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
drive. Linux and Windows share relative names; host executable suffixes and
OS-owned integration pointers are the only expected differences.

```text
<VAPOR_ROOT>/
├── apps/                 installed Vapor products and immutable app releases
├── bin/                  Vapor-owned launch shims
├── cache/                downloads and disposable caches
├── config/               Vapor configuration and selected-root metadata
├── data/                 setup, source inventory, registrations, task state
├── logs/                 Vapor operation logs
├── output/               named build/package/deploy outputs
├── sources/              registered first-party Superworkspace checkouts
├── targets/              Cargo target trees, isolated by workspace/target/profile
├── tmp/                  bounded task and transaction temp space
└── tools/                managed Rust/Cargo, SteamCMD, and related tools/state
```

Rules:

- Every Vapor-owned persistent file and ordinary task temporary file derives
  from this root. Child processes receive explicit root-relative paths and
  managed environment variables.
- OS integration is a small pointer/shortcut/registry entry to the selected
  root, never a second Vapor data store. A downloaded bootstrap may run outside
  the root only to establish it.
- Host facilities and explicitly OS-owned dependencies remain OS-owned. Git
  detection may find a compatible system Git; otherwise Vapor explains how to
  install it through the OS. Vapor does not build or silently vendor Git.
- SteamCMD is a managed Developer tool. The Steam desktop client is not a
  prerequisite for ordinary Vapor setup or development.
- First-party sources managed by Vapor live in `sources/`. An explicitly
  opened external project remains user-owned; Vapor must not silently move it.
- Build targets are per workspace and target/profile, persistent between runs,
  and removable through Vapor's explicit cleanup UI. No candidate-only target
  override or shared Cargo namespace across independent workspaces.
- Relocation is a deliberate copy/verify/repoint operation. No automatic
  migration or deletion of the old root.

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

| Lifecycle/task | Expected behavior |
| --- | --- |
| Install / promote to Developer | Choose root; establish managed layout; detect required host prerequisites; provision required Vapor tools; register sources; produce a readiness report |
| Repair / update | Reconcile the same declared setup and verify/replace owned files without resetting authored source or useful incremental state |
| Restore | Recreate a declared setup from exportable configuration and source identities; report uncommitted changes and non-transferable secrets/build state explicitly |
| Uninstall / demote | Preview owned files and effects; remove selected owned scope while preserving authored source unless explicitly included |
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

Build/test/package/release rules live in Vapor's task engine and versioned
repository task descriptions, not duplicated YAML shell blocks. Client and
Platform Server workflows remain separate entrypoints because their outputs
and authorities differ. Shared reusable workflow code is limited to mechanics
that truly repeat. Self-hosted runner registration and remote-to-local
dispatch remain retired.

## Evidence from the current map

### Historical baseline and latest update — 2026-12-13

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
  a complete paired release. The merged implementation still needs one
  candidate run on `dev`; a real release additionally requires both native
  signed-install gates and explicit publication from `main`.
- Candidate run [#111](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49064939030)
  is running from `dev` in default candidate mode against the merged archive
  command; it does not publish.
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

These are intentionally bounded; do not let them reopen settled principles:

- What exact repository-level task-description filename/schema is simplest to
  version and validate?
- Should repeated GitHub-only mechanics live in a small shared workflow repo,
  or remain reusable files in an existing repo until duplication is proven?
- Which provenance/signing service contract is the smallest reliable hosted
  boundary for local candidates?
- Which root-owned source/workspace metadata is portable in a setup export, and
  how should external projects be represented without implying ownership?
