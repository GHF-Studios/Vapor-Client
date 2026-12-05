# Vapor Build Execution and Target Selection Plan

## Goal

Keep one fixed Vapor-managed build task graph while making execution location
and OS target independent, explicit choices. Allow Linux-to-Windows and
Windows-to-Linux cross-builds. Require native Linux and Windows runtime
acceptance before any release publication.

## Design contract

- Execution selector: `github-hosted` by default, or explicit `local-build`.
- Target selector: `current`, `other`, or `both`, relative to the selected
  runner's OS; Linux and Windows only.
- Stable release always builds both target payloads and runs both native
  runtime/install gates before signing or publication.
- Native checks use a matching OS host, a full target-OS VM, or a native hosted
  runner. A same-kernel container does not count as cross-OS runtime proof.
- All source acquisition and pinned recursive submodule updates use Vapor's Git
  interface backed by compatible system Git; Cargo builds use Vapor-managed
  Cargo.
- Local persistent Cargo outputs stay under canonical Vapor User Data.
- Developer setup provisions the Vapor toolchain once. Direct local builds use
  that same setup without GitHub Actions; a GitHub self-hosted runner is an
  optional dispatch bridge managed by Vapor and must reuse the existing tools
  and Cargo target data. Removing the bridge must not remove Developer tools,
  sources, or Cargo output.
- GitHub Actions provides dispatch and result signaling. Vapor owns source
  checkout, dependency management, validation and builds. The runner is only a
  small listener process that hands the requested task to the existing
  Vapor-managed commands.
- No unique per-run tags, sccache, remote compiler caching, or changes to the
  shared signed Cargo snapshot design.

## Current checkout state

This section records the pre-implementation baseline. The source checkpoint
below supersedes only runner payload/lifecycle availability; registration and
native-host validation remain outstanding.

- Continue in the existing feature-branch checkout; do not make a duplicate
  tree.
- Preserve unrelated `.idea/` content.
- The local workflow/docs are existing untracked authored work and must be
  reconciled into the implementation.
- No self-hosted GitHub Actions runner is registered. The local execution
  option requires the Vapor-managed runner lifecycle to enable the bridge and
  keep it online; it must not make developers separately install another
  toolchain or manually clean up Cargo state.
- A private GitHub App named `Vapor Actions Bridge` has been created and
  installed only on `GHF-Studios/Vapor-Client`. It has Device Flow, no active
  webhook, and only the mandatory Metadata read plus repository Administration
  write. No App private key was generated or stored. User Device Flow
  authorization and runner registration remain pending.

## Tasks

### 1. Persist the clarified architecture

- [x] Update the foreground standalone-runtime workstream with the two-axis
  execution/target model and release gates.
- [x] Replace the per-scenario tag instructions with workflow-dispatch
  instructions for execution mode, target OS, and optional exact source SHA.
- [x] Keep local Cargo target data in canonical Vapor User Data.

### 2. Unify execution selection without duplicating task semantics

- [x] Make ordinary hosted execution the workflow default and local execution
  an explicit per-run override.
- [x] Remove `local-build-*` tag triggering.
- [x] Make target selection independent of runner placement and map current,
  other, and both to the existing Vapor root build/stage target interface.
- [x] Ensure a local selection cannot silently fall back to hosted execution.
- [x] Resolve the exact root commit and recursively honor its submodule pins
  using Vapor-managed Git.

### 3. Enforce release target-native acceptance

- [x] Stable release always produces both Linux and Windows bundles regardless
  of diagnostic dispatch selections.
- [x] Route selected diagnostic build outputs to native GitHub-hosted Linux
  and/or Windows startup-smoke jobs independently of the compiler host. Each
  job downloads the exact artifact from this workflow run; it does not rebuild.
- [ ] Generalize the local runner labels and target mapping to support a
  Windows local build host as well as the current Linux local build host.
- [ ] Route full release runtime checks to native Linux and Windows
  environments independently of the compiler host. For local `both`, use
  target-OS VMs or native hosted validation jobs; missing environments fail
  the gate.
- [ ] Run the full immutable-candidate setup/install/runtime validation on
  native Linux and Windows before signing/publishing.
- [ ] Make signing/publication depend on both platform payloads and both native
  validation results; fail closed if an artifact or check is absent.
- [ ] Keep post-publication checks only as additional observability, never as
  the first runtime proof.

### 4. Validate and hand off

- [x] Exercise the Linux-runner target mapping (`current`, `other`, `both`)
  with a lightweight local shell check.
- [ ] Parse/lint the GitHub workflow YAML and expressions; the available local
  environment has no actionlint, yq, or PyYAML, and this pass must avoid
  launching the slow full workflow for syntax-only assurance.
- [ ] Inspect the final dependency graph and confirm cross-target compilation
  does not stand in for native runtime acceptance.
- [ ] Add Vapor-managed enable/disable/removal for the optional GitHub Actions
  dispatch bridge. Keep its credentials and runner files separate from the
  persistent Developer toolchain, source checkouts, and Cargo target data.
- [ ] Validate the application-owned GitHub Device Flow and repository runner
  API client with the Vapor-managed test workflow. The installed Steam Vapor
  binary currently rejects `role = "developer"` from User Data before Cargo
  can start.
- [x] Add application-owned Device Flow, rotating refresh-token storage, and
  repository-scoped runner list/registration/removal-token API operations. The
  refresh token is the only credential persisted; short-lived runner tokens
  remain memory-only.
- [x] Wire application-owned GitHub Device Flow authorization, runner status,
  and local authorization removal into Vapor CLI and Studio. These frontends
  use the shared application API and show the one-time authorization code.
- [x] Add CLI install/enable/disable/remove operations after the managed
  runner payload and local lifecycle exist; registration records pending
  per-host state before configuration.
- [x] Manage the official Linux and Windows runner payloads by pinned version
  and upstream SHA-256, with guarded activation and removal.
- [x] Provide Vapor-owned CLI lifecycle operations and Studio authorization/
  status controls using per-user background service mechanisms.
- [ ] Complete Studio runner lifecycle controls and validate Linux service and
  Windows scheduled-task behavior on their native hosts.
- [ ] Keep direct Vapor build/test commands independent of GitHub Actions;
  local runner jobs must invoke those same commands and use the same persistent
  Cargo target.
- [ ] Make local-runner workflow jobs reuse the already-provisioned Developer
  environment; skip per-job Vapor bootstrap and Developer toolchain setup.
- [ ] Do not register a production runner, publish, or deploy until the
  managed lifecycle and both-platform acceptance gates are implemented.

## 2026-12-04 implementation checkpoint

- The application service owns GitHub Device Flow, protected refresh-token
  storage, and repository-scoped runner APIs. Dirty source now includes pinned
  Linux/Windows runner payloads; CLI install/enable/disable/remove commands;
  and Studio authorization/status controls. Registration first writes
  recoverable pending state, local status reports service-manager failures,
  and the pinned runner receives short-lived tokens via its input environment
  rather than process arguments.
- The new path and recovery-profile implementation is also present in dirty
  source. None of these additions has been built or tested in this checkpoint.
- The user’s existing runner is not registered, no Device Flow authorization
  was performed, and neither payload has native runtime proof. Studio's full
  lifecycle controls, native Linux and Windows service/task behavior, Windows
  local-host dispatch, workflow syntax validation, workflow reuse of the
  existing Developer environment, and release validation on both OSes remain
  open. Do not publish until both native gates pass.

## Implementation note

The existing stable workflow is Windows-hosted and already asks Vapor to build
both targets; the local candidate workflow currently builds on Ubuntu (hosted
or local) and can select either or both declared targets. Preserve those Vapor
paths while separating target selection from execution routing. The selected
diagnostic outputs are handed to matching native GitHub-hosted runners for
sidecar-free `vapor-setup --help` startup checks. These prove that the selected
compiled setup binary starts on its target OS; they do not prove installation
or product runtime. Keep full release validation on native Linux and Windows
before signing or publication.
