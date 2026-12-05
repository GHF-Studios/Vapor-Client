# Vapor Steamworks Provider Boundary Implementation Plan

**Design:** `docs/superpowers/specs/2026-12-05-vapor-steamworks-provider-boundary.md`
**Owner:** `standalone-vapor-runtime` workstream.

## Dependency order

1. Define a versioned, bounded protocol and serializable owned DTOs in the
   Steam-free `vapor_steam` facade. Add request/response round-trip, malformed
   input, and unsupported-version tests before implementing transport.
2. Move the current Steamworks implementation behind a new
   `vapor-steam-provider` executable. Keep `steamworks` and its build script
   dependency only in that executable/package. Implement one request per helper
   process; preserve callback polling, timeouts, and batching.
3. Implement the Steam-free facade transport. Resolve only the provider sibling
   in the active Vapor App Instance. Map process failures and provider errors
   to `Result` values; never panic the caller. For Workshop downloads, allocate
   a unique ID, let the provider copy callback-scoped Steam content to
   `<User Data>/cache/steam-workshop/<id>`, then consume and clean the exact
   Vapor-owned directory on success, error, or unwinding.
4. Update Client Application and Client Provider call sites to the facade while
   preserving existing public DTO/API behavior. Add coverage for cleanup on
   both callback success and failure.
5. Update workspace/product manifests, release assembly, standalone Installer
   validation, Client Service build metadata, and docs. Package
   `steam_api` beside `vapor-steam-provider`; remove it from parent executable
   link metadata. Keep it as a declared target runtime dependency of the helper.
6. Run focused and full checks with Vapor-managed commands and existing
   incremental outputs. Verify dependency tables for both native targets and
   startup without `steam_api`. Do not clean targets or trigger a long hosted
   CI build as an exploratory test.

## TDD checkpoints

- Protocol: unsupported version, invalid operation, oversized input/output,
  and serialization failures are covered before transport code.
- Provider lookup: missing sibling and non-executable provider return explicit
  errors and do not affect non-Steam commands.
- Download staging: parent rejects paths outside the expected root and removes
  the unique staging root even when a consumer returns an error.
- Packaging: manifest validation requires the provider and target sidecar;
  setup/bootstrap binaries remain usable without Steam API at startup.
- Runtime: Linux and Windows native validations are still required before any
  publication. Do not claim parity from cross-builds.

## Work rules

- Preserve existing dirty parent and submodule changes.
- Keep SteamCMD in the mandatory Developer tool set.
- Use Vapor-managed build/test/format operations only; preserve incremental
  outputs and do not clean.
- Do not move or delete existing Vapor state, and do not publish/deploy before
  native Linux and Windows gates pass.
