# Vapor standalone release versions

## Pre-alpha product identity

The standalone Vapor product uses `0.5.0-pre-alpha-MAJOR.MINOR.PATCH` while
the compatibility target remains pinned to `0.5.0`. The final three numeric
components are the product's inner SemVer version. They are separate from
Cargo package versions, content/schema versions, and the stable distribution
channel name.

Choose the inner SemVer change from the product change: patch for compatible
fixes, minor for new compatible behavior, and major for an incompatible
pre-alpha change. Versions must increase numerically; they do not have to be
consecutive. A published version and its immutable platform paths are never
reused.

## Candidate selection and validation

`vapor root package-release-candidate` chooses the next patch after its two
signed platform bootstraps by default. Pass `--release-version` when a minor or
major version is due. The candidate must be newer than both bootstrap versions.

The stable release workflow then verifies the candidate against the signed
Linux and Windows stable feeds and full release histories. It rejects malformed
versions, a version that is not newer than the newest verified release, and
any version that already has an immutable platform manifest. Signing and
publication operate on the exact candidate bytes that passed validation.

The stable channel is the install/update channel; a stable-channel artifact
can still carry the explicit pre-alpha product version above. No compatibility
target or phase transition is inferred from the channel name.

## Later maturity phases

This document defines the current pre-alpha version form. The compatibility
target and version form for Alpha and Beta must be reconciled with the project
maturity policy before those phase transitions are released. The eventual
`1.0.0` release line uses normal product SemVer.
