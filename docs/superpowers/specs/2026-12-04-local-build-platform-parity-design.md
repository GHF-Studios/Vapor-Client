# Vapor Build Execution and Target Selection

> **Historical decision, superseded 2026-12-06:** The self-hosted GitHub
> Actions runner and `local-build` dispatch mode described below are retired.
> GitHub-hosted Actions remain orchestration for hosted work; developers start
> local builds directly from Vapor. Keep this document as a record of the
> earlier proposal, not as instructions to restore the runner lifecycle.

## Retained intent

The original proposal sought one reusable entry for Vapor's fixed
build/check/package task graph and independent execution/target selectors. The
execution selector depended on a self-hosted Actions listener and is retired.
Developers start local work directly from Vapor; GitHub Actions remains
hosted-only. Cross-compilation between Linux and Windows is still useful, but
release acceptance requires native checks on both systems; macOS is out of
scope.

## Decisions

- Local build, check, and package operations start directly from Vapor, without
  a GitHub job dispatching work to a developer machine.
- GitHub Actions runs on GitHub-hosted runners and handles hosted automation.
- Cross-target compilation does not replace native runtime/install checks on
  each supported OS. A release must have both Linux and Windows payloads and
  both native checks before signing or publication.
- Source identity is the exact Vapor-Client root commit and its pinned,
  recursively initialized submodule graph. Acquisition and builds go through
  Vapor's workflow, using compatible system Git and Vapor-managed Cargo.
- Persistent local Cargo output belongs in canonical Vapor User Data, outside
  source checkouts. No sccache or remote compiler cache is introduced here.
- Vapor Developer setup owns the tools and build machinery used by direct local
  work. The server is not required for local build progress.
- Runtime acceptance is native to each target OS, even when compilation is
  cross-targeted. A release must have Linux and Windows candidate payloads and
  pass both target-native runtime/install gates before signing, publication,
  or deployment. Cross-compilation alone is not runtime proof.
- Native checks can run on a matching physical host, a full VM running the
  target OS, or a native GitHub-hosted runner. A container sharing the host
  kernel is not a substitute for testing the other OS.
- Shared signed Cargo snapshot semantics remain separate from this release
  acceptance contract.

## Current evidence

At the time this proposal was written, a local-build workflow used a
persistent Vapor User Data target and its working-tree revision had workflow
dispatch selectors. Those selectors and the self-hosted listener are retired;
this evidence is historical and does not describe supported current execution
modes. Local work starts directly from Vapor, and Actions remains hosted-only.

At the time this proposal was written, the stable release workflow built and
staged both declared targets from Windows and packaged them on Linux. The
workflow's historical smoke tests did not satisfy the intended
pre-publication runtime contract. This dated description is not a verification
of today's workflow.

The root `.gitmodules` declares seven source submodules. Their pinned commits
at the selected root revision define the build input; mutable submodule branch
heads must not replace those pins.

## Retired execution-selector proposal

The proposed `github-hosted` / `local-build` selector, per-run local dispatch,
target selectors tied to a selected execution host, source-SHA dispatch
override, and local-runner labels are not current workflow requirements. No
self-hosted Actions runner lifecycle or remote-to-local job dispatch is part of
Vapor. These proposal details are retained only as historical context.

## Non-goals

- macOS targets or runners.
- Reintroducing a self-hosted Actions listener or remote-to-local job dispatch.
- Changing the shared Build Cache service, adding sccache, or promising
  cross-machine Cargo artifact portability.
- Modifying submodule source code or bypassing Vapor's Git/Cargo workflow.
- Publishing or deploying before both target-native release gates pass.
