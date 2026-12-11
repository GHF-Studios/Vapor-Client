from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
import verify_signed_candidate_setup_install as verifier


class SignedCandidateVerifierTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.private_key = self.root / "test-private.pem"
        public_der = self.root / "test-public.der"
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
        self.version = "0.5.0-pre-alpha-0.2.0"

    def tearDown(self):
        self.temp.cleanup()

    def create_bundle(self, platform="linux-x86_64", *, archive_override=None, mutate=None):
        bundle = self.root / f"bundle-{platform}-{len(list(self.root.glob('bundle-*')))}"
        bundle.mkdir()
        target = verifier.PLATFORMS[platform]
        setup_name = "vapor-setup.exe" if platform == "windows-x86_64" else "vapor-setup"
        archive = bundle / "vapor.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            for name, payload in [(setup_name, b"MZfake-setup" if platform.startswith("windows") else b"#!/bin/sh\n"),
                                  ("libunwind.dll", b"dll") if platform.startswith("windows") else ("unused", b"ignore")]:
                path = self.root / name
                path.write_bytes(payload)
                tar.add(path, arcname=f"./bin/{target}/{name}")
            unrelated = self.root / "not-extracted.txt"
            unrelated.write_text("must not be extracted")
            tar.add(unrelated, arcname="./unrelated/not-extracted.txt")
        if archive_override is not None:
            archive.write_bytes(archive_override)
        archive_bytes = archive.read_bytes()
        manifest = {
            "key_id": verifier.KEY_ID,
            "version": self.version,
            "channel": "stable",
            "platform": platform,
            "artifact": {
                "url": f"{verifier.ORIGIN}/api/updates/v1/vapor/releases/{self.version}/{platform}/vapor.tar.gz",
                "size": len(archive_bytes),
                "sha256": hashlib.sha256(archive_bytes).hexdigest(),
            },
        }
        if mutate:
            mutate(manifest)
        manifest_bytes = (json.dumps(manifest, separators=(",", ":"), sort_keys=True) + "\n").encode()
        manifest_path = bundle / "manifest.json"
        manifest_path.write_bytes(manifest_bytes)
        signature = self.root / "signature.bin"
        subprocess.run(
            ["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(self.private_key), "-in", str(manifest_path), "-out", str(signature)],
            check=True,
            capture_output=True,
        )
        (bundle / "manifest.json.sig").write_text(signature.read_bytes().hex(), encoding="ascii")
        return bundle, archive

    def test_verifies_signature_identity_immutable_url_and_archive_digest(self):
        bundle, archive = self.create_bundle()
        with patch.object(verifier, "PUBLIC_KEY", self.public_key):
            manifest, verified_archive = verifier.verify_bundle(bundle, self.version, "linux-x86_64")
        self.assertEqual(manifest["channel"], "stable")
        self.assertEqual(verified_archive, archive)

        archive.write_bytes(archive.read_bytes() + b"tampered")
        with patch.object(verifier, "PUBLIC_KEY", self.public_key):
            with self.assertRaisesRegex(ValueError, "size does not match"):
                verifier.verify_bundle(bundle, self.version, "linux-x86_64")

    def test_rejects_bad_signature_platform_version_and_immutable_url(self):
        bundle, _ = self.create_bundle()
        (bundle / "manifest.json.sig").write_text("00" * 64, encoding="ascii")
        with patch.object(verifier, "PUBLIC_KEY", self.public_key):
            with self.assertRaisesRegex(ValueError, "signature verification failed"):
                verifier.verify_bundle(bundle, self.version, "linux-x86_64")

        bundle, _ = self.create_bundle(mutate=lambda m: m.update(platform="windows-x86_64"))
        with patch.object(verifier, "PUBLIC_KEY", self.public_key):
            with self.assertRaisesRegex(ValueError, "platform"):
                verifier.verify_bundle(bundle, self.version, "linux-x86_64")

        bundle, _ = self.create_bundle(mutate=lambda m: m["artifact"].update(url="https://example.invalid/a.tar.gz"))
        with patch.object(verifier, "PUBLIC_KEY", self.public_key):
            with self.assertRaisesRegex(ValueError, "immutable release path"):
                verifier.verify_bundle(bundle, self.version, "linux-x86_64")
        with self.assertRaisesRegex(ValueError, "version"):
            verifier.verify_bundle(bundle, "0.5.0-pre-alpha-9.9.9", "linux-x86_64")

    def test_bundle_requires_regular_nonsymlink_inputs(self):
        bundle, _ = self.create_bundle()
        (bundle / "manifest.json.sig").unlink()
        (bundle / "manifest.json.sig").symlink_to(self.root / "missing")
        with self.assertRaisesRegex(ValueError, "regular, non-symlink"):
            verifier.verify_bundle(bundle, self.version, "linux-x86_64")

    def test_extracts_only_expected_bootstrap_files_without_traversal(self):
        bundle, archive = self.create_bundle("windows-x86_64")
        output = self.root / "bootstrap"
        setup = verifier.extract_bootstrap(archive, output, "windows-x86_64")
        self.assertEqual(set(p.name for p in output.iterdir()), {"vapor-setup.exe", "libunwind.dll"})
        self.assertEqual(setup.read_bytes()[:2], b"MZ")
        self.assertFalse((output / "unrelated").exists())

        malicious = self.root / "malicious.tar.gz"
        with tarfile.open(malicious, "w:gz") as tar:
            content = self.root / "payload"
            content.write_bytes(b"oops")
            info = tarfile.TarInfo("./bin/../../escape")
            info.size = 4
            with content.open("rb") as source:
                tar.addfile(info, source)
        with self.assertRaisesRegex(ValueError, "unsafe path"):
            verifier.extract_bootstrap(malicious, self.root / "bad-bootstrap", "windows-x86_64")

    def test_windows_handoff_finds_new_result_log_when_gui_binary_has_no_stdout(self):
        logs = self.root / "Vapor" / "logs"
        logs.mkdir(parents=True)
        previous = set()
        result_log = logs / "vapor-maintenance-123-0.log"
        result_log.write_text("Vapor maintenance worker exit code: 0", encoding="utf-8")

        verifier.wait_for_windows_handoff(
            "repair", logs_root=logs, previous_logs=previous, timeout=0.1,
        )

    def test_windows_handoff_ignores_old_result_logs(self):
        logs = self.root / "Vapor" / "logs"
        logs.mkdir(parents=True)
        old_log = logs / "vapor-maintenance-100-0.log"
        old_log.write_text("Vapor maintenance worker exit code: 0", encoding="utf-8")

        with self.assertRaisesRegex(RuntimeError, "did not create a maintenance result log"):
            verifier.wait_for_windows_handoff(
                "repair", logs_root=logs, previous_logs={old_log}, timeout=0,
            )

    def test_installed_release_requires_platform_steam_provider(self):
        for platform, executable_suffix in (
            ("linux-x86_64", ""),
            ("windows-x86_64", ".exe"),
        ):
            with self.subTest(platform=platform):
                release = self.root / platform
                binary_dir = release / "bin" / verifier.PLATFORMS[platform]
                binary_dir.mkdir(parents=True)
                (binary_dir / f"vapor-entrypoint{executable_suffix}").write_bytes(b"entrypoint")

                with self.assertRaisesRegex(RuntimeError, f"vapor-steam-provider{executable_suffix}"):
                    verifier.require_installed_runtime(release, platform)

                (binary_dir / f"vapor-steam-provider{executable_suffix}").write_bytes(b"provider")
                verifier.require_installed_runtime(release, platform)

    def test_lifecycle_runs_install_twice_repair_and_uninstall_preserving_sentinel(self):
        bundle, _ = self.create_bundle()
        setup = self.root / "bootstrap" / "vapor-setup"
        setup.parent.mkdir()
        setup.write_text("placeholder")
        calls = []
        executables = []
        environments = []

        def fake_run_setup(executable, args, env):
            calls.append(args)
            executables.append(executable)
            environments.append(env.copy())
            root = Path(env["VAPOR_ROOT"])
            app = root / "apps" / "vapor"
            release = app / "releases" / self.version
            pointer = app / "active.version"
            if args[0] == "install":
                target = verifier.PLATFORMS["linux-x86_64"]
                binary_dir = release / "bin" / target
                binary_dir.mkdir(parents=True, exist_ok=True)
                entrypoint = binary_dir / "vapor-entrypoint"
                entrypoint.write_text("entrypoint")
                (binary_dir / "vapor-steam-provider").write_text("provider")
                pointer.parent.mkdir(parents=True, exist_ok=True)
                pointer.write_text(self.version)
                return f"Vapor {self.version} is active from {release} (stable / linux-x86_64)."
            if args[0] == "repair":
                return "Repaired."
            if args[0] == "uninstall":
                import shutil
                shutil.rmtree(app)
                return "Removed."
            raise AssertionError(args)

        with patch.object(verifier.os, "name", "posix"), \
             patch.object(verifier, "run_setup", side_effect=fake_run_setup):
            verifier.run_lifecycle(setup, bundle, self.version, "linux-x86_64", self.root / "smoke")
        self.assertEqual([call[:2] for call in calls], [
            ["install", "--root"], ["install", "--root"],
            ["repair", "--root"], ["uninstall", "--root"],
        ])
        expected_root = Path(calls[0][2])
        self.assertEqual(expected_root.name, "Vapor Root With Spaces")
        self.assertEqual(expected_root.parent.name, "candidate")
        self.assertEqual(calls[0], ["install", "--root", str(expected_root), "--bundle", str(bundle)])
        self.assertEqual(calls[1], calls[0])
        self.assertEqual(calls[2], ["repair", "--root", str(expected_root), "--bundle", str(bundle)])
        self.assertEqual(calls[3], ["uninstall", "--root", str(expected_root), "--confirm"])
        self.assertEqual(executables[0], setup)
        self.assertEqual(executables[1], setup)
        self.assertEqual(executables[2], setup)
        self.assertEqual(executables[3], setup)
        self.assertTrue(all(call_env["VAPOR_ROOT"] == str(expected_root) for call_env in environments))

    def test_windows_maintenance_uses_the_installed_setup_executable(self):
        bootstrap = self.root / "bootstrap" / "vapor-setup.exe"
        release_root = self.root / "release"
        installed = release_root / "bin" / verifier.PLATFORMS["windows-x86_64"] / "vapor-setup.exe"
        installed.parent.mkdir(parents=True)
        installed.write_bytes(b"MZinstalled setup")

        selected = verifier.maintenance_setup_for_lifecycle(
            bootstrap, release_root, "windows-x86_64",
        )

        self.assertEqual(selected, installed)

    def test_windows_maintenance_requires_the_installed_setup_executable(self):
        with self.assertRaisesRegex(RuntimeError, "missing its regular vapor-setup.exe"):
            verifier.maintenance_setup_for_lifecycle(
                self.root / "bootstrap" / "vapor-setup.exe",
                self.root / "release",
                "windows-x86_64",
            )

    def test_linux_maintenance_continues_using_the_bootstrap_executable(self):
        bootstrap = self.root / "bootstrap" / "vapor-setup"
        self.assertEqual(
            verifier.maintenance_setup_for_lifecycle(
                bootstrap, self.root / "release", "linux-x86_64",
            ),
            bootstrap,
        )

    def test_isolated_environment_selects_one_platform_neutral_root(self):
        env, selected_root = verifier.isolated_environment(self.root / "profile", "linux-x86_64")
        self.assertEqual(selected_root, self.root / "profile" / "candidate" / "Vapor Root With Spaces")
        self.assertEqual(env["VAPOR_ROOT"], str(selected_root))
        self.assertNotIn("VAPOR_USER_DATA_ROOT", env)


if __name__ == "__main__":
    unittest.main()
