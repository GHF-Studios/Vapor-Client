import importlib.util
import io
import tempfile
import unittest
import zipfile
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("package-managed-openssh.py")
SPEC = importlib.util.spec_from_file_location("package_managed_openssh", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ManagedOpenSshPackagingTests(unittest.TestCase):
    def make_windows_zip(self, entries):
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w") as archive:
            for name, contents in entries.items():
                archive.writestr(name, contents)
        return output.getvalue()

    def test_windows_package_contains_only_client_tools_required_runtime_and_licenses(self):
        archive = self.make_windows_zip({
            "OpenSSH-Win64/ssh.exe": b"ssh",
            "OpenSSH-Win64/ssh-keygen.exe": b"ssh-keygen",
            "OpenSSH-Win64/libcrypto.dll": b"crypto",
            "OpenSSH-Win64/LICENSE.txt": b"license",
            "OpenSSH-Win64/NOTICE.txt": b"notice",
            "OpenSSH-Win64/_manifest/spdx_2.2/manifest.spdx.json": b"spdx",
            "OpenSSH-Win64/sshd.exe": b"server must not ship",
        })
        source = b"source archive"
        with tempfile.TemporaryDirectory() as temporary:
            outputs = MODULE.package_windows_zip(
                archive, source, Path(temporary), MODULE.sha256(source)
            )
            payload = MODULE.read_tar_gz(outputs["artifact"])
            notices = MODULE.read_tar_gz(outputs["notices"])
            self.assertEqual(set(payload), {
                "bin/ssh.exe", "bin/ssh-keygen.exe", "bin/libcrypto.dll"
            })
            self.assertEqual(payload["bin/libcrypto.dll"], b"crypto")
            self.assertIn("LICENSE.txt", notices)
            self.assertIn("NOTICE.txt", notices)
            self.assertFalse(any(name.endswith("sshd.exe") for name in payload))

    def test_windows_package_rejects_missing_required_runtime_and_unsafe_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            missing = self.make_windows_zip({"OpenSSH-Win64/ssh.exe": b"ssh"})
            with self.assertRaises(ValueError):
                MODULE.package_windows_zip(missing, b"src", Path(temporary), MODULE.sha256(b"src"))
            unsafe = self.make_windows_zip({
                "../ssh.exe": b"escape",
                "OpenSSH-Win64/ssh.exe": b"ssh",
                "OpenSSH-Win64/ssh-keygen.exe": b"keygen",
                "OpenSSH-Win64/libcrypto.dll": b"crypto",
                "OpenSSH-Win64/LICENSE.txt": b"license",
                "OpenSSH-Win64/NOTICE.txt": b"notice",
            })
            with self.assertRaises(ValueError):
                MODULE.package_windows_zip(unsafe, b"src", Path(temporary), MODULE.sha256(b"src"))


if __name__ == "__main__":
    unittest.main()
