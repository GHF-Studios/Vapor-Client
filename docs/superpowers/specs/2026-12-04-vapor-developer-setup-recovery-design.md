# Vapor Developer Setup Recovery and Local Actions Runner Design

## Purpose

Make a Vapor Developer setup reproducible and recoverable on Linux and Windows,
except for uncommitted source edits. Setup, repair, managed dependencies,
workspace checkouts, and the optional GitHub Actions runner must be coordinated
through Vapor's existing lifecycle. GitHub Actions dispatches work and reports
results; Vapor performs the checkout, tool selection, validation, and build.

This continues the `standalone-vapor-runtime` workstream and incorporates the
local-build/runner work already present in the dirty checkout. It does not
replace the shared Cargo snapshot workstream or turn snapshots into a setup
requirement for Players.

## Owner decisions carried forward

- Preserve the established Linux developer layout. It is the reference setup,
  not a target to flatten into `~/Vapor/user-data`.
- Keep source workspaces and mutable managed runtime/build state in distinct,
  OS-appropriate roots. The current Linux source root is `~/Vapor/sources`; the
  active managed runtime/build tree is `~/.local/share/vapor`. The small
  `~/Vapor/user-data` tree contains unique state and must be inventoried and
  given an explicit owner before any migration or deletion.
- Windows must be reconciled to the same clear ownership model, but its final
  physical layout is not yet approved. The current code-derived target
  (`%USERPROFILE%\Vapor\sources` plus `%LOCALAPPDATA%\Vapor`) is provisional;
  the owner says the new Windows layout looks fragmented and needs comparison
  with the established Linux layout before it is treated as canonical. Do not
  move Windows files or announce Windows parity until its live installation
  has been inventoried. `%APPDATA%` remains suitable only for small settings
  that truly need roaming. Do not claim Windows parity from cross-compilation;
  native Windows install/repair/runner behavior needs a Windows runtime gate.
- Do not move or delete existing files as part of path-policy implementation.
  Make new installations resolve consistently; keep legacy roots discoverable
  and offer explicit migration/cleanup only after an ownership preview.
- A Developer setup should be reconstructible from pinned repository and
  submodule revisions, the selected role/capabilities, pinned tool providers,
  and non-secret settings. Uncommitted edits are intentionally outside the
  recovery guarantee. Credentials are reauthorized or restored through secure
  provider flows, never copied into a portable profile.
- The GitHub Actions runner is an optional Developer capability. Its payload,
  per-host registration, and authorization state are managed separately from
  source checkouts and Cargo outputs. Enabling it requires a ready Developer
  environment; removing it must not remove tools, sources, or build outputs.
- Normal repository operations use Vapor's Git interface backed by compatible
  system Git. Vapor manages Rust/Cargo, toolchains, and build interfaces. No raw
  Cargo/system Rust fallback, no sccache, and no new clean rebuild just to
  inspect state.
- At most one deliberate clean rebuild per OS and selected build profile may
  be used to seed/verify incremental outputs. Prefer existing incremental
  outputs and Vapor-managed checks; never clean a populated cache.

## Canonical ownership model

Vapor owns a *set of purpose-specific roots*, not one universal `user-data`
monolith. A single `VaporPathSet` (or equivalent resolver) is the source of
truth for application code, launchers, installers, scripts, setup status,
workspaces, and runner jobs.

### Linux reference mapping

| Purpose | Existing reference location | Owner |
|---|---|---|
| Superworkspace and source repos | `~/Vapor/`, repos under `~/Vapor/sources/` | Vapor workspace manager |
| Installed app releases, managed tools, Rust/Cargo homes, targets, generated outputs and build cache | `~/.local/share/vapor/` | Vapor runtime/developer environment |
| Linux service/config integrations | Use XDG config/state locations where required and record them in the setup profile; do not make a second Cargo/cache/output root | Respective Vapor subsystems |
| Existing small `~/Vapor/user-data/` | Preserve while assigning explicit owners to SSH/Studio state | Existing integrations |
| Steam Loo Cast depot | Steam owns; not a Vapor home or data root | Steam / game product |

The active Linux mapping is based on the current machine inventory. Source and
path-selection code must be reconciled so a fresh install and an existing
Developer setup resolve to the same roots. The small legacy tree must not be
silently treated as the replacement for the active 116 GiB tree.

### Windows mapping

- Sources and Superworkspace: `%USERPROFILE%\Vapor\sources`.
- Installed app/toolchain/build data: currently resolved under
  `%LOCALAPPDATA%\Vapor`, but this is a code-derived hypothesis pending live
  inspection and owner confirmation, not an approved canonical path.
- Roaming settings may use `%APPDATA%\Vapor` only for small user settings that
  should roam. Large caches, Cargo targets, toolchains, runner payloads, and
  build outputs do not belong in Roaming.
- All Windows paths must be short enough for the native toolchain and use one
  resolver; avoid nested repository names in target/cache paths.

The current Windows locations are code-derived hypotheses, not a settled
canonical layout. The user's Windows setup has not been inventoried in this
session, so retain existing files and wait for that inventory before changing
default roots or describing them as canonical.

## Recovery profile

Vapor should provide an inspectable, non-secret setup profile describing:

- Host OS/architecture and Vapor path-set schema version.
- Current role (Player or Developer) and enabled capabilities (including the
  optional local Actions runner and future provider-managed capabilities).
- Vapor product/release channel and pinned tool/provider versions.
- Superworkspace root identity plus every repository URL, exact commit, and
  recursive submodule commit.
- Non-secret setup preferences and environment/path overrides.
- Which caches/build outputs exist and where they live, as derived state that
  can be retained locally or repopulated; do not make it an activation gate.
- Per-host integrations that require reauthorization (for example GitHub
  Device Flow and runner registration), without exporting their secrets.

The current implementation is a local inspect/export inventory, not an import
or recovery executor. Its `regenerable_locally` derived-data flag means the
local provider can recreate that data on the same host; it is not evidence that
Cargo artifacts are portable between machines, that a full setup can be
reconstructed, or that all providers are currently ready. `app_instance_root`
names the active immutable App Instance, not the outer Superworkspace.

Recovery must be idempotent: inspect current state, report drift, and reconcile
only Vapor-owned components. Setup UI, CLI, standalone bootstrap, repair, and
Developer promotion must call the same application/service operations; there
must not be a second implementation hidden inside the installer.

## Runner lifecycle

The shared Actions bridge remains optional and repository-scoped; Developer
promotion does not silently register or enable it. It uses the same local Vapor
build/check task graph and managed Cargo output that a developer uses directly.
Per-host runner registration cannot be copied as portable setup state. Recovery
on another host installs/verifies the pinned runner payload, then requires
explicit authorization and registration. Repair must not strand a registered
runner while removing prerequisites; teardown must stop and unregister it or
clearly report when remote removal could not complete. Local disable/removal
must still work when the service, task, network, or authorization is absent.

Linux systemd user service and Windows logon task behavior are target-native
requirements. `local-build` is a per-dispatch choice, not a persistent override
or special tag; it must fail rather than silently fall back to hosted execution.
Target selection remains an independent `current` / `other` / `both` choice.
Cross-build output still needs native runtime/install acceptance on both OSes
before release publication.

## Acceptance criteria

1. One path resolver supplies all Vapor-owned root roles and is used by
   standalone install/repair, Player and Developer setup, launch wrappers,
   provider acquisition, workspace checkout, build/stage commands, logs, and
   runner output/work directories.
2. A non-destructive Linux inspection reports and explains the currently
   active roots, legacy roots, ownership, and expected recovery action without
   copying, moving, or deleting data.
3. New Linux setup and repair target the established Linux reference roots and
   do not create a duplicate `~/Vapor/user-data` toolchain/build tree.
4. Windows path resolution is covered by unit tests; native install, repeat
   install, repair, Developer setup, runner enable/disable/removal, and
   uninstall ownership behavior are validated on Windows before publication.
5. Linux native setup/repair and runner lifecycle receive equivalent validation.
6. Exported setup state reconstructs committed source/submodule revisions,
   roles, and pinned tool readiness without restoring uncommitted edits or
   disclosing secrets.
7. Runner recovery is explicit per host; the bridge remains optional and its
   removal preserves the Developer environment, sources, and Cargo outputs.
8. Existing authored changes and caches remain intact throughout. At most one
   clean build per OS/profile is run; no Cargo clean or full clean build is
   allowed merely to inspect the branch.

## Explicitly out of scope

- Migrating or deleting any existing Linux or Windows tree in this pass.
- Making the Actions runner permanently required for Developer workflows.
- Replacing Vapor's provider system with containers or system package-manager
  mutation.
- Implementing a new distributed compiler cache, sccache, or changing the
  shared signed Cargo snapshot design.
- Proving cross-machine Cargo artifact portability as part of setup recovery.
- macOS support.
