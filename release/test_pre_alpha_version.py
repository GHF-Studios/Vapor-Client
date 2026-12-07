#!/usr/bin/env python3
"""Tests for the rolling Pre-Alpha release version helper."""

import subprocess
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("pre-alpha-version.sh")


class PreAlphaVersionTests(unittest.TestCase):
    def run_version(self, *current_versions: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(SCRIPT), *current_versions],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_advances_after_single_current_version(self) -> None:
        result = self.run_version("0.5.0-pre-alpha-0.1.5")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0.5.0-pre-alpha-0.1.6")

    def test_advances_after_newest_of_different_platform_versions(self) -> None:
        result = self.run_version(
            "0.5.0-pre-alpha-0.1.4", "0.5.0-pre-alpha-0.1.5"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0.5.0-pre-alpha-0.1.6")

    def test_version_comparison_uses_numeric_semver_components(self) -> None:
        result = self.run_version(
            "0.5.0-pre-alpha-0.1.9", "0.5.0-pre-alpha-0.1.10"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0.5.0-pre-alpha-0.1.11")

    def test_rejects_malformed_version(self) -> None:
        result = self.run_version("0.5.0-pre-alpha-0.1.5", "not-a-version")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("current version must use", result.stderr)


if __name__ == "__main__":
    unittest.main()
