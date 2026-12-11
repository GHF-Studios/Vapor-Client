# Signed Local Release Bundle Installation

## Intent

Allow the Vapor setup executable to install or repair from a locally available
release bundle after authenticating the same pinned release manifest used by
the online updater. This supports offline recovery and lets release automation
exercise the exact signed candidate on native Linux and Windows before upload.

## Goals

- Keep online `install --channel stable` and `repair` behavior unchanged.
- Add explicit bundle-backed install and repair operations.
- Require a canonical bundle directory containing the signed manifest,
  detached signature, and archive.
- Reuse Vapor Core's pinned-key manifest verification and artifact digest check.
- Exercise install, repeat install, repair, and data-preserving uninstall on
  both native operating systems before the publishing job can run.
- Keep release signing in the protected GitHub environment; keep the publisher
  SSH identity inaccessible to validation jobs.

## Non-goals

- Accepting arbitrary feed origins, unsigned archives, or user-provided trust
  keys.
- Changing the installed Vapor directory layout or deleting user data.
- Running GitHub Actions jobs on developer machines.
- Publishing a candidate stable pointer before both native gates pass.

## Approaches

- **Move the existing Windows smoke before publication:** rejected because it
  downloads the current public stable release, not the current workflow's
  candidate.
- **Publish to a preview service first:** rejected because it adds external
  mutable state and another service path solely to test a candidate.
- **Install from the signed local release bundle:** selected. The setup app
  verifies the pinned signature and archive digest, installs from local bytes,
  and does not consult the stable pointer. It stays useful offline and permits
  native pre-publication lifecycle gates.

## Behavior

The setup CLI will accept `install --bundle DIRECTORY` and
`repair --bundle DIRECTORY`. The directory must contain regular, non-symlink
`manifest.json`, `manifest.json.sig`, and `vapor.tar.gz` files from one prepared
release bundle. The manifest must still identify the current OS, stable
channel, canonical immutable release URLs, and an embedded trusted key. The
archive must match the signed size and SHA-256 before extraction or app-state
mutation. Invalid inputs fail before touching the current installation.

For explicit publish runs, a protected signing job will create immutable
signed bundles without uploading them. Native Linux and Windows jobs will
verify the signed bundle, extract and validate the setup executable named in
its manifest, and use that executable for isolated install/repeat/repair/
uninstall checks. The publish job will consume those same signed bundle bytes
and require both lifecycle gates. Candidate and workspace-check runs remain
unsigned and do not receive release secrets.

## Validation

- Unit tests cover bundle path shape, signature and digest rejection, and
  argument parsing.
- Existing installer workspace tests pass through Vapor's managed build.
- Workflow structure checks prove both native gates depend on the same signed
  candidate and publication depends on both gates.
- The hosted Windows/Linux run remains the platform-native runtime proof; no
  release is published before that run passes.
