# Vapor Manifest Role Reform Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` and test-first changes. Preserve existing selected-root Cargo targets; do not retain filename aliases.

**Goal:** Give Vapor source identity, product identity, release policy, and installed-instance receipts separate, consistent manifest roles.

**Architecture:** `Source.vapor.toml` identifies the Vapor-Client source checkout; `Product.vapor.toml` is the single authority for the shipped Vapor product identity. `Standalone-Release.vapor.toml` references that product and owns release payload/bootstrap policy. Packaged standalone Vapor uses `Vapor-Instance.vapor.toml` as a versioned receipt; `App.vapor.toml` remains the app/depot-root manifest role. `Vapor-Home.toml` remains the installation marker but references the product rather than redeclaring its identity. Ordinary one-workspace repositories continue to use their `Workspace.vapor.toml` as their source/workspace identity; Loo-Cast Steam policy stays separate.

**Tech Stack:** Rust/TOML parsers in the Vapor submodule, Vapor-Client release task engine, Installer validation, Python release contracts, repository manifests and docs.

**Spec:** `docs/superpowers/specs/2026-12-13-vapor-workbench-and-delivery-map.md`, “Manifest ownership and names — target contract”.

## Global Constraints

- Declare each source, workspace, product, registry, and content identity once; lifecycle files use explicit references.
- Do not add compatibility filenames, identity fallbacks, or duplicate identity fields.
- Keep Client, Platform Server, Registry, and Loo-Cast ownership separate; do not combine release lifecycles.
- Preserve the selected Linux root and existing Cargo target; add no build profile or target dimension.
- Preserve `Workspace.vapor.toml`, typed content manifests, `Steam-Delivery.vapor.toml`, and OS-owned dependency boundaries.

## Review Focus

- A source repository without a Cargo workspace is still discoverable through `Source.vapor.toml`.
- A normal one-workspace repository remains discoverable without a redundant Source manifest.
- A package receipt references `ghf-studios/vapor` and carries the selected release version, never `ghf-studios/vapor-client`.
- App/depot `App.vapor.toml` files remain valid and are not parsed as Vapor runtime receipts.
- Renamed manifests are reflected in candidate preflight, hosted release packaging, documentation bundling, tests, and all current source checkouts; retired names fail closed.

---

### Task 1: Separate source and product identity roles

**Files:**
- Create: Client-root `Source.vapor.toml` and `Product.vapor.toml`.
- Modify: `Vapor/crates/vapor_client_provider/src/manifest.rs`, source discovery and focused tests.
- Keep: `Standalone-App.vapor.toml` only as a temporary release-packaging input until Task 2 replaces the package receipt generation; it is not a source marker or identity fallback.

**Interfaces:** `Source.vapor.toml` declares `[source] name`, `organization`, and `repository`; `Product.vapor.toml` declares `[product] name` and `organization`. Both infer IDs from those local declaration fields. The new source role is a root marker; the product role is identity-bearing but never a source-root marker.

- [x] Add failing parser/discovery tests for the new source role, product identity role, old filename rejection, and one-workspace discovery without `Source.vapor.toml`.
- [x] Run those focused tests and observe the expected failures.
- [x] Implement the two canonical identity roles and replace Client-only `Standalone-App` source discovery with `Source.vapor.toml`.
- [x] Run focused provider/core tests, scoped formatting, and diff checks.

### Task 2: Separate release policy and installed receipt

**Files:** Vapor standalone parsers, standalone package assembler, Installer validation, release packaging tests.

**Interfaces:** `Standalone-Release.vapor.toml` contains a product reference, ecosystem reference, registry endpoint, and payload target/directory policy. `Vapor-Instance.vapor.toml` contains a product reference and generated release version. `Vapor-Home.toml` references the product and carries only installation-root marker data.

- [ ] Add failing package and install-verification tests asserting the receipt references the Vapor product and has the candidate version, and rejecting source-identity or app/depot manifests as receipts.
- [ ] Generate the instance receipt from the typed product/release inputs; stop copying source identity into the standalone archive.
- [ ] Remove redundant Vapor product identity from release/home policy and consume the canonical Product declaration.
- [ ] Remove the temporary `Standalone-App.vapor.toml` package input and old `Vapor-Standalone.toml` filename in the same migration.
- [ ] Run package/core/Installer tests and focused formatting/diff checks on existing targets.

### Task 3: Migrate callers, manifests, and documentation together

**Files:** Client task/candidate/release code, hosted workflow contract tests, docs index/schema docs, Client and current first-party source manifests.

- [ ] Update every parser, source-discovery path, release task, candidate verifier, GUI manifest classifier, docs bundle, test fixture, and operation recipe to the canonical filenames and reference keys.
- [ ] Keep Loo-Cast `Workspace.vapor.toml` as its source/workspace identity and `Steam-Delivery.vapor.toml` as policy-only; keep Platform deployment inventory referenced to its workspace rather than redefining it.
- [ ] Remove retired standalone manifest names and fields in the same migration; add regressions that reject them.
- [ ] Run all affected Rust suites, Python release-contract tests, manifest/source inventories, scoped format checks, and `git diff --check`.

### Task 4: Local deployed smoke and checkpoint

- [ ] Rebuild and locally deploy through the existing root and debug targets only.
- [ ] Verify source listing distinguishes Vapor-Client and Loo-Cast; inspect the packaged Vapor instance receipt and run Installer validation against it.
- [ ] Update the architecture map and foreground workstream with exact changed files, commits, verification, and remaining hosted/native-platform gates.

