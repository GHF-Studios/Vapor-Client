from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))

from verify_vapor_publish_candidate import verify_candidate_bundle
from verify_vapor_validation_run import artifact_name, validate_artifacts, validate_jobs, validate_run


REPOSITORY = "GHF-Studios/Vapor-Client"
VERSION = "0.5.0-pre-alpha-0.1.8"
COMMIT = "0123456789abcdef0123456789abcdef01234567"
WORKFLOW = ".github/workflows/vapor-stable-release.yml"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def candidate_manifest() -> dict:
    base = {
        "schema": 1,
        "version": VERSION,
        "source": {"repository": REPOSITORY, "commit": COMMIT, "submodules": []},
        "targets": ["x86_64-unknown-linux-gnu", "x86_64-pc-windows-gnullvm"],
        "toolchain": {"channel": "stable", "version": "1.90.0", "date": "2025-09-18"},
        "archives": {
            "linux": {"name": "vapor-linux.tar.gz", "size": 12, "sha256": "a" * 64},
            "windows": {"name": "vapor-windows.tar.gz", "size": 34, "sha256": "b" * 64},
        },
    }
    return {"candidate_id": hashlib.sha256(canonical(base)).hexdigest(), **base}


class ValidationRunTests(unittest.TestCase):
    def test_only_successful_main_validation_workflow_run_is_accepted(self):
        candidate_id = candidate_manifest()["candidate_id"]
        run = {
            "id": 1234,
            "event": "workflow_dispatch",
            "head_branch": "main",
            "status": "completed",
            "conclusion": "success",
            "path": WORKFLOW,
        }
        self.assertIsNone(validate_run(run, 1234, WORKFLOW))
        for field, value in (("head_branch", "dev"), ("status", "in_progress"),
                             ("conclusion", "failure"), ("event", "push"),
                             ("path", "other.yml")):
            with self.subTest(field=field):
                wrong = {**run, field: value}
                with self.assertRaises(ValueError):
                    validate_run(wrong, 1234, WORKFLOW)

    def test_validation_requires_every_native_gate_to_succeed_exactly_once(self):
        names = [
            "Verify the exact local draft candidate",
            "Sign immutable candidate bundles for native install gates",
            "Native Linux signed-candidate install lifecycle",
            "Native Windows signed-candidate install lifecycle",
        ]
        jobs = [{"name": name, "conclusion": "success"} for name in names]
        self.assertIsNone(validate_jobs(jobs))
        for bad in (
            [*jobs[:-1], {**jobs[-1], "conclusion": "skipped"}],
            jobs[:-1],
            [*jobs, jobs[-1]],
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_jobs(bad)

    def test_validation_rejects_malformed_job_inventory(self):
        with self.assertRaisesRegex(ValueError, "job inventory"):
            validate_jobs({"jobs": []})

    def test_candidate_tag_produces_a_candidate_bound_artifact_name(self):
        candidate_id = candidate_manifest()["candidate_id"]
        self.assertEqual(
            artifact_name(f"vapor-candidate-{candidate_id}"),
            f"vapor-validated-candidate-{candidate_id}",
        )
        with self.assertRaisesRegex(ValueError, "candidate tag"):
            artifact_name("vapor-candidate-not-a-digest")

    def test_artifact_inventory_rejects_expired_or_ambiguous_candidate(self):
        candidate_id = candidate_manifest()["candidate_id"]
        name = f"vapor-validated-candidate-{candidate_id}"
        valid = {"id": 88, "name": name, "expired": False, "size_in_bytes": 4096}
        self.assertEqual(validate_artifacts([valid], name), valid)
        with self.assertRaisesRegex(ValueError, "expired"):
            validate_artifacts([{**valid, "expired": True}], name)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            validate_artifacts([valid, valid], name)


class SignedBundleTests(unittest.TestCase):
    def test_signed_bundle_must_match_candidate_id_and_archive_digests(self):
        manifest = candidate_manifest()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "candidate.json").write_bytes(canonical(manifest) + b"\n")
            for platform in ("linux", "windows"):
                (root / platform / "releases" / VERSION / f"{platform}-x86_64").mkdir(parents=True)
            with patch("verify_vapor_publish_candidate.verify_bundle") as verify_bundle:
                verify_bundle.side_effect = [
                    ({"version": VERSION, "platform": "linux-x86_64",
                      "artifact": {"size": 12, "sha256": "a" * 64}}, Path("linux.tar.gz")),
                    ({"version": VERSION, "platform": "windows-x86_64",
                      "artifact": {"size": 34, "sha256": "b" * 64}}, Path("windows.tar.gz")),
                ]
                self.assertEqual(verify_candidate_bundle(root, f"vapor-candidate-{manifest['candidate_id']}"), VERSION)
                self.assertEqual(verify_bundle.call_count, 2)

    def test_signed_bundle_rejects_an_archive_digest_not_bound_to_candidate(self):
        manifest = candidate_manifest()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "candidate.json").write_bytes(canonical(manifest) + b"\n")
            for platform in ("linux", "windows"):
                (root / platform / "releases" / VERSION / f"{platform}-x86_64").mkdir(parents=True)
            with patch("verify_vapor_publish_candidate.verify_bundle") as verify_bundle:
                verify_bundle.side_effect = [
                    ({"version": VERSION, "platform": "linux-x86_64",
                      "artifact": {"size": 12, "sha256": "c" * 64}}, Path("linux.tar.gz")),
                    ({"version": VERSION, "platform": "windows-x86_64",
                      "artifact": {"size": 34, "sha256": "b" * 64}}, Path("windows.tar.gz")),
                ]
                with self.assertRaisesRegex(ValueError, "does not match candidate provenance"):
                    verify_candidate_bundle(root, f"vapor-candidate-{manifest['candidate_id']}")


class WorkflowBoundaryTests(unittest.TestCase):
    def test_build_cache_candidate_timestamp_uses_whole_second_utc(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()

        self.assertIn(
            'datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")',
            workflow,
        )

    def test_local_build_rejects_unsupported_branch_instead_of_skipping(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()
        build_stage = workflow.split("  build-stage:", 1)[1].split("\n  publish-linux-snapshot:", 1)[0]

        self.assertNotRegex(build_stage, r"(?m)^    if:")
        self.assertIn("REF: ${{ github.ref }}", build_stage)
        self.assertIn("""if [[ "$REF" != 'refs/heads/main' && "$REF" != 'refs/heads/dev' && '${{ inputs.validation }}' != 'snapshot-measurement' && '${{ inputs.validation }}' != 'snapshot-publish' ]]; then""", build_stage)
        self.assertIn("Unsupported source branch", build_stage)

    def test_local_build_names_linux_and_windows_targets_explicitly(self):
        root = Path(__file__).resolve().parents[1]
        local = (root / ".github/workflows/vapor-local-build.yml").read_text()
        release = (root / ".github/workflows/vapor-stable-release.yml").read_text()

        self.assertIn("          - linux\n          - windows\n          - both", local)
        self.assertIn("            linux|windows|both)", local)
        self.assertIn('task="release-build-$TARGET_OS"', local)
        self.assertIn(
            '"$VALIDATION" == snapshot-measurement || "$VALIDATION" == snapshot-publish || "$VALIDATION" == snapshot-republish',
            local,
        )
        self.assertIn("inputs.target_os == 'linux'", local)
        self.assertIn("inputs.target_os == 'windows'", local)
        self.assertIn("target_os: linux", release)
        self.assertIn("vapor-stage-linux-${{ github.sha }}", release)
        self.assertNotIn("target_os: current", release)
        self.assertNotIn("vapor-stage-current-", release)

    def test_workspace_check_task_is_versioned_in_vapor_and_called_by_actions(self):
        root = Path(__file__).resolve().parents[1]
        task = root / "tasks/release-workspace-check.vapor"
        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()

        self.assertTrue(task.is_file(), "the workspace-check task must be versioned in the source repo")
        self.assertEqual(
            task.read_text().splitlines(),
            [
                "task-version 1",
                "# Check every release Cargo workspace through Vapor's pinned SDK.",
                "sdk --workspace Vapor check",
                "sdk --workspace Vapor-GUI check",
                "sdk --workspace Vapor-CLI check",
                "sdk --workspace Vapor-Installer check",
                "sdk --workspace Vapor-Steam-Entrypoint check",
            ],
        )
        self.assertIn(
            '"$VAPOR_RELEASE_CLI" task run release-workspace-check', workflow
        )
        workspace_check = workflow.split(
            "      - name: Check release workspaces through Vapor", 1
        )[1].split("      - name:", 1)[0]
        self.assertIn(
            'xvfb-run -a "$VAPOR_RELEASE_CLI" task run release-workspace-check',
            workspace_check,
        )
        self.assertNotIn('for name in Vapor Vapor-GUI Vapor-CLI Vapor-Installer Vapor-Steam-Entrypoint', workflow)

    def test_windows_workspace_check_has_a_valid_strict_shell_prelude(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        build_stage = workflow.split("  build-stage:", 1)[1].split("\n  linux-native-build:", 1)[0]
        workspace_check = build_stage.split("      - name: Check release workspaces through Vapor", 1)[1].split(
            "      - name:", 1
        )[0]

        self.assertIn("          set -euo pipefail\n", workspace_check)

    def test_windows_workspace_check_emits_client_service_log_on_task_failure(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        build_stage = workflow.split("  build-stage:", 1)[1].split("\n  linux-native-build:", 1)[0]
        workspace_check = build_stage.split("      - name: Check release workspaces through Vapor", 1)[1].split(
            "      - name:", 1
        )[0]

        self.assertIn('if "$VAPOR_RELEASE_CLI" task run release-workspace-check', workspace_check)
        self.assertIn("data/state/studio/logs/client-service.log", workspace_check)
        self.assertIn('tail -n 120 "$service_log"', workspace_check)

    def test_windows_build_uses_one_state_path_for_bootstrap_cli_and_service(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        build_stage = workflow.split("  build-stage:", 1)[1].split("\n  linux-native-build:", 1)[0]
        build = build_stage.split("      - name: Build and stage through the versioned Vapor task", 1)[1].split(
            "      - name:", 1
        )[0]

        state_path = 'export VAPOR_CLIENT_STATE_DIR="$(cygpath -w "$(cygpath -u "$VAPOR_ROOT")/data/state/studio")"'
        self.assertIn(state_path, build)
        self.assertLess(build.index(state_path), build.index('"$VAPOR_RELEASE_CLI" task run release-build-windows'))

    def test_windows_stage_parser_accepts_vapor_task_success_prefix(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        build_stage = workflow.split("  build-stage:", 1)[1].split("\n  linux-native-build:", 1)[0]
        build = build_stage.split("      - name: Build and stage through the versioned Vapor task", 1)[1].split(
            "      - name:", 1
        )[0]
        parser_pattern = re.search(r're\.findall\(\s*r"([^"]+)"', build)
        self.assertIsNotNone(parser_pattern, "the workflow's inline stage parser must be present")

        stage_log = (
            "[SUCCESS] [workspace.run-task] Staged standalone app "
            "at C:\\runner\\temp\\Vapor\\staging\\0.5.0-pre-alpha-0.19.0.\n"
        )
        matches = re.findall(parser_pattern.group(1), stage_log, re.MULTILINE)
        self.assertEqual(
            matches,
            [r"C:\runner\temp\Vapor\staging\0.5.0-pre-alpha-0.19.0"],
        )

    def test_windows_stage_parser_accepts_cli_metadata_after_stage_path(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        build_stage = workflow.split("  build-stage:", 1)[1].split("\n  linux-native-build:", 1)[0]
        build = build_stage.split("      - name: Build and stage through the versioned Vapor task", 1)[1].split(
            "      - name:", 1
        )[0]
        parser_pattern = re.search(r're\.findall\(\s*r"([^"]+)"', build)
        self.assertIsNotNone(parser_pattern, "the workflow's inline stage parser must be present")

        stage_log = (
            "[SUCCESS] [workspace.run-task] Staged 13 release artifact(s) for "
            "[x86_64-pc-windows-gnullvm] at \\\\?\\D:\\a\\_temp\\Vapor\\output\\standalone\\release. "
            "origin=cli  stream=stdout  operation=4  process=vapor\n"
        )
        matches = re.findall(parser_pattern.group(1), stage_log, re.MULTILINE)
        self.assertEqual(
            matches,
            [r"\\?\D:\a\_temp\Vapor\output\standalone\release"],
        )

    def test_workspace_check_lanes_are_named_for_the_selected_operation(self):
        root = Path(__file__).resolve().parents[1]
        release = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        local = (root / ".github/workflows/vapor-local-build.yml").read_text()

        self.assertIn(
            "name: Windows Vapor ${{ needs.validate-request.outputs.validation == 'workspace-check' && 'workspace check' || 'build and stage' }}",
            release,
        )
        self.assertIn(
            "name: Vapor ${{ inputs.target_os }} ${{ inputs.validation == 'workspace-check' && 'workspace check' || 'build and stage' }}",
            local,
        )

    def test_native_workspace_checks_prepare_the_full_developer_role(self):
        root = Path(__file__).resolve().parents[1]
        for workflow_name, setup_step in (
            ("vapor-local-build.yml", "Prepare the Vapor Developer setup and verify system Git"),
            ("vapor-stable-release.yml", "Prepare the Vapor Developer setup"),
        ):
            workflow = (root / ".github/workflows" / workflow_name).read_text()
            setup = workflow.split(f"- name: {setup_step}", 1)[1].split("      - name:", 1)[0]
            self.assertIn("dev-env install --dry-run", setup)
            self.assertIn("dev-env install\n", setup)
            self.assertNotIn("toolchain install", setup)

        local = (root / ".github/workflows/vapor-local-build.yml").read_text()
        display_setup = local.index("- name: Prepare virtual X11 for Linux Developer setup")
        developer_setup = local.index("- name: Prepare the Vapor Developer setup and verify system Git")
        self.assertLess(display_setup, developer_setup)
        setup = local[developer_setup:].split("      - name:", 1)[0]
        self.assertIn('xvfb-run -a "$installer" dev-env install --dry-run', setup)
        self.assertIn('xvfb-run -a "$installer" dev-env install', setup)

        release = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        setup = release.split("- name: Prepare the Vapor Developer setup", 1)[1].split("      - name:", 1)[0]
        self.assertIn('where.exe git.exe', setup)
        self.assertIn('export PATH="$(dirname "$runner_git"):$PATH"', setup)

    def test_candidate_build_and_stage_are_versioned_vapor_tasks(self):
        root = Path(__file__).resolve().parents[1]
        scripts = root / "tasks"
        expected = {
            "release-build-linux.vapor": [
                "task-version 1",
                "# Build and stage the Linux Vapor release target.",
                "root build --release --target x86_64-unknown-linux-gnu",
                "root stage-standalone --target x86_64-unknown-linux-gnu",
            ],
            "release-build-windows.vapor": [
                "task-version 1",
                "# Build and stage the Windows Vapor release target.",
                "root build --release --target x86_64-pc-windows-gnullvm",
                "root stage-standalone --target x86_64-pc-windows-gnullvm",
            ],
            "release-build-both.vapor": [
                "task-version 1",
                "# Build and stage both Vapor release targets.",
                "root build --release --release-targets",
                "root stage-standalone --release-targets",
            ],
        }
        for filename, lines in expected.items():
            task = scripts / filename
            self.assertTrue(task.is_file(), f"missing Vapor task {filename}")
            self.assertEqual(task.read_text().splitlines(), lines)

        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()
        self.assertIn("task run '${{ steps.target.outputs.task }}'", workflow)
        self.assertNotIn('"$VAPOR_RELEASE_CLI" root build', workflow)
        self.assertNotIn('"$VAPOR_RELEASE_CLI" root stage-standalone', workflow)

        stable_release = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        self.assertIn('"$VAPOR_RELEASE_CLI" task run release-build-windows', stable_release)
        self.assertNotIn('"$VAPOR_RELEASE_CLI" root build --release', stable_release)
        self.assertNotIn('"$VAPOR_RELEASE_CLI" root stage-standalone', stable_release)
        self.assertIn('"$VAPOR_RELEASE_CLI" task run release-workspace-check', stable_release)
        self.assertNotIn("for name in Vapor Vapor-GUI Vapor-CLI Vapor-Installer Vapor-Steam-Entrypoint; do", stable_release)

    def test_linux_bootstrap_installs_to_an_explicit_vapor_root(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()
        self.assertIn('vapor_root="$RUNNER_TEMP/Vapor"', workflow)
        self.assertIn('install --root "$vapor_root" --channel stable', workflow)
        self.assertIn('superworkspace create --path "$VAPOR_ROOT" --app-root "$VAPOR_INSTALL_ROOT"', workflow)

    def test_linux_build_uses_the_selected_vapor_root_for_staging(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()
        self.assertIn('echo "VAPOR_ROOT=$vapor_root" >> "$GITHUB_ENV"', workflow)
        self.assertNotIn('echo "VAPOR_USER_DATA_ROOT=$user_data_root" >> "$GITHUB_ENV"', workflow)
        self.assertIn('echo "VAPOR_CI_ROOT=$vapor_root" >> "$GITHUB_ENV"', workflow)
        self.assertIn('stage="$VAPOR_CI_ROOT/output/standalone/release"', workflow)

    def test_windows_release_resolves_the_host_git_executable(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        self.assertIn('where.exe git.exe', workflow)
        self.assertIn('|| true)', workflow)
        self.assertNotIn('runner_git="$(command -v git)"', workflow)
        self.assertIn('export PATH="$(dirname "$runner_git"):$PATH"', workflow)
        self.assertNotIn('export VAPOR_GIT=', workflow)

    def test_validation_never_publishes_and_publish_consumes_validation_run(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        cli = (root / "Vapor-CLI/crates/vapor_cli/src/command/root_commands/candidate.rs").read_text()
        self.assertIn("validation=validate-candidate", cli)
        self.assertIn("validation == 'publish-candidate'", workflow)
        self.assertIn("validation_run_id", workflow)
        self.assertIn("actions/runs/{run_id}/jobs?per_page=100&filter=latest", (root / "release/verify_vapor_validation_run.py").read_text())
        self.assertIn("run-id: ${{ inputs.validation_run_id }}", workflow)
        self.assertIn("retention-days: 30", workflow)
        self.assertIn("vapor-validated-candidate-${{ needs.verify-candidate.outputs.candidate_id }}", workflow)
        self.assertNotIn('"validation=publish"', cli)
        self.assertNotIn("validation=publish'", workflow)
        candidate_validation = workflow[workflow.index("  verify-candidate:"):workflow.index("  publish:")]
        publish_job = workflow[workflow.index("  publish:"):workflow.index("  retire-temporary-role-bootstrap:")]
        self.assertIn("validation == 'validate-candidate'", candidate_validation)
        self.assertNotIn("publish stable-pair", candidate_validation)
        self.assertNotIn("VAPOR_RELEASE_SSH_PRIVATE_KEY", candidate_validation)
        self.assertIn("validation == 'publish-candidate'", publish_job)
        self.assertIn("publish stable-pair", publish_job)
        self.assertNotRegex(publish_job, re.compile(r"cargo\s+(build|test)|sign-candidate"))

    def test_candidate_validation_rejects_reused_stable_version_before_signing(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-stable-release.yml").read_text()
        validation = workflow[workflow.index("  verify-candidate:"):workflow.index("  build-stage:")]
        version_check = validation.index("- name: Require a newer stable SemVer release version")
        candidate_verify = validation.index("- name: Verify committed recursive gitlinks and pinned toolchain")
        candidate_upload = validation.index("- name: Upload the verified unsigned pair once")
        self.assertLess(candidate_verify, version_check)
        self.assertLess(version_check, candidate_upload)
        self.assertIn("choose-next-stable-version.py", validation)
        self.assertIn("--require-candidate", validation)
        self.assertIn("release_version", workflow)
        self.assertIn("newer stable SemVer release version", validation)


if __name__ == "__main__":
    unittest.main()
