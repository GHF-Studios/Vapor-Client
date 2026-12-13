#!/usr/bin/env python3
"""Create a canonical provenance manifest for a local Vapor release candidate."""

from __future__ import annotations

import argparse
from datetime import date as calendar_date
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from urllib.parse import urlsplit


VERSION_PATTERN = re.compile(
    r"0\.5\.0-pre-alpha-(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z"
)
TOOLCHAIN_VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+\Z")
TOOLCHAIN_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
TARGETS = ["x86_64-unknown-linux-gnu", "x86_64-pc-windows-gnullvm"]
LINUX_ARCHIVE_NAME = "vapor-linux.tar.gz"
WINDOWS_ARCHIVE_NAME = "vapor-windows.tar.gz"
MAX_ARCHIVE_BYTES = 8 * 1024 * 1024 * 1024


class ManifestError(ValueError):
    """An input cannot be represented as a trusted candidate manifest."""


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        message = result.stderr.strip() or "Git command failed"
        raise ManifestError(message)
    return result.stdout.strip()


def ensure_clean(root: Path, label: str) -> None:
    status = git(
        root,
        "status",
        "--porcelain",
        "--untracked-files=all",
        "--ignore-submodules=none",
    )
    if status:
        raise ManifestError(f"{label} source worktree is dirty")


def repository_identity(root: Path) -> str:
    remote = git(root, "config", "--get", "remote.origin.url")
    if not remote:
        raise ManifestError("Client repository has no origin remote identity")
    # Git accepts both URL and scp-like SSH forms. Remove credentials and host,
    # retaining only the stable owner/repository identifier.
    if re.match(r"^[^/@:]+@[^:]+:", remote):
        path = remote.split(":", 1)[1]
    else:
        parsed = urlsplit(remote)
        path = parsed.path if parsed.scheme else remote
    path = path.strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    parts = path.split("/")
    if len(parts) < 2 or any(not part or part in {".", ".."} for part in parts[-2:]):
        raise ManifestError("Client origin remote does not identify an owner/repository")
    return "/".join(parts[-2:])


def submodule_gitlinks(root: Path) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    pending: list[tuple[Path, str]] = [(root, "")]
    while pending:
        repository, prefix = pending.pop()
        entries = git(repository, "ls-files", "--stage", "-z")
        for entry in entries.split("\0"):
            if not entry:
                continue
            header, relative_path = entry.split("\t", 1)
            mode, expected_commit, _stage = header.split()
            if mode != "160000":
                continue
            nested_root = repository / relative_path
            logical_path = f"{prefix}{relative_path}"
            try:
                nested_top = Path(git(nested_root, "rev-parse", "--show-toplevel")).resolve()
                actual_commit = git(nested_root, "rev-parse", "HEAD")
            except ManifestError as error:
                raise ManifestError(f"submodule {logical_path} is uninitialized") from error
            if nested_top != nested_root.resolve():
                raise ManifestError(f"submodule {logical_path} is uninitialized")
            if actual_commit != expected_commit:
                raise ManifestError(
                    f"submodule {logical_path} commit {actual_commit} does not match "
                    f"its gitlink {expected_commit}"
                )
            ensure_clean(nested_root, f"submodule {logical_path}")
            found.append({"path": logical_path.replace(os.sep, "/"), "commit": expected_commit})
            pending.append((nested_root, f"{logical_path}/"))
    return sorted(found, key=lambda item: item["path"])


def input_file(path: Path, label: str, *, allow_empty: bool = False) -> os.stat_result:
    try:
        metadata = path.lstat()
    except OSError as error:
        raise ManifestError(f"{label} file is missing or unreadable: {path.name}") from error
    if path.is_symlink() or not path.is_file():
        raise ManifestError(f"{label} must be a regular, non-symlink file")
    if not allow_empty and metadata.st_size == 0:
        raise ManifestError(f"{label} file is empty")
    return metadata


def archive_entry(path: Path, label: str) -> dict[str, object]:
    metadata = input_file(path, f"{label} archive")
    if metadata.st_size > MAX_ARCHIVE_BYTES:
        raise ManifestError(f"{label} archive exceeds the supported size limit")
    digest = hashlib.sha256()
    try:
        with path.open("rb") as archive:
            for chunk in iter(lambda: archive.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as error:
        raise ManifestError(f"could not read {label} archive") from error
    return {"name": path.name, "size": metadata.st_size, "sha256": digest.hexdigest()}


def validate_archive_inputs(linux: Path, windows: Path) -> None:
    input_file(linux, "Linux archive")
    input_file(windows, "Windows archive")
    try:
        if os.path.samefile(linux, windows):
            raise ManifestError("Linux and Windows archives must not be the same file")
    except OSError as error:
        raise ManifestError("could not compare Linux and Windows archive files") from error
    if linux.name != LINUX_ARCHIVE_NAME:
        raise ManifestError(f"Linux archive must be named {LINUX_ARCHIVE_NAME}")
    if windows.name != WINDOWS_ARCHIVE_NAME:
        raise ManifestError(f"Windows archive must be named {WINDOWS_ARCHIVE_NAME}")


def toolchain_identity(path: Path) -> dict[str, str]:
    input_file(path, "toolchain manifest")
    try:
        with path.open("rb") as source:
            metadata = tomllib.load(source)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ManifestError("toolchain manifest is not valid TOML") from error
    if type(metadata.get("schema")) is not int or metadata["schema"] != 1:
        raise ManifestError("toolchain manifest schema must be 1")
    channel = metadata.get("channel")
    version = metadata.get("version")
    date = metadata.get("date")
    if channel != "stable":
        raise ManifestError("toolchain manifest channel must be stable")
    if not isinstance(version, str) or not TOOLCHAIN_VERSION_PATTERN.fullmatch(version):
        raise ManifestError("toolchain manifest version is malformed")
    if not isinstance(date, str) or not TOOLCHAIN_DATE_PATTERN.fullmatch(date):
        raise ManifestError("toolchain manifest date is malformed")
    try:
        calendar_date.fromisoformat(date)
    except ValueError as error:
        raise ManifestError("toolchain manifest date is malformed") from error
    return {"channel": channel, "version": version, "date": date}


def canonical_json(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def create_manifest(args: argparse.Namespace) -> dict[str, object]:
    if not VERSION_PATTERN.fullmatch(args.version):
        raise ManifestError("candidate version is malformed")
    validate_archive_inputs(args.linux_archive, args.windows_archive)
    source_root = args.source_root
    if source_root.is_symlink() or not source_root.is_dir():
        raise ManifestError("source root must be a real directory")
    actual_root = Path(git(source_root, "rev-parse", "--show-toplevel")).resolve()
    if actual_root != source_root.resolve():
        raise ManifestError("source root must be the Client repository root")
    submodules = submodule_gitlinks(source_root)
    ensure_clean(source_root, "Client")
    commit = git(source_root, "rev-parse", "HEAD")
    base: dict[str, object] = {
        "schema": 1,
        "version": args.version,
        "source": {
            "repository": repository_identity(source_root),
            "commit": commit,
            "submodules": submodules,
        },
        "targets": TARGETS,
        "toolchain": toolchain_identity(args.toolchain_manifest),
        "archives": {
            "linux": archive_entry(args.linux_archive, "Linux"),
            "windows": archive_entry(args.windows_archive, "Windows"),
        },
    }
    return {"candidate_id": hashlib.sha256(canonical_json(base)).hexdigest(), **base}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--linux-archive", type=Path, required=True)
    parser.add_argument("--windows-archive", type=Path, required=True)
    parser.add_argument("--toolchain-manifest", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        manifest = create_manifest(args)
        output = args.output
        if output.is_symlink():
            raise ManifestError("output must not be a symlink")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(canonical_json(manifest) + b"\n")
    except (ManifestError, OSError) as error:
        print(f"candidate manifest error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
