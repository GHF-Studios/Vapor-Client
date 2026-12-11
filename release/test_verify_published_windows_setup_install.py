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
    require_windows_runtime,
    install_command_args,
    repair_command_args,
    uninstall_command_args,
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

    def test_setup_verifier_uses_actual_standalone_app_commands(self):
        root = Path("C:/Big Fat Storage/Vapor")
        self.assertEqual(install_command_args(root), ["install", "--root", str(root), "--channel", "stable"])
        self.assertEqual(repair_command_args(root), ["repair", "--root", str(root)])
        self.assertEqual(uninstall_command_args(root), ["uninstall", "--root", str(root), "--confirm"])

    def test_setup_verifier_finds_the_new_windows_maintenance_log_without_stdout(self):
        with tempfile.TemporaryDirectory() as temp:
            logs = Path(temp)
            previous = logs / "vapor-maintenance-100-0.log"
            previous.write_text("old", encoding="utf-8")
            current = logs / "vapor-maintenance-200-0.log"
            current.write_text("Vapor maintenance worker exit code: 0", encoding="utf-8")

            log_path = handoff_log_path(logs, {previous})

            self.assertEqual(log_path, current)

    def test_setup_verifier_rejects_ambiguous_or_missing_new_maintenance_logs(self):
        with tempfile.TemporaryDirectory() as temp:
            logs = Path(temp)
            with self.assertRaisesRegex(RuntimeError, "did not create a new maintenance result log"):
                handoff_log_path(logs, set())
            (logs / "vapor-maintenance-1.log").touch()
            (logs / "vapor-maintenance-2.log").touch()
            with self.assertRaisesRegex(RuntimeError, "multiple new maintenance result logs"):
                handoff_log_path(logs, set())

    def test_setup_verifier_uses_the_explicit_root_without_console_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            setup = root / "vapor-setup.exe"
            setup.write_bytes(b"setup")
            selected = root / "Big Fat Storage" / "Vapor"
            expected = selected / "apps" / "vapor" / "releases" / "0.5.0-pre-alpha-0.2.0"

            def setup_installs_silently(_setup, args, _env):
                self.assertEqual(args, ["install", "--root", str(selected), "--channel", "stable"])
                return ""

            with patch("verify_published_windows_setup_install.run_setup_command", side_effect=setup_installs_silently):
                self.assertEqual(
                    install_root_from_setup(
                        setup,
                        selected,
                        {"VAPOR_ROOT": str(selected)},
                        "0.5.0-pre-alpha-0.2.0",
                    ),
                    str(expected),
                )

    def test_setup_verifier_requires_an_explicit_root(self):
        with patch("verify_published_windows_setup_install.run_setup_command", return_value=""):
            with self.assertRaisesRegex(RuntimeError, "explicit absolute Vapor root"):
                install_root_from_setup(Path("vapor-setup.exe"), None, {}, "0.5.0-pre-alpha-0.2.0")

    def test_published_windows_install_requires_steam_provider(self):
        release = Path(self.temporary.name) / "release"
        binary_dir = release / "bin" / "x86_64-pc-windows-gnullvm"
        binary_dir.mkdir(parents=True)
        (binary_dir / "vapor-entrypoint.exe").write_bytes(b"entrypoint")

        with self.assertRaisesRegex(RuntimeError, "vapor-steam-provider.exe"):
            require_windows_runtime(release)

        (binary_dir / "vapor-steam-provider.exe").write_bytes(b"provider")
        require_windows_runtime(release)


if __name__ == "__main__":
    unittest.main()
