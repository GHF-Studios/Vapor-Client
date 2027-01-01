from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError


SCRIPT = Path(__file__).with_name("choose-next-stable-version.py")
SPEC = importlib.util.spec_from_file_location("choose_next_stable_version", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
VERSION_TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VERSION_TOOL)


class NextStableVersionTests(unittest.TestCase):
    def test_selects_patch_after_newest_of_both_platforms(self):
        version = VERSION_TOOL.next_stable_version([
            ((0, 1, 15), "0.5.0-pre-alpha-0.1.15"),
            ((0, 1, 14), "0.5.0-pre-alpha-0.1.14"),
        ])
        self.assertEqual(version, "0.5.0-pre-alpha-0.1.16")

    def test_accepts_a_newer_semver_release_version(self):
        VERSION_TOOL.require_candidate_version(
            "0.5.0-pre-alpha-0.19.0",
            [((0, 1, 18), "0.5.0-pre-alpha-0.1.18")],
        )

    def test_rejects_candidate_not_newer_than_a_published_stable_version(self):
        with self.assertRaisesRegex(ValueError, "latest verified stable version 0.5.0-pre-alpha-0.19.0"):
            VERSION_TOOL.require_candidate_version(
                "0.5.0-pre-alpha-0.1.18",
                [((0, 19, 0), "0.5.0-pre-alpha-0.19.0")],
            )

    def test_rejects_malformed_candidate_release_version(self):
        with self.assertRaisesRegex(ValueError, "pinned pre-alpha SemVer policy"):
            VERSION_TOOL.require_candidate_version(
                "0.5.0-pre-alpha-0.19", [((0, 1, 18), "0.5.0-pre-alpha-0.1.18")]
            )

    def test_parses_complete_release_history_for_the_expected_platform(self):
        versions = VERSION_TOOL.parse_version_history(
            "linux-x86_64",
            b'{"channel":"stable","platform":"linux-x86_64",'
            b'"versions":["0.5.0-pre-alpha-0.1.17","0.5.0-pre-alpha-0.1.16"]}',
        )
        self.assertEqual(versions, ["0.5.0-pre-alpha-0.1.17", "0.5.0-pre-alpha-0.1.16"])

    def test_rejects_history_index_with_wrong_platform_or_malformed_versions(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            VERSION_TOOL.parse_version_history(
                "linux-x86_64",
                b'{"channel":"stable","platform":"windows-x86_64","versions":[]}',
            )
        with self.assertRaisesRegex(ValueError, "version"):
            VERSION_TOOL.parse_version_history(
                "linux-x86_64",
                b'{"channel":"stable","platform":"linux-x86_64",'
                b'"versions":["latest"]}',
            )

    def test_rejects_candidate_if_an_immutable_release_already_occupies_its_version(self):
        with self.assertRaisesRegex(ValueError, "already has an immutable release"):
            VERSION_TOOL.require_version_unpublished(
                "0.5.0-pre-alpha-0.1.18", ["0.5.0-pre-alpha-0.1.18"]
            )

    def test_exact_immutable_manifest_probe_accepts_only_not_found(self):
        class Response:
            def __init__(self, url):
                self.url = url

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def geturl(self):
                return self.url

        version = "0.5.0-pre-alpha-0.1.18"
        url = (
            f"{VERSION_TOOL.ORIGIN}/api/updates/v1/vapor/releases/{version}/"
            "linux-x86_64/manifest.json"
        )
        with patch.object(
            VERSION_TOOL.urllib.request,
            "urlopen",
            side_effect=HTTPError(url, 404, "missing", {}, None),
        ):
            VERSION_TOOL.require_immutable_release_absent(version, "linux-x86_64")
        with patch.object(VERSION_TOOL.urllib.request, "urlopen", return_value=Response(url)):
            with self.assertRaisesRegex(SystemExit, "already has an immutable linux-x86_64 manifest"):
                VERSION_TOOL.require_immutable_release_absent(version, "linux-x86_64")

    def test_exact_immutable_manifest_probe_fails_closed_on_server_errors(self):
        version = "0.5.0-pre-alpha-0.1.18"
        url = (
            f"{VERSION_TOOL.ORIGIN}/api/updates/v1/vapor/releases/{version}/"
            "windows-x86_64/manifest.json"
        )
        with patch.object(
            VERSION_TOOL.urllib.request,
            "urlopen",
            side_effect=HTTPError(url, 503, "unavailable", {}, None),
        ):
            with self.assertRaisesRegex(SystemExit, "HTTP 503"):
                VERSION_TOOL.require_immutable_release_absent(version, "windows-x86_64")

    def test_exact_immutable_manifest_probe_does_not_treat_redirected_404_as_absent(self):
        version = "0.5.0-pre-alpha-0.1.18"
        url = (
            f"{VERSION_TOOL.ORIGIN}/api/updates/v1/vapor/releases/{version}/"
            "linux-x86_64/manifest.json"
        )
        redirected = HTTPError("https://other.example/missing", 404, "missing", {}, None)
        with patch.object(VERSION_TOOL.urllib.request, "urlopen", side_effect=redirected):
            with self.assertRaisesRegex(SystemExit, "immutable release check failed at"):
                VERSION_TOOL.require_immutable_release_absent(version, "linux-x86_64")


if __name__ == "__main__":
    unittest.main()
