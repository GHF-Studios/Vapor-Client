# Vapor Native Standalone Packaging Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Vapor produce the same deterministic standalone archives locally and in hosted packaging without relying on Bash or Python for archive assembly.

**Architecture:** Add a platform-neutral archive API to shared `vapor_core`, expose it through `vapor root package-standalone`, and use that command from both local candidate creation and the hosted release workflow. Keep native install/ABI checks, signing, native OS gates, and publication as distinct validation or authority boundaries.

**Tech Stack:** Rust, `tar`, `flate2`, `toml`, `ring`, existing Vapor CLI and GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-13-vapor-workbench-and-delivery-map.md`

## Global Constraints

- Both archives contain their platform binaries, matching launcher, managed tools, pinned toolchain metadata, Vapor home marker, and versioned Vapor-only `App.vapor.toml`.
- Windows and Linux platform selection must not depend on the packaging host OS.
- Preserve the current archive filenames, required runtime files, deterministic archive metadata, candidate schema, and SHA-256 provenance.
- Reject symlinks, special files, incomplete stages, wrong product identity, and output overwrite.
- Packaging does not build, sign, publish, activate, or deploy.
- Do not create or clean a Cargo target; use the existing selected-root target.

## Review Focus

- Missing runtime binary, especially `vapor-steam-provider`: reject before writing output.
- Symlink or special filesystem entry under packaged roots: reject rather than follow or archive it.
- Repeated packaging of unchanged input: produce identical archive bytes.
- Windows target packaged on Linux and Linux target packaged on Windows: select only the requested target and launcher.
- Candidate manifest: preserve canonical JSON identity and digest fields so hosted verification remains compatible.

---

### Task 1: Shared deterministic archive builder

**Files:**
- Create: `Vapor/crates/vapor_core/src/standalone_package.rs`
- Modify: `Vapor/crates/vapor_core/src/lib.rs`

**Interfaces:**
- `StandalonePlatform::{LinuxX86_64, WindowsX86_64}` with fixed target, launcher, filename, and required runtime-file sets.
- `package_standalone_archive(stage_root, template_manifest, vapor_home_marker, platform, version, output) -> Result<StandaloneArchive, StandalonePackageError>`.

- [x] Add failing tests for valid archive contents, required provider rejection, symlink rejection, wrong app identity, version substitution, deterministic bytes, and cross-platform target selection.
- [x] Run only the focused `vapor_core` tests using the existing selected-root Cargo target and verify the new tests fail for the missing API.
- [x] Implement allowlisted stage validation, sorted archive entries, fixed ownership/time metadata, reproducible gzip, and archive creation without invoking a shell or system `tar`.
- [x] Run the focused tests and formatting; confirm both platform archive contracts.

### Task 2: Vapor CLI task and local candidate integration

**Files:**
- Modify: `Vapor-CLI/crates/vapor_cli/src/command/model.rs`
- Modify: `Vapor-CLI/crates/vapor_cli/src/command/root_commands.rs`
- Modify: `Vapor-CLI/crates/vapor_cli/src/command/root_commands/candidate.rs`
- Modify: `Vapor-CLI/crates/vapor_cli/docs/commands.md`

- [x] Add parser tests for `root package-standalone` with explicit stage, platform, version, and output.
- [x] Route `root candidate` archive creation through the shared Rust API; remove its Bash packaging dependency.
- [x] Keep candidate manifest verification and submission semantics intact in this task.
- [x] Run focused CLI parser and candidate-preflight tests plus formatting on the existing selected-root target.

### Task 3: Hosted packaging uses the same Vapor operation

**Files:**
- Modify: `.github/workflows/vapor-stable-release.yml`
- Modify: `release/test_vapor_stable_release_platform_packaging.py`
- Modify: `docs/superpowers/specs/2026-12-13-vapor-workbench-and-delivery-map.md`

- [x] Add a workflow regression test that requires the hosted package job to invoke the built Vapor command for both platform stages and rejects direct calls to the retired archive packager.
- [x] Invoke the Linux-hosted staged Vapor CLI to create both target archives, leaving the existing Windows setup and Linux ABI validation gates explicit.
- [x] Run the focused workflow regression test.
- [x] Record the new shared task boundary and remaining Python manifest-generation seam in the architecture map.
- [ ] Run an Actions YAML parser/linter when available; this machine has neither `actionlint`, PyYAML, nor Ruby installed.

### Task 4: Remove obsolete archive implementation

**Files:**
- Delete: `release/package-vapor-standalone-archive.sh`
- Modify: `release/test_package_vapor_steam_provider_required.py`
- Modify: `Vapor-CLI/crates/vapor_cli/docs/distribution.md`
- Modify: `.agents/workstreams/open/standalone-vapor-runtime.md`

- [x] Move provider-presence assertions to the native package tests and remove script references from docs/tests.
- [x] Delete the script only after local and hosted callers both use the shared Vapor operation.
- [x] Run focused release and local CLI/Core checks, inspect both outputs from the built CLI, and check repository diffs/status.
- [ ] Run an Actions YAML parser/linter when available; this machine has neither `actionlint`, PyYAML, nor Ruby installed.

