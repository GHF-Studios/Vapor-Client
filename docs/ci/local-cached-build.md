# Vapor-managed build execution

GitHub Actions runs this workflow only on GitHub-hosted runners. The workflow
dispatch selects which OS targets to build and whether to run workspace checks
or stage a candidate; it does not select a machine. `current`, `other`, and
`both` refer to Linux and Windows targets relative to the Linux build host.

The source revision is the selected Vapor-Client root commit and its pinned
recursive submodule graph. Source acquisition uses Vapor's system-Git provider;
build and staging use Vapor-managed Cargo. An optional exact 40-character root
SHA can select a commit independent of the workflow ref.

The Vapor-managed Developer environment is also usable directly on a developer
machine. Start local work from Vapor itself; GitHub Actions does not dispatch
jobs to a developer machine. Local Vapor commands retain their local Cargo
outputs, while the hosted workflow is an independent hosted execution path.

Target selection controls compilation and staging only. Stable release builds
both Linux and Windows payloads and validates each on its native OS before
signing, publishing, or deployment. Cross-compiling a target does not count as
that target's runtime validation. Native checks can use a matching physical
host, a full VM running the target OS, or a native hosted runner. A container
that shares the host kernel does not count as cross-OS runtime validation.
macOS is outside this workflow.

After the build/stage job, the workflow uploads that exact staged output once.
Matching native Linux and/or Windows jobs download it and run the setup
executable's sidecar-free `--help` smoke; neither native job recompiles. These
checks prove that the selected compiled setup binary starts on its target OS.
They do not prove a full installation or product runtime. Full signed-candidate
install gates remain required before a stable release is publishable.

## Retired local Actions runner path

The former `local-build` dispatch mode used a GitHub self-hosted runner on the
developer machine. That listener and its registration lifecycle are retired.
Do not restore self-hosted labels, runner registration, or remote-to-local job
dispatch. This retirement does not remove Vapor's direct local build workflow
or local Cargo incremental outputs.
