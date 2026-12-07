import os
import subprocess
import tempfile
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]
PACKAGER = REPOSITORY / "release/package-vapor-standalone-archive.sh"


class StandaloneSteamProviderPackagingTests(unittest.TestCase):
    def test_linux_archive_requires_steam_provider_binary(self):
        self.assert_missing_provider_rejected(
            "linux-x86_64",
            "x86_64-unknown-linux-gnu",
            "vapor-launch.sh",
            "vapor-steam-provider",
        )

    def test_windows_archive_requires_steam_provider_binary(self):
        self.assert_missing_provider_rejected(
            "windows-x86_64",
            "x86_64-pc-windows-gnullvm",
            "vapor-launch.cmd",
            "vapor-steam-provider.exe",
        )

    def assert_missing_provider_rejected(self, platform, target, launcher, provider):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            app = root / "app"
            binary_dir = app / "bin" / target
            binary_dir.mkdir(parents=True)
            for name in (
                "vapor-entrypoint",
                "vapor",
                "vapor-installer",
                "vapor-gui",
                "vapor-setup",
                "vapor-client-service",
                "vapor-ide-host",
                "steam_api64.dll",
                "libsteam_api.so",
                "libunwind.dll",
            ):
                if platform == "linux-x86_64" and name.endswith(".dll"):
                    continue
                if platform == "windows-x86_64" and name in {"steam_api64.dll", "libunwind.dll"}:
                    actual_name = name
                elif platform == "windows-x86_64":
                    actual_name = name + ".exe"
                else:
                    actual_name = name
                (binary_dir / actual_name).write_bytes(b"fixture")
            (app / "bin" / launcher).write_text("launcher\n", encoding="utf-8")
            (app / "resources/vapor/tools").mkdir(parents=True)
            (app / "metadata").mkdir()
            (app / "metadata/toolchain.toml").write_text("version = '1.97.0'\n", encoding="utf-8")

            fake_bin = root / "fake-bin"
            fake_bin.mkdir()
            fake_python = fake_bin / "python3"
            fake_python.write_text(
                "#!/usr/bin/env bash\n"
                "case \"${1##*/}\" in\n"
                "  verify-standalone-setup.py|verify-linux-glibc-baseline.py) exit 0 ;;\n"
                "  *) exec /usr/bin/python3 \"$@\" ;;\n"
                "esac\n",
                encoding="utf-8",
            )
            fake_python.chmod(0o755)
            archive = root / "candidate.tar.gz"
            environment = os.environ.copy()
            environment["PATH"] = f"{fake_bin}:{environment['PATH']}"
            result = subprocess.run(
                ["bash", str(PACKAGER), str(app), platform, "0.5.0-pre-alpha-0.1.5", str(archive)],
                capture_output=True,
                text=True,
                env=environment,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"missing runtime file: bin/{target}/{provider}", result.stderr)


if __name__ == "__main__":
    unittest.main()
