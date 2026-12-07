# Native Dual-Platform Release Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Require a successful native Windows and native Linux Vapor build/stage before an explicitly requested stable publication.

**Architecture:** Reuse the existing Vapor-managed hosted build workflow as a callable workflow for the Linux native lane while retaining its manual entrypoint. Keep the stable workflow's Windows lane native to Windows, combine both target-specific stage artifacts once, and let the existing signed publisher consume only the combined artifact after explicit main-branch dispatch.

**Tech Stack:** GitHub Actions YAML, Vapor CLI/Installer commands, Actions artifacts.

**Spec:** `docs/superpowers/specs/2026-12-06-vapor-local-first-development-platform.md`

## Global Constraints

- GitHub Actions remains hosted-only and must not dispatch work to a developer machine.
- Publication is an explicit operation, not a side effect of a push or successful build.
- Stable publication requires successful native Linux and Windows build/stage gates in the same workflow run.
- Preserve existing Vapor-managed checkout, toolchain, build, and stage behavior; do not invoke raw Cargo or Git for those operations.
- Do not trigger a hosted workflow run as part of this local edit.

## Review Focus

- Manual candidate runs and workspace-check runs must remain publish-free.
- A publish request from a non-main ref must fail before expensive build jobs start.
- The Linux artifact name and source revision must resolve to the same workflow run and commit as the Windows artifact.
- The Windows native lane must build only its Windows target; Linux native work must not be repeated there.
- Publishing must not proceed when either native lane or package assembly fails or is skipped.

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

