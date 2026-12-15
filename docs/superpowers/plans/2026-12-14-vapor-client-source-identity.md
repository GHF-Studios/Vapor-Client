# Vapor Client Source Identity Plan

> **For agentic workers:** Execute inline from this plan; run the specified tests before each implementation step.

**Goal:** Make the Vapor-Client checkout resolve as `ghf-studios/vapor-client` and leave Loo Cast identity and depot policy in its separate checkout.

**Architecture:** Recognize the existing `Standalone-App.vapor.toml` as a role-specific root source marker in the shared manifest parser. Replace Client-only marker sniffing and docs generation with that marker, then remove the duplicated Loo Cast `App-Source.vapor.toml` and `App.vapor.toml` from the Client repository. Keep the Loo-Cast checkout unchanged.

**Tech Stack:** Rust/TOML identity parser, Vapor Client provider, existing Python release/docs checks.

**Spec:** `docs/superpowers/specs/2026-12-13-vapor-workbench-and-delivery-map.md`, Maps 2–3 and latest evidence.

## Global Constraints

- Vapor Client root identity is `ghf-studios/vapor-client`.
- Loo Cast remains its own source root and delivery lifecycle.
- Client standalone target declarations stay in `Vapor-Standalone.toml`; Cargo profile axes remain `debug`/`release`, runtime targets remain Linux/Windows.
- Do not add aliases or retain the duplicate Loo Cast manifests for compatibility.
- Do not edit the separate Loo-Cast checkout or create a Cargo target/profile.

## Review Focus

- Both Client markers present: `Standalone-App.vapor.toml` must identify Client; remove the conflicting Loo Cast source marker.
- Loo Cast source opened directly: its own `App-Source.vapor.toml` must keep its existing identity and depot semantics.
- Malformed standalone marker: fail with the normal role-specific identity error.
- Development/deploy discovery: Client root detection must still find the Client checkout when entered through any nested workspace.
- Docs bundle: publish Client standalone metadata, never the duplicate Loo Cast app/depot metadata.

---

### Task 1: Register standalone app as a source-root role

**Files:** `Vapor/crates/vapor_client_provider/src/manifest.rs`, `Vapor/crates/vapor_client_provider/src/workspace.rs`.

**Interfaces:** Recognized source marker filename `Standalone-App.vapor.toml`; identity comes from its `[root]` section and resolves through the existing `VaporEntity::Root` representation.

- [x] Add a test loading a Client source root with `Standalone-App.vapor.toml`, `Vapor-Standalone.toml`, and a `Vapor` submodule; assert ID `ghf-studios/vapor-client` and existing declared targets.
- [x] Run the focused provider test and verify it fails because the standalone marker is not recognized.
- [x] Add the standalone marker role to source-root candidates and root-marker candidates; parse `[root]` identity without treating it as an installed `App.vapor.toml`.
- [x] Run the focused provider test and verify it passes. Keep App-Source resolution unchanged for Loo Cast.

### Task 2: Replace Client-only App-Source marker checks

**Files:** `Vapor/crates/vapor_core/src/development.rs`, `Vapor/crates/vapor_client_provider/src/docs_publish.rs` and their tests.

**Interfaces:** Client root recognition uses `Standalone-App.vapor.toml`; docs expose `README.md`, `Standalone-App.vapor.toml`, and `Vapor-Standalone.toml`.

- [ ] Add failing tests for Client-root discovery and docs bundle identity using the standalone marker.
- [ ] Run focused tests and verify the current App-Source-only checks fail them.
- [ ] Switch only Client-specific sentinel and docs paths to the standalone marker; preserve generic App-Source handling for Loo Cast.
- [ ] Run focused tests and verify they pass.

### Task 3: Remove duplicate Loo Cast manifests from Client

**Files:** Client-root `App-Source.vapor.toml`, Client-root `App.vapor.toml`, `README.md`, the architecture map, this workstream.

**Interfaces:** Loo Cast's authoritative manifests remain under `sources/Loo-Cast`; Vapor-Client root uses `Standalone-App.vapor.toml` and `Vapor-Standalone.toml`.

- [ ] Confirm no remaining Client release/build operation requires the root Loo Cast manifests; add or update a regression test for standalone source loading and release-doc inputs.
- [ ] Remove the two duplicated Client-root Loo Cast manifests and update Client README wording to keep its app and delivery ownership separate.
- [ ] Run the full release Python suite, focused provider/core tests, formatting checks, and source-list verification using the existing canonical target only.
- [ ] Update the architecture/workstream checkpoints with the verified source identity and remaining hosted/Windows validation.
- [ ] Commit the Vapor submodule change, Client documentation/manifest removal, and the updated gitlink as separate reviewable commits.

## Verified checkpoint — 2026-12-14

- `SourceWorkspace::source_marker_at` was the remaining incomplete list: it
  omitted `Standalone-App.vapor.toml` despite the manifest parser already
  treating that file as a source-root marker. It now consumes the parser's
  canonical marker candidates instead of maintaining another filename list.
- The regression failed first with “no `Workspace.vapor.toml` exists in any
  ancestor”, then passed with the fix. Full `vapor_client_provider` plus
  `vapor_core` tests passed: 347 tests.
- Changed Rust files pass the pinned toolchain's direct `rustfmt --check`.
  The managed Cargo installation has no `cargo fmt` subcommand, so the
  installed `rustfmt` executable was invoked directly.
- `vapor client deploy local` completed under `/mnt/storage_alpha/Vapor`.
  The installed `vapor source list` now reports `ghf-studios/vapor-client` and
  `ghf-studios/loo-cast` as distinct source identities.
- The manifest taxonomy is a broader open design item in the workbench map;
  no manifest schema rename/consolidation is part of this checkpoint.
- The Vapor submodule change is committed locally as `a9fe3ca`; the Client
  source-identity checkpoint and manifest deletions are committed locally as
  `db4111f`. Both working trees are clean, but each `dev` branch still has
  earlier unpushed commits. Nothing was pushed or published.
