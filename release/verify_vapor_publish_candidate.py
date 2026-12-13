#!/usr/bin/env python3
"""Verify a signed artifact is exactly the candidate approved by native gates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys

from verify_signed_candidate_setup_install import verify_bundle


REPOSITORY = "GHF-Studios/Vapor-Client"
TARGETS = ["x86_64-unknown-linux-gnu", "x86_64-pc-windows-gnullvm"]
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
MAX_CANDIDATE_BYTES = 1024 * 1024
PLATFORMS = {
    "linux": ("linux-x86_64", "linux"),
    "windows": ("windows-x86_64", "windows"),
}


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"candidate provenance contains duplicate field {key!r}")
        result[key] = value
    return result


def _read_candidate(path: Path, expected_tag: str) -> tuple[dict, str]:
    if path.is_symlink() or not path.is_file():
        raise ValueError("candidate.json must be a regular non-symlink file")
    if not 0 < path.stat().st_size <= MAX_CANDIDATE_BYTES:
        raise ValueError("candidate.json size is invalid")
    try:
        candidate = json.loads(path.read_bytes(), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("candidate.json is malformed") from error
    if not isinstance(candidate, dict) or set(candidate) != {
        "candidate_id", "schema", "version", "source", "targets", "toolchain", "archives"
    }:
        raise ValueError("candidate.json schema is unexpected")
    candidate_id = candidate.get("candidate_id")
    if not isinstance(candidate_id, str) or not HEX64.fullmatch(candidate_id):
        raise ValueError("candidate identity is malformed")
    expected_id = expected_tag.removeprefix("vapor-candidate-")
    if expected_tag != f"vapor-candidate-{candidate_id}" or candidate_id != expected_id:
        raise ValueError("candidate identity does not match the requested tag")
    base = dict(candidate)
    del base["candidate_id"]
    encoded = json.dumps(base, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    if hashlib.sha256(encoded).hexdigest() != candidate_id:
        raise ValueError("candidate provenance digest is invalid")
    if candidate.get("schema") != 1:
        raise ValueError("candidate provenance schema version is unsupported")
    source = candidate.get("source")
    if not isinstance(source, dict) or source.get("repository") != REPOSITORY:
        raise ValueError("candidate source repository is unexpected")
    if not isinstance(source.get("commit"), str) or not HEX40.fullmatch(source["commit"]):
        raise ValueError("candidate source commit is malformed")
    if candidate.get("targets") != TARGETS:
        raise ValueError("candidate target matrix is unexpected")
    archives = candidate.get("archives")
    if not isinstance(archives, dict) or set(archives) != {"linux", "windows"}:
        raise ValueError("candidate archive provenance is incomplete")
    for name, archive_name in (("linux", "vapor-linux.tar.gz"), ("windows", "vapor-windows.tar.gz")):
        archive = archives[name]
        if not isinstance(archive, dict) or archive.get("name") != archive_name:
            raise ValueError(f"candidate {name} archive provenance is invalid")
        if type(archive.get("size")) is not int or archive["size"] <= 0:
            raise ValueError(f"candidate {name} archive size is invalid")
        if not isinstance(archive.get("sha256"), str) or not HEX64.fullmatch(archive["sha256"]):
            raise ValueError(f"candidate {name} archive digest is invalid")
    if not isinstance(candidate.get("version"), str):
        raise ValueError("candidate release version is missing")
    return candidate, candidate_id


def verify_candidate_bundle(root: Path, candidate_tag: str) -> str:
    if root.is_symlink() or not root.is_dir():
        raise ValueError("downloaded candidate artifact root must be a real directory")
    candidate, _candidate_id = _read_candidate(root / "candidate.json", candidate_tag)
    expected_top = {"candidate.json", "linux", "windows"}
    if {entry.name for entry in root.iterdir()} != expected_top:
        raise ValueError("validated candidate artifact has unexpected top-level contents")
    version = candidate["version"]
    for key, (platform, directory) in PLATFORMS.items():
        base = root / directory
        if base.is_symlink() or not base.is_dir():
            raise ValueError(f"signed {key} bundle is missing or unsafe")
        bundle = base / "releases" / version / platform
        if not bundle.is_dir():
            raise ValueError(f"signed {key} release bundle is missing")
        manifest, _archive = verify_bundle(bundle, version, platform)
        signed = manifest.get("artifact")
        provenance = candidate["archives"][key]
        if signed.get("size") != provenance["size"] or signed.get("sha256") != provenance["sha256"]:
            raise ValueError(f"signed {key} archive does not match candidate provenance")
    return version


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--candidate-tag", required=True)
    parser.add_argument("--github-output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        version = verify_candidate_bundle(args.directory, args.candidate_tag)
        with args.github_output.open("a", encoding="utf-8") as output:
            output.write(f"version={version}\n")
        print(f"Verified the signed Linux/Windows candidate {args.candidate_tag} ({version}).")
    except (OSError, ValueError) as error:
        print(f"signed candidate verification error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
