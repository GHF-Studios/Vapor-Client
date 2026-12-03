#!/usr/bin/env python3
"""Build the pinned, minimal SSH client payloads used by Vapor Platform access."""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import os
import shutil
import stat
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath


WINDOWS_VERSION = "10.4.0.0p1-Preview"
WINDOWS_RELEASE_URL = (
    "https://github.com/PowerShell/Win32-OpenSSH/releases/download/"
    f"{WINDOWS_VERSION}/OpenSSH-Win64.zip"
)
WINDOWS_RELEASE_SHA256 = "b67ff8becd203502190ec42ac7787c24c2cd3325ed7700485fe7a1c83d2a7957"
WINDOWS_SOURCE_URL = "https://github.com/PowerShell/Win32-OpenSSH/archive/39d8050.tar.gz"
WINDOWS_SOURCE_SHA256 = "666b6086ae9f2eb24df5fe340d014a13ef658395f01b9c664169aa07404ba64f"
LINUX_VERSION = "10.6p2"
LINUX_SOURCE_URL = "https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-10.6p2.tar.gz"
LINUX_SOURCE_SHA256_B64 = "muRIcgkM8vBrPPn/FH5/FvMJZxNAdj7S+ZJIOYrinVs="
OPENSSH_RELEASE_KEY_URL = "https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/RELEASE_KEY.asc"
OPENSSH_RELEASE_KEY_FINGERPRINT = "7168B983815A5EEF59A4ADFD2A3F414E736060BA"
MAX_UPSTREAM_BYTES = 64 * 1024 * 1024
MAX_EXPANDED_BYTES = 256 * 1024 * 1024


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download(url: str, destination: Path, limit: int = MAX_UPSTREAM_BYTES) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "Vapor-OpenSSH-Packager/1"})
    with urllib.request.urlopen(request, timeout=90) as response:
        if response.geturl().split(":", 1)[0] != "https":
            raise ValueError(f"upstream redirected away from HTTPS: {url}")
        data = response.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError(f"upstream file is empty or exceeds {limit} bytes: {url}")
    destination.write_bytes(data)
    return data


def _safe_zip_members(archive: zipfile.ZipFile) -> dict[str, zipfile.ZipInfo]:
    members: dict[str, zipfile.ZipInfo] = {}
    total = 0
    for info in archive.infolist():
        path = PurePosixPath(info.filename)
        mode = info.external_attr >> 16
        file_type = stat.S_IFMT(mode)
        if (
            path.is_absolute()
            or ".." in path.parts
            or "\\" in info.filename
            or (file_type not in (0, stat.S_IFREG, stat.S_IFDIR))
        ):
            raise ValueError(f"unsafe Win32-OpenSSH archive member: {info.filename}")
        if info.filename in members:
            raise ValueError(f"duplicate Win32-OpenSSH archive member: {info.filename}")
        if info.is_dir():
            continue
        total += info.file_size
        if info.file_size <= 0 or total > MAX_EXPANDED_BYTES:
            raise ValueError("Win32-OpenSSH archive is empty or exceeds its expansion limit")
        members[path.as_posix()] = info
    return members


def _write_tar_gz(destination: Path, members: dict[str, bytes], modes: dict[str, int] | None = None) -> None:
    with tarfile.open(destination, "w:gz", format=tarfile.PAX_FORMAT) as archive:
        for name, contents in sorted(members.items()):
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"unsafe output member path: {name}")
            info = tarfile.TarInfo(path.as_posix())
            info.size = len(contents)
            info.mode = (modes or {}).get(name, 0o644)
            info.mtime = 0
            archive.addfile(info, io.BytesIO(contents))


def read_tar_gz(path: Path) -> dict[str, bytes]:
    result = {}
    with tarfile.open(path, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile() or member.name in result:
                raise ValueError("generated OpenSSH archive has an invalid or duplicate member")
            source = archive.extractfile(member)
            if source is None:
                raise ValueError("generated OpenSSH archive has an unreadable member")
            result[member.name] = source.read()
    return result


def copy_non_system_runtime_libraries(executables: list[Path], library_dir: Path) -> None:
    system_libraries = ("libc.so", "libm.so", "libdl.so", "libpthread.so", "librt.so", "libresolv.so", "ld-linux")
    pending = list(executables)
    visited: set[Path] = set()
    while pending:
        binary = pending.pop()
        canonical_binary = binary.resolve()
        if canonical_binary in visited:
            continue
        visited.add(canonical_binary)
        output = subprocess.check_output(["ldd", str(binary)], text=True, stderr=subprocess.STDOUT)
        for line in output.splitlines():
            if "not found" in line:
                raise ValueError(f"missing runtime library required by {binary}: {line.strip()}")
            if "=>" not in line:
                continue
            name, resolution = (part.strip() for part in line.split("=>", 1))
            if any(name.startswith(prefix) for prefix in system_libraries):
                continue
            resolved_path = Path(resolution.split()[0])
            if not resolved_path.is_file():
                raise ValueError(f"runtime dependency has no regular file: {resolved_path}")
            target = library_dir / name
            if not target.exists():
                shutil.copy2(resolved_path, target)
            pending.append(target)


def package_windows_zip(
    data: bytes,
    source_data: bytes,
    output_dir: Path,
    source_sha256: str = WINDOWS_SOURCE_SHA256,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as error:
        raise ValueError("pinned Win32-OpenSSH download is not a valid ZIP") from error
    with archive:
        members = _safe_zip_members(archive)
        required = {
            "OpenSSH-Win64/ssh.exe": "bin/ssh.exe",
            "OpenSSH-Win64/ssh-keygen.exe": "bin/ssh-keygen.exe",
            "OpenSSH-Win64/libcrypto.dll": "bin/libcrypto.dll",
            "OpenSSH-Win64/LICENSE.txt": "LICENSE.txt",
            "OpenSSH-Win64/NOTICE.txt": "NOTICE.txt",
        }
        missing = set(required) - members.keys()
        if missing:
            raise ValueError(f"pinned Win32-OpenSSH archive is missing required files: {sorted(missing)}")
        payload = {
            target: archive.read(source)
            for source, target in required.items()
            if target.startswith("bin/")
        }
        notices = {
            target: archive.read(source)
            for source, target in required.items()
            if not target.startswith("bin/")
        }
        spdx_prefix = "OpenSSH-Win64/_manifest/spdx_2.2/"
        for name, info in members.items():
            if name.startswith(spdx_prefix):
                relative = name.removeprefix(spdx_prefix)
                if relative:
                    notices[f"spdx/{relative}"] = archive.read(info)
        artifact_path = output_dir / "openssh.tar.gz"
        notices_path = output_dir / "openssh-notices.tar.gz"
        _write_tar_gz(artifact_path, payload)
        _write_tar_gz(notices_path, notices)
    if not source_data or sha256(source_data) != source_sha256:
        raise ValueError("Win32-OpenSSH source archive does not match the pinned commit checksum")
    source_path = output_dir / "openssh-source.tar.gz"
    _write_tar_gz(source_path, {"upstream-source.tar.gz": source_data})
    return {"artifact": artifact_path, "source": source_path, "notices": notices_path}


def _download_bytes(url: str, expected_sha256: str, limit: int = MAX_UPSTREAM_BYTES) -> bytes:
    with tempfile.TemporaryDirectory(prefix="vapor-openssh-fetch-") as temporary:
        data = download(url, Path(temporary) / "upstream", limit)
    if sha256(data) != expected_sha256:
        raise ValueError(f"upstream SHA-256 mismatch for {url}")
    return data


def package_linux_source(source_path: Path, output_dir: Path) -> dict[str, Path]:
    digest = base64.b64encode(hashlib.sha256(source_path.read_bytes()).digest()).decode("ascii")
    if digest != LINUX_SOURCE_SHA256_B64:
        raise ValueError("Portable OpenSSH source does not match the official 10.6p2 checksum")
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vapor-openssh-build-") as temporary:
        work = Path(temporary)
        key_path = work / "release-key.asc"
        signature_path = work / "source.tar.gz.asc"
        download(OPENSSH_RELEASE_KEY_URL, key_path, 64 * 1024)
        download(LINUX_SOURCE_URL + ".asc", signature_path, 64 * 1024)
        gnupg_home = work / "gnupg"
        gnupg_home.mkdir(mode=0o700)
        env = {**os.environ, "GNUPGHOME": str(gnupg_home)}
        subprocess.run(["gpg", "--batch", "--import", str(key_path)], env=env, check=True, stdout=subprocess.DEVNULL)
        fingerprints = subprocess.check_output(
            ["gpg", "--batch", "--with-colons", "--fingerprint"], env=env, text=True
        )
        if OPENSSH_RELEASE_KEY_FINGERPRINT not in fingerprints:
            raise ValueError("Portable OpenSSH release key fingerprint does not match the pinned key")
        subprocess.run(["gpg", "--batch", "--verify", str(signature_path), str(source_path)], env=env, check=True)

        with tarfile.open(source_path, "r:gz") as archive:
            roots = {PurePosixPath(member.name).parts[0] for member in archive.getmembers() if member.name}
            if roots != {f"openssh-{LINUX_VERSION}"}:
                raise ValueError("Portable OpenSSH source archive has an unexpected root directory")
            members = archive.getmembers()
            if any(
                PurePosixPath(member.name).is_absolute()
                or ".." in PurePosixPath(member.name).parts
                or not (member.isfile() or member.isdir())
                for member in members
            ):
                raise ValueError("Portable OpenSSH source archive contains an unsafe entry")
            archive.extractall(work)
        source_root = work / f"openssh-{LINUX_VERSION}"
        required_notices = [source_root / "LICENCE", source_root / "CREDITS"]
        if any(not path.is_file() for path in required_notices):
            raise ValueError("Portable OpenSSH source is missing its license or credits")

        configure_env = {**env, "CFLAGS": "-O2 -fno-plt", "LDFLAGS": "-Wl,-rpath,'$$ORIGIN/../lib'"}
        subprocess.run(
            [
                "./configure", "--prefix=/usr", "--sysconfdir=/etc/ssh",
                "--with-privsep-path=/var/empty", "--without-pam",
                "--without-selinux", "--without-kerberos5", "--without-libedit",
                "--without-zlib",
            ],
            cwd=source_root,
            env=configure_env,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        subprocess.run(
            ["make", "-j2", "ssh", "ssh-keygen"],
            cwd=source_root,
            env=configure_env,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        binaries = {name: source_root / name for name in ("ssh", "ssh-keygen")}
        if any(not path.is_file() for path in binaries.values()):
            raise ValueError("Portable OpenSSH build did not install ssh and ssh-keygen")
        ssh_version = subprocess.run([str(binaries["ssh"]), "-V"], capture_output=True, text=True)
        if LINUX_VERSION not in ssh_version.stderr + ssh_version.stdout:
            raise ValueError("built ssh does not report the pinned OpenSSH version")
        key_path = work / "health-check-key"
        subprocess.run(
            [str(binaries["ssh-keygen"]), "-q", "-t", "ed25519", "-N", "", "-f", str(key_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [str(binaries["ssh-keygen"]), "-l", "-E", "sha256", "-f", f"{key_path}.pub"],
            check=True,
            capture_output=True,
            text=True,
        )
        # Ship OpenSSL with the tool, while retaining the host libc ABI as the
        # declared minimal Linux system boundary.
        payload_root = work / "payload"
        (payload_root / "bin").mkdir(parents=True)
        (payload_root / "lib").mkdir()
        shutil.copy2(binaries["ssh"], payload_root / "bin/ssh")
        shutil.copy2(binaries["ssh-keygen"], payload_root / "bin/ssh-keygen")
        copy_non_system_runtime_libraries(
            [payload_root / "bin/ssh", payload_root / "bin/ssh-keygen"],
            payload_root / "lib",
        )
        for path in (payload_root / "bin/ssh", payload_root / "bin/ssh-keygen"):
            path.chmod(0o755)
        if not (payload_root / "bin/ssh").is_file():
            raise ValueError("Linux OpenSSH payload validation failed")
        runtime_env = {**os.environ, "LD_LIBRARY_PATH": str(payload_root / "lib")}
        packaged_ssh = subprocess.run(
            [str(payload_root / "bin/ssh"), "-V"], env=runtime_env, capture_output=True, text=True
        )
        if packaged_ssh.returncode != 0 or LINUX_VERSION not in packaged_ssh.stderr + packaged_ssh.stdout:
            raise ValueError("packaged ssh failed its clean-runtime version check")
        runtime_key = work / "packaged-health-check-key"
        subprocess.run(
            [str(payload_root / "bin/ssh-keygen"), "-q", "-t", "ed25519", "-N", "", "-f", str(runtime_key)],
            env=runtime_env,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [str(payload_root / "bin/ssh-keygen"), "-l", "-E", "sha256", "-f", f"{runtime_key}.pub"],
            env=runtime_env,
            check=True,
            capture_output=True,
            text=True,
        )
        artifact_path = output_dir / "openssh.tar.gz"
        source_output = output_dir / "openssh-source.tar.gz"
        notices_path = output_dir / "openssh-notices.tar.gz"
        with tarfile.open(artifact_path, "w:gz") as archive:
            archive.add(payload_root / "bin/ssh", arcname="bin/ssh")
            archive.add(payload_root / "bin/ssh-keygen", arcname="bin/ssh-keygen")
            for library in sorted((payload_root / "lib").iterdir()):
                if library.is_file():
                    archive.add(library, arcname=f"lib/{library.name}")
        _write_tar_gz(source_output, {"openssh-10.6p2.tar.gz": source_path.read_bytes()})
        _write_tar_gz(notices_path, {path.name: path.read_bytes() for path in required_notices})
        return {"artifact": artifact_path, "source": source_output, "notices": notices_path}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", required=True, choices=("windows-x86_64", "linux-x86_64"))
    parser.add_argument("--output-dir", required=True, type=Path)
    arguments = parser.parse_args()
    if arguments.platform == "windows-x86_64":
        with tempfile.TemporaryDirectory(prefix="vapor-openssh-upstream-") as temporary:
            upstream = Path(temporary) / "OpenSSH-Win64.zip"
            data = download(WINDOWS_RELEASE_URL, upstream)
            if sha256(data) != WINDOWS_RELEASE_SHA256:
                raise SystemExit("pinned Win32-OpenSSH release SHA-256 mismatch")
            source_data = _download_bytes(WINDOWS_SOURCE_URL, WINDOWS_SOURCE_SHA256)
            paths = package_windows_zip(data, source_data, arguments.output_dir)
        print(f"OpenSSH {WINDOWS_VERSION}: " + ", ".join(str(path) for path in paths.values()))
    else:
        with tempfile.TemporaryDirectory(prefix="vapor-openssh-upstream-") as temporary:
            source = Path(temporary) / f"openssh-{LINUX_VERSION}.tar.gz"
            data = download(LINUX_SOURCE_URL, source)
            if base64.b64encode(hashlib.sha256(data).digest()).decode("ascii") != LINUX_SOURCE_SHA256_B64:
                raise SystemExit("pinned Portable OpenSSH source SHA-256 mismatch")
            paths = package_linux_source(source, arguments.output_dir)
        print(f"OpenSSH {LINUX_VERSION}: " + ", ".join(str(path) for path in paths.values()))


if __name__ == "__main__":
    main()
