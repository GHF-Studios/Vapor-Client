#!/usr/bin/env python3
"""Select or validate a stable pre-alpha SemVer release against both feeds."""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.error import HTTPError
import urllib.request

ORIGIN = "https://vapor.ghf-studios.site"
KEY_ID = "vapor-release-2026-11-24"
PUBLIC_KEY = bytes.fromhex("1e3ab22c2cf6cb7c67cf92ca5a9e242e8fc697c15ed04589da4cbd7ed1842a43")
VERSION_PATTERN = re.compile(
    r"0\.5\.0-pre-alpha-(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
)
PLATFORMS = ("linux-x86_64", "windows-x86_64")


def latest_verified_version(platform: str, temp: Path) -> tuple[tuple[int, int, int], str]:
    api = f"{ORIGIN}/api/updates/v1/vapor/stable/{platform}/latest.json"
    with urllib.request.urlopen(api, timeout=30) as response:
        manifest_bytes = response.read(64 * 1024 + 1)
    if len(manifest_bytes) > 64 * 1024:
        raise SystemExit(f"{platform} stable manifest is too large")

    with urllib.request.urlopen(api + ".sig", timeout=30) as response:
        signature_hex = response.read(256).decode("ascii").strip()
    if not re.fullmatch(r"[0-9a-f]{128}", signature_hex):
        raise SystemExit(f"{platform} stable signature is malformed")

    manifest = json.loads(manifest_bytes)
    if (
        manifest.get("key_id") != KEY_ID
        or manifest.get("channel") != "stable"
        or manifest.get("platform") != platform
    ):
        raise SystemExit(f"{platform} stable manifest identity is invalid")
    version = manifest.get("version")
    match = VERSION_PATTERN.fullmatch(version) if isinstance(version, str) else None
    if match is None:
        raise SystemExit(f"{platform} stable version violates the pinned pre-alpha SemVer policy")

    public_der = temp / "vapor-release-public.der"
    public_der.write_bytes(bytes.fromhex("302a300506032b6570032100") + PUBLIC_KEY)
    manifest_path = temp / f"{platform}-manifest.json"
    signature_path = temp / f"{platform}-manifest.sig"
    manifest_path.write_bytes(manifest_bytes)
    signature_path.write_bytes(bytes.fromhex(signature_hex))
    subprocess.run(
        [
            "openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
            "-inkey", str(public_der), "-rawin", "-in", str(manifest_path),
            "-sigfile", str(signature_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return tuple(map(int, match.groups())), version


def parse_version_history(platform: str, data: bytes) -> list[str]:
    try:
        history = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{platform} stable version history is invalid JSON") from error
    if (
        not isinstance(history, dict)
        or history.get("channel") != "stable"
        or history.get("platform") != platform
        or not isinstance(history.get("versions"), list)
    ):
        raise ValueError(f"{platform} stable version history identity is invalid")
    versions = history["versions"]
    if any(
        not isinstance(version, str) or VERSION_PATTERN.fullmatch(version) is None
        for version in versions
    ):
        raise ValueError(f"{platform} stable version history contains a malformed version")
    return versions


def stable_version_history(platform: str) -> list[str]:
    api = f"{ORIGIN}/api/updates/v1/vapor/stable/{platform}/versions.json"
    with urllib.request.urlopen(api, timeout=30) as response:
        data = response.read(64 * 1024 + 1)
    if len(data) > 64 * 1024:
        raise SystemExit(f"{platform} stable version history is too large")
    try:
        return parse_version_history(platform, data)
    except ValueError as error:
        raise SystemExit(str(error)) from None


def require_version_unpublished(candidate: str, published: list[str]) -> None:
    if candidate in published:
        raise ValueError(f"candidate version {candidate} already has an immutable release")


def require_immutable_release_absent(candidate: str, platform: str) -> None:
    url = f"{ORIGIN}/api/updates/v1/vapor/releases/{candidate}/{platform}/manifest.json"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            if response.geturl() != url:
                raise SystemExit(f"{platform} immutable release check redirected unexpectedly")
            raise SystemExit(
                f"candidate version {candidate} already has an immutable {platform} manifest"
            )
    except HTTPError as error:
        if error.code == 404 and error.geturl() == url:
            error.close()
            return
        error.close()
        raise SystemExit(
            f"{platform} immutable release check failed at {error.geturl()} "
            f"with HTTP {error.code}"
        ) from None


def next_stable_version(verified: list[tuple[tuple[int, int, int], str]]) -> str:
    if not verified:
        raise ValueError("at least one verified stable platform version is required")
    major, minor, patch = max(item[0] for item in verified)
    return f"0.5.0-pre-alpha-{major}.{minor}.{patch + 1}"


def require_candidate_version(
    candidate: str,
    latest_verified: list[tuple[tuple[int, int, int], str]],
) -> None:
    match = VERSION_PATTERN.fullmatch(candidate)
    if match is None:
        raise ValueError(f"candidate version {candidate} violates the pinned pre-alpha SemVer policy")
    if not latest_verified:
        raise ValueError("at least one verified stable platform version is required")
    candidate_parts = tuple(map(int, match.groups()))
    latest_parts, latest_version = max(latest_verified)
    if candidate_parts <= latest_parts:
        raise ValueError(
            f"candidate version {candidate} is not newer than the latest verified stable version "
            f"{latest_version}. Repackage and revalidate the candidate"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temporary-root", type=Path, required=True)
    parser.add_argument("--require-candidate")
    args = parser.parse_args()
    args.temporary_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix="next-release-", dir=args.temporary_root
    ) as temporary:
        verified = [latest_verified_version(platform, Path(temporary)) for platform in PLATFORMS]
    published = sorted(
        {
            version
            for platform in PLATFORMS
            for version in stable_version_history(platform)
        }
    )
    verified.extend(
        (tuple(map(int, VERSION_PATTERN.fullmatch(version).groups())), version)
        for version in published
    )
    if args.require_candidate is not None:
        try:
            require_candidate_version(args.require_candidate, verified)
        except ValueError as error:
            raise SystemExit(f"stable candidate version check failed: {error}") from None
        try:
            require_version_unpublished(args.require_candidate, published)
        except ValueError as error:
            raise SystemExit(f"stable candidate version check failed: {error}") from None
        for platform in PLATFORMS:
            require_immutable_release_absent(args.require_candidate, platform)
        print(f"Candidate version {args.require_candidate} is newer than all verified stable releases.")
    else:
        print(next_stable_version(verified))


if __name__ == "__main__":
    main()
