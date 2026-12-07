# Vapor Build Execution and Target Selection

## Intent

Provide one reusable entry for Vapor's fixed build/check/package task graph. A
run independently selects **where it executes** and **which operating-system
targets it builds**. This must work for native builds and cross-compilation
between Linux and Windows; macOS is out of scope.

## Decisions

- Execution is either the normal GitHub-hosted runner or an explicitly selected
  local Vapor-managed runner. Hosted remains the default. Local execution is a
  per-run override, never a permanent repository setting or a unique tag per
  scenario.
- Target selection is independent: `current`, `other`, or `both`, relative to
  the operating system where the selected runner executes. Vapor's managed
  toolchain owns compilation and linker setup for either target.
- The task set stays fixed. Choosing an execution location or target set does
  not silently omit required build/check/package stages. Faster diagnostic
  checks may be an explicit, clearly separate validation mode; they are not a
  release candidate.
- Source identity is the exact Vapor-Client root commit and its pinned,
  recursively initialized submodule graph. Acquisition and builds go through
  Vapor's workflow, using compatible system Git and Vapor-managed Cargo.
- Persistent local Cargo output belongs in canonical Vapor User Data, outside
  source checkouts. No sccache or remote compiler cache is introduced here.
- Vapor Developer setup already owns the tools and build machinery. A
  self-hosted GitHub Actions runner is an optional dispatch bridge for that
  existing setup, not a second Vapor/toolchain installation and not a
  prerequisite for running builds locally. Vapor should enable, disable, and
  remove that bridge through a simple managed lifecycle. Uninstalling the
  bridge unregisters/removes its runner files but preserves Vapor Developer
  tools, source, and Cargo outputs.
- GitHub Actions is a request/dispatch and status-orchestration layer. The
  Vapor-managed command/task graph owns source checkout, dependency/tool
  selection, formatting, checks, tests, builds, and persistent Cargo output.
  The local Actions runner only accepts a GitHub job and invokes that same
  Vapor-managed task graph; direct local Vapor commands remain available
  without GitHub.
- The first authorization path is a private GitHub App limited at installation
  to `GHF-Studios/Vapor-Client`. It enables Device Flow and requests only
  repository `Administration: write`, required by GitHub's repository runner
  registration/removal endpoints. App user/refresh tokens stay in per-user
  Vapor User Data with owner-only access; short-lived runner registration
  tokens are never persisted. No App private key or repository contents access
  is part of the client flow.
- Runtime acceptance is native to each target OS, even when compilation is
  cross-targeted. A release must have Linux and Windows candidate payloads and
  pass both target-native runtime/install gates before signing, publication,
  or deployment. Cross-compilation alone is not runtime proof.
- Native checks can run on a matching physical host, a full VM running the
  target OS, or a native GitHub-hosted runner. A container sharing the host
  kernel is not a substitute for testing the other OS. Local `both` selection
  must arrange both native environments or report the missing one as a
  required-check failure.
- The local-run choice and target selector are execution parameters, not a new
  remote Build Cache service contract. Shared signed Cargo snapshot semantics
  remain unchanged.

## Current evidence

The prior local-build workflow was Linux-only, accepted a `local-build-*` tag
or manual dispatch, and used a persistent Vapor User Data target. The current
working-tree revision removes tag triggering, selects hosted/local execution
and Linux-runner targets independently, and routes selected payloads to
native-hosted sidecar-free setup startup checks. These are `--help` startup
smokes, not full setup/install validation. No GitHub self-hosted runner is
currently registered. Its build host must reuse the Vapor Developer setup
already provisioned on that machine; only the optional Actions dispatch bridge
is separately enabled.

The stable release workflow currently builds and stages both declared release
targets from Windows, which includes the Windows-to-Linux cross-build path,
then packages both on Linux. The Linux-executed dispatch can select the
Windows target for the Linux-to-Windows cross-build path. It has sidecar-free setup
smokes on both operating systems, but the full detached Windows install smoke
runs after publication, and there is no corresponding pre-publication Linux
install gate. Therefore the current workflow does not satisfy the intended
pre-publication runtime contract.

The root `.gitmodules` declares seven source submodules. Their pinned commits
at the selected root revision define the build input; mutable submodule branch
heads must not replace those pins.

The private `Vapor Actions Bridge` GitHub App is now installed only on
`GHF-Studios/Vapor-Client`, with Metadata read and repository Administration
write. The installation does not itself authorize a user token or register a
runner. The local Vapor integration is being implemented separately; no runner
is currently installed or registered.

## Shape of the interface

The workflow should expose two independent selectors:

1. **Execution:** `github-hosted` (default) or `local-build`.
2. **Target OS:** `current`, `other`, or `both` relative to the selected
   execution host, for Linux and Windows only.

An optional exact 40-character root source SHA can override the dispatched
ref. A local run must clearly require an online runner with the declared local
label; it must never silently fall back to hosted execution. The ordinary
stable release trigger remains separate and always requests both targets.

The same Vapor-owned build/stage contract should accept the selected target
set. Runtime validation routes each produced target to a native Linux or
Windows environment, independent of the compilation host. A local workflow
may use local VMs or delegate runtime checks to native hosted runners; it may
not mark the other platform passed merely because cross-compilation succeeded.
The final candidate/publish dependency graph requires both native validations
for releases, regardless of which runner compiled the payloads.

## Non-goals

- macOS targets or runners.
- Registering runners outside the Vapor-managed enable/disable lifecycle.
- Changing the shared Build Cache service, adding sccache, or promising
  cross-machine Cargo artifact portability.
- Modifying submodule source code or bypassing Vapor's Git/Cargo workflow.
- Publishing or deploying before both target-native release gates pass.
