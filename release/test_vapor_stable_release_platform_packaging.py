import unittest
from pathlib import Path


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/vapor-stable-release.yml"


class StableReleasePlatformPackagingTests(unittest.TestCase):
    def test_packages_each_native_stage_from_its_own_root(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        step_start = workflow.index("      - name: Package and verify both platforms")
        step_end = workflow.find("\n      - name:", step_start + 1)
        step = workflow[step_start:step_end]

        self.assertIn('chmod a+x "$linux_stage/bin/vapor-launch.sh"', step)
        self.assertIn(
            'package-vapor-standalone-archive.sh" "$linux_stage" linux-x86_64',
            step,
        )
        self.assertIn(
            'package-vapor-standalone-archive.sh" "$windows_stage" windows-x86_64',
            step,
        )


if __name__ == "__main__":
    unittest.main()
