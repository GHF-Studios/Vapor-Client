# Local Vapor Release Candidate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and package the paired Linux and Windows Vapor release locally, then hand the exact unsigned candidate to GitHub Actions for trusted verification, signing, native lifecycle gates, and explicit publication.

**Architecture:** Add one Vapor CLI candidate operation that reuses `root build --release`, standalone staging, and the existing archive packager. A fixed manifest binds the clean Client commit, recursive submodule gitlinks, target/toolchain identity, and archive hashes. An optional authenticated submission creates a private draft release and dispatches the existing protected workflow from `main`; hosted jobs consume only those fixed archives and trusted scripts from `main`.

**Tech Stack:** Rust Vapor CLI/provider, Python manifest verifier, Bash packaging utilities, GitHub CLI/API, GitHub Actions YAML.

**Spec:** `docs/superpowers/specs/2026-12-12-local-vapor-candidate-design.md`

## Global Constraints

- `vapor root build --release` already works locally; do not remove its existing functionality or weaken actual signing/Steam/Workshop publication guards.
- The candidate is unsigned and cannot itself publish or replace the stable release.
- Build both `x86_64-unknown-linux-gnu` and `x86_64-pc-windows-gnullvm` from the exact clean, committed source revision.
- GitHub Actions runs from protected `main`; candidate source identity is validated separately.
- Hosted validation must use trusted scripts from `main` and must never execute candidate-supplied scripts.
- Keep both native Linux and Windows install/lifecycle gates before stable publication.
- No self-hosted runner, remote-to-local dispatch, distributed Cargo cache, or new signing key.
- Draft release assets require local contents-write and actions-write authorization; hosted retrieval uses contents-read.

## Review Focus

- Dirty source or changed submodule gitlink: candidate creation must stop before building or uploading.
- Missing/wrong platform archive or modified bytes: manifest creation or hosted verification must fail closed.
- Public access to a draft candidate: prove anonymous download is denied before relying on draft privacy.
- Candidate-supplied helper/script content: never execute it; use workflow code from `main`.
- Missing/expired local GitHub CLI credentials: report a clear authentication error without losing the locally built candidate.

---

### Task 1: Candidate provenance and archive manifest

**Files:**
- Create: `release/create-vapor-candidate-manifest.py`
- Create: `release/test_create_vapor_candidate_manifest.py`

**Interfaces:**
- Script inputs: `--source-root`, `--linux-archive`, `--windows-archive`, `--toolchain-manifest`, `--version`, `--output`.
- Output: canonical JSON with schema, candidate id, version, Client repository/commit, recursive submodule path+gitlink commit list, target triples, pinned Vapor toolchain identity, and each fixed archive's name/size/SHA-256.
- Reject dirty tracked/untracked source, uninitialized or mismatched submodules, missing files, symlinks, and malformed version/hash metadata.

- [x] Add failing tests for valid manifest/archive digest, dirty worktree, uninitialized submodule, and missing archive.
- [x] Run the focused Python unittest and confirm the new cases fail before implementation.
- [x] Implement manifest generation using Git subprocesses and `hashlib`; never include absolute machine paths.
- [x] Run the focused unittest and confirm all cases pass.

### Task 2: Vapor CLI local candidate operation

**Files:**
- Modify: `Vapor-CLI/crates/vapor_cli/src/command/model.rs`
- Modify: `Vapor-CLI/crates/vapor_cli/src/command/root_commands.rs`
- Modify: `Vapor-CLI/crates/vapor_cli/src/command/root_commands.rs` tests or adjacent command tests
- Create: `release/create-vapor-candidate.sh` only if a shell wrapper is needed by existing packaging conventions
- Modify: `Vapor-CLI/crates/vapor_cli/docs/commands.md`

**Interfaces:**
- Add `vapor root candidate [--submit]` with an optional stable version override only if the existing version policy cannot resolve the current version unambiguously.
- Build both declared runtime targets through the existing Vapor workspace operation, stage both targets, package `vapor-linux.tar.gz` and `vapor-windows.tar.gz`, and write `candidate.json` beside them under the selected Vapor root's output area.
- Without `--submit`, finish locally and print candidate directory, commit, version, and hashes.
- With `--submit`, require valid `gh` auth, create an exact-tag draft release targeting the candidate source commit, upload only the manifest and two archives, then dispatch `vapor-stable-release.yml` on `main` with the exact candidate tag and explicit publish request.
- If authentication/submission fails, retain the local candidate and provide a resumable submission command.

- [x] Add parser/command tests for default local-only behavior and explicit submit behavior.
- [x] Implement orchestration by reusing existing build, stage, package, and GitHub CLI facilities; do not duplicate Cargo build rules.
- [x] Run focused CLI tests and `cargo fmt --check` for the CLI workspace (focused warm-artifact harnesses passed; full Cargo integration build remains unverified).
- [x] Check existing output location for no-build preflight; no standalone stage existed, and live source was correctly rejected as dirty before building.

### Task 3: Hosted candidate verification and release gates

**Files:**
- Modify: `.github/workflows/vapor-stable-release.yml`
- Create: `release/verify-vapor-candidate.py`
- Create: `release/test_verify_vapor_candidate.py`

**Interfaces:**
- Add a `candidate_tag` workflow input. `publish` requires a draft release matching that tag and the exact fixed asset set.
- Candidate download job reads the draft through the authenticated GitHub API, verifies draft/repository/tag identity, JSON schema, source commit reachability, recursive gitlink provenance, target/toolchain identity, archive size bounds, and SHA-256 values.
- Reuse the existing trusted signing, native Linux/Windows lifecycle, publisher, and post-publication smoke jobs, switching their candidate source to verified assets. Hosted source build/package jobs are skipped for candidate publication.
- Consolidate workflow artifact handoffs: remove duplicate stage/package archives from the candidate path, use clear stable artifact names, and upload each candidate payload only once. The signed pair may be one shared artifact consumed by both native lifecycle gates and publication.
- Require publication dispatch from `main`; remove the implicit main-push publish path so local candidate submission is the only stable-release route.
- Keep release signing and VPS SSH credentials only in the existing protected jobs.

- [x] Add failing verifier tests for wrong tag, non-draft release metadata, unexpected assets, source mismatch, gitlink mismatch, and hash mismatch.
- [x] Run verifier tests before implementation and confirm expected failures.
- [x] Implement fixed-name/size verification; extract only after verification, and use only scripts checked out from trusted `main`.
- [x] Adapt workflow dependencies/conditions so candidate publication bypasses hosted compilation but still requires both native lifecycle gates.
- [x] Run YAML/schema/static workflow checks and Python verifier tests.

### Task 4: End-to-end local handoff and release checkpoint

**Files:**
- Modify: `release/test_package_vapor_steam_provider_required.py` only if provider coverage is incomplete
- Modify: `.agents/workstreams/open/standalone-vapor-runtime.md`
- Modify: `docs/superpowers/specs/2026-12-12-local-vapor-candidate-design.md`

- [ ] Verify package validation still requires `vapor-steam-provider` in both archives; inspect actual candidate contents.
- [ ] Run the paired candidate once through Vapor's canonical per-workspace target paths under the explicitly selected root. Do not copy, redirect, or delete the existing `targets/path-reform` bootstrap target; it is debug-only and not compatible with the current per-workspace target/lock/snapshot contract. Preserve all outputs if compilation fails so a retry is incremental rather than clean.
- [ ] Verify candidate hashes and confirm anonymous draft-asset access is denied before dispatch.
- [ ] Submit the candidate, dispatch the trusted workflow, and record its run URL and gate results.
- [ ] If both native gates and protected publisher succeed, record deployed version and URLs; otherwise retain the draft and report the exact failing gate for another iteration.
- [ ] Update the foreground workstream with changed paths, tests, candidate identity, and the smallest next action.
