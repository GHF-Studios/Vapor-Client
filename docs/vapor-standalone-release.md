# Standalone Vapor release pipeline

The `vapor-stable-release` workflow builds and stages the standalone Vapor
client through Vapor's signed bootstrap and managed toolchain. It does not use
Steam to build or publish the client.

Manual dispatch supports three modes. `candidate` (the default) builds and
stages the unsigned Windows and Linux candidate archive. The candidate is a
short-lived GitHub Actions artifact, retained for one day; this path has no
access to the release-signing or publisher credentials. `publish` is an
explicit stable-publication request, accepted only when dispatched from
`main`. `workspace-check` uses the signed
Vapor bootstrap, provisions its managed toolchain, acquires the same pinned
sources through Vapor, and runs Vapor-managed locked workspace checks for Vapor,
Vapor-GUI, Vapor-CLI, Vapor-Installer, and Vapor-Steam-Entrypoint. It skips
staging, candidate packaging, publication, and post-publication smoke. This
short mode is intended for dispatch on `dev` while iterating on lockfiles and
workspace metadata; it is not a replacement for candidate packaging.

In candidate mode, the Windows package step checks that
`vapor-setup.exe` has no dynamic
`libunwind.dll` import before the candidate can be uploaded. The Windows
build-stage job also runs the staged setup executable from an isolated folder
containing no sidecar DLLs and with a system-only `PATH`, exercising its help
path before publication. The Ubuntu 22.04 package job runs the Linux setup
binary from a sidecar-free directory with a clean environment limited to OS
tool paths before packaging. These candidate-mode checks cover process startup
and packaging only. For an explicit `publish` dispatch, the exact packaged
archives are signed into immutable bundles first. Native Ubuntu and Windows
jobs then verify the signed manifest and archive, extract only the platform
setup payload, and exercise install, same-version repeat, repair, and ordinary
uninstall against isolated data roots. Each job confirms the active release
pointer and entrypoint, and that uninstall preserves a user-data sentinel.
Publication depends on both native lifecycle jobs succeeding. A separate
post-publication Windows smoke repeats the install/repair/uninstall checks
against the published stable pointer. Upgrade/downgrade and full wipe remain
unverified.

The workflow automatically starts on every push to `main` and selects the
`publish` mode. Both native Windows and Linux build/stage jobs and the signed
candidate install/lifecycle gates must succeed before a separate job uses the
`vapor-stable-release` protected environment to sign the immutable bundles and
publish them through the restricted SSH publisher. Manual `candidate` runs on
`main` or `dev` stop after candidate upload; `workspace-check` is
non-publishing on every branch. Vapor's standalone release feed is one delivery
route: products registered with Steam may instead use SteamPipe/Steam CDN,
through its separate reviewed publishing workflow. A product's delivery route
does not make the Steam desktop client a Vapor prerequisite.

Source revisions are acquired through Vapor's source command. The runner's
read-only `GITHUB_TOKEN` is exposed only to that acquisition step and is used
as the Git credential; it must have read access to the private repositories
and submodules needed by the pinned Client and Platform sources. Do not replace
it with a broad repository secret. If the token cannot read a required
repository, configure narrowly scoped Actions access for the Client
repository's token rather than making the release credentials available to the
build job.

Optimized distribution builds are restricted by Vapor to this designated CI
job. Do not reproduce them with a local Cargo invocation or a local override
of Vapor's distribution guard.

The build-stage runner is Windows so Vapor can start from the signed Windows
setup bundle even when the currently published Linux setup is incompatible
with the packaging baseline. Vapor provisions Rust and its managed Zig
cross-linker, builds both runtime targets, and stages the payload. Vapor's
managed Linux linker targets `x86_64-linux-gnu.2.35`; that ABI floor is part of
the managed linker contract and the Cargo snapshot provider identity. Ubuntu
22.04 then packages the staged payload and checks every Linux ELF import
against the same glibc 2.35 ceiling. This catches a too-new Linux ABI before a
candidate can be uploaded or signed; changing the packaging runner cannot
relax that gate.
