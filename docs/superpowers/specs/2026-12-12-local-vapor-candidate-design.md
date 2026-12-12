# Local Vapor Release Candidate Design

## Intent

Keep expensive compilation and package assembly on the developer's persistent
Vapor machine so Cargo's incremental target remains useful. Use GitHub Actions
only for hosted checks and credentials that must not live on that machine.

## Agreed boundaries

- Vapor locally builds and packages the selected exact source revision for the
  declared Linux and Windows targets.
- The local candidate is unsigned and cannot publish or replace the stable
  release.
- Vapor uploads it as assets on a temporary GitHub draft release, then starts
  the hosted verification workflow. Draft assets are staging data, not a public
  release.
- Actions downloads that exact candidate, verifies its source/submodule
  provenance and hashes, runs native Linux and Windows setup/lifecycle gates,
  and only then signs and publishes through the existing protected release
  environment and VPS publisher.
- Actions never dispatches work back to the developer machine. A candidate may
  be built locally while offline; upload and hosted verification happen later.
- Candidate staging has bounded retention and cleanup. Stable publication
  remains an explicit, separate transition.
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
- Re-running candidate upload/dispatch is idempotent by candidate identity.
- Draft cleanup must not delete stable releases or unrelated drafts.

## Non-goals

- No self-hosted runner or remote-to-local dispatch.
- No distributed Cargo cache service in this change.
- No change to stable signing keys, protected environment, VPS publisher, or
  the requirement to pass both native lifecycle gates.
- No automatic stable publication merely because local build succeeds.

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
