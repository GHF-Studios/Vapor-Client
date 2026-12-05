# Vapor-managed build execution

The build task set is fixed. A manual workflow run selects two independent
parameters:

| Parameter | Choices | Meaning |
| --- | --- | --- |
| Execution | `github-hosted`, `local-build` | Where the build steps execute. Hosted is the normal default; local is an explicit one-run override. |
| Target OS | `current`, `other`, `both` | Linux and/or Windows target relative to this workflow's Linux build host. |

The source revision is the selected Vapor-Client root commit and its pinned
recursive submodule graph. Source acquisition uses Vapor's system-Git provider;
build/staging use Vapor-managed Cargo. An optional exact 40-character root SHA can be
used to select a commit independent of the workflow ref.

The Vapor-managed Developer environment is the build system: its pinned
toolchain, build commands, and Cargo target outputs live under Vapor ownership;
compatible system Git remains a host prerequisite. A Developer can invoke the same build/check task graph
locally without GitHub Actions. GitHub Actions is an optional orchestrator
that can request those same operations.

For GitHub to dispatch a job to a developer machine, that machine also needs
the GitHub Actions runner agent. This is only a dispatch bridge, not another
Vapor/toolchain installation. Vapor should provide one-button enable/disable
and removal for that bridge; removing it must unregister and remove the runner
files while preserving the Developer tools and Cargo target cache. The
`local-build` choice currently requires a Linux self-hosted runner with the
`vapor-build` label to be registered and online. It must not silently route to
GitHub-hosted hardware. Local runs must use the existing Developer setup and
canonical, Vapor-inferred User Data paths; they must not redownload setup or
reconcile/install the toolchain on every job. Local runs do not use sccache or
a remote cache.

Target selection controls compilation/staging only. A release always produces
both Linux and Windows payloads and validates each on its native OS before
signing, publishing, or deployment. Cross-compiling a target does not count as
that target's runtime validation. Native checks can use a matching physical
host, a full VM running the target OS, or a native hosted runner. A container
that shares the host kernel does not count as cross-OS runtime validation.
macOS is outside this workflow.

After the build/stage job, the current dispatch uploads that exact staged
output once. Matching native Linux and/or Windows jobs download it and run the
setup executable's sidecar-free `--help` smoke; neither native job recompiles.
These checks prove the selected compiled setup binary starts on its target OS.
They do not prove a full installation or product runtime. Full signed-candidate
install gates remain required before a stable release is publishable.

There are no per-scenario tags such as `local-build-<label>`; use the workflow
dispatch selectors for each run. Stable release triggers continue to use the
required hosted/release path and cannot skip a platform gate.
