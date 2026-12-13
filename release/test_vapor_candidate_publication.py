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
    def test_linux_bootstrap_installs_to_an_explicit_vapor_root(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/vapor-local-build.yml").read_text()
        self.assertIn('vapor_root="$HOME/Vapor"', workflow)
        self.assertIn('install --root "$vapor_root" --channel stable', workflow)
        self.assertIn('superworkspace create --path "$HOME/Vapor" --app-root "$VAPOR_HOME"', workflow)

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


if __name__ == "__main__":
    unittest.main()
