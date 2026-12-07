# Vapor Steamworks Provider Boundary

## Decision

Steam must not be a startup dependency for Vapor's standalone CLI, Client
Service, Installer, or ordinary local setup/build workflows. SteamCMD remains a
required, Vapor-managed Developer tool. Workshop and other Steamworks-backed
features remain supported and are invoked on demand through a separate
Vapor-managed provider executable.

## Proposed shape

- `vapor_steam` becomes a Steam-free client facade. Its public operations keep
  their current call-site semantics and invoke the sibling
  `vapor-steam-provider` process only when a Steamworks operation is requested.
- A new provider executable owns the `steamworks` dependency and the
  `steam_api` runtime library. Its manifest, installation, and version are
  controlled by Vapor like other managed runtime artifacts.
- The provider uses a bounded, versioned JSON request/response protocol over
  stdin/stdout. Diagnostics go to stderr. Unknown protocol versions and
  malformed requests fail closed.
- Workshop downloads are copied from Steam's callback-scoped folders into a
  unique, Vapor-owned staging directory below the canonical User Data root
  before the provider exits. The caller consumes only that copy, after which
  Vapor removes the exact staging directory. No Steam-owned path escapes the
  helper process.
- Non-download requests return owned DTO values. The Steam API is initialized
  only for a provider operation; missing Steam session/authority is reported
  as an operation error, not a Vapor startup error.
- Release packaging places `steam_api` next to the provider executable, not
  next to `vapor` or `vapor-client-service`. Developer readiness continues to
  provision SteamCMD independently.

## Required behavior

1. `vapor --help`, setup inspection, install/repair entrypoints, and
   `vapor-client-service` start when the Steamworks runtime sidecar is absent.
2. The CLI and service binaries have no dynamic dependency on `steam_api`.
3. A Steam-backed operation launches the managed provider and reports a clear
   missing-provider, missing-runtime, or Steam-session error without crashing
   the parent process.
4. Workshop search, subscriptions, subscription changes, item deletion, and
   download/import retain existing results and behavior.
5. Downloaded files are staged only under Vapor User Data, are path-contained,
   and are cleaned after callback completion or failure.
6. Release manifests and packaging identify the provider executable and its
   runtime sidecar as a matched target-specific set.
7. Windows and Linux package layout and request behavior remain equivalent.

## Validation

- Add unit tests for protocol versioning, bounded input/output, error mapping,
  provider lookup, and Vapor-owned download staging cleanup.
- Run affected suites and full workspace checks through Vapor-managed commands
  with existing incremental outputs. Do not run `cargo clean` or a clean build.
- Inspect target binary dynamic dependencies with platform-native tooling. The
  two parent executables must not list Steam API as a needed library; only the
  provider executable may list it.
- Run a no-Steam startup smoke for CLI and Client Service. Steam-backed runtime
  behavior is validated separately on an installed target where Steam is
  available.
- Do not publish until both native Linux and Windows install/startup gates
  pass. Cross-compilation alone is not a native runtime gate.

## Out of scope

- Removing SteamCMD from Developer setup.
- Removing Workshop or Steam publishing support.
- Reworking credentials/session acquisition for Steam.
- Changing Steam library, Workshop content, or Loo Cast depot ownership.
- Moving or deleting existing Vapor state.
