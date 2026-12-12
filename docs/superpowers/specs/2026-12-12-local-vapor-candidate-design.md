# Local Vapor Release Candidate Design

## Intent

Keep expensive compilation and package assembly on the developer's persistent
Vapor machine so Cargo's incremental target remains useful. Use GitHub Actions
only for hosted checks and credentials that must not live on that machine.

## Proposed lifecycle boundaries

- Vapor builds and packages the selected exact source revision for the declared
  Linux and Windows targets locally. Build outputs, package bundles, and local
  test deployments are distinct objects and commands.
- The local candidate is unsigned and cannot publish or replace a release.
- Local checks run against the local build/package where compatible; they do
  not need the public service. This does not replace the signed native Linux
  and Windows lifecycle gates.
- Vapor uploads it as assets on a temporary GitHub draft release. Draft assets
  are staging data, not a public release. Submission requests hosted validation
  only; it does not dispatch publication.
- The hosted validation operation downloads and verifies that exact candidate,
  validates source/submodule provenance and hashes, applies protected signing,
  then runs native Linux and Windows setup/lifecycle gates against the exact
  signed bytes. It returns one clearly named, bounded-retention workflow
  artifact containing the signed manifest and both platform bundles, without
  publishing them.
- After hosted validation, the signed candidate may optionally be installed
  locally through the standalone Setup lifecycle into an explicit local test
  root. It must not replace the active stable installation implicitly; this
  lets the owner inspect the exact signed release before publication.
- A separate explicit publish operation promotes that exact validated
  candidate by validation run ID through the existing protected release
  environment and VPS publisher. It rechecks the run, candidate identity,
  manifest, signatures, and hashes; it must not rebuild or re-sign different
  bytes. Publish must happen before the validation artifact expires, or the
  same candidate must be revalidated without rebuilding.
- The destination is part of the publish request. Vapor's standalone download
  and update service and Steam depots have different publication providers and
  policies; publishing to one does not publish to the other.
- Platform Server build/package/local smoke/deployment is a separate product
  lifecycle. A server deployment targets a named server environment through its
  own protected deployment path; it is not part of Client publication.
- Actions never dispatches work back to the developer machine. A candidate may
  be built locally while offline; upload and hosted verification happen later.
- Candidate staging has bounded retention and cleanup. Hosted validation and
  signing are separate from stable publication; publication remains explicit.
- Hosted validation emits one artifact with an understandable name and a
  bounded retention period; do not scatter target bundles across opaque
  per-job artifacts.
- The local candidate operation requires a clean, committed source revision
  reachable by the hosted workflow; it records Client HEAD and all recursive
  submodule gitlinks before building.

## Current constraint

`vapor root build --release` already performs a local Vapor-managed release
profile build. The separate `build_application_release*` API has a GitHub-job
guard, but it is not the path used by `root build --release`; keep that guard
and the guards on actual Steam/Workshop publication intact. The missing
capability is a Vapor-owned local-candidate operation that composes the
existing build and standalone staging/package steps, records provenance, and
hands an unsigned candidate to hosted checks. The candidate must identify
Client HEAD, every recursive submodule gitlink, target/toolchain identity, and
SHA-256 digests for both packaged archives.

Hosted jobs must use trusted scripts checked out from the workflow's protected
`main` ref. They must never execute helper scripts supplied inside the
unsigned candidate. Candidate archive paths and asset names are fixed by the
workflow contract, and archive hashes are checked before extraction or signing.

## Approaches considered

1. **Draft GitHub release assets (selected):** uses the existing GitHub
   repository as a temporary handoff, is inspectable, and needs no new service.
   It requires local authenticated contents-write access and hosted contents-read
   access. Draft assets must remain unavailable as public release downloads
   until publication.
2. **Vapor artifact endpoint:** avoids using GitHub for candidate storage, but
   requires new service capacity, authentication, retention, and availability
   work. Defer it.

## Failure behavior

- Missing target toolchain or an unsupported cross-build fails locally with a
  clear target-specific error; it must not silently fall back to hosted
  compilation.
- A missing, altered, stale, or mismatched candidate fails hosted verification
  before signing.
- Native Linux or Windows lifecycle failure prevents publication.
- Hosted validation/signing can succeed while publication remains pending; the
  signed candidate must remain identifiable and resumable without rebuilding.
- Client publication failure must not trigger or partially perform a Platform
  Server deployment, and vice versa.
- Re-running candidate upload/dispatch is idempotent by candidate identity.
- Draft cleanup must not delete stable releases or unrelated drafts.

## Non-goals

- No self-hosted runner or remote-to-local dispatch.
- No distributed Cargo cache service in this change.
- No change to stable signing keys, protected environment, VPS publisher, or
  the requirement to pass both native lifecycle gates.
- No automatic stable publication merely because local build succeeds.
- No combined Client-release-and-Platform-Server-deployment transaction.

## Handoff access

GitHub documents that draft releases are listed only to users with push access.
The local Vapor command therefore needs repository contents-write access to
create the draft and upload candidate assets, plus actions-write access to
dispatch the trusted workflow. The hosted verifier needs contents-read access
to retrieve the draft asset. Verify that unauthenticated public download fails
and authenticated contents-read download succeeds before relying on draft
privacy; if that check fails, use the authenticated Vapor artifact endpoint
instead. The workflow must run from `main`, while candidate source identity is
validated separately against the accepted source commit and recursive
submodule gitlinks.

## End-to-end evidence — 2026-12-12

The full candidate CLI compiled successfully in the existing
`/mnt/storage_alpha/Vapor/targets/path-reform` target, and its candidate help
command runs. The full release Python suite passes 66 tests, including separate
Linux and Windows regressions requiring `vapor-steam-provider` in packaging.

Paired candidate execution is blocked before compilation: the ordinary build
provider overrides `CARGO_TARGET_DIR` with a separate hashed target directory
for each workspace. With selected root `/mnt/storage_alpha/Vapor`, these resolve
below `targets/linux/<64-hex-project-id>`, not the authorized existing
`targets/path-reform`. No paired build was launched and no existing target was
deleted. Build and standalone staging need one coherent existing-target
selection before the end-to-end run can proceed under the storage constraint.

No actual candidate manifest or archives exist from this attempt. Draft privacy,
authenticated asset retrieval, workflow dispatch, native Linux and Windows
lifecycle gates, signing, and protected publication remain unverified. The
GitHub browser is authenticated; the saved GitHub CLI token is invalid. No
release or deployment was changed.

## Path Reform ruling — 2026-12-12

Do not add a candidate-only target-directory override or merge independent
workspaces into one Cargo output namespace. The existing
`targets/path-reform` cache contains only debug-profile outputs and is not the
canonical per-workspace location; Vapor's build locks, cleanup, and snapshot
ownership rely on that per-workspace isolation. The candidate will use the
normal per-workspace target paths under the selected root, creating each
release-profile cache there once. Keep the existing bootstrap target intact;
do not copy it, clear it, or repeat a clean candidate build. A failed candidate
must leave its partially completed canonical targets available for an
incremental retry.

## Lifecycle boundary ruling — 2026-12-12

The product lifecycle is `build → package → local checks → submit → hosted
validate/sign/native gates → optional local install of the signed candidate →
explicit publish`. Build may target Linux, Windows, or both from either
supported host when the managed cross toolchain supports it. A cross-OS package
is not locally runnable. Optional signed-candidate installation is a local
test action that cannot change public downloads or the Platform Server.

The Platform Server lifecycle is separate: `build → package → local smoke →
explicit deployment request → protected deployment/health check`. It consumes
an exact server package and its own configuration/migration contract. Client
release publication and server deployment do not share a transaction or
implicitly trigger one another.

Current implementation does not match this fully: `vapor root candidate
--submit` uploads a draft and dispatches the workflow's `publish` mode, which
verifies, signs, runs both native lifecycle gates, and publishes in one hosted
run. The CLI's existing `root deploy` means deploying the local Vapor
application into its local app/service lifecycle; it is not Platform Server
deployment and should not be used as a synonym for package or publication.
Split the hosted handoff into resumable `validate/sign` and explicit `publish`
operations before making it the normal local release flow. Any prepublication
local install must consume the exact signed candidate bundle through the Setup
lifecycle and use an explicit test root; the existing `root deploy` workspace
command is not this operation.

## Hosted validation/publication split — 2026-12-12

The CLI now dispatches `validate-candidate` when a local candidate is
submitted. That operation verifies the candidate draft, signs its fixed
Linux/Windows bundles, and runs both native install lifecycle gates, but never
publishes. It uploads one 30-day artifact named
`vapor-validated-candidate-<candidate-id>` and includes the original candidate
manifest so publication can bind the signed bundles to the exact local bytes.

Publication is a separate `publish-candidate` dispatch from `main`, given the
exact candidate tag and validation run ID. It fetches that run's metadata,
requires the expected workflow-dispatch event on `main`, requires candidate
verification, signing, and both native lifecycle jobs to each appear exactly
once and conclude successfully, then retrieves the uniquely named artifact
from that run. Trusted code verifies its exact file layout, candidate identity,
signatures, and archive hashes before the existing protected VPS publisher
receives the bundles. It does not rebuild or resign them. The 30-day artifact
retention bounds the resume window; if it expires, the same local candidate
must be revalidated.

Local verification on 2026-12-12: 74 release Python tests and 17 focused CLI
candidate tests pass; the modified Rust sources pass the pinned toolchain's
format check. The hosted workflow and a real publish have not yet been run.

## Local paired candidate result — 2026-12-12

The paired local candidate now builds and packages for both declared targets.
The initial Windows failure was an import-library spelling mismatch: Vapor
requested `Kernel32`, while the managed LLVM-MinGW archive is named
`libkernel32.a`. Changing the link name to lowercase fixed the Windows
cross-link. The fix is committed in the nested Vapor repository and referenced
by the Client source commit.

Candidate `0.5.0-pre-alpha-0.1.8` was created locally with candidate ID
`2bd5f820b92a47795380ee4f3da7bf50e0905c065633264a6d4c4fff4b6dcdbc` and
both fixed-name archives. Their SHA-256 digests are recorded in the
implementation plan and generated `candidate.json`. The Linux archive was
extracted to an isolated smoke directory on the selected HDD; the Linux CLI
successfully starts and displays help. Windows release executables were
verified as x64 PE files, but no Windows host runtime was available.

This verifies local build/package, not setup lifecycle or release. The local
candidate remains unsigned; hosted validation/signing/native install gates,
the submit/publish workflow split, public publication, and Platform Server
deployment remain open. No active installation or public state was changed.
