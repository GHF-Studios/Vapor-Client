#!/usr/bin/env python3
"""Tests for the local Vapor candidate manifest generator."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("create-vapor-candidate-manifest.py")
VERSION = "0.5.0-pre-alpha-1.2.3"


class CandidateManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "client"
        self.source.mkdir()
        self._git(self.source, "init", "-q")
        self._git(self.source, "config", "user.name", "Manifest Test")
        self._git(self.source, "config", "user.email", "manifest@example.invalid")
        self._git(
            self.source,
            "remote",
            "add",
            "origin",
            "https://github.com/GHF-Studios/Vapor-Client.git",
        )
        (self.source / "tracked.txt").write_text("clean\n", encoding="utf-8")
        self._commit(self.source, "initial")

        self.linux = self.root / "vapor-linux.tar.gz"
        self.windows = self.root / "vapor-windows.tar.gz"
        self.linux_bytes = b"linux archive bytes\n"
        self.windows_bytes = b"windows archive bytes\n"
        self.linux.write_bytes(self.linux_bytes)
        self.windows.write_bytes(self.windows_bytes)
        self.toolchain = self.root / "metadata" / "toolchain.toml"
        self.toolchain.parent.mkdir()
        self.toolchain.write_text(
            'schema = 1\nchannel = "stable"\nversion = "1.97.0"\n'
            'date = "2026-01-01"\n',
            encoding="utf-8",
        )
        self.output = self.root / "manifest.json"

    def _git(self, cwd: Path, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=cwd, check=True, text=True, capture_output=True
        ).stdout.strip()

    def _commit(self, cwd: Path, message: str) -> str:
        self._git(cwd, "add", "--all")
        self._git(cwd, "commit", "-q", "-m", message)
        return self._git(cwd, "rev-parse", "HEAD")

    def _run(self, *overrides: str) -> subprocess.CompletedProcess[str]:
        args = [
            sys.executable,
            str(SCRIPT),
            "--source-root",
            str(self.source),
            "--linux-archive",
            str(self.linux),
            "--windows-archive",
            str(self.windows),
            "--toolchain-manifest",
            str(self.toolchain),
            "--version",
            VERSION,
            "--output",
            str(self.output),
            *overrides,
        ]
        return subprocess.run(args, text=True, capture_output=True, check=False)

    def test_writes_canonical_manifest_with_archive_digests(self) -> None:
        commit = self._git(self.source, "rev-parse", "HEAD")

        result = self._run()

        self.assertEqual(result.returncode, 0, result.stderr)
        raw = self.output.read_bytes()
        manifest = json.loads(raw)
        canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(raw, canonical + b"\n")
        self.assertEqual(manifest["schema"], 1)
        self.assertEqual(manifest["version"], VERSION)
        self.assertEqual(manifest["source"]["repository"], "GHF-Studios/Vapor-Client")
        self.assertEqual(manifest["source"]["commit"], commit)
        self.assertEqual(manifest["source"]["submodules"], [])
        self.assertEqual(
            manifest["targets"],
            ["x86_64-unknown-linux-gnu", "x86_64-pc-windows-gnullvm"],
        )
        self.assertEqual(
            manifest["toolchain"],
            {"channel": "stable", "version": "1.97.0", "date": "2026-01-01"},
        )
        self.assertEqual(
            manifest["archives"],
            {
                "linux": {
                    "name": "vapor-linux.tar.gz",
                    "size": len(self.linux_bytes),
                    "sha256": hashlib.sha256(self.linux_bytes).hexdigest(),
                },
                "windows": {
                    "name": "vapor-windows.tar.gz",
                    "size": len(self.windows_bytes),
                    "sha256": hashlib.sha256(self.windows_bytes).hexdigest(),
                },
            },
        )
        self.assertNotIn(os.fsencode(self.temp.name), raw)
        self.assertRegex(manifest["candidate_id"], r"^[0-9a-f]{64}$")

    def test_rejects_dirty_tracked_and_untracked_source(self) -> None:
        (self.source / "tracked.txt").write_text("changed\n", encoding="utf-8")
        (self.source / "untracked.txt").write_text("new\n", encoding="utf-8")

        result = self._run()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("dirty", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_rejects_uninitialized_submodule(self) -> None:
        child = self.root / "child"
        child.mkdir()
        self._git(child, "init", "-q")
        self._git(child, "config", "user.name", "Manifest Test")
        self._git(child, "config", "user.email", "manifest@example.invalid")
        (child / "nested.txt").write_text("nested\n", encoding="utf-8")
        self._commit(child, "child")
        self._git(
            self.source,
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            "-q",
            str(child),
            "modules/child",
        )
        self._commit(self.source, "add submodule")
        shutil.rmtree(self.source / "modules" / "child")

        result = self._run()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("submodule", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_records_recursive_submodule_gitlinks(self) -> None:
        leaf = self.root / "leaf"
        leaf.mkdir()
        self._git(leaf, "init", "-q")
        self._git(leaf, "config", "user.name", "Manifest Test")
        self._git(leaf, "config", "user.email", "manifest@example.invalid")
        (leaf / "leaf.txt").write_text("leaf\n", encoding="utf-8")
        leaf_commit = self._commit(leaf, "leaf")

        child = self.root / "child"
        child.mkdir()
        self._git(child, "init", "-q")
        self._git(child, "config", "user.name", "Manifest Test")
        self._git(child, "config", "user.email", "manifest@example.invalid")
        self._git(
            child,
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            "-q",
            str(leaf),
            "modules/leaf",
        )
        child_commit = self._commit(child, "child with nested submodule")

        self._git(
            self.source,
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            "-q",
            str(child),
            "modules/child",
        )
        self._git(
            self.source,
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "update",
            "--init",
            "--recursive",
        )
        self._commit(self.source, "add nested submodule tree")

        result = self._run()

        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["source"]["submodules"],
            [
                {"path": "modules/child", "commit": child_commit},
                {"path": "modules/child/modules/leaf", "commit": leaf_commit},
            ],
        )

    def test_rejects_missing_archive(self) -> None:
        self.linux.unlink()

        result = self._run()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("archive", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_rejects_swapped_platform_archives(self) -> None:
        result = self._run(
            "--linux-archive",
            str(self.windows),
            "--windows-archive",
            str(self.linux),
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("vapor-linux.tar.gz", result.stderr)
        self.assertFalse(self.output.exists())

    def test_rejects_arbitrary_archive_name(self) -> None:
        arbitrary = self.root / "candidate.tar.gz"
        arbitrary.write_bytes(self.linux_bytes)

        result = self._run("--linux-archive", str(arbitrary))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("vapor-linux.tar.gz", result.stderr)
        self.assertFalse(self.output.exists())

    def test_rejects_same_archive_input_for_both_platforms(self) -> None:
        result = self._run("--windows-archive", str(self.linux))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("same file", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_rejects_distinct_archive_paths_for_the_same_file(self) -> None:
        self.windows.unlink()
        os.link(self.linux, self.windows)

        result = self._run()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("same file", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_rejects_malformed_candidate_version(self) -> None:
        result = self._run("--version", "0.5.0-pre-alpha-01.2.3")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("version", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_rejects_malformed_toolchain_date(self) -> None:
        self.toolchain.write_text(
            'schema = 1\nchannel = "stable"\nversion = "1.97.0"\n'
            'date = "2026-13-40"\n',
            encoding="utf-8",
        )

        result = self._run()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("toolchain manifest date", result.stderr.lower())
        self.assertFalse(self.output.exists())

    def test_rejects_symlink_archive(self) -> None:
        self.linux.unlink()
        self.linux.symlink_to(self.windows)

        result = self._run()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("non-symlink", result.stderr.lower())
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
