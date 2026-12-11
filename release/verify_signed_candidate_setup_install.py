#!/usr/bin/env python3
"""Verify a signed Vapor release bundle and exercise isolated setup lifecycle."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time


ORIGIN = "https://vapor.ghf-studios.site"
KEY_ID = "vapor-release-2026-11-24"
PUBLIC_KEY = bytes.fromhex(
    "1e3ab22c2cf6cb7c67cf92ca5a9e242e8fc697c15ed04589da4cbd7ed1842a43"
)
PLATFORMS = {
    "linux-x86_64": "x86_64-unknown-linux-gnu",
    "windows-x86_64": "x86_64-pc-windows-gnullvm",
}
VERSION_PATTERN = re.compile(
    r"0\.5\.0-pre-alpha-(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z"
)
MAX_MANIFEST_BYTES = 64 * 1024
MAX_ARCHIVE_BYTES = 8 * 1024 * 1024 * 1024
MAX_BOOTSTRAP_FILE_BYTES = 512 * 1024 * 1024


def openssl_command() -> str:
    configured = os.environ.get("VAPOR_OPENSSL") or shutil.which("openssl")
    if configured:
        return configured
    if os.name == "nt":
        candidates = [
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git/usr/bin/openssl.exe",
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Git/usr/bin/openssl.exe",
        ]
        for candidate in candidates:
            if candidate.is_file():
                return str(candidate)
    raise RuntimeError("OpenSSL is required to verify the signed Vapor release manifest")


def verify_signature(manifest: bytes, signature_hex: str) -> None:
    if len(PUBLIC_KEY) != 32 or not re.fullmatch(r"[0-9a-f]{128}", signature_hex):
        raise ValueError("release signature or pinned public key has an invalid format")
    with tempfile.TemporaryDirectory(prefix="vapor-candidate-signature-") as temp:
        root = Path(temp)
        public_der = root / "release-public.der"
        manifest_path = root / "manifest.json"
        signature_path = root / "manifest.sig"
        public_der.write_bytes(bytes.fromhex("302a300506032b6570032100") + PUBLIC_KEY)
        manifest_path.write_bytes(manifest)
        signature_path.write_bytes(bytes.fromhex(signature_hex))
        result = subprocess.run(
            [
                openssl_command(), "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
                "-inkey", str(public_der), "-rawin", "-in", str(manifest_path),
                "-sigfile", str(signature_path),
            ],
            capture_output=True,
            check=False,
            text=True,
        )
        if result.returncode:
            raise ValueError("release manifest signature verification failed")


def _regular_file(path: Path, label: str, max_bytes: int) -> bytes:
    metadata = path.lstat()
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{label} must be a regular, non-symlink file")
    if metadata.st_size <= 0 or metadata.st_size > max_bytes:
        raise ValueError(f"{label} size is invalid")
    return path.read_bytes()


def verify_bundle(bundle: Path, version: str, platform: str) -> tuple[dict, Path]:
    if platform not in PLATFORMS:
        raise ValueError("expected platform must be linux-x86_64 or windows-x86_64")
    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError("expected release version is invalid")
    bundle = bundle.absolute()
    if bundle.is_symlink() or not bundle.is_dir():
        raise ValueError("bundle directory must be a real directory")
    manifest_bytes = _regular_file(bundle / "manifest.json", "manifest.json", MAX_MANIFEST_BYTES)
    signature_bytes = _regular_file(bundle / "manifest.json.sig", "manifest.json.sig", 128)
    try:
        signature_hex = signature_bytes.decode("ascii")
        manifest = json.loads(manifest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("release manifest or detached signature is malformed") from error
    if not isinstance(manifest, dict):
        raise ValueError("release manifest must be a JSON object")
    if manifest.get("key_id") != KEY_ID:
        raise ValueError("release manifest key identity is not trusted")
    if manifest.get("channel") != "stable" or manifest.get("platform") != platform:
        raise ValueError("release manifest channel or platform is unexpected")
    if manifest.get("version") != version:
        raise ValueError("release manifest version does not match the candidate")
    artifact = manifest.get("artifact")
    if not isinstance(artifact, dict):
        raise ValueError("release manifest has no artifact declaration")
    expected_url = f"{ORIGIN}/api/updates/v1/vapor/releases/{version}/{platform}/vapor.tar.gz"
    if artifact.get("url") != expected_url:
        raise ValueError("signed artifact URL is outside its immutable release path")
    size = artifact.get("size")
    digest = artifact.get("sha256")
    if not isinstance(size, int) or isinstance(size, bool) or not 0 < size <= MAX_ARCHIVE_BYTES:
        raise ValueError("signed artifact size is invalid")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("signed artifact SHA-256 is invalid")
    verify_signature(manifest_bytes, signature_hex)
    archive = bundle / "vapor.tar.gz"
    archive_metadata = archive.lstat()
    if archive.is_symlink() or not archive.is_file():
        raise ValueError("vapor.tar.gz must be a regular, non-symlink file")
    if archive_metadata.st_size != size or archive_metadata.st_size > MAX_ARCHIVE_BYTES:
        raise ValueError("archive size does not match the signed manifest")
    hasher = hashlib.sha256()
    with archive.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            hasher.update(chunk)
    if hasher.hexdigest() != digest:
        raise ValueError("archive SHA-256 does not match the signed manifest")
    return manifest, archive


def extract_bootstrap(archive: Path, destination: Path, platform: str) -> Path:
    target = PLATFORMS[platform]
    names = ["vapor-setup.exe", "libunwind.dll"] if platform == "windows-x86_64" else ["vapor-setup"]
    wanted = {f"bin/{target}/{name}": name for name in names}
    destination.mkdir(parents=True, exist_ok=False)
    found: set[str] = set()
    try:
        with tarfile.open(archive, mode="r:gz") as tar:
            for member in tar:
                raw_name = member.name
                while raw_name.startswith("./"):
                    raw_name = raw_name[2:]
                path = PurePosixPath(raw_name)
                if path.is_absolute() or ".." in path.parts:
                    raise ValueError("release archive contains an unsafe path")
                output_name = wanted.get(path.as_posix())
                if output_name is None:
                    continue
                if output_name in found:
                    raise ValueError(f"release archive contains duplicate {output_name}")
                if not member.isfile() or member.size <= 0 or member.size > MAX_BOOTSTRAP_FILE_BYTES:
                    raise ValueError(f"release archive {output_name} is not a bounded regular file")
                source = tar.extractfile(member)
                if source is None:
                    raise ValueError(f"release archive cannot read {output_name}")
                output = destination / output_name
                with output.open("xb") as target_file:
                    copied = 0
                    for chunk in iter(lambda: source.read(1024 * 1024), b""):
                        copied += len(chunk)
                        if copied > member.size or copied > MAX_BOOTSTRAP_FILE_BYTES:
                            raise ValueError(f"release archive {output_name} exceeded its declared size")
                        target_file.write(chunk)
                if copied != member.size:
                    raise ValueError(f"release archive {output_name} was truncated")
                found.add(output_name)
    except (tarfile.TarError, OSError) as error:
        raise ValueError(f"could not safely read signed release archive: {error}") from error
    if found != set(names):
        missing = ", ".join(sorted(set(names) - found))
        raise ValueError(f"release archive is missing bootstrap file(s): {missing}")
    setup_name = "vapor-setup.exe" if platform == "windows-x86_64" else "vapor-setup"
    setup = destination / setup_name
    if platform == "windows-x86_64":
        if setup.read_bytes()[:2] != b"MZ":
            raise ValueError("Windows setup payload is not a PE executable")
    else:
        setup.chmod(0o755)
    return setup


def run_setup(setup: Path, args: list[str], env: dict[str, str]) -> str:
    result = subprocess.run(
        [str(setup), *args], capture_output=True, check=False, text=True,
        timeout=60 * 60, env=env,
    )
    if result.returncode:
        raise RuntimeError(
            f"vapor-setup {' '.join(args)} failed ({result.returncode})\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result.stdout.strip()


def require_installed_runtime(release_root: Path, platform: str) -> None:
    target = PLATFORMS[platform]
    executable_suffix = ".exe" if platform == "windows-x86_64" else ""
    required = (
        f"vapor-entrypoint{executable_suffix}",
        f"vapor-steam-provider{executable_suffix}",
    )
    binary_root = release_root / "bin" / target
    missing = [name for name in required if not (binary_root / name).is_file()]
    if missing:
        raise RuntimeError(
            f"installed {platform} release is missing required runtime file(s): "
            + ", ".join(missing)
        )


def maintenance_setup_for_lifecycle(
    bootstrap_setup: Path, release_root: Path, platform: str,
) -> Path:
    if platform != "windows-x86_64":
        return bootstrap_setup
    installed_setup = (
        release_root / "bin" / PLATFORMS[platform] / "vapor-setup.exe"
    )
    if installed_setup.is_symlink() or not installed_setup.is_file():
        raise RuntimeError(
            "installed Windows release is missing its regular vapor-setup.exe "
            "maintenance executable"
        )
    return installed_setup


def maintenance_logs(logs_root: Path) -> set[Path]:
    if not logs_root.is_dir():
        return set()
    return {
        path
        for path in logs_root.glob("vapor-maintenance-*.log")
        if path.is_file() and not path.is_symlink()
    }


def wait_for_windows_handoff(
    operation: str,
    *,
    logs_root: Path,
    previous_logs: set[Path],
    timeout: int = 1200,
) -> None:
    new_logs = maintenance_logs(logs_root) - previous_logs
    if not new_logs:
        raise RuntimeError(
            f"Windows {operation} did not create a maintenance result log under {logs_root}"
        )
    if len(new_logs) > 1:
        raise RuntimeError(
            f"Windows {operation} created multiple maintenance result logs"
        )
    log_path = next(iter(new_logs))
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            contents = log_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            time.sleep(1)
            continue
        if "Vapor maintenance worker exit code:" in contents:
            if "Vapor maintenance worker exit code: 0" not in contents:
                raise RuntimeError(f"detached Windows {operation} failed:\n{contents}")
            return
        if "Vapor maintenance handoff failed:" in contents:
            raise RuntimeError(f"detached Windows {operation} failed:\n{contents}")
        time.sleep(1)
    raise RuntimeError(f"detached Windows {operation} timed out")


def isolated_environment(root: Path, platform: str) -> tuple[dict[str, str], Path]:
    env = os.environ.copy()
    if platform == "windows-x86_64":
        if os.name != "nt":
            raise RuntimeError("Windows setup lifecycle must run on a native Windows host")
        profile = root / "UserProfile"
        profile.mkdir(parents=True)
        env["USERPROFILE"] = str(profile)
    else:
        if os.name == "nt":
            raise RuntimeError("Linux setup lifecycle must run on a native Linux host")
        home = root / "home"
        home.mkdir(parents=True)
        env["HOME"] = str(home)
    selected_root = root / "candidate" / "Vapor Root With Spaces"
    env["VAPOR_ROOT"] = str(selected_root)
    env.pop("VAPOR_USER_DATA_ROOT", None)
    env.pop("VAPOR_HOME", None)
    return env, selected_root


def run_lifecycle(setup: Path, bundle: Path, version: str, platform: str, smoke_root: Path) -> None:
    if smoke_root.exists() and (smoke_root.is_symlink() or not smoke_root.is_dir()):
        raise RuntimeError("smoke root must be a real directory")
    smoke_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vapor-candidate-smoke-", dir=smoke_root) as temp:
        isolated = Path(temp)
        env, vapor_root = isolated_environment(isolated, platform)
        expected_release = vapor_root / "apps" / "vapor" / "releases" / version
        pointer = vapor_root / "apps" / "vapor" / "active.version"
        sentinel = vapor_root / "data" / "state" / "candidate-preserves-user-data.txt"

        run_setup(setup, ["install", "--root", str(vapor_root), "--bundle", str(bundle)], env)
        first = expected_release
        if first.resolve() != expected_release.resolve():
            raise RuntimeError(f"setup installed outside isolated Vapor data: {first}")
        require_installed_runtime(expected_release, platform)
        if pointer.read_text(encoding="utf-8").strip() != version:
            raise RuntimeError("setup did not activate the signed candidate")

        run_setup(setup, ["install", "--root", str(vapor_root), "--bundle", str(bundle)], env)
        second = expected_release
        if second.resolve() != expected_release.resolve():
            raise RuntimeError("repeated setup changed the active release root")
        maintenance_setup = maintenance_setup_for_lifecycle(
            setup, expected_release, platform,
        )

        sentinel.parent.mkdir(parents=True, exist_ok=True)
        sentinel.write_text("preserve through uninstall", encoding="utf-8")
        logs_root = vapor_root / "logs"
        repair_logs_before = maintenance_logs(logs_root)
        run_setup(maintenance_setup, ["repair", "--root", str(vapor_root), "--bundle", str(bundle)], env)
        if os.name == "nt":
            wait_for_windows_handoff(
                "repair",
                logs_root=logs_root,
                previous_logs=repair_logs_before,
            )
        if pointer.read_text(encoding="utf-8").strip() != version:
            raise RuntimeError("repair did not preserve the active signed candidate")
        require_installed_runtime(expected_release, platform)

        uninstall_logs_before = maintenance_logs(logs_root)
        run_setup(maintenance_setup, ["uninstall", "--root", str(vapor_root), "--confirm"], env)
        if os.name == "nt":
            wait_for_windows_handoff(
                "uninstall",
                logs_root=logs_root,
                previous_logs=uninstall_logs_before,
            )
        if expected_release.exists() or pointer.exists():
            raise RuntimeError("uninstall left release files or active pointer behind")
        if sentinel.read_text(encoding="utf-8") != "preserve through uninstall":
            raise RuntimeError("uninstall removed Vapor user data")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--version", required=True)
    parser.add_argument("--platform", required=True, choices=sorted(PLATFORMS))
    parser.add_argument("--smoke-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        manifest, archive = verify_bundle(args.bundle, args.version, args.platform)
        args.smoke_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="vapor-candidate-run-", dir=args.smoke_root) as temp:
            bootstrap = Path(temp) / "bootstrap"
            setup = extract_bootstrap(archive, bootstrap, args.platform)
            run_lifecycle(setup, args.bundle.absolute(), args.version, args.platform, Path(temp))
        print(f"Verified signed {args.platform} candidate {manifest['version']} lifecycle")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, tarfile.TarError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
