# Vapor Local-First Development Platform

## Status

This document records the product direction agreed with Leslie on 2026-12-06.
It is an umbrella design, not approval to implement every subsystem at once.
Detailed component designs and plans must be reviewed before their
implementation begins.

## Intent

Vapor should become the primary place to work across Vapor ecosystem projects:
inspect and change source, understand branches and cross-repository work,
build and test, inspect outputs, and interact with GitHub without making the
GitHub website, a separate Git client, or a terminal the required center of
the workflow. Vapor should reduce context switching while keeping the
underlying Git and GitHub concepts accessible.

Vapor is local-first. The Vapor client must be able to make meaningful local
progress while the Vapor servers and GitHub are unavailable. Remote services
may supply collaboration facts or accept explicitly requested changes, but
must never wake or dispatch work to a developer's local machine.

## Agreed product invariants

1. **Vapor owns workflow meaning; providers perform underlying operations.**
   Git remains the local version-control implementation. GitHub is a remote
   collaboration provider. Vapor adds Superworkspace, task, branch, operation,
   preview, and recovery context. Advanced users retain access to supported
   provider passthroughs.
2. **Local and hosted execution share one Vapor pipeline.** The app, CLI, and
   any future local frontend invoke the same Vapor-owned pipeline authority.
   GitHub Actions may invoke that pipeline on its own hosted runner. Actions
   should be a thin adapter and must not contain a second implementation of
   build, test, packaging, or publication semantics.
3. **Repositories describe their own pipeline.** Each repository carries a
   small version-controlled Vapor description of the tasks it supports. A
   shared Vapor engine interprets it. The exact file name, schema, supported
   task vocabulary, and extension points are deliberately deferred to a
   component design.
4. **Offline work remains useful.** Local inspection and Git operations use
   available local data. Vapor can plan, build, test, and package from available
   local sources and tools. Missing inputs fail with a concrete local reason;
   lack of GitHub does not invalidate local work. Remote-dependent facts are
   shown as unknown or stale, not guessed.
5. **A build is an output, not an authority level.** Vapor does not label a
   build “official” merely because it exists. Build and packaging are separate
   from publishing. Publishing is an explicit operation to a named destination
   and is checked against that destination's current rules when connected.
6. **Registration governs trust, not local build permission.** Any user can
   perform local builds. A registered machine may provide provenance that a
   publishing destination accepts. Registration is distinct from GitHub
   Actions runners. Vapor must not contain a GitHub Actions runner listener,
   registration flow, or local dispatch integration. Offline revocation
   freshness and the exact attestation format remain open design details.
7. **GitHub never dispatches work to the local PC.** Local operations start
   from Vapor on that machine. A website or GitHub event cannot start a local
   build. Hosted Actions can run the same pipeline on a GitHub-hosted runner.
8. **Publication is not an implicit build side effect.** A successful build,
   test, push to a branch, or default-branch event does not itself publish a
   release. Vapor presents a separate, explicit destination operation. That
   operation may be unavailable, allowed, or blocked based on current remote
   facts and policy.
9. **One Vapor product, multiple appropriate surfaces.** The Vapor client
   provides local work. The Vapor website may expose remote-only collaboration
   and administration. Both should express Vapor concepts consistently, but
   the website is not a remote control channel for local execution.

## Ownership boundaries

| Concern | Owner |
| --- | --- |
| Local repository graph, task/branch context, operation state, local pipeline, and user-facing orchestration | Vapor client/service |
| Local refs, commits, merge mechanics, and worktree inspection | System Git provider invoked by Vapor |
| Remote repositories, pull requests, checks, review state, and remote policy facts | GitHub provider invoked explicitly by Vapor or through hosted Actions |
| Build/test/package task semantics | Shared Vapor pipeline component |
| Per-repository task selection and inputs | Version-controlled repository Vapor description |
| Hosted execution entrypoint | Thin GitHub Actions adapter invoking a declared Vapor version and repository revision |
| Destination-specific validation, signing, upload, and promotion | Explicit Vapor publication operation plus destination provider |
| Local machine identity and accepted provenance | Vapor registration/trust mechanism; separate from runner-listener lifecycle |

## Proposed build, package, publish, and deploy lifecycle

These are separate operations and produce separate state transitions:

1. **Build** compiles the selected source revision for one or more targets on
   the machine running Vapor. It may use native or cross-compilation. The build
   result is a local output, not a release or a trust claim.
2. **Package** assembles immutable, target-specific distribution bundles from
   identified build outputs and records their source, submodule, toolchain, and
   digest provenance. Packaging does not imply signing or publication.
3. **Local test** runs the selected build/package checks that are possible on
   the current host. It does not sign, upload, publish, or alter a remote
   environment. A cross-OS package can be assembled locally, but it cannot be
   treated as natively tested on this host.
4. **Hosted validation/signing** is a separately requested hosted operation.
   It verifies the exact submitted package and provenance, applies only the
   protected release signature/metadata, then runs the required native Linux
   and Windows lifecycle gates against those exact signed bytes. It returns
   one bounded-retention, clearly named signed candidate bundle. It never
   rebuilds the product or dispatches work to a developer machine.
5. **Local signed-candidate install** may optionally install a host-compatible
   signed candidate into an explicit local test root after hosted validation.
   This exercises the real signed setup package without making it public; it is
   distinct from `root deploy`, which deploys a workspace application.
6. **Publish** is a separate, explicit promotion of the exact signed candidate
   that passed the required gates to a named destination. A successful build,
   local deploy, hosted check, or signature alone cannot publish it. The
   publish request identifies the successful validation run and re-verifies
   its exact candidate before promotion. Distribution destination is explicit:
   Vapor's download/update service and Steam depots are distinct providers and
   are not automatically mirrored to each other.
7. **Platform Server deploy** is a different product operation: build and
   package the server, perform local smoke checks, then deploy that exact server
   package to a named environment through the server's protected deployment
   path. Client release publication must not deploy the server, and server
   deployment must not publish a client release.

The local Vapor root owns build outputs, candidates, packages, and temporary
packaging state. These paths must follow the selected-root/path-reform contract;
a candidate-only target override or a second cache namespace is not allowed.
GitHub Actions is an adapter for hosted validation, signing, native gates, and
publication. Its YAML must call the shared Vapor pipeline and carry credentials
only for the remote operation it performs.

For Vapor Client, `candidate submit` should mean “stage this immutable local
candidate for hosted validation” only. It must not also mean “publish.” The
user-facing flow should expose hosted validation/signing and publication as
distinct transitions, even if a future explicit “validate and publish” shortcut
composes them while preserving a visible approval boundary. Platform Server
deployment remains a separate explicit operation and approval.

Current-state note: the existing local candidate `--submit` path dispatches the
workflow's `publish` operation, which combines candidate verification,
protected signing, native Linux/Windows lifecycle gates, and publication. That
is a known interface mismatch with this lifecycle design and must be split
before using it as the routine local-to-hosted path.

The registered Superworkspace is the scope for cross-repository Vapor context.
Vapor must not enroll arbitrary `.git` directories by recursively scanning the
machine. A task may relate branches across explicitly registered repositories;
it is not a content composition or a game/library object.

## Interaction model

- Local facts and local operations are available without network access.
- Fetch, push, pull-request, check, review, and publication operations require
  a remote connection and user intent. UI should state which facts were just
  refreshed and which are cached/stale.
- Branch/task operations preview material changes before mutation where the
  operation can affect multiple repositories or merge history.
- A pipeline can be planned without execution. An offline dry-run describes
  local steps and their prerequisites; it does not pretend to have refreshed
  GitHub policy or destination eligibility.
- An output may exist locally even if publication is pending or blocked.
  Publication failure must not retroactively fail or erase the build output.

## Approaches considered

- **Actions-centric execution with GitHub dispatching to a self-hosted local
  runner:** rejected for the target model because remote events can wake the
  developer PC and local operation depends on remote orchestration.
- **One Vapor-owned pipeline with local and hosted adapters:** selected. It
  supports offline local work and reuses the same task semantics in hosted CI.
- **Separate duplicated local and CI implementations:** rejected because they
  drift and force users to maintain the same build logic in multiple places.

## Existing state and required reconciliation

The current Vapor service architecture already aims for shared workflow
authority across frontends, and the local branch/task CLI work provides an
initial Git-backed foundation. Current branch/task changes and design documents
are uncommitted local work and must be preserved while this direction is
integrated.

Local builds start directly from Vapor. The current `vapor-local-build`
workflow is manually dispatched and runs only on GitHub-hosted Linux and
Windows runners; it has no self-hosted listener, local-runner registration,
or remote-to-local dispatch path. GitHub-hosted Actions remain an adapter for
hosted work and should converge on the shared Vapor pipeline.

At the time this design was drafted, the stable-release workflow triggered on
pushes to `main` without waiting for native Linux and Windows release gates.
**Update (2026-12-12):** Client `main` now triggers its native dual-platform
release workflow on push. Run [#98](https://github.com/GHF-Studios/Vapor-Client/actions/runs/48894099569)
is exercising the Windows and Linux builds on the merged path-compatibility
fix; its packaging, signed lifecycle, and publishing gates have not completed
yet. Keep the historical proposal below as context, but use the live workflow
and run as the current implementation evidence.
The self-hosted listener and registration lifecycle were retired by owner
decision (2026-12-06); machine trust for explicit publishing remains a
separate concern. The retirement record is
`docs/superpowers/plans/2026-12-06-retire-github-self-hosted-runner.md`.

## Component designs to produce before implementation

1. **Local Git and GitHub client:** local status/diff/history and guided branch,
   commit, merge, and conflict flows; explicit online repository, pull-request,
   check, and review operations; freshness and authorization behavior.
2. **Shared pipeline and hosted adapter:** fixed task vocabulary, minimal
   repository description, structured plan/progress/result contract, offline
   semantics, source revision identity, and minimal Actions invocation.
3. **Output provenance and publication:** machine enrollment, provenance
   claims, revocation freshness, destination eligibility, explicit confirmation,
   signing, upload, and promotion.

These are related but independently reviewable components. Keep the first
implementation slices small enough to validate with local Vapor operations
before using long hosted CI runs.

## Non-goals

- Replacing Git or GitHub with a proprietary version-control or hosting system.
- Requiring GitHub or Vapor servers for ordinary local development.
- Forcing all repositories into only `main` and `dev`; permanent and temporary
  branches may both be useful.
- Including a GitHub Actions self-hosted listener or registration lifecycle in
  Vapor. Local builds start from Vapor; hosted CI runs on GitHub-hosted runners.
- Automatically publishing because a build passed or a branch advanced.
- Building a general remote execution service that sends work from the website
  to a local machine.

## Open design questions

- What is the smallest declarative repository task description that supports
  current Vapor repositories without embedding arbitrary shell logic?
- Which Git operations should be available as guided Vapor concepts first, and
  which remain provider passthroughs initially?
- How should remote repository policy be cached and shown as fresh, stale, or
  unknown?
- What does machine registration attest, how is revocation enforced offline,
  and which destinations require registered provenance?
- Which remote-only features belong on the Vapor website versus the local
  client, while preserving the no-remote-to-local-work invariant?
