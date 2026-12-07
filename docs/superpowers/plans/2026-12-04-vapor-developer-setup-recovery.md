# Vapor Developer Setup Recovery Implementation Plan

**Design:** `docs/superpowers/specs/2026-12-04-vapor-developer-setup-recovery-design.md`
**Foreground owner:** existing `standalone-vapor-runtime` workstream.
**Branch/state:** continue in the existing dirty checkout; preserve every
authored/untracked change and do not create a duplicate clone/worktree.

## Current ownership update — 2026-12-05

This update supersedes earlier plan/checkpoint statements about acquiring,
building, or activating managed Git. Older dated checkpoint narratives remain
historical evidence, not current blockers or instructions.

- Git is a required Developer prerequisite supplied by the host OS. Vapor
  discovers compatible system Git (minimum 2.30.0) and gives package-manager
  guidance when unavailable; it never downloads, builds, activates, upgrades,
  or removes Git. The Steam desktop app remains unnecessary for Developer
  setup; SteamCMD remains a required Vapor-managed Developer tool.
- Old Linux Git source-build code, Windows MinGit acquisition, release payload
  production/serving, and their Git-only cache/runtime were removed. The old
  private Git path remains only in teardown cleanup for installations created
  by older Vapor versions. Existing Rust/Cargo targets and caches remain.
- Current Linux check: a Vapor-managed incremental build refreshed the staged
  standalone release. Its `provider git status` reports compatible `/usr/bin/git`
  2.56.0 ready, and setup inspection reports the managed Developer toolchain
  ready. The installed Steam entrypoint has not yet been replaced by this
  staged build. Do not recreate a managed Git directory or invoke raw Cargo.
- Windows inventory remains unavailable from this Linux session. The Windows
  NTFS volume is unmounted and inaccessible to the current process; no files
  were mounted, moved, or changed.

## Portable profile checkpoint — 2026-12-04

- Added `vapor setup export --portable` as a separate desired-state format;
  `setup inspect` and the existing local inventory export retain host-specific
  diagnostic paths. The portable profile records repository/submodule commit
  pins, relative source identities, managed-tool versions, and non-secret
  capability state while omitting absolute roots, local cache paths, and
  credentials. It explicitly marks Cargo outputs non-transferable and dirty
  source contents excluded.
- Incomplete or unsafe repository pins remain visible but make
  `sources_complete` false. Restore rejects incomplete or unsafe profiles
  before touching source paths.
- Vapor-managed Linux format and full Vapor workspace tests pass for Core;
  Vapor-CLI format and workspace tests pass (29 CLI tests). No clean build,
  data movement/deletion, runner registration, publish, or deploy occurred.
- Restore implementation now exists, but end-to-end restore remains
  unverified until the system-Git prerequisite and Developer tools reconcile
  successfully on a disposable target.

## Latest checkpoint — 2026-12-04

This checkpoint supersedes any broader completion language below where it
conflicts with verified current state.

- The existing goal and this plan remain active. No second checkout was
  created; every pre-existing root/submodule edit and `.idea/` remains intact.
- Preserve the proven Linux split: sources at `~/Vapor/sources`, managed
  releases/tools/targets/output/cache under XDG `~/.local/share/vapor`, and
  separate small `~/Vapor/user-data` state. No paths or caches were moved or
  deleted. The Windows LocalAppData mapping remains provisional pending a
  live inventory.
- Setup profile schema 3 keeps host-specific inventory separate from portable
  profile schema 1. Portable export recursively checks committed repo/submodule
  pins and marks missing/external roots incomplete. Restore now handles
  Developer profiles through Vapor's system-Git provider and shared
  role/RustRover setup;
  actual network restore and native Windows behavior remain unverified.
- CLI `role promote developer` now enters the same Installer setup operation
  as `dev-env install`: Player prerequisites run first, then Core reconciles
  and persists Developer only when ready. Added order and failure-short-circuit
  tests. GUI still establishes the user PATH/integration before invoking the
  shared Core Developer reconciler.
- Vapor-managed `fmt` and `test` for Vapor-Installer passed after the change;
  the setup and teardown ordering tests passed. Developer teardown now calls
  the installed Vapor CLI to disable the local Actions runner before removing
  Vapor-managed Rust/Cargo/toolchain paths. Git is host-owned and is never
  removed. It preserves the runner registration and
  payload for re-enable; if Actions state exists but the CLI is unavailable or
  shutdown fails, tool removal stops instead of leaving a live runner behind.
  No clean or release build ran. No runner was authorized/registered and
  nothing was published/deployed.
- RustRover integration is now included in the Developer setup lifecycle:
  setup reconciles Superworkspace project files after the managed toolchain is
  ready, and cloning into a Developer Superworkspace refreshes the same files.
  The old `ide patch-rustrover` entry is a compatibility alias to the Core
  reconciler. Added a one-time RustRover guide; global IDE preferences remain
  user-owned. Incremental Vapor-managed Installer tests pass with 15 Installer
  and 7 UI tests. Native Windows behavior remains unverified.
- `vapor setup restore --profile PATH [--super-workspace PATH]` now accepts
  validated Developer profiles, provisions Developer tools through Vapor,
  clones only missing roots through Vapor's system-Git provider at exact
  commits, initializes and
  verifies submodules, registers source state, then reconciles RustRover project
  files. Existing checkout paths are preserved without reset. Credentials and
  runner registration remain host-specific. Core and CLI test suites pass
  through Vapor. A successful end-to-end restore was not run on this
  installation; Windows-native restore remains unverified.
- Read-only reviews confirmed that the local workflow is Linux-only (Bash,
  Linux labels/paths); Windows runner payload/lifecycle code exists but lacks
  native validation and a Windows dispatch adapter. The restore contract is
  implemented but lacks an end-to-end run. Git is a host prerequisite
  discovered by Vapor; no Git payload, builder, or MinGit inventory is part of
  the current setup. Tracy readiness was also incomplete at this historical
  checkpoint.
- Independent big-picture review reaffirmed that the Windows `%LOCALAPPDATA%`
  root is provisional and may strand existing `%USERPROFILE%\Vapor` state if
  enabled without inventory; keep it unchanged until Windows is inventoried.
  The hosted workflow's native smoke jobs currently check only sidecar-free
  `--help` startup, not full setup/runtime parity.

**Next dependency order:** (1) resolve Tracy readiness through its existing
Vapor-owned provider; (2) make recovery-profile limitations explicit and
capture the actual Windows roots before changing defaults; (3) prove the Linux
runner install/enable/disable/remove lifecycle; (4) implement a native Windows
workflow adapter against that inventory; (5) execute native setup/runner gates
on Linux and Windows; (6) only then prepare a paired-platform candidate. Keep
existing incremental outputs. Windows inventory/native checks require the
user's Windows instance; until then do not claim parity or change its defaults.

## Explicit lifecycle acceptance — 2026-12-04

One sub-goal is to consolidate the currently split install/repair/role-change/
uninstall shenanigans into one coherent Vapor setup experience. The user should
not have to understand which subtool owns a particular step. GUI, CLI, bootstrap
installer, and runner controls must enter the same shared lifecycle services
and display the same canonical setup state. The visible flow must cover:

1. Install Vapor as a Player.
2. Repair the current role without losing authored source or unrelated data.
3. Promote to or demote from Developer, reconciling dependent tools and the
   optional local runner in dependency order.
4. Uninstall Vapor while clearly distinguishing removal of the app, removal of
   managed tools/state, and the explicitly requested total user-data wipe.

Current source routes Installer status, setup, repair, ordinary uninstall, and
explicit Developer-tool removal through the shared Core/Installer state model.
RustRover workspace setup is now part of Developer installation/repair and
source cloning, while global IDE preferences are documented rather than
rewritten. Continue reconciling remaining entrypoint differences against this
acceptance list; never make a status command repair implicitly. Native Windows
and complete fresh-install parity remain open.

## RustRover acceptance — 2026-12-04

- RustRover is installed and maintained separately from Vapor. Its global
  configuration contains user preferences and session state and is not edited
  by Vapor.
- Developer setup/repair configures each canonical Vapor Superworkspace's
  project-level Cargo project list, managed toolchain, Rust source path,
  `RUSTUP_HOME`, `CARGO_HOME`, VCS roots, and supported Vapor run configs.
- Cloning a source into an existing Developer Superworkspace refreshes these
  project settings automatically. Manual repair uses
  `vapor-installer ide repair [--super-workspace PATH]`.
- A short guide documents first-time global preferences, which project to open,
  and how to inspect the managed toolchain paths. Linux behavior is covered by
  source/tests; Windows parity is still an explicit native-validation item.

## Work rules

- First reconcile the plan with actual dirty implementation; do not overwrite
  unrelated work or assume uncommitted code is validated.
- Git access and repository operations go through Vapor's Git provider, which
  now resolves system Git. Rust/Cargo, builds, tests, and formatting go through
  Vapor's managed providers and command graph; no raw Cargo/system Rust fallback.
- Keep existing caches and incremental outputs. No clean commands.
- Do not move/delete user data during implementation. Path changes affect new
  resolution and discovery only until a separate reviewed migration exists.
- Do not authorize/register a GitHub runner or publish/deploy merely to make a
  local test pass. Candidate publication is allowed only after applicable
  native platform gates and the one-clean-build budget are satisfied.
- Work is one integrated lifecycle with explicit component ownership; UI and
  CLI are entrypoints into shared Installer/Core services.

## Dependency graph

```text
Inventory existing paths and dirty work
                 │
                 ▼
Canonical VaporPathSet + legacy discovery/diagnostics
                 │
        ┌────────┴────────┐
        ▼                 ▼
Unified setup/repair   Reproducible setup profile
        │                 │
        └────────┬────────┘
                 ▼
Runner lifecycle integrated as optional Developer capability
                 │
                 ▼
Native Linux + Windows acceptance and gated release candidate
```

## Phase 0 — Preserve state and establish a baseline

- [x] Record root and recursive submodule `HEAD`, branch, dirty files, and
  existing build output/cache roots. Do not stage or reset anything.
- [x] Reconcile the newly reviewed design with
  `docs/superpowers/plans/2026-12-04-local-build-platform-parity.md` and the
  workstream record. Keep the existing plan as a component plan; distinguish
  implemented source from unvalidated behavior.
- [x] Read-only architecture reviews completed for path authority, setup and
  recovery, repository inventory, runner lifecycle, and release validation.
- [x] Confirmed the historical root mismatch and recorded the current policy:
  Linux sources remain in `~/Vapor/sources`, managed data remains in
  `~/.local/share/vapor`, and the distinct small `~/Vapor/user-data` tree is
  preserved. Dirty source now implements those Linux and Windows resolver
  choices; native validation remains open.
- [x] Kept credentials opaque; recovery profiles exclude secret values.

**Exit:** current dirty implementation and verified behavior are explicitly
separated; no existing tree or cache has changed.

Baseline captured 2026-12-04:

- Client `codex/local-cargo-runner-and-storagebox-2026-12-03` at
  `da15d2ebd211120d9903026220b1db0874d10314`.
- Existing dirty submodules: Vapor `77b4811c`, Vapor-CLI `36c47b13`,
  Vapor-GUI `eae66a1c`, Vapor-Installer `fe14a114`, Vapor-Studio `5c8e6304`.
  Clean pinned submodules include Vapor-Examples `f0a1929b` and
  Vapor-Steam-Entrypoint `a7ae9679`.
- Root dirty/untracked work includes the standalone-runtime record, local-build
  workflow/docs, local parity design/plan, and unrelated `.idea/`; all are
  preserved. Each dirty implementation submodule remains uncommitted.
- Linux has approximately 51 GiB free. The active `~/.local/share/vapor` tree
  is approximately 116 GiB and must not be cleaned. The Windows installation
  cannot be inventoried in this Linux session.
- No clean operation has been run for this consolidation pass. Incremental
  Vapor-managed Linux `check`, `test`, and CLI `build` operations are now
  recorded below.

## Phase 1 — Canonical path authority

- [x] Add/extend one typed path resolver for source workspace, app releases,
  managed tools, Cargo/Rustup, targets/output/cache, configuration, logs/state,
  and optional integrations.
- [x] Set Linux defaults to the established `~/Vapor/sources` and active
  `~/.local/share/vapor` layout. Inventory `~/Vapor/user-data` as a distinct
  legacy/owned root; do not silently merge it or create a second managed tree.
- [x] Implement the current Windows resolver proposal and preserve explicit
  supported absolute overrides in source.
- [ ] Compare that proposal with the actual Windows Developer setup before
  calling it canonical. The owner says the new Windows layout looks
  fragmented; keep it provisional until the live Windows roots and existing
  Vapor-owned folders are inventoried. Do not move or delete files as part of
  this comparison. The default may currently resolve to `%LOCALAPPDATA%`, but
  implementation presence is not owner approval or native install proof.
- [x] Update standalone launchers, generated toolchain environments, Installer,
  Core, command wrappers, and runner/workflow paths to consume the same
  resolver rather than embedding defaults.
- [x] Add inexpensive resolver/unit coverage for Linux XDG defaults, Windows
  Local/Roaming paths, overrides, and path ownership boundaries.

Implementation and unit coverage are present in dirty source. The Vapor
workspace check and full test suite pass on Linux. Fresh-install and native
Windows behavior remains unverified. Review found one parity edge: the Rust
resolver accepts forward-slash Windows absolute overrides, while the Windows
launcher/activation scripts accepted only backslash drive paths or UNC paths.
All three CMD entrypoints now normalize forward slashes before the existing
absolute-path check; a Linux-runnable regression test covers the static
launcher and both generated activation templates.

**Exit:** Linux retains its established split; Windows has a confirmed owner
decision based on a real inventory. Both path sets are tested without moving
data.

Latest layout clarification: do not flatten the Linux layout into a single
`~/Vapor/user-data` tree. The established source root is `~/Vapor/sources`,
while the active managed app/tool/build root is `~/.local/share/vapor`; the
small `~/Vapor/user-data` directory contains separate state and is not a
catch-all. On Windows, the current `%LOCALAPPDATA%\Vapor` data root is a
provisional code default: inspect the actual Windows installation and compare
its physical folders with the Linux reference before changing or blessing any
default. No migration or file movement is authorized by this clarification.

Resolver naming issue from read-only review: `VAPOR_HOME` has been used for
both the outer source home and an active immutable app release in different
layers. Treat this as a separate compatibility cleanup: introduce explicit
source/superworkspace, app-instance, and managed-data concepts, then migrate
callers without silently changing existing roots.

## Phase 2 — One setup and repair reconciliation engine

- [x] Make Installer status use the canonical Core inventory in CLI and GUI;
  status stays read-only.
- [x] Route Player install, ordinary repair, and ordinary app uninstall through
  one Installer API used by both CLI and GUI.
- [x] Route Developer-tool removal through a clearly labeled, confirmed GUI
  action as well as the CLI; keep role demotion non-destructive by default.
- [ ] Route standalone bootstrap GUI/CLI, Player setup, Developer promotion,
  and installed Studio/CLI repair through this operation. Preserve thin
  entrypoints and remove duplicated setup behavior only where the shared call
  replaces it.
- [ ] Keep Player setup independent of Developer-only Git, compilers, Cargo
  snapshots, and the Actions runner.
- [x] Add non-destructive inventory and portable profile export for committed
  root/submodule pins, role/capability flags, provider versions, and non-secret
  state. Reauthorization/runner registration is represented as host-specific
  follow-up.
- [x] Implement validated profile restore into missing source paths at exact
  commits through Vapor's system-Git provider. Preserve existing source trees and dirty
  files; restore Developer tools and RustRover through shared setup/repair.
- [ ] Exercise a successful restore on a disposable target with compatible
  system Git available, then validate the restore path on native Windows.
- [ ] Verify ordinary repair preserves sources and build outputs; make
  uninstall/erase-all scope explicit and based on registered Vapor ownership.

**Exit:** the setup user sees one coherent install/status/repair/role-change/
uninstall experience with explicit destructive scope; the profile can recreate
committed setup state without copying uncommitted edits or secrets.

Current evidence: inventory and CLI `setup inspect` / `setup export` compile;
profile command parsing tests pass. Installer CLI and GUI now share the
canonical status formatter and the `prepare_player_installation`,
`repair_installation_for`, and `uninstall_installation_for` lifecycle API.
`repair_installation_for` prepares Player state before Core health repair and
stops on setup failure. Vapor-managed Installer tests passed after these
changes. `export` produces inventory for recovery and is not yet a setup
import/restore operation. Player-mode copy now explains that role demotion
keeps tools; the Installer GUI offers a confirmed Developer-tool removal which
uses the same teardown as CLI and refreshes role status. Standalone bootstrap
parity and end-to-end lifecycle validation remain open.

Entry-point audit makes the intended boundary concrete:

| Surface | Current responsibility | Reconciliation target |
|---|---|---|
| Downloaded `vapor-setup` | Acquires, verifies, activates, updates, repairs, and removes the Vapor Client app itself | Keep as the standalone Client bootstrap; do not make it a second toolchain manager |
| Installed `vapor-installer` GUI | Player setup, broad repair, and role controls | Thin UI over the same Core setup/repair/role operations used by CLI |
| Installed `vapor-installer` CLI | `install`, `dev-env install/uninstall`, role promotion/demotion, and toolchain setup | Make scope explicit and route through shared Core lifecycle; Player setup remains independent of Developer tools |
| Vapor shell | Source/build workflows and setup inspect/export | Keep recovery export read-only and use shared provider readiness |
| `vapor actions` CLI | Optional local runner authorization/install/enable/disable/remove | Show the optional capability in setup status/UI; runner registration is never required for Developer readiness |

Read-only review found GUI and CLI role changes currently use different
service layers. The GUI role readiness summary also omits Git and SteamCMD,
although Core requires them for a ready Developer setup. `role demote player`
retains Developer tools, while `dev-env uninstall` removes them; preserve this
distinction but label both operations so users can predict whether tools are
kept. Do not combine standalone app acquisition with Developer tool setup.

## Phase 3 — Integrate the optional local Actions runner

- [x] Reconcile dirty runner implementation with the reviewed lifecycle; keep
  official payload pins/checksums and guarded extraction/activation.
- [x] Require Developer readiness before enable/register; make registration
  and enable separate, observable states.
- [ ] Integrate disable/remove with Developer repair/teardown so an enabled
  runner cannot accept work with removed prerequisites. Preserve sources,
  Cargo outputs, and other Developer tools when removing the bridge.
- [x] Make local status and disable/removal succeed when the runner task/service
  is absent, GitHub is unreachable, or authorization has expired; report remote
  deregistration failures separately from local teardown.
- [ ] Resolve checkout and artifact/output roots through the path resolver;
  remove hard-coded `~/Vapor/user-data` assumptions. Support Linux and Windows
  local dispatch. Preserve current/other/both target choice and fail closed
  when the selected execution platform is unavailable.
- [ ] Reconcile workflow/docs to ensure GitHub Actions only signals, schedules,
  and reports; the build path stays inside Vapor and reuses an existing
  Developer install without per-job bootstrap.
- [ ] Do not register an actual machine until local lifecycle checks pass and
  the owner explicitly requests/authorizes the per-host enrollment.

**Exit:** optional runner can be independently installed, enabled, disabled,
recovered, and removed on both OSes with Vapor-managed operations.

## Phase 4 — Validation and candidate handoff

- [x] Run incremental Vapor-managed path/provider/runner and setup-profile CLI
  checks and tests; serialize builds to protect the shared target cache.
- [ ] Keep the one-clean-build-per-OS/profile budget. Reuse existing Linux
  incremental state; a clean build requires a documented reason and remaining
  budget. Treat Windows separately and do not duplicate a clean profile run.
- [ ] Run native Linux setup/repair/Developer/runner checks; run equivalent
  native Windows checks on the user's Windows system or a native runner.
- [ ] Validate both release payloads on their own OS before signing or
  publication. Cross-compilation is build evidence only.
- [ ] Produce a candidate release only when native gates pass; otherwise hand
  over exact Windows-only manual checks while preserving a reviewable Linux
  result and code changes.
- [ ] Update Client issue #3 and Vapor issue #4 only with evidence for their
  respective Player release and Developer bootstrap ownership. Keep snapshot
  issues #12/#13/Platform #3 separate and do not claim their work is complete.

**Exit:** the user can inspect a recoverable Linux and Windows setup model,
understand any platform-specific remaining test, and install one candidate
that meets parity gates without repeated clean CI builds.

## 2026-12-04 managed Linux validation checkpoint

- Vapor `fmt --project vapor` passed; `check --project vapor` passed; the full
  Vapor workspace test pass passed after two runner regressions were fixed.
  The failures were an unloaded-systemd-unit message not recognized when the
  service name appeared between “unit” and “not loaded,” and Windows drive
  paths not rejected by Linux `Path` parsing during ZIP validation.
- Vapor-CLI formatting passed. Its first check correctly refused a stale
  lockfile; `resolve-lockfile` updated the lockfile through Vapor-managed,
  offline Cargo, after which check, tests, and an incremental development build
  passed. The CLI profile inspect/export parser tests passed.
- No `clean` operation ran. No release was built or published. The installed
  `.1.1` environment cannot exercise the new CLI path in a fresh installation;
  native Windows tests and full repair/runner teardown remain outstanding.
- Independent review found that Developer teardown does not yet disable an
  enabled runner, Windows local-build dispatch is absent, Linux runner
  autostart may depend on an interactive session, and Windows absolute-path
  override validation differs between Rust and generated CMD scripts. Track
  these explicitly before claiming lifecycle or cross-platform parity.
- Disk has 50 GiB free after managed checks/tests; all prior targets, caches,
  output trees, user data, and authored changes remain in place.

- Windows override parity follow-up: a test was added first and failed because
  `vapor-launch.cmd` lacked forward-slash normalization. The launcher and the
  generated Core and SDK activation scripts now normalize `/` to `\` before
  applying their existing absolute-path guard. The complete Vapor workspace
  test pass is green, including the regression contract test; formatting is
  green. This proves script-source consistency on Linux, not native CMD
  execution. The Linux runner still has approximately 49 GiB free; no cache or
  target directory was deleted and no clean build was run.

## Parallel implementation boundaries

The path resolver, recovery profile/inventory, and runner hardening are separate
file claims within this one workstream. They must not edit each other's owned
files. Only the integrator runs builds/tests, serially, through Vapor so the
existing Cargo target cache is not contended. Subagent reviews are read-only;
all changes remain in the existing dirty checkout and its existing submodules.

## Historical checkpoints — superseded by the current ownership update

## Latest recovery checkpoint — 2026-12-04

- The recovery inventory now reports the Rust analyzer, both Rust target
  libraries, and both matching Vapor-managed linkers with provider-relative
  paths. This closes a review finding where a target could appear ready while
  its linker was missing. The existing Rust toolchain inventory already
  reports the pinned compiler.
- Vapor Installer `dev-env status` on Linux reported Git missing, Linux GNU
  linker missing, and Tracy profiler/analysis missing. Running the supported
  Vapor Installer `toolchain install` repaired the Linux linker; a second
  status read confirms both GNU target/linker pairs and the pinned Rust
  toolchain are ready. No Cargo build cache was cleared or rebuilt.
- Developer setup remains blocked on a distributable signed Git payload and
  the two Tracy components. The current stable release manifest has no
  `managed_git` payload. The Linux native Git builder explicitly marks its
  candidate non-distributable pending source/component attribution and
  redistribution evidence; Windows MinGit is inventory-only, with no
  activation path or native runtime proof. Do not satisfy this requirement
  with ambient system Git or an unverified candidate.

## Verification and inventory checkpoint — 2026-12-04, later

- The shared Developer role transition is implemented in Core and Installer:
  setup reconciles and verifies all declared Developer capabilities before
  persisting Developer; teardown demotes to Player before removing managed
  tools. The strict one-way role-promotion API remains unchanged.
- The first Installer workspace test found a compile error in the shared
  post-install anchor report after the anchor resolver became optional. The
  writer now returns the resolved anchor path, and the Vapor-managed
  `vapor-installer` workspace test completed successfully (13 tests passed).
- The Vapor workspace initially exposed two tests that inherited the machine's
  real Developer role through `VAPOR_USER_DATA_ROOT`. Production-service test
  spawning can now set an isolated User Data root, and Core role unit tests use
  an isolated test-only root. The subsequent Vapor-managed workspace test
  passed. The earlier failed test runs are superseded; no clean profile build
  was run.
- The live Linux layout remains intentionally split: sources under
  `~/Vapor/sources`, main managed tools/builds/state under the XDG Vapor data
  root, and the small `~/Vapor/user-data` tree retained separately for its
  existing SSH/Studio state. Nothing was moved or deleted.
- No Windows filesystem is mounted in this Linux session. Historical notes
  about `%USERPROFILE%`, `%LOCALAPPDATA%`, and `%APPDATA%` are from uncertain
  old machine state and are not accepted as current evidence. The Windows
  resolver remains provisional until a live, secret-free Windows setup export
  and storage inventory are reviewed.
- The local Actions runner lifecycle is installed in source, but the workflow
  currently routes local builds only to Linux labels and Linux shell steps.
  Windows runner registration alone therefore does not make the workflow
  usable on Windows. The workflow needs host-OS-aware dispatch while preserving
  its independent `current` / `other` / `both` build-target selector.
- Current remaining blockers: licensed/distributable Git payloads for both
  host OSes; complete Tracy acquisition; native Windows setup/runtime proof;
  Windows local-runner workflow support; runner teardown integration; and
  both-platform acceptance before any release publication.

## Shared setup lifecycle checkpoint — 2026-12-04, latest

- Application-level Developer promotion now selects the idempotent Core ensure
  operation, with or without a progress context. The strict lower-level
  `promote_role` API remains available for callers that explicitly require a
  one-way transition.
- The Installer's “Repair Developer setup” button now reuses the same
  application Developer promotion operation instead of repairing only generic
  managed state. Re-running it for an already-Developer install reconciles the
  complete capability set.
- Developer readiness now includes Vapor-managed Git and SteamCMD in the
  protocol snapshot and Installer display. Older snapshots deserialize with
  those new fields false, so they cannot falsely claim full readiness.
- Added coverage for Git/SteamCMD readiness and old snapshot compatibility;
  Vapor workspace tests passed after the change. Installer workspace tests
  passed, including the shared repair-path code. Formatting passed through
  Vapor. Builds used existing incremental targets; no clean build was run.
- A read-only audit confirms current Actions local-build workflow remains
  Linux-only despite the runner payload supporting both Linux and Windows.
  Supporting Windows requires a host-OS selector plus Windows-native source
  acquisition and task orchestration; changing `runs-on` alone is not enough.
  The current workflow hard-codes Bash, XDG paths, Linux executable names,
  and Linux-relative target choices. No runner registration or release was
  performed.
- Windows inventory command compatibility: the source-tree
  `vapor setup inspect/export` addition is not in the currently committed or
  proven installed release. Do not instruct the owner to run it from their
  installed Windows client yet. After that CLI is shipped, export is a
  secret-free known-roots/repository/tool readiness profile, not a byte-for-
  byte restore and not an arbitrary filesystem scan. Existing `metadata`
  and `cleanup list` are only partial inventories.
- Remaining dependency order: (1) resolve signed/licensed Git provisioning
  for Linux and Windows and finish Tracy acquisition; (2) make Developer
  environment inventory and role repair converge across Installer, GUI, and
  CLI; (3) add cross-host-aware local runner orchestration and lifecycle
  teardown without splitting the task graph; (4) collect a live Windows setup
  inventory and validate native Windows; (5) require matching Linux/Windows
  gates before any publication. Preserve the current Linux roots and caches.

## Installer role-transition checkpoint — 2026-12-04

- A read-only lifecycle review found a concrete split: `dev-env install`
  prepares Player prerequisites and reconciles `DeveloperEnvironment`, but it
  does not persist the Developer role. Conversely, `dev-env uninstall`
  deletes Developer-managed tools and its legacy receipt without demoting the
  persisted Developer role. This can leave role/readiness inconsistent in
  both directions.
- Preserve the explicit `role promote developer` transition semantics. Add a
  shared, idempotent Core ensure-Developer operation for setup/repair: reconcile
  the entire Developer capability set, verify readiness, then persist the
  role. Re-running it must repair an existing Developer installation. A
  reconciliation failure must not promote a Player installation.
- `dev-env uninstall` should demote Developer to Player before tool deletion
  starts, so partial teardown never leaves a persisted role that promises the
  deleted capabilities. It must preserve sources and Cargo build targets; its
  existing tool removal scope remains explicit. Keep the legacy receipt out of
  the role/readiness authority.
- At the time this checkpoint was first written, no code had changed for this
  role transition. That statement is superseded by the implementation update
  below. The current managed Developer setup is incomplete
  (Git and Tracy missing), the installed `.1.1` shell cannot parse the current
  `developer` role state, and the source-built shell refuses task-graph work
  until the complete Developer set is ready. Therefore the source test/build
  path is presently blocked under the no-raw-Cargo rule. Do not claim tests for
  the latest setup-profile linker inventory edits; they remain unverified.
- Dependency order remains: (1) establish a Vapor-owned Git payload with
  acceptable attribution/redistribution and platform activation, plus make
  Tracy acquisition reachable; (2) restore the supported managed test/build
  entrypoint without cleaning its target cache; (3) implement and test the
  idempotent role lifecycle; (4) connect optional runner disable/teardown;
  (5) obtain native Windows checks; (6) gate any candidate on Linux and Windows
  parity. No clean build, data move/removal, release, or publication occurred.
- The installed stable `.1.1` shell cannot read the current `developer` role
  value because that shell predates the role schema. The source-built shell
  recognizes the role but refuses the Developer command graph while Git/Tracy
  are incomplete. This prevented Vapor-managed formatting/testing during this
  checkpoint. Do not rewrite the user's role state to accommodate an older
  shell. The profile code and its new linker/path assertions have not yet been
  verified by the managed test graph.
- No Windows-native action was run; no raw Git/Cargo operation was used to
  fetch source or build/test. No clean build, data move/removal, release, or
  publish occurred. The existing 47 GiB Cargo build cache remains untouched.
- Remaining dependency order: finish/choose a distributable managed Git
  realization for both OSes; complete Git and Tracy readiness so the Vapor
  command graph can run; fix `dev-env install` to persist the Developer role
  and make teardown demote it consistently; integrate runner stop before
  Developer teardown/full erase; then validate natively on Linux and Windows.

## Continuity checkpoint — 2026-12-04, latest

- The owner reaffirmed the current Linux layout as the reference: keep
  `~/Vapor/sources`, XDG-managed Vapor apps/tools/builds, and the separate small
  `~/Vapor/user-data` tree. Do not flatten these roots or move data. The
  Windows `%LOCALAPPDATA%` proposal remains unapproved until a live inventory.
- A live read-only `vapor source list` showed two registered roots resolving
  to the same `ghf-studios/loo-cast` identity (`~/Vapor/sources/Loo-Cast` and
  `~/Vapor/sources/Vapor-Client`). `source open loo-cast` previously chose the
  first match silently. Resolution now reports all matching paths and asks
  for `source open PATH`; focused Vapor-managed CLI tests cover unique and
  ambiguous names. No source registration was removed.
- Fixed a hosted-workflow startup defect: its disk report targeted
  `$HOME/Vapor` before that path existed. It now reports `$HOME` and the
  already-created Vapor data root.
- Workflow review also found unresolved blockers: local-build clones into a
  separate `.github-actions` checkout, so reuse of the normal checkout's Cargo
  fingerprints is unproven; private recursive submodules may not be readable
  with the repo-scoped `GITHUB_TOKEN`; and local dispatch still supports Linux
  only. Do not dispatch a long build until source-path/cache reuse and token
  access are settled.
- Setup-profile design now reflects only current Player/Developer roles and
  explicitly says the export is an observed local inventory, not import or
  restore. Profile schema 3 calls the active release root `app_instance_root`
  and the derived-data flag `regenerable_locally`; that flag does not prove
  portable cache reuse or full setup recovery.
- Vapor-managed `fmt` and `test --project vapor-cli` passed; the focused CLI
  suite reports 28 passed. One expected red run before implementation failed
  to compile because the ambiguity helper did not yet exist. No clean, release,
  runner registration, cache deletion, source movement, publication, or deploy
  occurred.
- The source-built debug CLI works under the managed toolchain, but the
  installed stable `.1.1` CLI predates `vapor actions`. Read-only status through
  the source-built shell reports `NotInstalled` and `not authorized`. The
  Vapor Actions Bridge Device Flow is now pending owner confirmation; no
  runner payload download or registration has occurred yet.

## Continuity checkpoint — 2026-12-04, Installer/RustRover lifecycle

- RustRover is now part of Developer setup: the Installer reconciles the
  canonical Superworkspace's project-level settings after the Vapor-managed
  toolchain is ready; source clones refresh those settings; `ide repair` and
  its compatibility alias share Core's reconciler. `docs/rustrover-setup.md`
  documents the one-time global configuration and managed toolchain paths.
- Ordinary Installer uninstall now checks for `integrations/github-actions/runner.json`
  and stops a registered local Actions runner through the installed Vapor CLI
  before Core removes the runtime. Runner stop failure cancels uninstall; an
  authorization-only or runner-payload-only directory does not trigger a stop.
  The uninstall preserves runner registration/payload and all other User Data.
- Vapor-managed `fmt`, `test --project vapor-installer` (18 Installer, 7 UI),
  and incremental `build --project vapor-installer` passed. The new ordering
  and stop-failure tests were observed failing before the implementation and
  passing afterward. No clean build ran and no user data was changed.
- Remaining main gates: portable setup restore rather than export-only
  inventory; live Windows setup inventory and runner/task parity; cross-host
  workflow implementation; and full Windows+Linux release validation. No
  runner was registered, no release was published, and nothing was deployed.
- The Core inventory now queries Windows Task Scheduler read-only for the
  `Vapor Actions Runner` task, distinguishing present, absent, and query
  unavailable. Vapor-managed Linux Core tests and build pass. This is source
  coverage only; native Windows Task Scheduler behavior remains unverified.
