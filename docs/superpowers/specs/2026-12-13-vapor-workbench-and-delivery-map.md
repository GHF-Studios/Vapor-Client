# Vapor Workbench and Delivery Map

**Status:** Target architecture map, derived from current behavior and owner intent.
It replaces neither product-specific implementation plans nor release policy.
Use it to scope the next implementation plans; do not treat the current workflow
graph or filesystem layout as the target.

## Purpose

Vapor is a local-first workbench for developing and operating the Vapor
ecosystem. It gives one coherent place to select projects, understand their
state, run supported tasks, inspect results, and request remote collaboration
or delivery. The website and product applications remain valid places to be;
GitHub, IDEs, shells, and host package managers are providers or tools rather
than the required center of the workflow.

The system must remain useful when GitHub and Vapor servers are unavailable.
Local work starts locally. Remote services never dispatch work back to a
developer machine.

## Map 1 — products and repositories

```text
GHF-Studios organization
├── Vapor-Client          Vapor desktop app, CLI, GUI, setup, local workbench, client release
│   ├── Vapor             shared Rust libraries and provider contracts (pinned submodule)
│   ├── Vapor-CLI / GUI / Installer / Studio / Steam Entrypoint / Examples
│   └── release + local task integration
├── Vapor-Platform-Server independent platform-server product and deployment
│   ├── independently deployed server services, including Vapor-Artifact-Server
│   └── deploy/recovery orchestration for the server host
├── Vapor-Registry        reviewed machine-readable identity/permission data
├── Loo-Cast              independent product and Steam delivery lifecycle
├── [Vapor umbrella?]     future ecosystem grouping/entrypoint (decision deferred)
└── [shared workflows?]  only if repeated GitHub-specific glue justifies a repo
```

Repository names above describe product boundaries, not a requirement to merge
repositories. The current Vapor-Client superworkspace pins shared Vapor
components; the Platform Server superworkspace pins independently deployable
services. The umbrella repository, shared workflow repository, registry, and
shared code library have distinct jobs and must not be conflated.

| Product/repository | Owns | Does not own |
| --- | --- | --- |
| Vapor-Client | Local workbench, setup lifecycle, shared task execution, client packaging and release | Platform Server deployment; Loo-Cast release |
| Vapor shared libraries | Reusable domain, protocol, and provider code | Product policy that belongs to a client or server |
| Vapor-Platform-Server | Its server product, configuration, and named-environment deployment | Client release or developer-machine orchestration |
| Vapor-Artifact-Server (Platform submodule) | Artifact storage, immutable release data, availability facts | Workspace semantics, builds, or branch policy |
| Vapor-Registry | Reviewed identities, first-party app metadata, permission grants | Runtime service implementation or Steamworks enforcement |
| Loo-Cast | Game/product content and its own distribution | Vapor platform/server release lifecycle |
| Shared workflow repo (optional) | Small reusable GitHub adapters only | Canonical build/test/package implementation |

Do not create a shared workflow repository merely to centralize YAML. First
make the task contract and runner in Vapor-Client reusable; then extract only
duplicated GitHub glue if actual use across Client and Platform Server warrants
the additional versioning and access boundary.

## Map 2 — selected Vapor root

The user explicitly selects an absolute root on any supported volume. Vapor
does not infer a root from the home directory, XDG, LocalAppData, or the system
drive. Linux and Windows share relative names; executable suffixes are the only
expected filesystem difference.

```text
<VAPOR_ROOT>/
├── apps/                 installed Vapor products and immutable app releases
├── bin/                  Vapor-owned launch shims
├── cache/                downloads and disposable caches
├── config/               Vapor configuration and selected-root metadata
├── data/                 setup, source inventory, registrations, task state
├── diagnostics/          bounded local operation diagnostic records
├── development/          local development-session history and telemetry
├── docs/                 generated local Vapor documentation site
├── keys/                 local Vapor infrastructure keys; excluded from exports
├── logs/                 Vapor operation logs
├── output/               named build/package/deploy outputs
├── platform/             Platform integration state, including SSH access
├── sources/              registered first-party Superworkspace checkouts
├── steam/                SteamCMD-owned login and runtime state
├── targets/              Cargo roots, partitioned by build host/workspace
├── tmp/                  bounded task and transaction temp space
└── tools/                managed Rust/Cargo, SteamCMD, and related tools/state
```

Rules:

- Every Vapor-owned persistent file and ordinary task temporary file derives
  from this root. Child processes receive explicit root-relative paths and
  managed environment variables.
- `VaporRootLayout` is the sole code-level authority for these relative
  locations. Cargo target, Rust toolchain, application-release, state, and SSH
  access path construction delegate to it. There is no `VaporUserDataLayout`
  alias, `VAPOR_USER_DATA_ROOT` fallback, or `VAPOR_HOME`-as-root fallback;
  APIs name the selected root directly. Active releases resolve from
  `VAPOR_ROOT` or the executable's marked root. A root-local launcher in
  `<root>/bin` discovers the nearest marked root, so a verified root copy remains
  independently launchable without a home-directory pointer. Do not retain a
  parallel compatibility API during the pre-alpha path reform.
- Launch context keeps root identity and installed-app identity separate:
  `VAPOR_ROOT` selects the relocatable root; `VAPOR_INSTALL_ROOT` names the
  active app release beneath `<root>/apps/vapor/releases/`. Shared tools reject
  active-release paths outside that subtree and do not infer a root from the
  user's home or a machine-wide locator. This distinction does not rename the
  app-release marker or the internal installation model in this slice.
- Local infrastructure credentials belong below `keys/` with restrictive
  permissions and stay out of repositories and portable setup exports.
  Platform SSH access state belongs below `platform/ssh-access/`.
- Setup may run from a downloaded bootstrap outside the selected root, but
  installation writes the stable launcher inside `<root>/bin`. The launcher
  discovers its marked root from its own location; invoke it by its explicit
  path or through a user-created shell alias. Vapor does not edit shell
  profiles, global PATH, the Windows registry, user environment variables, or
  home-directory root locators. Updating replaces app-owned release files;
  uninstall removes the root-local launcher and app releases while preserving
  the rest of the selected root unless the user chooses the separate erase
  operation.
- The root-local launcher resolves its root from its own location or an
  explicit `VAPOR_ROOT`, exports that root to child processes, and travels with
  a verified root copy. Steam/depot launchers are separate product-owned
  integrations and must supply root context without restoring global Vapor
  state.
- Host facilities and explicitly OS-owned dependencies remain OS-owned. Git
  detection may find a compatible system Git; otherwise Vapor explains how to
  install it through the OS. Vapor does not build or silently vendor Git.
- SteamCMD is a managed Developer tool. The Steam desktop client is not a
  prerequisite for ordinary Vapor setup or development.
- First-party sources managed by Vapor live in `sources/`. An explicitly
  opened external project remains user-owned; Vapor must not silently move it.
- Build selection has two user-facing axes: Cargo profile (`debug` or
  `release`) and runtime target (Linux or Windows). Vapor's Cargo roots are
  `<root>/targets/<build-host>/<workspace-id>` (Core uses `core` instead of a
  workspace ID). Cargo owns its profile and explicit target-triple layout
  beneath each root; Vapor does not add another target or profile directory.
  A storage-directory name is never a build profile or target selection.
  Target cleanup is an explicit Vapor operation. Avoid ad-hoc target overrides
  that create duplicate copies of the same workspace build state.
- `targets/path-reform` is a legacy manual `CARGO_TARGET_DIR` cache, not a
  supported profile, runtime target, or canonical managed target root. Current
  managed tasks must not select it or create a new build dimension for it. Keep
  its existing files intact until the cache ownership/migration decision is
  explicit; do not copy it or seed another target from it.
- Managed staged Cargo artifacts use exactly one profile component:
  `output/<debug|release>/<project>/<runtime-target>/`. The Vapor development
  build action maps to Cargo's `debug` profile; do not append Cargo's profile
  directory again. Cargo's reusable build state stays under `targets/`; output
  is a regenerable staging area. Promotion reads only the canonical path; if
  staging is absent, rerun the Vapor build/stage task from the existing Cargo
  target instead of relying on historical output layouts.
- The current Linux and Windows layouts are evidence, not compatibility
  targets. Preserve their structural lessons (ownership boundaries, source and
  workspace relationships, expensive incremental state, and OS integration
  pointers), but do not reproduce the old directory trees or retain legacy
  paths solely for compatibility. Implement the canonical root layout directly.
- A clean install/reinstall into the explicitly selected root is a valid
  pre-alpha transition. Do not silently migrate legacy data. Preserve or reuse
  a specific existing artifact only when it has a clear owner and doing so
  materially avoids wasted work; Cargo state is an operational optimization,
  not a constraint on the target architecture. Review the old layout for
  structural insights before retiring it.

## Map 3 — setup and local workbench

```mermaid
flowchart LR
  GUI[Vapor GUI] --> CORE[Shared Vapor client/service]
  CLI[Vapor CLI] --> CORE
  BOOT[Setup bootstrap] --> CORE
  CORE --> ROOT[Selected Vapor root]
  CORE --> TASKS[Repository task descriptions]
  TASKS --> PROVIDERS[Git / Rust / SteamCMD / compiler providers]
  CORE --> IDE[RustRover project integration]
  CORE --> GH[GitHub provider, when online]
```

The shared service owns operation meaning, readiness, parameters, progress,
results, cancellation, and recovery. GUI and CLI are surfaces over the same
operations and state; neither implements a parallel workflow universe.

Keep three product lifecycles distinct:

- **Install Vapor:** acquire, update, repair, relocate, or uninstall the Vapor
  application under the explicitly selected root. Own the root-local launcher
  and the reversible command-discovery pointer. This does not choose Player or
  Developer role or provision role-specific tools.
- **Set up Vapor:** choose or change Player/Developer role and reconcile the
  tools and readiness required by that role. This does not install or remove
  the Vapor application itself.
- **Set up a workspace:** register/open source workspaces and keep project
  integrations such as RustRover configuration synchronized with the workspace
  graph. This does not change application installation or setup role.

These operations may be offered together in the UI when useful, but they must
remain independently callable, inspectable, and reversible.

| Lifecycle/task | Expected behavior |
| --- | --- |
| Install / update / repair Vapor | Use the explicitly selected root, verify or replace app-owned files, maintain the root-local launcher; preserve setup, sources, and useful incremental state |
| Uninstall Vapor | Remove app-owned releases and root-local launchers; preserve role setup, sources, and other selected-root data unless the user chooses the separate erase operation |
| Set up / repair Player or Developer role | Reconcile only the selected role's declared tools and readiness; do not install or remove the Vapor application |
| Promote / demote role | Change role through the same setup service and remove only tools owned by the role being removed |
| Set up / restore workspace | Register or restore source identities and synchronize project-local IDE settings; report uncommitted changes and non-transferable secrets/build state explicitly |
| Erase selected root | Preview all owned files and external pointers, then erase only after explicit confirmation |
| Build / test / check / format / package / local deploy | Run local Vapor tasks from registered source using selected root, managed tool identities, fixed profiles, and visible outputs |
| Git work | Expose local Git concepts with Vapor context and previews; use system Git provider; remote GitHub actions require explicit online operation |
| RustRover | Maintain project/module configuration from the workspace graph; never rewrite global IDE settings |

Repository task descriptions declare the supported task vocabulary and inputs;
the shared Vapor engine interprets them. They are data/configuration for the
engine, not copied per-repository workflow implementations. Vapor's interfaces
remain offline-capable for local facts and tasks; remote facts are marked stale
or unknown when disconnected.

## Map 4 — build, validation, publication, deployment

```mermaid
flowchart LR
  SRC[Committed source + submodule pins] --> LOCAL[Vapor local build]
  LOCAL --> PKG[Vapor package]
  PKG --> LTEST[Local checks / local deploy]
  LTEST --> CAND[Immutable candidate + provenance]
  CAND --> HOST[Optional hosted validation / signing]
  HOST --> PUB[Explicit publication to named destination]
  SRC2[Platform Server source] --> SBUILD[Vapor server build/package]
  SBUILD --> SDEPLOY[Explicit deploy to named server environment]
```

- A build is a local output, not an authority level or release. Package,
  validation/signing, publication, and deployment are separate operations.
- Vapor does as much work locally as practical and retains Cargo incremental
  state under the selected root. Cross-compilation is permitted when the
  declared managed toolchain supports it; a cross-OS package is not represented
  as natively executed on that host.
- Standalone archive assembly is a shared Vapor task, used by both local
  candidate creation and hosted release packaging. Native installation and
  ABI verification remain platform-specific gates; archive assembly does not
  imply that either platform has been executed or validated on the host.
- Local checks and dry runs must work without GitHub or Vapor servers when
  required source and tools are present.
- Hosted validation may use protected credentials and native Linux/Windows
  runners. It validates the exact candidate bytes and provenance; it does not
  rebuild them or dispatch work back to the developer machine.
- Both required native platform gates must pass for a paired Vapor Client
  release. A missing platform is a failure, never a silently successful skip.
- Publication is an explicit promotion to a named destination. Vapor download
  distribution and Steam depots are distinct providers.
- Platform Server deployment is independent from Client release publication.
  Loo-Cast has its own lifecycle.
- The release-signing/trust model and candidate handoff must remain explicit;
  local build success alone does not grant publishing authority.

## Map 5 — GitHub Actions' narrow role

Actions is the hosted adapter and credential boundary. A workflow should only
need to:

1. accept a named, explicit operation and validate its inputs/ref;
2. obtain a trusted Vapor runner/pipeline version and exact source/candidate
   identity;
3. invoke the shared Vapor task contract on its own hosted runner when hosted
   execution is required;
4. provide scoped credentials, approvals, retention, and upload/download
   handoffs for that operation;
5. report the task result and artifact identity.

Each hosted job selects an explicit ephemeral Vapor root below the runner's
temporary directory. It must not infer the product root from the runner user's
home directory; source checkouts and all Vapor-managed job state derive from
that selected root.

Build/test/package/release rules live in Vapor's task engine and versioned
repository task descriptions, not duplicated YAML shell blocks. Client and
Platform Server workflows remain separate entrypoints because their outputs
and authorities differ. Shared reusable workflow code is limited to mechanics
that truly repeat. Self-hosted runner registration and remote-to-local
dispatch remain retired.

Initial repository-task contract: each repository stores named recipes in
`tasks/NAME.vapor`, one Vapor task step per line. CLI and GUI submit one typed
`RunTask` action to the Vapor Client service; the shared application layer
validates every line before execution and owns step execution, progress,
cancellation, and results. The initial grammar supports managed SDK `fmt`,
`check`, and `test`, release builds, and standalone staging with declared or
explicit targets. SDK paths must remain inside the open repository, explicit
targets must be declared by its workspace manifest, and arbitrary shell
commands are rejected. Preview validates the recipe and reports the ordered
steps without running them. Extend this small contract only for a real task
requirement.

Current integration evidence: Client run #131 (`49284837424`) successfully
selected `/home/runner/work/_temp/Vapor` and `D:\\a\\_temp\\Vapor` as explicit
runner roots, installed signed Vapor 0.1.14, created each Superworkspace, and
checked out the pinned sources. Run #131 failed on Linux because the lane had
prepared only Rust/Cargo instead of the Developer role; Windows also reported
that the Vapor Client service exited with status 0. Run #132 (`49286732951`)
confirmed full Developer setup succeeds on Windows, but the same task failure
persists and its service log is not yet surfaced. Linux then exposed Tracy's
need for detected X11/Wayland capability during Developer provisioning. Current
workflow edits provide virtual X11 before Linux setup and surface the Windows
service log on failure. Run #133 (`49287690788`, commit `4030e2b`) confirmed
Developer setup and source checkout on both runners. Linux then failed because
the virtual display was stopped before the task started; the task now keeps
Xvfb active for its full run. Windows still exits with status 0 after its
15-second idle period, while its service log is empty. Source now records
privacy-safe service lifecycle events in that log so a signed candidate can
show whether the task request arrived and why the service became idle. The
updated task wrapper and diagnostic candidate still need paired hosted
validation.

## Evidence from the current map

### Historical baseline and latest update — 2026-12-13

Selected-root API cleanup: removed `VaporUserDataLayout`, user-data-root
accessors and constructors, compatibility spellings on `VaporRootLayout`, the
old `VAPOR_USER_DATA_ROOT` environment fallback, and related facade exports.
Core, providers, client process setup, source state, Cargo, toolchain, content,
and uninstall flows now pass the selected root directly. CLI, Installer,
Steam Entrypoint, and shared setup helpers use the same contract. The retired
`user-data/` child is no longer recognized as a separate owned root; it is
outside the supported layout. Superworkspace validation accepts either the
selected root itself or a disjoint external workspace, not the old split
`~/Vapor` plus nested `user-data/` arrangement. Workspace tests pass on Linux;
Windows runtime behavior remains unverified.

Cargo path clarification: `debug` and `release` are Cargo profiles. A
`CARGO_TARGET_DIR` is the parent that Cargo fills with profile and, when
cross-compiling, target-triple directories. The local `targets/path-reform`
directory is a manual build target override, not a profile name or canonical
Vapor target layout. Existing Cargo fingerprints can embed the target path, so
renaming or copying that tree can force rebuilds; reconcile its use before any
cleanup or migration.

### Latest evidence — 2026-12-15

- Client candidate `05352636b265cc1495c79bf8ec1a3291008f45be6e7024b131d93ec23c703a39`, built from source commit `5600d53`, passed signed candidate verification and both native Linux/Windows install lifecycle gates in run #142 (`49487290030`). Publish-only run #143 (`49497411896`) initially hit GitHub API HTTP 502 while verifying the prior run; retrying only failed jobs succeeded. Publication then passed its detached Windows setup smoke and retired the temporary role bootstrap. The live downloads page now advertises `0.5.0-pre-alpha-0.1.16` on both Linux and Windows. No rebuild occurred during publication. Setup archive SHA-256 values on the live page: Linux `2e9e5a3fd71765435b78c24254c5fa0b1af77ba8f3a94d2e1547c663b34ada7b`; Windows `ad5b3948091890e58c956ca05fcd603d75de089880a1e81980459142ccb95ec3`.

- Manifest ownership split is pushed across Vapor `4e131a4`, Vapor-CLI
  `a69a6a9`, Loo-Cast `cd3f03e`, and Client `c393155`. Loo-Cast identity now
  comes from its Workspace; Steam publication policy lives in
  `Steam-Delivery.vapor.toml`. The GUI classifies that file separately and no
  longer treats retired `App-Source.vapor.toml` as a Vapor manifest. The
  `vapor_ide_ui` library suite passes (122 tests).
- The Client’s explicit-root relocation command and UI are pushed through
  Vapor-Installer `2adc99d`; its library suite passes (36 tests). No live root
  copy or data migration occurred.
- Platform Server CI exposed two setup requirements after the task-parser
  header was removed. Run #363 accepted the current task syntax and passed 232
  helper tests, then failed because CI installed Rust without promoting Vapor
  to Developer role. Commit `c45c663` changed both native setup lanes to run the
  full Developer setup. Run #364 then completed Windows recovery and all 233
  Linux helper tests, but Linux task execution still lacked Tracy's required
  X11/Wayland display. Commit `451f0e9` wraps Linux setup, task tests, and release
  packaging in Xvfb and adds a workflow regression test. Platform run #365
  (`49441516429`, commit `451f0e9`) passed Developer setup on both hosts, Windows
  recovery, all 234 Linux helper tests, the full Vapor-managed Platform Cargo
  test task, Linux release packaging, and artifact upload. It produced
  `vapor-node-agent-linux-x86_64` (2.66 MB, SHA-256
  `a3d75f243c8d766d5b289fc19594553697ebb503d84ef693f745c13150350d14`). This CI
  publishes a workflow artifact; it does not deploy the Platform Server. The
  `task-version 1` header remains deferred until the signed bootstrap contains
  its parser.
- The earlier concern that the published Linux runtime omitted
  `vapor-steam-provider` is stale: the current stable `0.5.0-pre-alpha-0.1.15`
  manifest signature verifies, and streaming its 115.9 MB runtime archive shows
  both `vapor-entrypoint` and `vapor-steam-provider` under the Linux bin path.
  Archive SHA-256 matches the signed manifest (`ed135a567e6b9c6f4caf98b5891c72417743f7a43fef766d6c61a10fa819c78c`).
- The Linux Cargo target audit now measures `targets/path-reform` at 44 GiB and
  the managed hashed target at 56 GiB. Both use the same Rust release but have
  distinct Cargo fingerprints; current managed tasks select only the hashed
  root. Keep both intact pending a deliberate cache-ownership decision. The
  `path-reform` name is neither a Cargo profile nor a runtime target.
- Client pushes do not automatically start an Actions run: both Client build
  workflows currently expose manual dispatch. The manifest/GUI tests above
  were run locally against the existing HDD debug target; no paired release,
  deployment, or Client binary build was started by this slice.

### Release evidence — 2026-12-14

Release version collision: Client run #140 (`49351750735`) validated signed
candidate version `0.5.0-pre-alpha-0.1.15` and passed both native install
gates. Publish-only run #141 (`49352563939`) correctly refused to overwrite
the different immutable release already stored under that version. This was a
version allocation failure, not a signature failure. Client commits
`b8d05b6`, `54878aa`, and `ba095d9` add an early preflight before native gates:
verify both signed active manifests, read each platform's complete immutable
version index, require the candidate to be the next version, and fail closed
if either exact immutable manifest path already exists or cannot be checked.
The paired publisher remains the atomic final guard. The focused release suite
passes 91 tests locally. All three commits are present on `dev`; a complete
paired signed release has not yet validated this preflight.

The source/delivery ownership mismatch found during live inventory is
resolved. Vapor-Client uses `Source.vapor.toml` for checkout identity and
`Product.vapor.toml` for the shipped Vapor identity. Loo-Cast uses
`Workspace.vapor.toml` for source/workspace identity and
`Steam-Delivery.vapor.toml` for Steam policy. Steam beta upload configuration
uses the `dev` branch name to match GitHub. Historical plans retain retired
filenames only as migration history.

The user-selected Linux root remains `/mnt/storage_alpha/Vapor`; no Cargo
target or project files were migrated. Its existing `targets/path-reform`
directory is still only a historical cache name, never a build profile. The
home-side `/home/leslieghf/Vapor` directory is not a second source checkout;
its RustRover files and superworkspace marker remain untouched. One expired
Nov 24 two-hour host-inspection SSH key was removed after confirming it was
distinct from the current root-managed Platform key and had no active source
or state references. Windows root/install behavior remains unverified.

The run #109 packaging failure and `478741f` correction below are historical
baseline evidence. Subsequent packaging work has now been merged to `dev`:

- Vapor PR #16 merged as `d04938ad0681493b285673b1bb7b77960d6564ec`.
- Vapor-CLI PR #4 merged as `1c596c16ca6138196eb11e3d190a1f937d2c4aee`.
- Client PR #54 merged as `be10b798d482bf5c00a4851559c1bc55d59bc38d`.
- The three PRs had no GitHub checks configured; focused local tests passed.
- Client stable-release run [#110](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49058709133)
  succeeded, but ran on the pre-merge Client commit `f2bade1`. It built and
  staged a candidate, packaged it using the previous workflow implementation,
  and passed Linux setup smoke. Signing, exact-candidate verification, both
  signed native install gates, publication, and post-publication smoke were
  skipped. Its Windows smoke was skipped because that job ran on Linux.
- Thus #110 is neither validation of PR #54's Vapor-owned archive command nor
  a complete paired release. Run #111 below validates the merged archive
  command; a real release additionally requires both native signed-install
  gates and explicit publication from `main`.
- Candidate run [#111](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49064939030)
  completed successfully from `dev` in default candidate mode. Linux and
  Windows build/stage lanes and standalone packaging/validation succeeded.
  Candidate signing, the signed-candidate install lifecycle on both native
  operating systems, publication, and post-publication smoke were skipped by
  candidate mode. This validates the merged archive command, not the complete
  paired release gate.
- Live root inventory on 2026-12-13: `/mnt/storage_alpha/Vapor` is the
  selected root and contains the existing `targets/path-reform` target. The
  registered source home has now been copied to `/mnt/storage_alpha/Vapor/sources`
  and hash-verified; `data/state/sources.toml` stores the active Client path as
  `sources/Vapor-Client`. A later comparison found no unique source work or
  commits in the old `/home/leslieghf/Vapor/sources` mirror; that duplicate has
  since been removed. No Cargo output was moved or copied.
- Structural lessons retained from the superseded Linux layout: first-party
  checkouts lived in `~/Vapor/sources`; installed releases, managed tools,
  Cargo targets, and staged output lived in XDG-managed `~/.local/share/vapor`;
  a much smaller `~/Vapor/user-data` held separate SSH/Platform integration
  state; shell configuration and root locators were external launch pointers;
  and Steam-owned content was outside Vapor's runtime home. Those paths had
  distinct owners even though the split made the setup feel fragmented. The
  selected-root design consolidates Vapor-owned state under the chosen root
  while retaining purpose-specific subdirectories; it does not turn everything
  into an undifferentiated `userdata` folder or absorb host/Steam-owned data.
  The stale absolute release path in shell startup also proved that a correct
  root locator is insufficient unless every launcher resolves through it.
- Live shell inspection found that the old `~/.local/share/vapor` install had
  a 23 GiB data tree while `.profile` and `.bashrc` still pinned PATH to its
  `0.1.1` release. The selected-root pointer already referenced the HDD root,
  but the shell therefore launched the stale install. Root selection must
  register a root-independent command shim and update marked PATH blocks before
  changing the locator; the lesson and implementation are recorded in the
  standalone runtime workstream.
- The installer now registers a stable Linux user shim and marked PATH block;
  Windows has the matching `.cmd` shim and user-PATH registration. Linux
  formatting and installer tests pass, and a clean login shell resolves the
  shim to `/mnt/storage_alpha/Vapor/apps/vapor/releases/0.5.0-pre-alpha-0.1.7`.
  After capturing the legacy-layout evidence, the old 23 GiB XDG Vapor tree and
  stale `~/.config/Vapor/home.path` were removed. Post-removal local Client
  deployment still succeeds from the selected root. About 9 GiB was physically
  reclaimed from the OS drive; Windows behavior is not yet runtime-verified.
- The persisted Superworkspace field initially pointed to the unrelated
  ChatGPT workspace, while active/known source fields already resolved beneath
  this root. The deployed CLI previewed that mismatch, then `source repair
  --write` changed only the Superworkspace field to `.`. `source status` now
  reports the Client source open, all 7 Cargo workspaces, and 17 discovered
  saved sources; no checkout moved.
- Cargo target audit (2026-12-13): managed code writes workspace targets under
  `<root>/targets/<build-host>/<workspace-id>`; Cargo adds profile and explicit
  target-triple directories beneath that. Five workspace target IDs currently
  occupy about 33 GiB. The separate manually selected `targets/path-reform`
  cache occupies about 34 GiB and is not selected by managed build code. Its
  fingerprints contain many of the same crate names, but that does not prove
  the compiled artifacts are interchangeable or reused. Neither tree was
  moved or deleted; keep both until the target-tree ownership decision is made.
- Core now exposes an explicit preview/apply source-home migration, and CLI
  exposes `source relocate-home PATH [--write]`. The operation copies to the
  selected root, verifies tree contents and relative Git metadata, then
  repoints only registered roots inside that source home. It retains the old
  copy and refuses symlinks, absolute Git pointers, and conflicting target
  contents. Focused Core tests pass (18/18); the CLI incrementally builds on
  the existing target. An installed older Client service still needs a local
  update before it can consume the newer root-relative source registry without
  an explicit workspace override.
- The first root-relocation slice now stores Vapor-root-owned source registry
  paths relative to the selected root, while keeping external project paths
  absolute. All 15 focused source-state tests pass on the existing HDD target.
  A follow-up now provides an idempotent preview/apply repair for existing
  absolute registrations already inside the selected root, without moving any
  checkout. Vapor PR #18 (`d94ee70`) adds the shared Core operation, and
  Vapor-CLI PR #5 (`af7371a`) exposes it as `source repair` and
  `source repair --write`. Core source tests pass 16/16 and the CLI check
  passes using the same existing HDD target. The Client integration branch
  `codex/source-registry-repair-2026-12-13` pins both actual merged submodule
  commits and merged as Client PR #56 (`fd29044`). No GitHub checks were
  configured; focused local tests and the CLI check passed. This is still not
  a full root migration: source-checkout relocation and the wider root-owned
  path inventory remain open.

- Run #109 (Client, `3dc5532`) built and staged both native platforms. Linux
  sidecar-free smoke passed; the Windows build job's Windows smoke passed. A
  differently named Linux-workflow Windows smoke job was skipped because it
  was not applicable to that Linux runner. Candidate sign/validation/publication
  was skipped because the run was a development candidate.
- Packaging then failed because the workflow combined only the Linux target
  directory into the Windows stage and invoked the Linux packager on the wrong
  root, where its launcher was absent.
- A regression test and workflow fix were committed/pushed as Client dev commit
  `478741f`; it preserves separate Linux and Windows stage roots. This fixes
  the observed wiring defect but has not yet been validated by a new Actions run.
- Existing explicit-root, local-task, and release-candidate specs provide
  useful requirements, but their separate, historical implementation states
  show why the target maps above should be the single reference before the next
  broad implementation tranche.

## Current task/delivery implementation checkpoint — 2026-12-13

- The reusable Client workflow's workspace-check loop is now a source-controlled
  Vapor script, `release-workspace-check.vapor`. Its first live run exposed that
  SDK commands need to resolve workspace paths from Vapor's selected source
  cursor, not the installed app directory. SDK dispatch now supplies that source
  context when available, while preserving source-free SDK commands.
- Release build-and-stage sequencing is now represented by three versioned
  Vapor scripts: `release-build-linux.vapor`, `release-build-windows.vapor`,
  and `release-build-both.vapor`. Both the reusable Linux build workflow and
  the native Windows release job invoke these versioned tasks; Actions supplies
  hosted X11 where needed, then checks and uploads staged output. The Windows
  job no longer duplicates the root build/stage command arguments or ordering.
- Verification: the full Vapor Cargo workspace and Installer workspaces pass;
  the 161 Vapor-CLI library tests and 80 release-helper tests pass. All five
  workspace checks passed through both the built CLI and the
  installed release CLI in the same source-directory context used by Actions.
  Each build task dry-runs through the installed CLI. Formatting and diff
  checks pass. A Windows GNU/LLVM target check also passes with the managed
  LLVM-MinGW compiler and the existing selected-root debug target; it caught
  and fixed a Windows-only UTF-16 slice-prefix type error in SDK argument
  handling. The Windows release-task boundary regression test passes, and the
  installed CLI dry-run prints both expected Windows task commands. No release
  build, publication, deployment, or remote Actions run was started. Checks
  reused existing selected-root debug targets; no additional Cargo profile or
  target root was introduced.
- The `.vapor` command scripts are a first task vertical slice, not yet the
  complete task-description contract. The IDE Run menu now dispatches the same
  workspace `Build release` and `Validate` operations as the CLI; GUI access to
  app/depot and standalone archive packaging, portable task inputs, and the full
  Linux/Windows release gates remain incomplete and unverified.

- GUI project selection now uses the existing shared `WorkspaceProjectSelection`
  service contract. The IDE Run menu supports all projects, installable
  projects, or one exact named Cargo workspace; an empty name is rejected
  before dispatch. Focused mapping coverage and all 120 `vapor_ide_ui` tests
  passed. The local Client deployment completed, and the installed
  `vapor-gui` binary contains the new project-selection labels. `Vapor-GUI`
  commit `b090169` and Client pointer commit `eaa80b0` are pushed to `dev`.
  This advances GUI/CLI interoperability for workspace tasks; broader release
  task inputs and paired native release gates remain open.

- The IDE Run menu now also exposes `Package configured targets` and `Deploy
  built Vapor locally` when the open root is the Vapor standalone source. Both
  call the existing shared workspace actions and are disabled while edits are
  unsaved or another operation is active. An unspecified package target list
  now resolves from `Workspace.vapor.toml`; explicit target lists continue to
  override that default.
- The Client Service accepts the empty package-target request as the
  workspace-default sentinel, while continuing to validate explicit target
  triples. GUI delivery controls also refuse to run while another workspace
  operation is pending.
- Verification: all Vapor workspace tests passed after making the discovery
  test fixture place temporary executables outside the selected marked root;
  all 121 `vapor_ide_ui` tests and all 15 launcher UI tests passed. The first
  broad run exposed this fixture-only failure because Vapor correctly sets
  managed task temp paths below its root. Formatting and diff checks passed.
  The service regression tests cover omitted and malformed explicit package
  targets. Final `vapor client deploy local` completed through its source-built
  authority; installed `vapor-gui`, `vapor-ide`, and `vapor-client-service`
  were refreshed, and the GUI binaries contain the new delivery actions. No
  publication or hosted CI run was started.

### Local build versus publication boundary — 2026-12-13

Vapor's optimized `release` profile is now allowed for local build/run work.
This only creates or locally promotes artifacts. SteamPipe and Workshop uploads
remain guarded by the designated hosted Steam publishing job and its scoped
credentials. The build-only Actions workflows no longer set the Steam-publication
marker. Focused Core, Client provider, and SDK Core test suites passed against
the existing HDD target (336 / 85 / 10 tests respectively); no new target,
publication, deployment, or remote Actions run was created.

## Migration order

1. Keep this target map as the architecture reference; resolve any owner
   corrections before making broad structural changes.
2. Inventory existing implementations and choose which are foundations,
   adapters, or obsolete paths. Preserve the existing HDD Cargo target; do not
   create a second cold target merely to establish caches.
3. Finish the explicit-root and shared setup/task contracts, then connect GUI
   and CLI to the same service operations.
4. Move repository build/package semantics into the shared Vapor task model;
   reduce Actions to hosted entrypoints and gates. Keep Client, Platform Server,
   and Loo-Cast delivery independent.
5. Validate focused behavior locally, then dispatch a paired Linux/Windows
   hosted validation and publish a reviewable build only after both required
   lanes pass.

## Open design questions

### Manifest ownership and names — target contract (2026-12-15)

The root configuration surface is not one coherent manifest system today.
Several different file families overlap or carry the same identity fields:

| Current file family | Current role | Observed overlap |
| --- | --- | --- |
| `App-Source.vapor.toml` → `Steam-Delivery.vapor.toml` | Loo-Cast Steam product/depot selection, file allowlists, and runtime targets | Formerly duplicated Workspace identity; migration now removes that identity and uses top-level `[steam]` / `[runtime]` policy. |
| `Source.vapor.toml` | Vapor-Client source checkout identity | Identifies the repository and is a source-root marker; it does not declare the shipped product. |
| `Product.vapor.toml` | Shipped Vapor product identity | The single identity source for release and installation lifecycle references. |
| `Standalone-Release.vapor.toml` | Standalone payload, bootstrap, and target policy | References Product; owns release policy, not source identity or installation state. |
| `Vapor-Home.toml` and `Vapor-Instance.vapor.toml` | Selected Vapor home marker and generated versioned package receipt | Reference Product; the instance receipt also records version and runtime target. |
| `App.vapor.toml` | Application/depot-root manifest | Retains the app/depot role and is not used as Vapor's runtime receipt. |
| `Workspace.vapor.toml` | Cargo/Vapor workspace identity, members, target and task-facing metadata | Repeated at repo and nested-workspace roots; may repeat project identity held by another root marker. |
| `Registry.vapor.toml` and content-specific `*.vapor.toml` | Registry identity and typed content identity | These are distinct entity descriptions, not app or workspace configuration. |
| `Standalone-Release.vapor.toml`, `Vapor-Instance.vapor.toml`, `Vapor-Build-Snapshot.toml`, `Vapor-Root.toml`, `Superworkspace.vapor.toml`, `release/*.toml`, `tasks/*.vapor` | Standalone release policy and generated package receipt, cache recipe, selected-root/superworkspace, target policy, and task definitions | Release policy references `Product.vapor.toml`; the instance receipt records product, version, and target. Other operational contracts still need a systematic schema/discovery review. |

`vapor_client_provider::manifest` chooses a typed identity role from filenames;
workspace parsing is separate in Core/SDK, and standalone release, home, and
instance receipt metadata have typed parsers. Discovery, docs, installer,
candidate packaging, candidate verification, and GUI recognition now consume
the canonical roles. The paired hosted candidate and publish-only runs (#142
and #143) validated and published the `.1.16` package for both native targets.
A separate Installer release-marker regression was found afterward and fixed
on `dev`; that fix still needs its own paired candidate.

The current cross-repository sample confirms the ownership ambiguity:

- Vapor-Client's `Source.vapor.toml` identifies the source checkout as
  `ghf-studios/vapor-client`; `Product.vapor.toml` identifies the shipped
  product as `ghf-studios/vapor`. `Standalone-Release.vapor.toml` references
  that product, while `Vapor-Home.toml` and generated
  `Vapor-Instance.vapor.toml` carry lifecycle references rather than duplicate
  identity declarations.
- Loo-Cast formerly repeated its root name, organization, version, and
  repository in both `App-Source.vapor.toml` and `Workspace.vapor.toml`.
  The migration removes the former identity and renames it
  `Steam-Delivery.vapor.toml`, which now owns only Steam app/depot policy and
  target matrix. `Workspace.vapor.toml` remains the repository/workspace
  identity and owns membership, toolchain, and run profiles.
- Platform Server keeps deployment/service inventory in
  `Vapor-Platform-Server.vapor.toml` and build/workspace metadata in a separate
  `Workspace.vapor.toml`; that split is a useful distinction, but the naming
  and schema conventions do not make the ownership obvious.

This evidence supports making identity ownership explicit and referencing it
from lifecycle-specific declarations. The user asked to proceed with the
reform, so the following is the chosen migration contract:

1. **Declare each identity once.** A source checkout, a workspace, an
   installable product, a registry, and a content artifact are separate
   entities where their lifecycles or ownership actually differ. Each entity
   has one authoritative identity declaration. Repeated identity strings are
   references, not additional declarations.
2. **Make lifecycle manifests name their subject.** Build/workspace settings,
   runtime installation metadata, release payload policy, Steam delivery, and
   server deployment are distinct lifecycle concerns. Each lifecycle document
   refers to the source, workspace, product, or service it operates on. It
   does not redefine that entity's name, organization, repository, or product
   ID.
3. **Keep one clear file role per manifest.** Source identity is not depot
   policy; product identity is not a release payload; workspace membership is
   not installation state. Prefer short, consistent role names over historical
   product-specific names. Generated installation metadata is a receipt of a
   particular product/version/target, not another identity authority.
4. **Do not force a one-to-one relationship.** One source repository may
   contain multiple Vapor workspaces, and one workspace may build one or more
   products. The declarations must represent those relationships directly;
   do not infer them from matching display names or repository paths.
5. **Keep typed content identity.** Registry and content manifests continue to
   describe their own entities. A workspace references registered content
   projects; Steam or other delivery metadata belongs to the product/delivery
   lifecycle that owns it.
6. **No prolonged compatibility layer.** Migrate parsers, discovery,
   templates, docs, tests, and all in-tree manifests together. Remove obsolete
   filenames and duplicate fields in the same migration. No alias filenames or
   legacy identity fallback are part of the target design.

The core manifest-role migration is implemented across Core, Installer, CLI,
GUI, candidate packaging, hosted archive verification, and user-facing docs.
The affected Rust suites and Python release-contract tests pass. Generated
Linux and Windows archives were inspected for product receipt, target, docs,
and examples, then the signed `.1.16` candidate passed paired native
Linux/Windows install gates and was published without rebuilding. The local
Linux Developer source listing distinguishes `vapor-client` and `loo-cast`.
The later Installer marker-validation fix is pushed to `dev` and passes its
37-test suite plus a local `.1.16` install smoke, but is not in the published
release yet; a paired candidate is still required for that fix.

The first source/delivery filename split is now implemented: Loo-Cast identity
comes only from `Workspace.vapor.toml`; `Steam-Delivery.vapor.toml` is a
strict policy-only file with top-level `[steam]` and `[runtime]`. The source
parser no longer recognizes `App-Source.vapor.toml` as identity, and there is
no filename alias. The old nested `[root.steam]` shape is rejected. This
removes one concrete duplicate identity and makes discovery independent of
Steam policy.

The broader migration replaces overloaded filenames/sections and repeated
fields with the contract above. Remaining role filenames and TOML keys still
need review against every consumer and fixture. This map is the architectural
authority for that plan; `manifest-schema.md` describes the implemented
baseline and must not be read as the target contract.

### Root-path authority progress — 2026-12-14

`VaporRootLayout` now exposes `resources`, `cache/downloads`, and `cache/extract`
in addition to the existing root locations, and root initialization creates
`resources/`. Rustup temp paths, Cargo build-lock error paths, snapshot
activation paths, Workshop staging, and service fixture-temp checks now derive
their root-owned directories through `VaporRootLayout`. More direct path
construction remains elsewhere and must be audited by distinguishing selected
Vapor-root paths from app-instance, source-workspace, and test-fixture paths.
Recent path passes add canonical accessors for managed SteamCMD, cross-compilers,
SteamCMD runtime state, development-session state, staging, installed Vapor
scripts, content, and output. SteamCMD discovery, environment reporting,
linker selection, content state, development sessions, cross-toolchain
readiness/install paths, candidate output, installer staging, and installed-
script lookup now use those accessors. Source-controlled scripts and workspace
content remain source-relative by design.

Do not rename files or merge schemas piecemeal. The reform needs explicit
ownership for source/repository identity, workspace composition,
installable-product identity, runtime installation, product delivery,
target/cache recipes, and content identity. The working direction to evaluate
is one authoritative identity declaration per entity, with explicit references
between related entities. Do not collapse a source repository, a workspace, and
a shipped product into one identity just to reduce file count; do not copy the
same entity identity into multiple lifecycle files. Keep delivery, cache,
tasks, runtime installation, and content metadata separate when they have
distinct owners or lifecycles. Generated install metadata must not become a
second source of identity. No compatibility alias layer is intended. Once the
boundary is settled, migrate code, examples, docs, templates, and tests
together.

These are intentionally bounded; do not let them reopen settled principles:

- Repository tasks use the deliberately small `tasks/NAME.vapor` format with
  a strict supported-step vocabulary. CLI and GUI now submit the same service
  action; keep the grammar small until a concrete task needs more composition.
- Should repeated GitHub-only mechanics live in a small shared workflow repo,
  or remain reusable files in an existing repo until duplication is proven?
- Which provenance/signing service contract is the smallest reliable hosted
  boundary for local candidates?
- Which root-owned source/workspace metadata is portable in a setup export, and
  how should external projects be represented without implying ownership?


## Paired candidate result — 2026-12-14

Candidate `0.5.0-pre-alpha-0.1.10` was built locally from Client `dev` and
validated/published as a signed Linux/Windows pair. Run [#116](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49187775542)
passed provenance, signing, and both native signed-install gates; run [#117](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49188105842)
published the exact signed bytes and passed post-publication Windows setup
smoke. The selected-root Linux release outputs were locally promoted without
rebuilding. The prior 60-commit estimate and “no integration PR” statement are
stale: Client PR #62 integrated the reform into `main` as `f0100da`.

## Update — 2026-12-14

- PR #63 fixed the malformed Windows `workspace-check` shell prelude and added
  a regression assertion; it merged to `main` as `85df42f`. The source fix is
  commit `ba31a55` on `dev`.
- Run [#118](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49190176740)
  exposed the typo. Run [#120](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49191383142)
  reached the corrected Windows workspace-check and completed Vapor, Vapor-GUI,
  Vapor-CLI, and Vapor-Installer checks; it was cancelled during the fifth
  workspace check to avoid repeating the full paired check after the targeted
  shell regression and syntax checks passed locally. Run [#121](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49192558119)
  also validated the `workspace-check` input, then was cancelled during lane
  setup before another check started. The generic build/stage labels were
  misleading in check mode; the current `dev` workflow now names both task lanes
  by OS and selected operation. The regression test passes locally; this naming
  update has not yet run in Actions. Neither run is a full paired workspace-check
  or a full CI pass.
- Local verification: all 16 tests in `release.test_vapor_candidate_publication`
  passed, the Windows check block passed `bash -n`, and `git diff --check`
  passed. No new Client build, local deploy, or publication was performed.

## Paired candidate result — Client task-manifest integration — 2026-12-14

Client PR #66 merged as `197114a` with source commit `e956966`. It moves
workspace checks and paired Linux/Windows build-and-stage recipes to
`tasks/*.vapor`, invoked by `vapor task run` from both local and hosted flows.
Run #125
built and locally deployed `0.5.0-pre-alpha-0.1.12`, then passed hosted signing
and native install lifecycle validation for Linux and Windows. Run #126
published the candidate for both targets.

This completes one paired delivery path, not the full root/workbench reform.

## Shared task operation — 2026-12-14

- `vapor_client_application` now parses the checked-in `.vapor` task language
  and runs SDK checks, release builds, and standalone staging through shared
  operations with progress, cancellation, and output reporting. The parser
  rejects shell commands and repository-escaping SDK paths; declared runtime
  targets are checked against the source manifest.
- CLI and GUI both submit `WorkspaceAction::RunTask` to the Vapor Client
  service. Preview validates the entire recipe and lists its steps without
  running commands. GUI task subprocess launching was removed.
- Focused verification passes against the existing HDD debug target: task
  parser tests (5), service tests (99), CLI tests (170), GUI tests (123), the
  protocol action round-trip, the task readiness regression test, and formatting
  checks. The build reports existing unrelated dead-code/unused-variable warnings.
- `vapor client deploy local` refreshed the Linux Developer installation at
  `0.5.0-pre-alpha-0.1.12` from this source. Running
  `vapor task run release-build-both --dry-run` through that install returned
  the expected two-step preview from the shared service. The final installed
  CLI/service also completed the five-step `release-workspace-check` recipe.
  This is a local Developer deployment, not a published release or hosted CI
  result.
- The hosted workflow still bootstraps the published stable Vapor CLI/service
  pair before invoking `vapor task run`. The newly shared `RunTask` action is
  available in source and the local Developer deployment, but the currently
  published bootstrap does not yet contain it. Consequently the workflow cannot
  validate this implementation from the current stable release; no hosted run
  was triggered for this change. The shared implementation is committed and
  pushed on the Client `dev` branch (`743670b`, with the Vapor, CLI, and GUI
  submodule commits pinned by that commit). The open Client PR #67 has no checks
  configured/reported for this head. Paired Linux and Windows hosted validation
  remains outstanding.
- The Client and its changed Vapor, CLI, and GUI submodules are clean after
  their commits. The Platform Server checkout has a separate existing edit to
  its Storage Box design note; it was left untouched. No new Cargo profile or
  target root was created for this verification; the existing HDD incremental
  target was used.

## Shared task catalog parity — 2026-12-14

Repository task discovery and recipe validation now live in
`vapor_client_application::list_workspace_tasks`. The CLI adds
`vapor task list [--workspace PATH]`; the GUI consumes the same catalog,
shows invalid recipe errors, and disables those recipes. CLI `task run` also
validates through the shared catalog before dispatching the existing service
action. The shared catalog tests (7), CLI library tests (170), GUI UI tests
(121), formatting checks, and whitespace checks pass. The local Developer
installation has been refreshed and its task-list command smoke-tested. This
is a small completed interoperability slice; delivery workflow simplification,
paired hosted validation, and the overall workbench/root reform remain open.

## Canonical state path cleanup — 2026-12-14

The selected root's only state path is `<root>/data/state`. Removed root-level
`state/` fallback and silent first-access import from version-specific App
Instance state; uninstall no longer triggers that migration. The old tree is
left untouched by ordinary reads. CLI bootstrap diagnostics use the same
canonical state path. Migration remains explicit if old data must be retained.
The live root already uses `data/state`, and no release-local state tree was
present. Core (337), product layout (32), and CLI (170) tests pass, along with
format and diff checks. The local Developer installation was refreshed from
source using the existing HDD target.


## Update — 2026-12-15 root-local entrypoint checkpoint

- Install/repair and the explicit `ensure-launcher` operation create a stable
  launcher inside the chosen root (`bin/vapor` or `bin/vapor.cmd`) and register
  it for command discovery. Linux uses marked shell-profile blocks; Windows
  uses the selected root's User PATH and `VAPOR_ROOT`. Setup role changes do
  not own this registration. Uninstall removes only the selected root's
  managed entries. Vapor root discovery uses explicit `VAPOR_ROOT` or the
  running executable's marked-root ancestry; the home-root locator is not
  consulted.
- Root relocation is now copy-and-verify only. The root-local launcher travels
  with the copy; relocation no longer writes or repoints an external home file.
  Previously-created `.vapor-root` files are recognized only by explicit
  erasure cleanup; they do not participate in current root discovery.
- The standalone runtime operation is named `ensure-launcher`: it validates
  the installed root and creates its local launcher; it does not switch a
  global current root. The active root is whichever root-local launcher or
  explicit `VAPOR_ROOT` launches the operation.
- Steam-depot launch from a fresh install still needs a product-owned way to
  supply the selected root; setup no longer creates a home locator for it. The
  existing Steam bootstrap chooser remains available, but this integration has
  not yet been redesigned or runtime-verified.

## Update — 2026-12-15 standalone package validation

- Standalone staging now includes the curated offline documentation site and
  Vapor-Examples source content required by `Standalone-Release.vapor.toml`.
  The examples payload is limited to its README, Cargo manifest/lockfile,
  workspace manifest, and content tree; Git internals and agent instructions
  are omitted.
- Locally generated Linux and Windows candidates were inspected under
  `/mnt/storage_alpha/Vapor/output/candidates/local-manifest-validation-pair/`.
  Both receipts identify `ghf-studios/vapor`, share version
  `0.5.0-pre-alpha-0.1.17+local.manifest-check.2`, and name their expected
  target. Both contain docs and examples and only their target runtime.
- The provider/core suites pass (452 tests combined); Installer's focused
  product-instance receipt regression, Rust formatting, and diff checks pass.
  These local candidates are unsigned, so actual Installer activation remains
  gated on hosted signing and paired native Linux/Windows validation.
- The source changes remain uncommitted and unpublished. The prior successful
  Client stable run #140 and following failed run #141 predate this package fix;
  neither validates it.

## Update — 2026-12-15 installation and setup boundary

- Vapor Core now names the Player workspace operation `prepare_player_setup`;
  the Installer service exposes the same `prepare_player_setup` name to both
  CLI and GUI. It prepares the Player workspace receipt and canonical
  Superworkspace; app acquisition, root launcher registration, and app removal
  remain owned by the independent installation lifecycle. Installer copy now
  calls command discovery “Vapor command registration,” not legacy integration.
- Linux command registration rejects a non-UTF-8 selected root instead of
  silently writing a lossy path into shell profiles. The regression test
  verifies the typed error and preserves the exact path.
- Focused local verification passed: Vapor Core (358 tests), Installer (37),
  and Installer UI (9). Installer and UI were rerun offline with the canonical
  Cargo home. All used existing root-managed debug target trees; no new profile
  or target root was created.
- The preinstalled CLI initially could not discover the current nested Vapor
  source layout. Rebuilding the source CLI on the existing debug target allowed
  `vapor client deploy local` to complete. Its Linux binaries were refreshed in
  the selected root's existing `0.5.0-pre-alpha-0.1.18` app instance; this is a
  local deployment, not a public release. Windows registration/runtime and a
  Windows local deployment remain unverified.
- The parent Client and nested Vapor and Vapor-Installer `dev` checkouts are
  clean with these changes committed locally. They remain ahead of their
  GitHub `origin/dev` refs; nothing in this update was pushed or published.

## Update — 2026-12-15 unified command and local deployment verification

- The top-level `vapor` CLI now routes setup, app lifecycle, workspace creation,
  source cloning, and RustRover operations through the bundled Installer
  service; native inspection/export/restore operations stay in the CLI where
  they already have a shared implementation. Linux and Windows launchers route
  `ide status|repair|sync|run` to the CLI while bare `ide` still opens the IDE.
- Source discovery now prioritizes the selected root's `sources/` checkout,
  avoiding the installed app release's decoy Superworkspace marker when
  commands are started from the root launcher. A successful local Client
  deployment refreshes the root-local launcher from the promoted app wrapper.
- Verification: `vapor_core` (358 tests), Installer core (38), Installer UI
  (9), Vapor CLI (177), product-layout (31), scoped formatting checks, Windows
  CLI cross-check with the managed LLVM-MinGW compiler, and Linux CLI build
  pass.
  A local `vapor client deploy local` completed and updated the selected root's
  existing `0.5.0-pre-alpha-0.1.18` instance. `vapor ide status` resolves the
  expected root/source and reports current project settings; the root launcher
  matches the installed wrapper. This is a local deploy only, not a public
  release.
- The deploy reused Vapor's workspace-specific target root under the selected
  HDD root. An initial manual Windows cross-check omitted the managed C
  compiler from `PATH`; rerunning with the provisioned LLVM-MinGW toolchain
  passed. The interrupted first deploy was stopped before completion and was
  then rerun successfully; no target data was deleted.
- The installed root-local `vapor` command is discoverable in a fresh
  interactive shell. Live `vapor --help`, `vapor setup status`,
  `vapor setup developer install --dry-run`, `vapor source status`, and
  `vapor app versions` all route through the selected root. The current setup
  reports Developer role, 15 current RustRover Cargo projects, and the expected
  seven-workspace source tree.
- A read-only local inventory found a stale 16 KB `~/.local/share/vapor`
  state/log tree. Its saved source path pointed to the old `/home/leslieghf/Vapor`
  workspace; the two saved composition entries were already present in newer
  root-local Studio state, and current root-local logs were being updated. No
  Vapor process was using the old tree, so it was removed. The separate old
  `/home/leslieghf/Vapor` workspace remains untouched: it has no source
  checkouts or Vapor root marker, but it does contain personal RustRover state
  and run configurations, including a stale absolute app-version path and a
  Loo-Cast configuration not present in the selected root. Reconcile those IDE
  files deliberately before removing that workspace.
- Local checkpoints: Client `613735c`, Vapor `efd219d`, CLI `c45139f`, and
  Installer `24ef6e0`. These repositories and their active worktrees are clean;
  their `dev` branches remain ahead of GitHub. Nothing was pushed or publicly
  published in this update.
  Windows runtime/install behavior and the broader delivery reform remain
  open; do not treat the Linux local deploy as a paired release.

## Update — 2026-12-15 RustRover run-config update stability

- Generated run configurations for the selected Vapor root now invoke its
  root-local `$PROJECT_DIR$/bin/vapor` launcher, so an app version update does
  not leave those configurations pinned to an obsolete versioned executable.
  External workspaces continue to use the selected installation's executable.
- Added focused regression coverage for both selected-root and external
  workspace paths. The complete `vapor_core` suite passes (360 tests), and the
  scoped formatting check passes.
- `vapor client deploy local` completed against the existing debug target and
  deployed into the selected root's existing `0.5.0-pre-alpha-0.1.18` app
  instance. `vapor ide sync` and `vapor ide status` both report the 15-project
  selected-root configuration as current; the generated Client Build run
  configuration uses `$PROJECT_DIR$/bin/vapor`. No second build profile or
  Cargo target was created, and no existing target was removed.
- This checkpoint remains local. No paired Windows release gate, public
  publication, or remote deployment was run.
- Removed the obsolete generated `targets/path-reform` Cargo tree after
  confirming current code resolves targets under
  `targets/linux/<stable-workspace-id>`. Its apparent size was 45 GB; the active
  71 GB `targets/linux` tree and current debug/release outputs were preserved.
  Filesystem free space increased by 45 GB after it finished reclaiming the
  removed tree's blocks.
- CLI setup documentation now calls Player and Developer **setup roles** and
  states that `vapor app ...` manages installation while `vapor setup ...`
  configures the installed instance. `git diff --check` passes; no app build was
  needed for this documentation-only correction.
- Local checkpoints now include Vapor `ec0debf`, Vapor-CLI `84ed6e6`, and Client
  parent `d247f0e` plus this follow-up. The worktrees remain clean and the
  branches are still local, ahead of GitHub.

## Update — 2026-12-15 RustRover run discovery follows the workspace graph

- RustRover run configurations for Vapor workspaces now come from the selected
  `VaporSuperworkspace` repository inventory, filtered to repositories declared
  as Vapor Workspaces. This replaces immediate-child filesystem scanning, so
  registered workspaces below `sources/` are included without another
  path-specific exception.
- Added a regression fixture with `sources/Loo-Cast/Workspace.vapor.toml`; it
  verifies that the generated run entry invokes the selected root's stable
  launcher and uses the root-relative workspace directory.
- Verification: the focused regression passes; all 361 `vapor_core` tests pass
  serially; formatting and diff checks pass. One parallel suite run had an
  intermittent Git-version assertion, which passed when isolated and in the
  serial suite.
- The local deployment operation compiled the updated Client binaries, but its
  source-authority promotion did not complete visibly in this session. The
  existing app instance has not been verified as updated; inspect the pending
  deployment authority before retrying. No public release or remote deployment
  occurred.
- Local Vapor submodule checkpoint: `92e83fa` (`fix(ide): generate runs from
  workspace graph`). The parent Client pointer and this progress record are
  still uncommitted; no changes were pushed.

## Update — 2026-12-15 local deployment completed

- Retried `vapor client deploy local`; the source-built authority completed and
  promoted the Linux Client binaries into the existing app instance
  `0.5.0-pre-alpha-0.1.18`. The temporary authority from the interrupted first
  attempt was verified unused and removed before retrying.
- `vapor ide sync` and `vapor ide status` now report current settings with 15
  Cargo projects. RustRover generated run configurations for Loo-Cast and
  Vapor Examples from their registered `sources/` workspace entries, using the
  root-local launcher and relative workspace paths.
- This is a local Linux deployment only. No public release, push, Windows gate,
  or remote deployment occurred.

- During the final IDE check, corrected the status hint from the unsupported
  `validate` command to the supported `vapor ide sync` operation. The existing
  CLI parser regression passes. Local CLI checkpoint: `8cfd06b`; refreshed
  local Client deployment is in progress.

- The follow-up local deployment completed. `vapor ide status` now reports the
  supported `vapor ide sync` hint, and the 15-project IDE configuration remains
  current. Both local-only changes are present in the selected app instance.
- Final local Vapor checkpoint: `1c1b48a` keeps the Superworkspace type import
  available on Windows as well as Linux. The Client parent pin is being advanced
  to this commit; no new rebuild was needed for the import-only adjustment.

## Update — 2026-12-15 live setup lifecycle check

- The selected-root app is installed and reports `0.5.0-pre-alpha-0.1.18` as
  active. `vapor setup status` independently reports Developer role, the same
  app/root pair, current RustRover state, and 15 Cargo projects. The app-version
  listing and setup inspection are distinct operations in the live CLI.
- Current Developer readiness: managed Rust, both cross-targets/linkers,
  SteamCMD, and Tracy report ready; managed OpenSSH is missing. No setup repair
  or provisioning mutation was run.
- Two UX gaps are now evidenced: linker readiness appears twice in the status
  summary, and `setup developer install --dry-run` prints only a generic
  precompiled-maintenance message rather than the concrete planned changes.
  Improve those before treating the setup flow as reviewable/recoverable.

## Security update — selected-root SSH authorization state — 2026-12-15

- Requester SSH keys, pinned host keys, and local status bearer proofs remain
  under `<root>/platform/ssh-access/`. Linux uses owner-only directory/file
  modes. Windows creates that directory with a protected DACL granting access
  only to the current user and SYSTEM; new secret files inherit that boundary.
  Existing state is secured before reads, and callers reject symlinked files.
- This closes the source-level platform permission gap. Linux regression tests
  and Windows cross-compilation pass; native Windows ACL behavior remains to be
  exercised before calling the auth portion fully verified on both platforms.

## Path audit — remove repository-local toolchain scratch — 2026-12-15

Removed the unreferenced `Vapor/aaaaaaaaaa.sh` diagnostic, which created
`.vapor/{cargo-home,rustup-home}` inside a source checkout and started by
running `sudo rm -rf .vapor`. No callers or current scratch directory existed.
Vapor's supported toolchain and Cargo state remain under the explicitly selected
root; no existing cache or target was moved or deleted.

## Runtime root identity — 2026-12-15

- `VAPOR_ROOT` is the movable selected root; `VAPOR_INSTALL_ROOT` identifies
  the active app release. Managed Rust/Cargo and Steam provider child processes
  receive both explicitly, and stale inherited `VAPOR_HOME` is removed.
- SteamCMD state belongs under `<VAPOR_ROOT>/steam`, never under a versioned
  app release. SDK status reports the app installation root and selected root
  separately. Root-local launchers require no global shell/PATH/registry
  mutation, and the lifecycle table above now reflects that policy.
- Existing HDD debug-target verification: Core 361/361, SDK Core 13/13, Steam
  provider 7/7, CLI formatting and `cargo check -p vapor_sdk_cli` pass. The
  Steam provider test asserts both root values and rejects ambient `VAPOR_HOME`.
  Native Windows runtime setup and root relocation remain unverified.
