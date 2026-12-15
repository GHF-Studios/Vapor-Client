from pathlib import Path
import unittest


CLIENT = Path(__file__).resolve().parents[1]


class SelectedRootRuntimeContextTests(unittest.TestCase):
    def test_active_release_environment_has_one_shared_definition(self):
        source = (CLIENT / "resources/vapor/tools/_shared/vapor_tools.rs").read_text()
        self.assertEqual(source.count('pub const VAPOR_INSTALL_ROOT_ENV: &str = "VAPOR_INSTALL_ROOT";'), 1)

    def test_shared_tool_discovery_has_no_home_directory_default_or_anchor(self):
        source = (
            CLIENT
            / "resources/vapor/tools/_shared/vapor_tools/discovery_paths.rs"
        ).read_text()
        self.assertNotIn("VAPOR_HOME", source)
        self.assertNotIn("--vapor-home", source)
        for stale in (
            "canonical_user_home",
            "home.join(\"Vapor\")",
            "vapor_home_anchor_file",
            "setx",
            "VAPOR_HOME_ENV",
        ):
            self.assertNotIn(stale, source)

    def test_active_app_release_is_confined_to_the_selected_root(self):
        source = (
            CLIENT
            / "resources/vapor/tools/_shared/vapor_tools/discovery_paths.rs"
        ).read_text()
        self.assertTrue(
            "StandaloneProductLayout::from_vapor_root" in source
            and "path.starts_with(&releases)" in source,
            "app release overrides must be confined to apps/vapor/releases under VAPOR_ROOT",
        )

    def test_launchers_pass_selected_root_and_active_release_separately(self):
        linux = (
            CLIENT / "resources/vapor/shell-scripts/linux/vapor-launch.sh"
        ).read_text()
        windows = (
            CLIENT / "resources/vapor/shell-scripts/windows/vapor-launch.cmd"
        ).read_text()
        for source in (linux, windows):
            self.assertIn("VAPOR_ROOT", source)
            self.assertIn("VAPOR_INSTALL_ROOT", source)
            self.assertNotIn("VAPOR_HOME", source)

    def test_generated_superworkspace_names_the_app_root_environment_explicitly(self):
        source = (
            CLIENT
            / "resources/vapor/tools/_shared/vapor_tools/source_workspace.rs"
        ).read_text()
        self.assertIn("VAPOR_INSTALL_ROOT_ENV", source)
        self.assertNotIn("VAPOR_HOME_ENV", source)


if __name__ == "__main__":
    unittest.main()
