#!/usr/bin/env python3
"""Select the next stable pre-alpha release after verifying each platform feed."""

import argparse
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ORIGIN = "https://vapor.ghf-studios.site"
KEY_ID = "vapor-release-2026-11-24"
PUBLIC_KEY = bytes.fromhex("1e3ab22c2cf6cb7c67cf92ca5a9e242e8fc697c15ed04589da4cbd7ed1842a43")
VERSION_PATTERN = re.compile(
    r"0\.5\.0-pre-alpha-(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
)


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


def next_stable_version(verified: list[tuple[tuple[int, int, int], str]]) -> str:
    if not verified:
        raise ValueError("at least one verified stable platform version is required")
    major, minor, patch = max(item[0] for item in verified)
    return f"0.5.0-pre-alpha-{major}.{minor}.{patch + 1}"


def require_candidate_version(candidate: str, expected: str) -> None:
    if candidate != expected:
        raise ValueError(
            f"candidate version {candidate} is stale or out of sequence; "
            f"the next stable release version is {expected}. Repackage and revalidate the candidate"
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
        verified = [
            latest_verified_version(platform, Path(temporary))
            for platform in ("linux-x86_64", "windows-x86_64")
        ]
    expected = next_stable_version(verified)
    if args.require_candidate is not None:
        try:
            require_candidate_version(args.require_candidate, expected)
        except ValueError as error:
            raise SystemExit(f"stable candidate version check failed: {error}") from None
        print(f"Candidate version {expected} is the next stable release version.")
    else:
        print(expected)


if __name__ == "__main__":
    main()
