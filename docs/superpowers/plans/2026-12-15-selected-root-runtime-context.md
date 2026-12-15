# Selected-root Runtime Context Implementation Plan

> **For agentic workers:** Execute this plan inline with focused test-first changes; preserve the active HDD Cargo target.

**Goal:** Remove home-based discovery from shared Vapor tools and distinguish the selected Vapor root from the active app release.

**Architecture:** `VAPOR_ROOT` identifies the explicitly selected, movable Vapor directory. `VAPOR_INSTALL_ROOT` identifies the active app release nested beneath that root. Launchers set both for child processes. Shared tools may resolve an app release only from explicit arguments, these runtime values, or the running tool's location; they must not consult user-home defaults, a home anchor, or machine-wide environment changes.

**Tech Stack:** Existing Rust shared-tool scripts, Linux shell launcher, Windows command launcher, Python release-contract tests.

**Spec:** `docs/superpowers/specs/2026-12-13-vapor-workbench-and-delivery-map.md`

## Global Constraints

- Require an explicitly selected root; never infer one from home, XDG, LocalAppData, or the system drive.
- Put Vapor-owned persistent state and ordinary temporary files beneath the selected root.
- Do not add a compatibility alias or write shell profiles, user PATH, registry, XDG, desktop integration, or home locator files.
- Reuse existing Cargo targets and profiles; do not move or duplicate the current HDD target.

## Review Focus

- An inherited `VAPOR_HOME` must not silently override the active root or release.
- A missing explicit root must fail with actionable instructions, even if `$HOME/Vapor` exists.
- A valid release launched through a root-local shim must still resolve both root and release.
- Post-install and pre-uninstall hooks must not write or delete machine-wide state.

### Task 1: Root-only discovery and runtime naming

**Files:** `resources/vapor/tools/_shared/vapor_tools/discovery_paths.rs`, `resources/vapor/tools/_shared/vapor_tools/entrypoints.rs`, `resources/vapor/tools/_shared/vapor_tools/source_workspace.rs`, their tool wrappers, and focused release contract tests.

- [x] Add failing contract cases proving user-home/default/anchor fallback is rejected and explicit app-root discovery remains valid.
- [x] Rename the active-release override/argument from `VAPOR_HOME` / `--vapor-home` to `VAPOR_INSTALL_ROOT` / `--app-root` in active shared-tool code and current docs.
- [x] Remove user-home candidate discovery, persistent anchor creation, and `setx`; make post-install report the selected root and make pre-uninstall perform no locator cleanup.
- [x] Run focused tool contract tests, script syntax checks, and `git diff --check`.

### Task 2: Launcher handoff and source-workspace contract

**Files:** Linux/Windows launcher templates, generated Superworkspace manifest, active launcher tests, architecture map, and workstream checkpoint.

- [x] Set `VAPOR_INSTALL_ROOT` and `VAPOR_ROOT` from the root-local launcher without consulting `VAPOR_HOME`.
- [x] Generate the app-root manifest reference with `VAPOR_INSTALL_ROOT` and update commands/docs to use `--app-root`.
- [x] Verify shared-tool resolution ignores inherited `VAPOR_HOME`; verify root and active release remain under the selected root.
- [x] Run focused tests, format/parser checks, shell syntax, and diff checks without publishing or creating a build profile.

## Verification boundary

- Passing checks: five selected-root runtime contract tests, 20 candidate-publication
  contract tests, all five repository SDK checks on existing debug targets, Rust
  formatting/parser checks for shared tool sources, Linux launcher shell syntax,
  Windows launcher CRLF preservation, and `git diff --check`.
- The Client was rebuilt and locally deployed through `vapor client deploy local`
  into the existing `0.5.0-pre-alpha-0.1.12` App Instance. The root-local launcher
  was installed at `/mnt/storage_alpha/Vapor/bin/vapor` and successfully resolved
  the release and task list with `VAPOR_ROOT`/`VAPOR_INSTALL_ROOT` unset and an
  unrelated temporary `HOME`.
- Hosted paired Linux/Windows release validation and Windows runtime execution
  remain outstanding; no public release was published.
