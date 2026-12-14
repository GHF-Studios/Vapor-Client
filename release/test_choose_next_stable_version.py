from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest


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

    def test_accepts_only_the_next_stable_version(self):
        VERSION_TOOL.require_candidate_version(
            "0.5.0-pre-alpha-0.1.16", "0.5.0-pre-alpha-0.1.16"
        )

    def test_rejects_candidate_reusing_a_published_stable_version(self):
        with self.assertRaisesRegex(ValueError, "next stable release version is 0.5.0-pre-alpha-0.1.16"):
            VERSION_TOOL.require_candidate_version(
                "0.5.0-pre-alpha-0.1.15", "0.5.0-pre-alpha-0.1.16"
            )


if __name__ == "__main__":
    unittest.main()
