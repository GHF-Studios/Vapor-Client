#!/usr/bin/env python3
"""Verify the published detached Windows setup and exercise install plus same-version repeat."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request


ORIGIN = "https://vapor.ghf-studios.site"
PLATFORM = "windows-x86_64"
KEY_ID = "vapor-release-2026-11-24"
PUBLIC_KEY = bytes.fromhex(
    "1e3ab22c2cf6cb7c67cf92ca5a9e242e8fc697c15ed04589da4cbd7ed1842a43"
)
MAX_MANIFEST_BYTES = 64 * 1024
MAX_SETUP_BYTES = 512 * 1024 * 1024
VERSION_PATTERN = re.compile(
    r"0\.5\.0-pre-alpha-(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z"
)


def _openssl_command() -> str:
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


def _openssl_verify(manifest_bytes: bytes, signature: bytes, public_key: bytes) -> None:
    if len(public_key) != 32 or len(signature) != 64:
        raise ValueError("release signature or public key has an invalid size")
    with tempfile.TemporaryDirectory(prefix="vapor-release-verify-") as temp:
        root = Path(temp)
        public_der = root / "release-public.der"
        manifest_path = root / "manifest.json"
        signature_path = root / "manifest.sig"
        public_der.write_bytes(bytes.fromhex("302a300506032b6570032100") + public_key)
        manifest_path.write_bytes(manifest_bytes)
        signature_path.write_bytes(signature)
        result = subprocess.run(
            [
                _openssl_command(), "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
                "-inkey", str(public_der), "-rawin", "-in", str(manifest_path),
                "-sigfile", str(signature_path),
            ],
            capture_output=True,
            check=False,
            text=True,
        )
        if result.returncode != 0:
            raise ValueError("release manifest signature verification failed")


def verify_signed_manifest(
    manifest_bytes: bytes,
    signature_hex: str,
    public_key: bytes,
    expected_version: str,
) -> dict:
    if not 0 < len(manifest_bytes) <= MAX_MANIFEST_BYTES:
        raise ValueError("release manifest size is invalid")
    if not VERSION_PATTERN.fullmatch(expected_version):
        raise ValueError("expected release version is invalid")
    if not re.fullmatch(r"[0-9a-f]{128}", signature_hex):
        raise ValueError("release signature is malformed")
    try:
        manifest = json.loads(manifest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("release manifest is not valid JSON") from error
    if not isinstance(manifest, dict):
        raise ValueError("release manifest must be a JSON object")
    if manifest.get("key_id") != KEY_ID:
        raise ValueError("release manifest key identity is not trusted")
    if manifest.get("channel") != "stable" or manifest.get("platform") != PLATFORM:
        raise ValueError("release manifest channel or platform is unexpected")
    version = manifest.get("version")
    if version != expected_version or not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
        raise ValueError("release manifest version does not match this workflow run")
    expected_url = f"{ORIGIN}/api/updates/v1/vapor/releases/{version}/{PLATFORM}/vapor-setup.exe"
    setup = manifest.get("setup")
    if not isinstance(setup, dict) or setup.get("url") != expected_url:
        raise ValueError("signed setup URL is outside its immutable release path")
    size = setup.get("size")
    digest = setup.get("sha256")
    if not isinstance(size, int) or isinstance(size, bool) or not 0 < size <= MAX_SETUP_BYTES:
        raise ValueError("signed setup size is invalid")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("signed setup digest is invalid")
    _openssl_verify(manifest_bytes, bytes.fromhex(signature_hex), public_key)
    return manifest


def verify_setup_payload(payload: bytes, manifest: dict) -> None:
    setup = manifest["setup"]
    if len(payload) != setup["size"]:
        raise ValueError("setup executable size does not match the signed manifest")
    if hashlib.sha256(payload).hexdigest() != setup["sha256"]:
        raise ValueError("setup executable digest does not match the signed manifest")
    if payload[:2] != b"MZ":
        raise ValueError("signed setup payload is not a Windows executable")


def verify_stable_pointer(latest_bytes: bytes, immutable_bytes: bytes, expected_version: str) -> None:
    try:
        latest = json.loads(latest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("stable release pointer is not valid JSON") from error
    if not isinstance(latest, dict) or latest.get("version") != expected_version:
        raise ValueError("stable release pointer version does not match this workflow run")
    if latest_bytes != immutable_bytes:
        raise ValueError("stable pointer does not match the signed immutable release manifest")


def download_verified_setup(expected_version: str, destination: Path) -> None:
    if not VERSION_PATTERN.fullmatch(expected_version):
        raise ValueError("expected release version is invalid")
    feed = f"{ORIGIN}/api/updates/v1/vapor/stable/{PLATFORM}/latest.json"
    with urllib.request.urlopen(feed, timeout=30) as response:
        manifest_bytes = response.read(MAX_MANIFEST_BYTES + 1)
    immutable = f"{ORIGIN}/api/updates/v1/vapor/releases/{expected_version}/{PLATFORM}/manifest.json"
    with urllib.request.urlopen(immutable, timeout=30) as response:
        immutable_bytes = response.read(MAX_MANIFEST_BYTES + 1)
    with urllib.request.urlopen(immutable + ".sig", timeout=30) as response:
        signature_hex = response.read(256).decode("ascii").strip()
    verify_stable_pointer(manifest_bytes, immutable_bytes, expected_version)
    manifest = verify_signed_manifest(immutable_bytes, signature_hex, PUBLIC_KEY, expected_version)
    setup_url = manifest["setup"]["url"]
    with urllib.request.urlopen(setup_url, timeout=300) as response:
        payload = response.read(manifest["setup"]["size"] + 1)
    verify_setup_payload(payload, manifest)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)


def run_setup_command(setup: Path, args: list[str], env: dict[str, str]) -> str:
    result = subprocess.run(
        [str(setup), *args],
        capture_output=True,
        check=False,
        text=True,
        timeout=60 * 60,
        env=env,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"vapor-setup {' '.join(args)} failed with exit code {result.returncode}\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result.stdout.strip()


def install_command_args(root: Path) -> list[str]:
    return ["install", "--root", str(root), "--channel", "stable"]


def repair_command_args(root: Path) -> list[str]:
    return ["repair", "--root", str(root)]


def uninstall_command_args(root: Path) -> list[str]:
    return ["uninstall", "--root", str(root), "--confirm"]


def install_root_from_setup(
    setup: Path,
    vapor_root: Path | None,
    env: dict[str, str],
    expected_version: str,
) -> str:
    if vapor_root is None or not vapor_root.is_absolute():
        raise RuntimeError("an explicit absolute Vapor root is required")
    run_setup_command(setup, install_command_args(vapor_root), env)
    return str(vapor_root / "apps" / "vapor" / "releases" / expected_version)


def maintenance_logs(logs_root: Path) -> set[Path]:
    if not logs_root.is_dir():
        return set()
    return {
        path
        for path in logs_root.glob("vapor-maintenance-*.log")
        if path.is_file() and not path.is_symlink()
    }


def handoff_log_path(logs_root: Path, previous_logs: set[Path]) -> Path:
    new_logs = maintenance_logs(logs_root) - previous_logs
    if not new_logs:
        raise RuntimeError(
            f"standalone maintenance command did not create a new maintenance result log under {logs_root}"
        )
    if len(new_logs) > 1:
        raise RuntimeError("standalone maintenance command created multiple new maintenance result logs")
    return next(iter(new_logs))


def require_windows_runtime(release_root: Path) -> None:
    binary_root = release_root / "bin" / "x86_64-pc-windows-gnullvm"
    required = ("vapor-entrypoint.exe", "vapor-steam-provider.exe")
    missing = [name for name in required if not (binary_root / name).is_file()]
    if missing:
        raise RuntimeError(
            "installed Windows release is missing required runtime file(s): "
            + ", ".join(missing)
        )


def wait_for_handoff(log_path: Path, expected_operation: str, timeout_seconds: int = 1200) -> None:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        try:
            contents = log_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            time.sleep(1)
            continue
        if "Vapor maintenance worker exit code:" in contents:
            if "Vapor maintenance worker exit code: 0" not in contents:
                raise RuntimeError(f"detached {expected_operation} failed:\n{contents}")
            return
        if "Vapor maintenance handoff failed:" in contents:
            raise RuntimeError(f"detached {expected_operation} failed before the worker completed:\n{contents}")
        time.sleep(1)
    raise RuntimeError(f"detached {expected_operation} did not finish within {timeout_seconds} seconds")


def run_install_smoke(setup: Path, expected_version: str, smoke_root: Path) -> None:
    if os.name != "nt":
        raise RuntimeError("the published Windows setup install smoke must run on Windows")
    siblings = sorted(path.name for path in setup.parent.iterdir())
    if not setup.is_file() or siblings != [setup.name]:
        raise RuntimeError(f"bootstrap directory must contain only vapor-setup.exe: {siblings}")
    profile = smoke_root / "UserProfile"
    profile.mkdir(parents=True, exist_ok=True)
    vapor_root = smoke_root / "candidate" / "Big Fat Storage" / "Vapor Root With Spaces"
    env = os.environ.copy()
    env["USERPROFILE"] = str(profile)
    env["VAPOR_ROOT"] = str(vapor_root)
    env.pop("VAPOR_USER_DATA_ROOT", None)
    env.pop("VAPOR_HOME", None)
    app_root = vapor_root / "apps" / "vapor"
    install_root = install_root_from_setup(setup, vapor_root, env, expected_version)
    expected_root = app_root / "releases" / expected_version
    if Path(install_root).resolve() != expected_root.resolve():
        raise RuntimeError(f"setup installed outside the explicitly selected Vapor root: {install_root}")
    require_windows_runtime(expected_root)
    pointer = app_root / "active.version"
    if pointer.read_text(encoding="utf-8").strip() != expected_version:
        raise RuntimeError("the installed Vapor release was not activated")

    second_root = install_root_from_setup(setup, vapor_root, env, expected_version)
    if Path(second_root).resolve() != expected_root.resolve():
        raise RuntimeError("repeated standalone setup did not remain on the signed stable release")

    sentinel = vapor_root / "data" / "state" / "maintenance-preserves-user-data.txt"
    sentinel.parent.mkdir(parents=True, exist_ok=True)
    sentinel.write_text("preserve through ordinary app removal", encoding="utf-8")
    installed_setup = expected_root / "bin" / "x86_64-pc-windows-gnullvm" / "vapor-setup.exe"
    logs_root = vapor_root / "logs"
    repair_logs_before = maintenance_logs(logs_root)
    run_setup_command(installed_setup, repair_command_args(vapor_root), env)
    wait_for_handoff(handoff_log_path(logs_root, repair_logs_before), "repair")
    if pointer.read_text(encoding="utf-8").strip() != expected_version:
        raise RuntimeError("detached repair did not activate the signed stable release")
    require_windows_runtime(expected_root)

    uninstall_logs_before = maintenance_logs(logs_root)
    run_setup_command(installed_setup, uninstall_command_args(vapor_root), env)
    wait_for_handoff(handoff_log_path(logs_root, uninstall_logs_before), "uninstall")
    if expected_root.exists() or pointer.exists():
        raise RuntimeError("detached uninstall left Vapor release files or the active pointer behind")
    if sentinel.read_text(encoding="utf-8") != "preserve through ordinary app removal":
        raise RuntimeError("ordinary standalone uninstall removed Vapor User Data")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--smoke-root", type=Path)
    args = parser.parse_args()
    try:
        download_verified_setup(args.version, args.output)
        print(f"Verified standalone setup for {args.version}: {args.output}")
        if args.smoke_root is not None:
            run_install_smoke(args.output, args.version, args.smoke_root)
            print("Verified isolated Windows install, same-version repeat, detached repair, and data-preserving uninstall")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
