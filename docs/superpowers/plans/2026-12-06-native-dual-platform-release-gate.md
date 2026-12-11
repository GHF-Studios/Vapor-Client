# Native Dual-Platform Release Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Require successful native Windows and native Linux build/stage plus signed-candidate install lifecycle checks before an explicitly requested stable publication.

**Architecture:** Reuse the existing Vapor-managed hosted build workflow as a callable workflow for the Linux native lane while retaining its manual entrypoint. Keep the stable workflow's Windows lane native to Windows and combine both target-specific stage artifacts once. In publish mode, sign immutable local bundles in the protected environment, validate the same signed candidate through the native setup lifecycle on Linux and Windows, then let the publisher consume those exact bundles only after both gates pass.

**Tech Stack:** GitHub Actions YAML, Vapor CLI/Installer commands, Actions artifacts.

**Spec:** `docs/superpowers/specs/2026-12-06-vapor-local-first-development-platform.md`; `docs/superpowers/specs/2026-12-06-signed-local-release-bundle-install-design.md`

## Global Constraints

- GitHub Actions remains hosted-only and must not dispatch work to a developer machine.
- Publication is an explicit operation, not a side effect of a push or successful build.
- Stable publication requires successful native Linux and Windows build/stage gates in the same workflow run.
- Stable publication requires successful native Linux and Windows lifecycle verification of the same signed candidate bundle.
- Candidate runs remain unsigned and do not receive release signing secrets.
- Local bundle installation uses the pinned release key and signed artifact digest; it never trusts an arbitrary origin or key.
- Preserve existing Vapor-managed checkout, toolchain, build, and stage behavior; do not invoke raw Cargo or Git for those operations.
- Do not trigger a hosted workflow run as part of this local edit.

## Review Focus

- Manual candidate runs and workspace-check runs must remain publish-free.
- A publish request from a non-main ref must fail before expensive build jobs start.
- The Linux artifact name and source revision must resolve to the same workflow run and commit as the Windows artifact.
- The Windows native lane must build only its Windows target; Linux native work must not be repeated there.
- Publishing must not proceed when either native lane or package assembly fails or is skipped.
- Failed native lifecycle tests must leave the published stable pointer and publisher SSH path untouched.

---

### Task 1: Make Vapor's hosted build workflow callable

**Files:**
- Modify: `.github/workflows/vapor-local-build.yml`

- [x] Add a `workflow_call` interface mirroring the existing `target_os`, `validation`, and `source_revision` inputs, and expose the existing bootstrap version as a reusable-workflow output.
- [x] Allow the shared build job to run for either manual dispatch or a valid reusable-workflow invocation on `main`/`dev`.
- [x] Preserve the manual dispatch interface and the current native Linux smoke dependency for `target_os: current`.
- [x] Validate YAML and inspect the resolved workflow input/output names without dispatching a hosted run.

### Task 2: Gate stable candidates on native Windows and Linux outputs

**Files:**
- Modify: `.github/workflows/vapor-stable-release.yml`

- [x] Remove the automatic `push: branches: [main]` trigger.
- [x] Add an explicit validation choice `candidate | publish | workspace-check`, defaulting to `candidate`.
- [x] Add a preflight job that rejects `publish` unless the selected ref is exactly `main`; make all expensive jobs depend on it.
- [x] Call the reusable hosted workflow for `target_os: current`, the exact current commit, and candidate/workspace validation.
- [x] Change the Windows Vapor build and stage arguments to only `x86_64-pc-windows-gnullvm`.
- [x] Download both same-run target stage artifacts, verify their expected target trees, and combine them before package/ABI verification.
- [x] Require both native jobs and package assembly before the publish job; gate signing and upload on `validation == publish` and `main`.
- [x] Keep post-publication detached Windows install verification and temporary-bootstrap cleanup dependent on successful publication.
- [x] Validate YAML, artifact-name agreement, job dependencies, ref guards, and diff whitespace locally; do not dispatch the long hosted workflow.

**Local verification record (2026-12-06):** Both workflow files parsed as YAML with
`CPAN::Meta::YAML`; focused structural assertions passed for explicit dispatch,
main/dev ref guards, target-specific Windows commands, exact source revision,
same-run Linux artifact naming, and publish dependencies; the seven focused
published-Windows-setup verifier tests, `git diff --check`, and the release
archive shell syntax check passed. `actionlint` is unavailable in this
environment. No GitHub Actions run or publication was started.

---

### Task 3: Add a signed local bundle source to standalone setup

**Files:**
- Modify: `Vapor-Installer/crates/vapor_installer/src/standalone.rs`
- Modify: `Vapor-Installer/crates/vapor_installer/src/cli.rs`
- Test: `Vapor-Installer/crates/vapor_installer/src/cli.rs`
- Test: `Vapor-Installer/crates/vapor_installer/src/standalone.rs`

- [ ] Add explicit `install --bundle DIRECTORY` and `repair --bundle DIRECTORY` parsing while preserving online defaults.
- [ ] Validate that the three required bundle files are regular files in a real directory; reject missing files and symlinks before setup state changes.
- [ ] Authenticate the manifest with Vapor Core's pinned release key, require `stable` plus the current OS/architecture, and verify archive size/digest before extraction.
- [ ] Route verified local archives through the same staging, extraction, activation, repair rollback, and user-data preservation logic as online installs.
- [ ] Add tests for invalid bundle structure, wrong-platform/rejected signatures, digest mismatch, and CLI option conflicts.
- [ ] Run the Installer workspace test suite with Vapor's managed build.

### Task 4: Sign one candidate for pre-publication native lifecycle gates

**Files:**
- Modify: `.github/workflows/vapor-stable-release.yml`
- Create: `release/verify_signed_candidate_setup_install.py`
- Test: `release/test_verify_signed_candidate_setup_install.py`
- Modify: `release/verify_published_windows_setup_install.py` only if shared verification code can be reused without changing post-publication behavior.

- [ ] Add a protected signing-only job for `publish` mode that consumes the exact candidate archives and emits immutable signed bundle artifacts; it must not have the publisher SSH key.
- [ ] Verify signature, release identity, archive size/digest, and setup executable size/digest before executing the candidate setup on either runner.
- [ ] On native Linux and Windows, run isolated install, same-version repeat, repair, and ordinary uninstall while asserting User Data preservation.
- [ ] Keep Windows detached-process behavior exercised by invoking maintenance through the installed setup executable; run Linux with the Linux setup executable.
- [ ] Keep candidate/workspace-check runs unsigned and secret-free.
- [ ] Run verifier unit tests and local workflow structure assertions without dispatching Actions.

### Task 5: Make publication consume the tested bytes

**Files:**
- Modify: `.github/workflows/vapor-stable-release.yml`
- Modify: `docs/vapor-standalone-release.md`

- [ ] Make `publish` depend on the signed-candidate job and both native lifecycle jobs; use an explicit success condition so skipped gates cannot pass.
- [ ] Publish the exact signed bundles already exercised by both OS jobs; keep the publisher SSH private key confined to the final job.
- [ ] Retain post-publication Windows feed/download verification as delivery verification, not as the only install test.
- [x] Automatically treat each `main` push as a publish request, but publish only after both native platform lifecycle gates pass; keep manual candidate/workspace-check dispatches non-publishing.
- [x] Test rolling version selection against both published platform bootstraps, including semver ordering and malformed input.
- [ ] Integrate this workflow change into `main`; the live default branch does not use this updated paired-gate workflow yet.

