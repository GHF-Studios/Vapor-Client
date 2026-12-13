# Canonical Superworkspace Repair Implementation Plan

> **For agentic workers:** Follow the checked tasks in order. Preserve existing source and Cargo state.

**Goal:** Reconcile stale Superworkspace registration with the explicitly selected Vapor root through a preview/apply operation shared by setup, CLI, and GUI.

**Architecture:** Core computes and applies the canonical-root registration repair. CLI `source repair` previews by default and applies only with `--write`; the existing GUI initialize action uses the same Core operation. Service startup detects and reports stale registration without changing it.

**Tech Stack:** Rust, existing Vapor Core and CLI crates, existing Cargo target `/mnt/storage_alpha/Vapor/targets/path-reform`.

**Spec:** `docs/superpowers/specs/2026-12-11-explicit-vapor-root-design.md`

## Global Constraints

- The selected Vapor root owns the canonical Superworkspace and managed `sources/` tree.
- Root migration is explicit; preview does not write.
- Repointing preserves all known and active source registrations and never moves or deletes checkouts.
- External opened projects remain user-owned.
- Reuse the existing HDD target; create no target/profile and do no clean build.

## Review Focus

- Stale external Superworkspace path: preview shows old and selected paths; apply repoints only the Superworkspace field.
- Already-canonical state: repeated apply is a no-op.
- External known source and active source: both survive the repair unchanged.
- Startup with stale registration: reports repair need without writing state.
- Missing or invalid selected-root Superworkspace: operation fails without changing registration.

---

### Task 1: Core repair report and tests

**Files:** `Vapor/crates/vapor_core/src/source.rs`, `Vapor/crates/vapor_core/src/lib.rs`

- [x] Add a test proving preview leaves persisted state unchanged, apply sets `superworkspace` to the selected root, preserves `active`/`known`, and repeated apply reports no write.
- [x] Run the focused Core test and observe it fail for the missing operation.
- [x] Add `repair_canonical_superworkspace(installation, write_changes)` and a report containing current path, selected-root path, `needs_repair`, and `written`. Validate the selected-root Superworkspace before any write.
- [x] Rerun the focused test and pass it.

### Task 2: Explicit setup/GUI behavior

**Files:** `Vapor/crates/vapor_core/src/install.rs`, `Vapor/crates/vapor_client_service/src/session.rs`

- [x] Make explicit install and `InitializeSuperworkspace` apply the Core repair to the selected root.
- [x] Change service startup to inspect and report mismatch without applying the repair.
- [x] Run the existing service test suite after the startup change; the Core preview regression proves preview does not mutate registration.

### Task 3: CLI repair surface

**Files:** `Vapor-CLI/crates/vapor_cli/src/command/source_commands.rs`

- [x] Make `source repair` report the current and selected-root Superworkspace paths in preview mode.
- [x] Make `source repair --write` apply the same Core operation and report the repoint.
- [x] Keep source-metadata repair limited to workspace roots.

### Task 4: Verification and live state

- [x] Run Core (331/331), CLI (157/157), and service (95/95) tests; format only changed Rust files and run `git diff --check`, all using the existing HDD target.
- [x] Run live `source repair` preview, then `source repair --write`, then `source status`; verify the root pointer changed and active/known source state stayed intact.
- [x] Locally deploy the tested Client changes; do not publish or create a release.
- [x] Update the active workstream with exact results and remaining gaps.
