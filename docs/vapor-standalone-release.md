# Standalone Vapor release pipeline

The `vapor-stable-release` workflow builds and stages the standalone Vapor
client through Vapor's signed bootstrap and managed toolchain. It does not use
Steam to build or publish the client.

Manual dispatch supports two modes. `candidate` (the default) builds and stages
the unsigned Windows and Linux candidate archive. The candidate is a short-lived
GitHub Actions artifact, retained for one day; this path has no access to the
release-signing or publisher credentials. `workspace-check` uses the signed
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
tool paths before packaging. These are process-start checks only. After
publication, a separate Windows smoke downloads and verifies the signed setup,
installs it into isolated Vapor User Data, repeats the same-version setup,
checks detached repair, and checks ordinary uninstall while confirming that
User Data is preserved. Upgrade/downgrade, full wipe, and the Linux install
lifecycle remain unverified.

Pushes to `main` run the same build and packaging path, then a separate job uses
the `vapor-stable-release` protected environment to sign the immutable release
bundles and publish them through the restricted SSH publisher. Publication
cannot start unless the candidate job succeeds. A `candidate` run on `dev`
stops after candidate upload. The `workspace-check` mode is non-publishing on
every branch, including `main`.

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
