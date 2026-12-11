# Vapor Build Execution and Target Selection Plan

> **Historical plan, superseded 2026-12-06:** The self-hosted GitHub Actions
> runner, its lifecycle, and `local-build` dispatch mode are retired. GitHub
> Actions remain hosted-only; developers start local work directly from Vapor.
> The remaining platform-target and native-validation notes are historical
> context, not a current authorization to recreate the listener.

## Retained platform goal

Local builds are started directly from Vapor, while GitHub Actions runs only on
GitHub-hosted runners. Linux-to-Windows and Windows-to-Linux cross-builds are
useful build paths, but cross-compilation is not native runtime acceptance.
Any release still needs Linux and Windows runtime acceptance before
publication. The execution/target selectors proposed below were part of the
retired local-runner design and are not current workflow requirements.

## Design contract

- Stable release always builds both target payloads and runs both native
  runtime/install gates before signing or publication.
- Native checks use a matching OS host, a full target-OS VM, or a native hosted
  runner. A same-kernel container does not count as cross-OS runtime proof.
- All source acquisition and pinned recursive submodule updates use Vapor's Git
  interface backed by compatible system Git; Cargo builds use Vapor-managed
  Cargo.
- Local persistent Cargo outputs stay under canonical Vapor User Data.
- Developer setup provisions the Vapor toolchain once. Direct local builds use
  that same setup without GitHub Actions.
- GitHub Actions remains hosted-only orchestration. It never dispatches work
  to a developer machine; local work begins directly in Vapor.
- No unique per-run tags, sccache, remote compiler caching, or changes to the
  shared signed Cargo snapshot design.

## Current checkout state

This section records the pre-implementation baseline for the retired design.
It is historical context, not an implementation checklist.

- Continue in the existing feature-branch checkout; do not make a duplicate
  tree.
- Preserve unrelated `.idea/` content.
- The local workflow/docs are existing untracked authored work and must be
  reconciled into the implementation.

The retired proposal included a self-hosted runner and a GitHub App for its
registration lifecycle. Neither is part of the current Vapor workflow; no
runner is to be registered or recreated.

## Tasks

### 1. Persist the clarified architecture (historical)

- [x] Update the foreground standalone-runtime workstream with the two-axis
  execution/target model and release gates.
- [x] Replace the per-scenario tag instructions with workflow-dispatch
  instructions for execution mode, target OS, and optional exact source SHA.
- [x] Keep local Cargo target data in canonical Vapor User Data.

### 2. Unify execution selection without duplicating task semantics

This entire execution-selection proposal is retired with the local runner.
The completed checklist entries below record what was implemented at the time;
they do not authorize a local Actions dispatch path.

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
- [ ] Route full release runtime checks to native Linux and Windows
  environments independently of the compiler host. Use target-OS VMs or native
  hosted validation jobs; a missing environment fails the gate.
- [ ] Run the full immutable-candidate setup/install/runtime validation on
  native Linux and Windows before signing/publishing.
- [ ] Make signing/publication depend on both platform payloads and both native
  validation results; fail closed if an artifact or check is absent.
- [ ] Keep post-publication checks only as additional observability, never as
  the first runtime proof.

### 4. Validate and hand off

- [ ] Parse/lint the GitHub workflow YAML and expressions; the available local
  environment has no actionlint, yq, or PyYAML, and this pass must avoid
  launching the slow full workflow for syntax-only assurance.
- [ ] Inspect the final dependency graph and confirm cross-target compilation
  does not stand in for native runtime acceptance.
- The prior implementation checklist for GitHub App authorization, runner
  payloads, services/tasks, registration, and lifecycle is retired. No part of
  that work is pending for Vapor.

## 2026-12-04 implementation checkpoint (historical)

At this checkpoint, the dirty source contained the proposed GitHub App
authorization, repository runner APIs, runner payloads, and local lifecycle
commands. That implementation was later retired; none of those capabilities or
the related service/task checks is current or pending work. The path and
recovery-profile implementation was also present but had not been built or
tested at that checkpoint.

## Implementation note

At the time this note was written, the stable workflow built both targets from
Windows and packaged them on Linux; the diagnostic workflow also had dispatch
and target-selection modes that are now retired. Its sidecar-free
`vapor-setup --help` smoke checks proved startup only, not installation or
product runtime. This historical note does not describe the current workflow;
native Linux and Windows release validation remains the platform-parity goal.
