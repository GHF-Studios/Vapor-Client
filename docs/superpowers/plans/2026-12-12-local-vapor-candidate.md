# Local Vapor Release Candidate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Keep local build, local test deployment, package assembly, hosted validation/signing, public publication, and Platform Server deployment as separate, resumable Vapor operations.

**Architecture:** Use the shared Vapor pipeline for local or hosted build/package work. A candidate is an immutable local package plus manifest; local checks run where the host supports them. Submission stages the exact candidate for hosted validation, signing, and native gates, returning a resumable signed candidate. An optional prepublication install consumes that signed bundle through the Setup lifecycle at an explicit local test root. A separate explicit publish operation promotes those exact bytes. Platform Server deployment stays an independent named-target lifecycle.

**Tech Stack:** Rust Vapor CLI/provider, Python manifest verifier, Bash packaging utilities, GitHub CLI/API, GitHub Actions YAML.

**Spec:** `docs/superpowers/specs/2026-12-12-local-vapor-candidate-design.md`

## Global Constraints

- `vapor root build --release` already works locally; do not remove its existing functionality or weaken actual signing/Steam/Workshop publication guards.
- The candidate is unsigned and cannot itself publish or replace the stable release.
- Local checks do not publish or alter Platform Server. Optional prepublication install consumes the signed candidate through Setup and uses an explicit test root; it does not replace the active stable install implicitly.
- Candidate submission requests hosted validation/signing only; it must not dispatch the workflow's public-publish operation.
- Publication consumes the exact signed candidate that passed both native gates and never rebuilds it.
- Platform Server deployment is a separate operation with its own package, target, approval, and health check.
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
- Add `vapor root candidate [--version VERSION]` as the local build/package operation; keep explicit submit/resume separate.
- Build both declared runtime targets through the existing Vapor workspace operation, stage both targets, package `vapor-linux.tar.gz` and `vapor-windows.tar.gz`, and write `candidate.json` beside them under the selected Vapor root's output area.
- After hosted signing, expose the signed candidate bundle for optional local Setup install using `vapor-installer app install --root TEST_ROOT --bundle BUNDLE`; verify the signature, hashes, and explicit root before install. It must not reuse `root deploy`, which deploys the selected source workspace application.
- Candidate creation finishes locally and prints candidate directory, commit, version, and hashes; it never submits implicitly.
- Explicit submit/resume requires valid GitHub auth, creates an exact-tag draft release targeting the candidate source commit, uploads only the manifest and two archives, then dispatches hosted validation/signing only. It must not trigger public publication.
- If authentication/submission fails, retain the local candidate and provide a resumable submission command.

- [x] Add parser/command tests for default local-only behavior and explicit submit behavior.
- [x] Implement orchestration by reusing existing build, stage, package, and GitHub CLI facilities; do not duplicate Cargo build rules.
- [x] Run focused CLI tests and `cargo fmt --check` for the CLI workspace (focused warm-artifact harnesses passed; full Cargo integration build remains unverified).
- [x] Check existing output location for no-build preflight; no standalone stage existed, and live source was correctly rejected as dirty before building.
- [ ] Verify the signed-candidate installer accepts the exact validation bundle and explicit test root, and refuses an altered bundle or missing root. Keep this optional local check separate from publishing.

### Task 3: Hosted candidate verification and signing

**Files:**
- Modify: `.github/workflows/vapor-stable-release.yml`
- Create: `release/verify-vapor-candidate.py`
- Create: `release/test_verify_vapor_candidate.py`

**Interfaces:**
- Add a `validate-candidate` operation requiring a draft release matching the candidate tag and exact fixed asset set; it verifies provenance, signs the verified candidate, and runs both native gates. It returns one artifact named `vapor-validated-candidate-<candidate-id>` containing the signed manifest and both platform bundles, with 30-day retention. It does not publish.
- Candidate download job reads the draft through the authenticated GitHub API, verifies draft/repository/tag identity, JSON schema, source commit reachability, recursive gitlink provenance, target/toolchain identity, archive size bounds, and SHA-256 values.
- Reuse existing trusted signing and native Linux/Windows lifecycle jobs, switching their candidate source to the exact verified assets. Hosted source build/package jobs are skipped for local candidates.
- Consolidate workflow artifact handoffs: remove duplicate stage/package archives from the candidate path, use clear stable artifact names, and upload each candidate payload only once. The signed pair may be one shared artifact consumed by both native lifecycle gates and publication.
- Add a separate `publish-candidate` operation from `main` that consumes a completed validation run's exact signed artifact by run ID; verify run conclusion, candidate ID, manifest, signatures, and digests before using the protected publisher. Remove the implicit main-push publish path. Candidate submission and validation never publish. If the artifact expired, require validation again without rebuilding.
- Keep release signing and VPS SSH credentials only in the existing protected jobs.

- [x] Add failing verifier tests for wrong tag, non-draft release metadata, unexpected assets, source mismatch, gitlink mismatch, and hash mismatch.
- [x] Run verifier tests before implementation and confirm expected failures.
- [x] Implement fixed-name/size verification; extract only after verification, and use only scripts checked out from trusted `main`.
- [x] Split current combined candidate verification/signing/native-gates/publication into `validate-candidate` and `publish-candidate`; emit one readable bounded-retention signed artifact, and require publish to consume only the successful validation run's exact signed artifact. Publish checks the prior run's identity and requires candidate verification, signing, and both native lifecycle jobs to each appear exactly once with success.
- [x] Run YAML/schema/static workflow checks and Python verifier tests.

**Local implementation status — 2026-12-12:** The CLI now submits only
`validate-candidate` and exposes a separate `publish-candidate --tag ...
--validation-run-id ...` command. The release workflow retains one
30-day `vapor-validated-candidate-<candidate-id>` artifact; the separate
publish operation downloads and verifies that exact artifact and does not
rebuild or sign. Prior-run verification rejects missing, skipped, duplicate,
or unsuccessful candidate-verification, signing, Linux lifecycle, and Windows
lifecycle jobs. Local release tests pass (74), focused CLI tests pass (17),
and Rust formatting passes. Hosted workflow execution and actual publication
have not yet been run.

### Task 4: End-to-end local test and hosted handoff

**Files:**
- Modify: `release/test_package_vapor_steam_provider_required.py` only if provider coverage is incomplete
- Modify: `.agents/workstreams/open/standalone-vapor-runtime.md`
- Modify: `docs/superpowers/specs/2026-12-12-local-vapor-candidate-design.md`

- [x] Verify package validation still requires `vapor-steam-provider` in both archives; inspect actual candidate contents.
- [x] Run the paired candidate once through Vapor's canonical per-workspace target paths under the explicitly selected root. Do not copy, redirect, or delete the existing `targets/path-reform` bootstrap target; it is debug-only and not compatible with the current per-workspace target/lock/snapshot contract. Preserve all outputs if compilation fails so a retry is incremental rather than clean.
- [x] Verify local candidate archive hashes. Anonymous draft-asset access remains untested because no draft was uploaded.
- [ ] Submit the candidate, dispatch the trusted validation workflow, and record its run URL and gate results; confirm no public release changes.
- [ ] If validation/signing/native gates succeed, issue the separate publish operation for the exact run artifact and record the published version and URLs; otherwise retain the candidate for a resumable retry.
- [ ] Keep any Platform Server local smoke/deployment in its own plan and run; do not make it a side effect of Client publication.
- [ ] Update the foreground workstream with changed paths, tests, candidate identity, and the smallest next action.

### Local paired candidate — 2026-12-12

- Committed the Linux-hosted Windows linker fix: request `kernel32` lowercase
  so LLVM-MinGW resolves its lowercase `libkernel32.a` on case-sensitive
  hosts. The old `Kernel32` spelling was the specific cross-link failure.
- Vapor release builds completed for Linux and Windows; the local-only
  `0.5.0-pre-alpha-0.1.8` paired candidate was created. Candidate ID:
  `2bd5f820b92a47795380ee4f3da7bf50e0905c065633264a6d4c4fff4b6dcdbc`.
- Archives on the selected HDD:
  `vapor-linux.tar.gz` SHA-256
  `ffffbba099f9a041f7c5481615bb1af16692e545671be1ae20a6d19af943abbd`;
  `vapor-windows.tar.gz` SHA-256
  `49f8b1a3a4faf418dd250b6573c484502ca5d9ba4efd6b09c16309ede7ca6c06`.
  Both archive integrity checks pass and both packages include their
  `vapor-steam-provider` executable. The extracted Linux CLI starts and prints
  help; the Windows CLI, Installer, and service are verified as x64 PE files.
- Focused Python release tests pass (50); the modified Rust file passes
  `rustfmt --check`. The source and recursive submodules are clean. The root
  repo is 11 commits ahead of `origin/dev`, and the nested Vapor repo is 3
  commits ahead; neither was pushed.
- No candidate draft, hosted validation/signing, public publication, active
  local install, or Platform Server deployment was performed. The Linux smoke
  extraction is isolated below the candidate directory on `/mnt/storage_alpha`.
- Next: resolve the design/implementation mismatch where `candidate --submit`
  still dispatches the combined workflow `publish` mode; split hosted
  validate/sign/native gates from explicit publish before submission. Then
  validate and install the exact signed candidate into a disposable local test
  root. Keep Platform Server build/deploy as its own lifecycle.
