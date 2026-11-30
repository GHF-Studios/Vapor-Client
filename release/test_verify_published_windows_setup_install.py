import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from verify_published_windows_setup_install import (
    ORIGIN,
    PLATFORM,
    verify_setup_payload,
    verify_signed_manifest,
    verify_stable_pointer,
    handoff_log_path,
    install_root_from_setup,
)
from unittest.mock import patch


class PublishedWindowsSetupInstallVerificationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        root = Path(self.temporary.name)
        self.private_key = root / "test-private.pem"
        public_der = root / "test-public.der"
        self.manifest_path = root / "manifest.json"
        self.signature_path = root / "manifest.sig"
        subprocess.run(
            ["openssl", "genpkey", "-algorithm", "ED25519", "-out", str(self.private_key)],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["openssl", "pkey", "-in", str(self.private_key), "-pubout", "-outform", "DER", "-out", str(public_der)],
            check=True,
            capture_output=True,
        )
        self.public_key = public_der.read_bytes()[-32:]

    def tearDown(self):
        self.temporary.cleanup()

    def signed_manifest(self, version="0.5.0-pre-alpha-0.2.0", setup_bytes=b"MZtest executable"):
        digest = hashlib.sha256(setup_bytes).hexdigest()
        manifest = {
            "key_id": "vapor-release-2026-11-24",
            "version": version,
            "channel": "stable",
            "platform": PLATFORM,
            "artifact": {
                "url": f"{ORIGIN}/api/updates/v1/vapor/releases/{version}/{PLATFORM}/vapor.tar.gz",
                "size": 1,
                "sha256": "a" * 64,
            },
            "setup": {
                "url": f"{ORIGIN}/api/updates/v1/vapor/releases/{version}/{PLATFORM}/vapor-setup.exe",
                "size": len(setup_bytes),
                "sha256": digest,
            },
        }
        manifest_bytes = (json.dumps(manifest, separators=(",", ":"), sort_keys=True) + "\n").encode()
        self.manifest_path.write_bytes(manifest_bytes)
        subprocess.run(
            ["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(self.private_key), "-in", str(self.manifest_path), "-out", str(self.signature_path)],
            check=True,
            capture_output=True,
        )
        return manifest, manifest_bytes, self.signature_path.read_bytes().hex(), setup_bytes

    def test_manifest_requires_valid_signature_and_expected_release_identity(self):
        manifest, data, signature, _ = self.signed_manifest()
        verified = verify_signed_manifest(data, signature, self.public_key, manifest["version"])
        self.assertEqual(verified["platform"], PLATFORM)

        with self.assertRaisesRegex(ValueError, "signature"):
            verify_signed_manifest(data, "00" * 64, self.public_key, manifest["version"])
        with self.assertRaisesRegex(ValueError, "version"):
            verify_signed_manifest(data, signature, self.public_key, "0.5.0-pre-alpha-0.1.1")

    def test_manifest_must_sign_the_exact_immutable_setup_path(self):
        manifest, _, signature, _ = self.signed_manifest()
        manifest["setup"]["url"] = "https://example.invalid/vapor-setup.exe"
        tampered = (json.dumps(manifest, separators=(",", ":"), sort_keys=True) + "\n").encode()
        with self.assertRaisesRegex(ValueError, "immutable release path"):
            verify_signed_manifest(tampered, signature, self.public_key, manifest["version"])

    def test_stable_pointer_must_match_the_signed_immutable_manifest(self):
        manifest, manifest_bytes, _, _ = self.signed_manifest()
        verify_stable_pointer(manifest_bytes, manifest_bytes, manifest["version"])

        with self.assertRaisesRegex(ValueError, "stable pointer"):
            verify_stable_pointer(manifest_bytes + b" ", manifest_bytes, manifest["version"])

        other, other_bytes, _, _ = self.signed_manifest(version="0.5.0-pre-alpha-0.2.1")
        with self.assertRaisesRegex(ValueError, "version"):
            verify_stable_pointer(other_bytes, other_bytes, manifest["version"])

    def test_detached_setup_must_match_signed_size_and_digest(self):
        manifest, data, signature, setup_bytes = self.signed_manifest()
        verified = verify_signed_manifest(data, signature, self.public_key, manifest["version"])
        verify_setup_payload(setup_bytes, verified)
        with self.assertRaisesRegex(ValueError, "size"):
            verify_setup_payload(setup_bytes + b"tampered", verified)
        with self.assertRaisesRegex(ValueError, "digest"):
            verify_setup_payload(b"MZtest Executable", verified)

    def test_standalone_maintenance_reports_an_observable_result_log(self):
        log = handoff_log_path("Repair was scheduled. Result log: C:\\Users\\test\\Vapor\\logs\\repair.log")
        self.assertEqual(str(log), "C:\\Users\\test\\Vapor\\logs\\repair.log")
        with self.assertRaisesRegex(RuntimeError, "did not report its result log"):
            handoff_log_path("Repair was not scheduled")

    def test_setup_verifier_reads_root_from_file_for_gui_subsystem_binary(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            setup = root / "vapor-setup.exe"
            setup.write_bytes(b"setup")
            output_file = root / "vapor-root.txt"
            expected = r"C:\Users\runner\Vapor\apps\vapor\releases\0.5.0-pre-alpha-0.2.0"

            def setup_writes_root(_setup, args, _env):
                self.assertEqual(args[-2], "--print-root-file")
                Path(args[-1]).write_text(expected + "\n", encoding="utf-8")
                return ""

            with patch("verify_published_windows_setup_install.run_setup_command", side_effect=setup_writes_root):
                self.assertEqual(install_root_from_setup(setup, {}, output_file), expected)

    def test_setup_verifier_fails_if_root_file_was_not_written(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            setup = root / "vapor-setup.exe"
            setup.write_bytes(b"setup")
            with patch("verify_published_windows_setup_install.run_setup_command", return_value=""):
                with self.assertRaisesRegex(RuntimeError, "did not write its installed root"):
                    install_root_from_setup(setup, {}, root / "missing-root.txt")


if __name__ == "__main__":
    unittest.main()
