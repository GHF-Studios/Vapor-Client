# RustRover Ongoing Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Keep RustRover project/toolchain integration visible and synchronized throughout Vapor's Developer workflow.

**Architecture:** Reuse `vapor_core::ide` as the only settings reconciler. Surface its read-only status and repair through Vapor Installer CLI and GUI, and periodically check/reconcile while the Developer Installer GUI is open. Vapor's registered workspace topology remains the source of truth.

**Tech Stack:** Rust, Cargo workspace, Vapor Core, Vapor Installer CLI, eframe/egui Installer UI.

**Spec:** `docs/superpowers/specs/2026-12-06-rustrover-ongoing-integration-design.md`

## Global Constraints

- Keep `modules.xml` as the generic root IntelliJ module registration.
- Keep Cargo project attachments and managed toolchain settings in ignored, machine-specific `workspace.xml`.
- Do not change global RustRover settings, add a permanent daemon, or recursively attach arbitrary Cargo manifests.
- Vapor-registered source/workspace manifests remain authoritative for standalone Cargo workspaces.
- Preserve unrelated `.idea` settings and make reconciliation idempotent.
- Periodic IDE checks run only for Developer setups and do not overlap Installer operations.
- Do not claim Windows live behavior from Linux verification.

## Review Focus

- A Cargo package added within an attached workspace is handled by RustRover's Cargo reload. An independent workspace must first be added through Vapor's registered source/workspace lifecycle, whose existing hooks already reconcile IDE files.
- Player setup must not poll or change RustRover state; the shared sync API is a no-op unless a Developer setup has registered projects.
- A sync while RustRover is open reports whether generated files changed and a reload is needed.

---

### Task 1: Expose Core IDE health through the Installer

**Files:**
- Modify: `Vapor-Installer/crates/vapor_installer/src/lib.rs`
- Modify: `Vapor-Installer/crates/vapor_installer/src/script_bridge.rs`
- Test: `Vapor-Installer/crates/vapor_installer/src/lib.rs`

**Interfaces:**
- Consume `vapor_core::diagnose_managed_state_for(&VaporInstallation)` for read-only status.
- Add `RustRoverIntegrationStatus { applicable: bool, current: bool, cargo_project_count: usize, diagnostic: Option<String> }` and `RustRoverSyncReport { status: RustRoverIntegrationStatus, changed_files: Vec<PathBuf>, reload_required: bool }` in the Installer library.
- Add `rustrover_status_for_installation(&VaporInstallation) -> Result<RustRoverIntegrationStatus, String>` and `sync_rustrover_for_installation(&VaporInstallation) -> Result<RustRoverSyncReport, String>`.
- Sync uses `MaintenanceStatus.superworkspace_root` and `vapor_core::reconcile_existing_development_environment_for`, then re-diagnoses; it does not reinstall Developer tools.

- [x] Add focused tests for status rendering and current/pending sync states.
- [x] Implement the shared read-only status and narrow RustRover sync wrappers using Core's existing maintenance APIs.
- [x] Run focused Installer library tests.

### Task 2: Expose the integration in Installer CLI and status output

**Files:**
- Modify: `Vapor-Installer/crates/vapor_installer/src/lib.rs`
- Modify: `Vapor-Installer/crates/vapor_installer/src/cli.rs`
- Modify: `Vapor-Installer/crates/vapor_installer/src/script_bridge.rs`
- Test: `Vapor-Installer/crates/vapor_installer/src/cli.rs`

**Interfaces:**
- Consume `rustrover_status_for_installation` and `sync_rustrover_for_installation` from Task 1.
- Add read-only `vapor-installer ide status` and `vapor-installer ide sync`; keep `ide repair` and `ide patch-rustrover` as compatibility aliases.
- Include concise RustRover health and reload-needed state in the shared Developer setup status.

- [x] Add CLI help and missing-operation tests.
- [x] Implement `ide status` and `ide sync` while preserving `ide repair` and its compatibility alias.
- [x] Include RustRover health in shared Developer setup status output.
- [x] Run the focused Installer library tests.

### Task 3: Make RustRover visible and self-maintaining in Installer GUI

**Files:**
- Modify: `Vapor-Installer/crates/vapor_installer_ui/src/lib.rs`
- Test: `Vapor-Installer/crates/vapor_installer_ui/src/lib.rs`

**Interfaces:**
- Consume `rustrover_status_for_installation` and `sync_rustrover_for_installation` from Task 1.
- Add RustRover integration status and a sync action to the Developer panel.
- While the installed Developer setup screen is open, check every 15 seconds; reconcile owned settings on drift, avoid overlapping operations, and tell the user whether project reload is needed.

- [x] Add tests for 15-second periodic refresh and suppression of overlapping Installer operations.
- [x] Implement bounded background reconciliation in the visible Developer panel; Player mode is not polled.
- [x] Run the Installer UI test suite and compile the GUI test target.

### Task 4: Document the user-facing workflow and verify locally

**Files:**
- Modify: `docs/rustrover-setup.md`
- Modify: `docs/superpowers/specs/2026-12-06-rustrover-ongoing-integration-design.md` only if implementation evidence changes its assumptions.

- [x] Update user docs with automatic triggers, explicit status/sync, Cargo workspace membership behavior, and reload guidance.
- [x] Format and check only the modified Rust files.
- [x] Run Installer and GUI tests with Vapor's pinned Rust/Cargo 1.97.0 toolchain: 21 Installer tests and 9 GUI tests passed.
- [ ] Check the live RustRover project on Linux. Current `VAPOR_HOME` points at the older Steam app root without the standalone `Vapor-Home.toml` marker, and the installed app predates this source CLI; the new live command cannot inspect that legacy installation yet.
- [ ] Commit and push the Installer submodule and parent docs/pin changes to authorized `dev` branches; run CI. Windows live verification remains pending.

