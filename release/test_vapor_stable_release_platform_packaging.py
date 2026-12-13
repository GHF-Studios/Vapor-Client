import unittest
from pathlib import Path


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/vapor-stable-release.yml"


class StableReleasePlatformPackagingTests(unittest.TestCase):
    def test_packages_each_platform_with_the_shared_vapor_task(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        abi_start = workflow.index("      - name: Verify the Linux release ABI baseline")
        abi_end = workflow.find("\n      - name:", abi_start + 1)
        abi_step = workflow[abi_start:abi_end]
        self.assertIn("verify-linux-glibc-baseline.py", abi_step)

        step_start = workflow.index("      - name: Package and verify both platforms")
        step_end = workflow.find("\n      - name:", step_start + 1)
        step = workflow[step_start:step_end]

        self.assertIn('"$linux_vapor" root package-standalone', step)
        self.assertIn('--stage-root "$linux_stage"', step)
        self.assertIn('--platform linux-x86_64', step)
        self.assertIn('--stage-root "$windows_stage"', step)
        self.assertIn('--platform windows-x86_64', step)
        self.assertIn('chmod a+x "$linux_vapor"', step)
        self.assertNotIn("package-vapor-standalone-archive.sh", step)


if __name__ == "__main__":
    unittest.main()
