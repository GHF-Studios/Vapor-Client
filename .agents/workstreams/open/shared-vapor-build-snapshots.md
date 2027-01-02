# Workstream — Shared Vapor Build Snapshots

## Queue checkpoint — 2026-12-07

- State: queued behind the foreground Vapor Git-workflow checkpoint, per the
  user's selection. Keep the existing snapshot design, implementation, and
  evidence intact; do not make snapshot changes until this Git checkpoint is
  complete.
- To remove the previous path-claim collision, snapshot edits are limited to
  snapshot-owned files and operations: `Vapor/crates/vapor_core/src/build_snapshot.rs`,
  `Vapor/crates/vapor_client_provider/src/snapshot_transport.rs`,
  `Vapor/crates/vapor_client_provider/src/workspace_build.rs`,
  `Vapor-CLI/crates/vapor_cli/src/command/snapshot_commands.rs`, snapshot-only
  workflow/configuration paths, and the Platform Build Cache Server candidate
  and publication paths below. The foreground Git checkpoint owns the CLI
  model, branch command implementation, and shared command reference, so no
  snapshot changes may touch those files until the checkpoint is released.
- Resume action: complete and checkpoint the Vapor Git workflow slice, then
  reactivate this workstream and plan the one-time Ubuntu 22.04 measurement
  capture before wiring any production consumer.

## Windows Cargo path correction — 2026-12-01

- The live Windows release runner failed in MSVC `link.exe` before packaging:
  its generated ICU build-script executable path was 264 characters under the
  prior `%LOCALAPPDATA%/Vapor/cache/build/<host>/<target>/projects/<id>` tree.
- Cargo target data now resolves under `<User Data>/targets/<host-label>/<target-label>/<full-workspace-id>`.
  The current labels are `win-msvc`, `win-gnu`, and `linux-gnu`; these abbreviate
  storage paths only. Exact triples remain in Vapor compatibility metadata,
  Cargo invocations, and manifests. Host and runtime target stay separate.
- The same failing Windows output path is now 215 characters under the shared
  `%USERPROFILE%/Vapor/user-data` home. The dedicated target root omits the
  redundant `cache/build/projects` layers and keeps the full 256-bit workspace
  ID. Runtime targets created before this layout are still recognized by the
  clean operation.
- Vapor Core build snapshot activation and provider cleanup now use the same
  canonical target-path resolver. Vapor-managed formatting and the full Vapor
  workspace test suite pass locally. The first run exposed stale cleanup and
  path assertions; those were corrected before the passing rerun. No Windows
  workflow run has yet confirmed the linker succeeds with this path.

- State: active component of the integrated standalone-runtime and CI bootstrap program. Snapshot production/restore can proceed alongside the Player release work; it is not a Player install gate.
- Goal: distribute one signed, compatible Cargo `target/` snapshot per supported target so Vapor can seed both a developer workspace and an ephemeral CI runner, then continue with ordinary Vapor-managed Cargo operations. Persistent Developer installs attempt this at first workspace initialization or an explicit Vapor refresh/recovery action; ordinary builds do not poll or synchronize with the server. Each ephemeral CI workspace uses the same path as a fresh bootstrap.
- User contract: an initialized developer workspace remains usable if the Build Cache Server is unavailable. CI treats the snapshot as an optional seed and falls back to a cold Vapor-managed build. No branch-specific or historical snapshot pool, compiler-result cache, or continuous synchronization is in scope.
- Ownership: Build Cache Server stores, verifies, promotes, and serves opaque signed snapshot archives; Platform build orchestration prepares and publishes candidates; Vapor Client checks compatibility, verifies and restores safely, reports cache facts, and invokes managed Cargo. The Server does not interpret workspace freshness or enforce Git policy.
- Review guardrail: use a read-only independent big-picture review at coherent architecture boundaries, checking #12 ownership, adjacent Player/source-bootstrap boundaries, dependency direction, and deferred work. Reconcile findings into this workstream before widening scope; don’t add a review gate to routine local edits.
- **Bootstrap call-site boundary review — 2026-11-30:** an independent review confirmed the existing `run_selected_with_snapshot_restore` provider composition is the correct shared restore-before-managed-build primitive. The next eventual consumers are explicit Developer workspace initialization/refresh and ephemeral CI bootstrap; both should call that same Vapor-owned operation and report restored vs cold fallback. Keep normal builds on their existing path, with no cache polling after local initialization. The setup/service layer owns whether initialization is due. Production restore remains disabled until a separately trusted transport, measured archive limits, a compatible candidate, and useful reuse evidence exist. Do not merge Player release (#3), managed Git (#4), Platform candidate production (#3), or portability evidence (#13) into this call-site tranche.
- Issue owners: [Platform candidate orchestration #3](https://github.com/GHF-Studios/Vapor-Platform-Server/issues/3), [Vapor restore for Developer setup and CI #12](https://github.com/GHF-Studios/Vapor-Client/issues/12), and [cross-machine portability evidence #13](https://github.com/GHF-Studios/Vapor-Client/issues/13). #13 is queued until restore and candidate production are ready. Client #3 remains the separate Player release owner; Vapor #4 is Developer Git setup and does not block Player install/launch.
- Compatibility contract: Vapor and toolchain lock digests, `build_recipe_sha256` over a canonical resolved recipe descriptor, build-host triple, target triple, and stable artifact-relevant environment must match. The signed `vapor_version` records which Vapor release produced the candidate; it is provenance, not a snapshot selector. Client API requests still require the currently supported Vapor release, and a candidate operation pins its producer release. There is one declared host OS/ABI baseline per target; different physical runners may share it when they satisfy that contract, while another host OS/ABI is a cold-build case. A signed source-manifest digest records immutable source/submodule provenance but does not select branches or reject a consumer's changed source; Cargo handles the required recompilation. Physical runner ID, username, home, checkout path, and CI job ID are not compatibility keys. The host's arbitrary installed Cargo, Git, or compiler is never silently selected when Vapor provides that tool.
- Required evidence: compare a cold managed build with snapshot download/verification/restore and post-restore build across different compatible runner instances, homes/users, and checkout paths; test offline use after restore; demonstrate rejection for incompatible artifact-relevant inputs; record actual reuse and rebuild behavior. Inventory host-built build scripts and proc-macro outputs in cross-target `Cargo target/` contents and verify safe reuse/invalidation across distinct compatible builders. Extend to each supported OS baseline and representative CPUs before claiming cross-machine portability.
- Scope boundary: Client Player release publication proceeds independently. Platform Server disaster recovery, repo branch-policy cleanup, and Loo-Cast content builds remain separate. Loo-Cast may consume the same signed snapshot service later only through an explicit owning workflow.
- Paths: `../Vapor/crates/vapor_core/src/build_snapshot.rs`,
  `../Vapor/crates/vapor_client_provider/src/snapshot_transport.rs`,
  `../Vapor/crates/vapor_client_provider/src/workspace_build.rs`, and
  `../Vapor-CLI/crates/vapor_cli/src/command/snapshot_commands.rs`; snapshot
  release/CI integration in `.github/workflows/vapor-local-build.yml`; opaque
  snapshot API/service and configuration in
  `../Vapor-Platform-Server/Vapor-Build-Cache-Server/**`; candidate build
  orchestration only in snapshot-specific Platform paths; and snapshot
  contract/portability evidence in Platform docs. Expand these claims only at a
  later checkpoint after reconciling with other active workstreams.

## Owner direction — 2027-01-02

Leslie explicitly directed implementation of persistent cache production and
consumption, overriding earlier scope notes that treated publication and
ordinary restore as deferred. Preserve the existing signed snapshot and
identity checks, and make the requested path real: durable Storage Box-backed
archives, protected one-shot production, Vapor-managed restore on local
Developer operations and ephemeral Actions jobs, and a cold-build fallback.
The successful Ubuntu 22.04 measurement is capacity evidence, not publication
or restore proof. Windows remains a separately measured target.

## Current evidence

**Portability-harness and scope review — 2026-11-30:** independent API,
harness, and big-picture reviews agree that the empirical proof should compose
existing Vapor-owned machinery rather than add a second cache path. The
producer uses the real registered snapshot capture and packages its archive
with the actual capture identity; a test-only, per-run Ed25519 key signs only
that disposable candidate. A separate compatible Ubuntu 22.04 consumer uses
different home, User Data, and checkout paths, explicitly trusts only that
run's public key, restores through Core's signed verifier/activation API, then
runs one ordinary managed build through
`run_selected_with_snapshot_restore`. Capture Cargo's structured
`compiler-artifact` events to report reused versus rebuilt units alongside
archive size and capture/transfer/restore/build times. This proves local
archive portability and the shared restore/build composition, not production
transport, trust distribution, or publication. Keep it opt-in and off normal
push/release runs: the full capture is expensive and the standard runner's
space for it has not been demonstrated. Preflight real runner capacity; do not
shrink or bypass the registered recipe to make it fit. This review leaves
Player release #3, managed Git #4, Platform candidate production #3, and
portability acceptance #13 as distinct owners; no unsigned restore path,
sccache, or production cache authority is introduced.

**Core request identity guard — 2026-11-30:** Vapor Core now exposes a
registered-installation compatibility resolver for remote snapshot requests;
it derives lock, recipe, host, target, and environment identity through the
same registered-input path used before restore. The recipe-declared target
check is a named Core guard with a focused allow/reject regression test. The
Vapor-managed `test --project vapor` workspace run passed after this change.
This verifies code and the Core workspace suite, not a live request/restore:
the test exercises the target guard and identity assembly separately rather
than constructing an isolated installed home with its registered toolchain.
The resolver still requires a registered source and installed pinned target;
transport, separately pinned Build Cache trust, justified archive limits,
cold-build fallback integration, a candidate, and cross-machine reuse remain
unimplemented or unproven. Keep these gates explicit; do not enable production
restore through caller-selected keys or guessed quotas.

**Big-picture boundary review — 2026-11-30:** an independent review
reconfirmed that the clean Linux Developer/snapshot end-to-end run is not the
next acceptance gate. The signed managed-Git payload is unavailable pending
the explicit Linux redistribution and Windows source/component/notice gates in
Vapor #4, and the local Arch/glibc 2.44 machine cannot produce the Ubuntu
22.04/glibc 2.35 baseline. A generic Ubuntu Actions job now would either fail
on known prerequisites or accidentally use ambient tools; it would not prove
the desired bootstrap. Keep Client #3's standalone Player release as the
nearest user-facing gate because it is independent of Git and snapshots. For
#12, continue local fixture/capture work or bounded runner-capacity measurement;
defer the full Linux proof until managed Git and runner capacity are real.

**Trust/bootstrap review — 2026-11-30:** a separate read-only review confirmed
that the signed app-release manifest is a plausible future trust-distribution
channel, but it is not a prerequisite for the fixture-backed restore path. Its
strict schema would require coordinated verifier, installer, publisher, and
test changes, and putting measured extraction ceilings there would make cache
publication depend on another app release. Keep the cache endpoint fixed and
hard restore limits in Vapor. Add production trust metadata only after an
actual candidate and measurements establish the needed key/limit lifecycle;
initialized workspaces must not depend on the release service remaining
available.

The resulting review boundary is: the next implementation slice is a
Core-derived request identity plus fixture-backed transport into the existing
registered restore primitive and shared restore-before-managed-build path.
Keep the remote path unavailable without a separate trust key, justified
limits, and a compatible candidate. Preserve the current fixed `0.5.0`
compatibility pin separately from the rolling Client release identity used by
the Build Cache request gate; derive the latter from Vapor's installed release
identity rather than `Cargo.toml` or the compatibility pin.

The companion Developer-path audit distinguished the actual callers: primary
`role promote developer` uses Core's `DeveloperEnvironment::reconcile`, while
legacy `dev-env install` has a second Installer-owned provisioning/receipt path
and calls host `curl`, `sha256sum`, and `tar`. Several Core Developer providers
also call host `tar`; Linux Tracy may fall back to host CMake/compiler tools.
These findings do not affect the standalone Player installer. They are
Vapor #4/Developer-tool ownership work and must not be treated as evidence of
a Player release defect or used to turn #12 into a generic Linux-tooling
overhaul. Keep the temporary CI Git seed explicitly temporary.

**Current checkpoint — 2026-11-30, local candidate command:** Vapor Core now
has `capture_registered_snapshot_archive`, which validates every explicit
resource ceiling before entering the recipe-wide build matrix, builds the
declared seven-project/two-profile candidate using managed tools, inventories
the completed roots under canonical User Data, and writes an unsigned archive.
After a successful synced write it retains only the newest completed local
archive for that host/target and removes matching crash-left partials; failed
writes preserve the prior candidate. Capture still holds the exclusive Cargo
host lock through archive retention, so cleanup cannot remove an active capture.
The source CLI now exposes `snapshot prepare-local` with all ceilings
required. Core's managed Vapor test run passed after adding preflight and
retention regressions, including a red/green check for partial cleanup. The
source CLI now compiles and its managed tests pass. The CLI workspace lock was
refreshed offline through the source-built Vapor CLI in managed output, using
the local standalone bundle as `VAPOR_HOME`; that managed operation added the
cached `ruzstd 0.9.1` entry. Vapor-managed `test --project vapor-cli` passed
with 20 `vapor_cli` and 2 `vapor_sdk_cli` tests, and the managed CLI build
passed. The built binary's `snapshot prepare-local --help` runs successfully
with the bundle's managed runtime environment. Existing unrelated dead-code
and unused-variable warnings remain. No candidate command has run, and there
is no clean Ubuntu 22.04 capture, restore under another User Data/home,
measured reuse, production candidate, Developer/CI consumer, or publication.
The local Arch/glibc 2.44 workstation remains ineligible for the Linux
baseline. An independent big-picture review confirmed the cleared lock/build
gate is still #12 work only; Player release #3 and managed Git/source bootstrap
Vapor #4 remain separate immediate gates.

**Resolved lock-refresh gate — 2026-11-30:** the installed shell's workspace
facade still exposes only `status` and `sync`, so the source CLI could not
refresh its own lock through that older runtime. The source-built Vapor CLI in
managed output provided the supported `sdk workspace resolve-lockfile`
operation; it ran offline against Vapor-managed Cargo after being started with
the local standalone bundle as its home. The lock update added the already
cached `ruzstd 0.9.1` dependency. Vapor-managed CLI tests and build then passed,
and the compiled snapshot command's help path ran successfully. No raw Cargo or
system Rust was used. This resolves source CLI compilation, not candidate
capture or portability.

**Identity and runner feasibility review — 2026-11-30 (initial finding):**
two read-only implementation reviews and an independent big-picture review
found that the seven registered source workspaces had separate Cargo locks,
and correctly rejected hashing those files as a substitute for the
ecosystem-level `Vapor.lock`. The initial finding that canonical identity and
provenance producers were absent is superseded by the implementation below:
Core now derives canonical `Vapor.lock` and toolchain-lock bytes/digests from
registered workspaces and managed toolchain/provider configuration, and
captures source provenance through Vapor-managed Git. The source-manifest
digest remains provenance, not a compatibility selector. Release identity
must still come from verified Vapor release metadata rather than package
version `0.5.0`. Production manifest issuance remains gated on Platform
binding the generated identities and clean-source evidence to its candidate
operation and protecting that relationship through publication; local
identity generation does not authorize a candidate.

The lock semantics are now resolved in the current snapshot spec: `Vapor.lock`
will be a canonical ecosystem build-input lock containing stable workspace
identity and named per-workspace Cargo-lock digests, without embedding source
revisions. Exact Git/submodule revisions remain signed provenance only, and
the toolchain lock and recipe own their distinct inputs. This supersedes the
older draft's source-revision wording. Core derives canonical Vapor.lock and
toolchain-lock bytes and digests from registered workspaces and managed
toolchain/provider configuration; see the **Snapshot identity producer
checkpoint** in
`docs/superpowers/specs/2026-11-29-vapor-standalone-and-shared-snapshots.md`
and the local candidate command checkpoint below. Individual Cargo.lock
hashes must still not be substituted for the canonical Vapor.lock digest.

The rolling app release is not itself a reusable-artifact input. A later
`0.5.0-pre-alpha-*` client may seed from a snapshot produced by an earlier
release when all declared build inputs match. Its request must still use the
currently supported client release; Build Cache candidate tickets continue to
pin the producer's exact release and source provenance. Keep the signed
`vapor_version` for that producer evidence, but do not compare it when deciding
whether the current snapshot can seed a newer client. This prevents ordinary
pre-alpha release bumps from forcing cache churn without weakening client API
version policy or the exact lock/toolchain/recipe/host/environment checks.

**Follow-up checkpoint — 2026-11-30, rolling-release compatibility:** the
independent review's compatibility finding is implemented in Client Core and
the Build Cache current-pointer matcher. Producer release and source revision
remain signed provenance and stay pinned by candidate operation tickets;
current API requests still require the configured Client release. The
Build-Cache Server suite passed 11 unit and 7 contract tests through Vapor.
The Client managed workspace test compiled the changed Core code but remains
red on the unrelated existing
`player_service_rejects_workspace_run_configuration_without_developer_setup`
role test; the Core regression test was not separately observed passing in
that run. `git diff --check` passed in Client, Vapor, Platform, and Build Cache.
No current snapshot is published, and this does not prove restore behavior or
cross-machine Cargo reuse.

**Source-provenance checkpoint — 2026-11-30:** the recipe now names the
canonical `GHF-Studios/Vapor-Client` container. Local candidate reports derive
a canonical JSON source manifest through Vapor-managed Git, pinning the root
commit and each workspace repository ID/path/parent gitlink/checked-out commit.
Submodule mismatches fail closed. Cleanliness checks include tracked,
untracked, and ignored files; dirty trees remain diagnostic-only. The unsigned
capture retains the manifest sidecar beside the archive and reports its digest
and eligibility. Git repository/config redirection environment overrides are
cleared for these identity reads. Core checks the canonical source digest again
after the build matrix and rejects candidate preparation if it changed; a
future publisher still needs to bind that verified provenance to its operation
ticket. “Clean” means eligible for later candidate review, not authorized for
publication. This is local provenance only: Platform has not yet bound the
bytes/cleanliness to an operation ticket, and no signed candidate, restore
consumer, baseline capture, or portability proof exists.

The candidate command is a real Vapor-managed operation, but a Linux run
requires the exact Ubuntu 22.04/glibc 2.35 baseline, a fully bootstrapped Vapor
Developer environment, managed Rust/Zig/Git, all registered sources, and the
complete seven-workspace × two-profile native matrix (14 builds). The existing
release workflow builds on Windows; its Ubuntu job only packages outputs and
does not bootstrap or run Vapor. Its temporary role-CLI bundle is Windows-only,
so a clean Linux Developer transition is not presently proven. The local Arch
machine is ineligible and has only about 29 GiB free; prior local output/cache
sizes show the full matrix is multi-gigabyte but do not predict a clean runner's
candidate size. Consequently, do not wire candidate capture into every release
or default-branch run. First establish a manual, opt-in Ubuntu proof path that
stays inside Vapor for source/tool/build operations, measures runner disk/time
and archive size, and produces unsigned diagnostic evidence only. Follow it on
a second isolated checkout/User Data root with a Vapor-managed restore and
normal build; record what Cargo reuses. Keep Player release independent, the
managed Git seed explicitly temporary, Windows snapshot activation cold-build
only, and production signing/publication deferred until identity and reuse are
real.

Correction from live installed-runtime inspection: the local Linux Vapor home
does support `vapor-installer role status` and reports Developer when pointed
at the actual Vapor home. The installed release CLI does not recognize
`snapshot`; current source does. The release workflow has no Linux Developer
setup/capture path, and remote signed Linux artifact parity still needs
verification. Building the current `vapor-cli` with Vapor's documented
`root build --project vapor-cli --host-only` is not a valid cycle-breaker from
the published `0.1.1` CLI: that binary lacks `--project` as well as `snapshot`.
The source CLI supports the selector, but must first be bootstrapped through a
Vapor-owned entrypoint or a clearly temporary signed current-CLI seed. Do not
treat source-tree commands as available in the published binary.

The current standard GitHub-hosted `ubuntu-22.04` runner has 14 GB SSD, 16 GB
RAM, and 4 vCPUs ([runner specifications](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)); the full 14-build
matrix must not be assumed to fit. A larger 150 GB runner exists but is an
account/plan and cost decision, so do not silently select it. First connect
the existing Vapor Developer role machinery to a Linux proof workflow and
verify clean signed artifact parity, then inspect the actual standard-runner
free-space budget and choose a manual standard-runner
probe or request a larger-runner entitlement only if measured requirements
justify it. A package job that merely assembles Linux outputs is not a Linux
Vapor build or snapshot capture.

The big-picture reviewers found no scope drift: this remains #12's shared
Developer/ephemeral-CI bootstrap mechanism. Client #3 Player release and Vapor
#4 managed source bootstrap are immediate adjacent workstreams, but neither is
silently made a snapshot prerequisite beyond the source/tool access needed for
the bounded proof. Client #13 portability measurements remain queued until a
real candidate and restore consumer exist. No sccache/WebDAV lane, production
trust key, full CI consumer, or server-side build workload is introduced by
this feasibility pass.

**Historical checkpoint — 2026-11-29, local activation slice (superseded):** Vapor Core verifies
the signed schema-v2 manifest/archive digest, decodes a bounded single zstd
frame, validates the indexed USTAR/PAX stream, extracts into a private staging
tree, and activates it at the canonical Cargo target parent through a journaled
rename/recovery state machine under the exclusive Cargo host lock. Workspace
Cargo lock acquisition detects pending journals and recovers before any Cargo
consumer proceeds; the activation guard is bound to its exact User Data root
and compiler host. `fmt --project vapor` passed and the full
`test --project vapor` passed through Vapor on Linux. An earlier run stopped on
the known intermittent process-fixture `Text file busy` race; the immediate
managed rerun passed. This is fixture-backed local activation only: there is no
canonical identity resolver, network fetch, production trust pin, candidate
packer, Developer bootstrap, CI restore/build call, published candidate, or
measured Cargo reuse/cross-home result.

Windows snapshot preparation intentionally fails closed before activation:
Vapor has no verified directory-namespace durability strategy there yet.
Describe current status as Linux activation implementation and Windows
cold-build-only; cross-platform restore is unproven and Windows activation is
required before enabling the shared mechanism on that host. Linux recovery
selects a complete tree from its journaled rename state; it does not re-hash the
entire restored tree on startup.

At this checkpoint, the next proof was a complete Vapor-managed
capture/restore/build round trip. The current next proof is recorded above.
The existing Linux cache is not
a valid candidate: it mixes legacy direct `debug/` output with newer
`projects/` roots and does not prove complete recipe coverage; the separate
native-tool cache is excluded. The declared initial snapshot root set is the
seven registered project roots only; `core/` is deliberately outside it.
Capture must use that complete explicit root set; restore must use different
Vapor User Data and checkout paths, then record Cargo reuse, rebuilds,
correctness, size, and time. Player install/release stays independently
deliverable and snapshot-optional.

**Historical issue-graph review (2026-11-29, superseded by the Linux activation
checkpoint below):** Client #12 explicitly allows a fixture-backed restore
consumer and empty-cache/cold-build fallback before a production candidate
exists. At that point, the proposed next step was to wire the verifier, bounded
decoder, inventory validator, and inactive extractor behind one Vapor-owned
restore/build entrypoint, while deferring activation until its contract was
complete. The later implementation and ordered sequence below supersede that
recommendation: Linux journaled activation now has a fixture-backed contract,
and the next proof is local capture → restore → managed build under different
User Data/checkout paths. This remains a fixture/portability experiment, not
cross-machine reuse or production network restore.
Client #3 remains the next Player-facing release gate, but its broad `dev`
range must not be merged wholesale; Vapor #4 gates clean Developer source
acquisition and CI only. These are parallel acceptance paths, not prerequisites
for fixture work or for Player launch.

The primary Installer role-change UI already calls Core's
`DeveloperEnvironment::reconcile`. The separate legacy
`vapor-installer dev-env install` command still has overlapping setup logic
and a different receipt; do not describe the main role flow as split or
replace it casually. Any cleanup there must first preserve its CLI contract and
decide whether SteamCMD belongs in Core's reconciled capability set.

- Current installed-shell observation: `root build --project vapor` is
  rejected; its `--help` lists no project selector. The source CLI does contain
  `--project`, so this is an installed-release/source divergence, not proof
  that the source feature is missing. The root selector limitation is recorded
  for later and is not being changed in this slice.
- A newer inspection (2026-11-29) found a mixed native target parent rather
  than a clean legacy-only tree: about 4.7 GiB under `projects/` and 6.8 GiB
  under legacy `debug/`, with no `core/`. The neighboring legacy host roots are
  about 12 GiB `debug/` and 2.4 GiB `release/`. This supersedes the earlier
  inventory below as the present layout, but none of these mixed roots forms a
  complete candidate.
- The filesystem has about 30 GiB free. A full all-project dev+release build
  before target filtering and archive sizing could consume that headroom, so
  the next candidate experiment starts with a bounded complete recipe and
  measured space requirements, not a broad rebuild.

- The Build Cache Server already verifies signed candidates and atomically promotes one current snapshot per target, but no supported target is currently configured or published.
- No network download/restore caller is implemented. Vapor Core and the source CLI now provide local unsigned candidate preparation, but no real candidate has been captured.
- Cargo may rebuild artifacts after restore when fingerprints, build-script inputs/environment, paths, timestamps, or compiler identity differ; this affects reuse and must be measured rather than treated as an impossible condition.
- The local target root is named by compiler-host triple and runtime target. Vapor now resolves the declared host OS/ABI baseline for snapshot build and inventory, so a matching target triple alone cannot authorize candidate preparation. The restore consumer still does not compare that locally resolved baseline to the signed manifest before activation; signed compatibility enforcement remains unwired.
- Earlier local Linux inventory (default XDG data root, no `XDG_DATA_HOME` override) found `cache/build/native-tools/git` as a separate 7.3 GiB tool-build cache and a legacy direct `debug/` tree (~6.8 GiB, 17,467 regular files). A later read found the mixed current `projects/` + legacy `debug/` parent described above. No files were moved or deleted. Candidate inventory must be explicit and reject incomplete coverage of the seven declared project roots; the separate native-tool cache remains excluded.
- The dirty sccache/WebDAV lane was removed because it does not carry Cargo incremental state or solve Cargo target-directory relocation.
- Vapor Core has fixture-tested schema-v2 manifest/archive verification,
  bounded managed zstd decoding, complete inventory and USTAR/PAX validation,
  inactive extraction, and Linux journaled target activation/recovery. The
  production trust anchor is intentionally not configured. Local unsigned
  candidate preparation is connected through `snapshot prepare-local`; HTTP,
  persistent Developer setup, and CI consumers are not connected.
- The live `Vapor-Client` issue/run state was refreshed on 2026-11-29: run #39 passed Vapor-managed build/staging plus Linux and Windows package validation, but its signing/publication and bootstrap-retirement jobs were skipped on `dev`. No hosted release or restore/portability proof exists yet.

## Ordered implementation

1. Implement Vapor-owned canonical lock and identity producers per the current
   spec. `Vapor.lock` names stable workspace identities and their Cargo lock
   digests; source revisions remain provenance, while the toolchain lock,
   recipe, host ABI, and verified Vapor release each retain distinct ownership.
   Generate identity only from these real inputs, never fixture-shaped values.
   Preserve the existing signature and cold-build boundaries.
2. Establish a Vapor-owned manual Linux bootstrap/capture path. The published
   `0.1.1` CLI lacks both `root build --project` and `snapshot`; source-built
   CLI support is not automatically present on a clean runner. Use an updated
   signed bootstrap or a clearly temporary signed current-CLI seed. The local
   Linux install does support Developer role status, but the release workflow
   has no Linux setup/capture job and remote signed artifact parity is not
   verified.
3. Measure capacity before running the 14-build matrix: the standard hosted
   Ubuntu 22.04 runner has 14 GB SSD, and the local Arch machine is both ABI
   ineligible and not a clean baseline. Capture only as a manual opt-in
   diagnostic, recording disk, duration, archive size, and exact source/tool
   identities. Never attach the matrix to every release/default-branch run
   until it fits and provides value.
4. Use the captured local diagnostic archive for a Vapor-managed
   capture → verifier → extractor → journaled activation → normal-build proof
   under different User Data and checkout paths. Measure correctness,
   reuse/invalidation, elapsed time, archive size, and staging-space needs.
   Existing fixtures prove mechanics, not Cargo reuse across homes. Do not
   change production signing custody or publish a candidate yet.
5. Resolve Windows directory durability and recovery before enabling snapshot
   preparation/activation on Windows; it remains cold-build-only meanwhile.
6. If first-baseline reuse and cost are positive, define production Build Cache
   trust, then add the target-native Platform producer and one shared
   Developer/ephemeral-CI restore/build caller with managed cold-build
   fallback. Keep Build Cache opaque and never compile on the low-capacity
   public VPS. Extend to another host baseline only with evidence.
7. Keep Client #3 Player release and Vapor #4 managed source bootstrap as
   adjacent, independently accepted work. Snapshot must not gate Player
   setup/launch; the temporary CI Git seed retires only after its managed
   replacement is released and clean-bootstrap verified.

## Implementation checkpoint — 2026-11-29 (continued)

- Added `vapor_core::build_snapshot` as the Client-side signed-artifact trust
  boundary. It strictly parses the current schema-v2 manifest, rejects unknown
  fields and malformed digest/signature encodings, verifies the Ed25519
  signature over the exact response bytes using an explicitly supplied,
  Build-Cache-specific public-key set, and checks the exact compatibility
  identity before exposing a verified manifest handle.
- Archive bytes are then streamed through bounded size and SHA-256 checks using
  that verified handle. The schema's source-manifest digest remains signed
  provenance and does not become a compatibility selector. No application
  release key or production Build Cache key was added.
- The managed `fmt --project vapor` and full `test --project vapor` commands
  passed after implementation. The suite still emits existing dead-code and
  provider warnings from unrelated files. `git diff --check` passed.
- This is not a restore path: there is still no canonical lock/recipe/environment
  identity resolver, production trust pin, zstd decoder, archive inventory or
  safe extraction/activation, download client, Developer bootstrap hook, or CI
  call. Remote restore remains disabled until those owner inputs and contracts
  are ready.
- The owner selected one target-native OS/ABI baseline per target. Different
  physical machines may share it only after matching the signed stable
  environment identity; another host OS/ABI cold-builds. The Linux release
  floor is currently capped at glibc 2.35; Windows minimum baseline and both
  clean-machine reuse results remain unproven.

## Contract refinement — 2026-11-29

- The earlier tar.zst `snapshot.json` schema 1 draft declares roots only and
  is insufficient for bounded extraction. The accepted pre-publication
  contract requires schema 2
  before publishing any candidate: a complete sorted inventory of payload
  files/directories (excluding the index and PAX metadata), exact file sizes,
  portable modes, aggregate file bytes, and entry count. It specifies one
  ordinary zstd frame and a narrow deterministic POSIX PAX subset. Local Vapor
  validates the effective tar members against the signed archive inventory;
  Build Cache continues to store opaque bytes. Expanded-byte, entry, index,
  path, and decoder-window ceilings remain unset until a full candidate is
  measured against the declared clean-install disk baseline; that target must
  remain unpublished/unrestorable until limits are chosen and enforced in both
  Vapor and CI. Free space must cover staged replacement plus retained current
  data.
- The public manifest, signature, and archive routes each resolve `current`
  independently. Promotion can happen between reads, so Vapor must discard a
  mismatched or transiently incomplete attempt and restart the full sequence.
- Replacing a target parent requires multiple directory renames on supported
  systems. A durable activation journal and startup recovery gate are required
  so Cargo cannot use a root after an interrupted swap until the old or new
  complete tree has been selected. The prior valid tree must survive a normal
  restore failure.
- An intermediate `test --project vapor` invocation failed an existing
  `vapor_client` process fixture with `Text file busy` after 20 tests passed in
  that crate; an immediate full rerun then passed across the workspace,
  including the managed-tool resolution tests below. `check --project vapor`
  also passed after these changes. Adding the managed zstd decoder remains
  blocked at the tool boundary:
  this shell does not expose the source CLI's managed lock-refresh operation,
  while its test command correctly enforces `--locked`. No raw/system Cargo
  fallback was used; restore code remains disabled until Vapor can update its
  own lock through its supported command.
- These refinements keep the snapshot as one optional bootstrap shared by
  local Developer setup and ephemeral CI. They do not add sccache, continuous
  synchronization, branch snapshots, or a Player install dependency.

## Implementation checkpoint — 2026-11-29

- Vapor now uses stable per-workspace Cargo roots under the shared
  `<User Data>/cache/build/<build-host>/<runtime-target>` parent, passes the
  runtime target explicitly, stages outputs under
  `output/{dev|release}/{project}/{runtime-target}/{debug|release}`, and
  ignores legacy profile directories during target-cache enumeration.
- Cross-process locks now coordinate target use: unrelated projects can build
  concurrently under shared host locks; build/run/clean/materialization for a
  project serialize under its stable project lock; snapshot replacement takes
  an exclusive host lock. Deployment keeps locks until promotion consumes
  target outputs.
- SDK `vapor workspace` Cargo operations now use the same workspace lock.
  Cargo roots distinguish the managed Rust compiler-host triple from the
  runtime target triple, including Windows GNU/LLVM builds whose compiler host
  is MSVC.
- `fmt --project vapor` and `check --project vapor` passed through Vapor. In
  the latest full managed test run, 71 tests passed; the existing Git-provider
  fixture `managed_resolution_ignores_an_explicit_external_git_provider`
  failed to launch its temporary executable with `Text file busy`. An earlier
  run in this Developer-configured home also failed the service-role test
  `player_service_rejects_workspace_run_configuration_without_developer_setup`
  (expected `Rejected`, observed `OperationAccepted`). The lock concurrency
  test passes after fixing creation of its `projects/` lock directory.
- The lock code compiles through Vapor's managed toolchain and includes
  concurrency coverage. Windows lock behavior and snapshot restore/activation
  remain unverified.
- This is a path foundation only: the Client restore consumer, candidate
  producer, and cross-machine snapshot evidence remain absent. The current
  signed service contract also has no matching Client-side canonical
  `Vapor.lock`, pinned Build-Cache-specific public key, or Vapor-managed zstd
  decoder. Do not substitute Cargo.lock or the application-release key.
- The installed standalone 0.1.1 CLI does not expose the source tree's existing
  `root build --project` selector. The selector is source-implemented, not yet
  user-facing release evidence. Linux standalone setup is already rootless and
  per-user; the XDG data root is separate from the `~/Vapor` Superworkspace.

## Managed-tool routing checkpoint — 2026-11-29

- SDK Steam status/login now use SteamCMD under Vapor User Data by default;
  callers must explicitly supply `--steamcmd` to choose another executable.
  The ordered Vapor-owned root lookup is shared with Client Steam publishing.
- SDK Rustup no longer falls back to an ambient `PATH` executable when the
  Vapor-managed copy is absent. A matching host installation does not satisfy
  Vapor's managed-tool requirement.
- `check --project vapor` passed through the Vapor shell after these edits.
  The full `test --project vapor` rerun passed, including managed-default and
  explicit-override resolution tests. Neither SteamCMD runtime behavior nor
  snapshot restore was exercised. SteamCMD acquisition/reconciliation and its
  Linux host-`tar` dependency remain open.

## Archive path primitive — 2026-11-29

- Vapor Core now validates logical archive paths without consulting host path
  APIs. It preserves exact UTF-8 spelling, rejects traversal, absolute paths,
  backslashes, controls, Windows-invalid characters and device names, and
  trailing dots/spaces. It supplies a deterministic Unicode-uppercase
  collision key for the future inventory parser.
- Table-driven path fixtures passed in the full `test --project vapor` run
  through Vapor. This code does not parse an index, detect duplicate keys,
  extract archives, or activate snapshots; those remain disabled until the
  measured limits, trust key, and restore contract are complete.

## Schema-v2 inventory validator — 2026-11-29

- Vapor Core now parses the exact schema-v2 index model using explicit caller
  limits for encoded index bytes, entry count, regular-file bytes, and path
  length. It checks signed host/target identity, exact expected roots, sorted
  unique roots and entries, complete root/parent directories, portable modes,
  exact counts/totals, path validity, and Windows collision keys. It does not
  decompress or extract archives and has no default resource quotas.
- The full `test --project vapor` run passed through Vapor. One earlier rerun
  hit the existing intermittent `Text file busy` process fixture; a subsequent
  run exposed that lowercase Unicode mapping missed the Greek final-sigma
  collision. The collision key now uses uppercase mapping; the latest full run
  passed. Existing workspace warnings remain.
- Live Build Cache code holds one configured public key, copies it into its
  short-lived operation ticket, and verifies candidate signatures. It never
  reads the private half. Deployment scripts currently omit the key ID/public
  key, so the cache remains unconfigured and fails closed. The private half is
  reserved for an isolated protected snapshot-signing step, separate from App
  Release and SSH identities. No signer or production key was configured.
- At this 2026-11-29 schema-inventory checkpoint, the index validator was not
  connected to a trusted manifest or archive stream. Later dated checkpoints
  below add bounded zstd/PAX decoding, extraction, and Linux activation/recovery.
  Canonical candidate identity, production trust, capture, and CI/Developer
  restore remain open.
- Additional adversarial fixtures now reject unknown index fields, a reserved
  `snapshot.json` inventory path, special permission bits, symlink members,
  and missing parent directories. The decoder dependency is present and tested.
  The installed Vapor SDK command exposes only `workspace status` and `sync`;
  the installed pre-alpha binary does not expose a working lock refresh.
  Direct top-level `vapor resolve-lockfile` is invalid, and executing the
  source-script probe also failed at runtime; its dry-run only checked syntax.
  Adding an encoder still requires a supported Vapor-managed dependency/build
  path and an explicit decision about its native build requirements. No raw
  Cargo fallback was used.

## Integrated audit — 2026-11-29

- Parallel source review confirmed the snapshot implementation boundary: Client
  verifies the signed schema-v2 outer manifest and compressed archive bytes;
  it has no cache HTTP client, archive-index parser, zstd decoder, extractor,
  activation journal, or Developer/CI restore integration. Build Cache verifies
  and promotes operation-bound signed bytes but deliberately treats the archive
  as opaque. Platform has no candidate producer or durable build-operation
  lifecycle, and no target is configured or published.
- Client run #39 is the current CI evidence: managed bootstrap, build, staging,
  and Linux/Windows package checks passed on `dev`; stable publication and
  temporary-bridge retirement were skipped. The Linux package was cross-built
  on Windows, so it does not establish the Linux-native snapshot baseline. No
  restore or cross-machine reuse was exercised.
- The primary Installer role-change UI uses Core's
  `DeveloperEnvironment::reconcile` for role setup. Only the legacy
  `vapor-installer dev-env install` CLI retains a separate overlapping
  `app_setup` path, including SteamCMD and its own receipt; this is a bounded
  secondary cleanup, not a Player or primary Installer blocker. Linux setup's
  host `curl`, `sha256sum`, and `tar` use remains a real managed-tool gap where
  that legacy path consumes them. Existing acquisition paths do not justify a
  speculative generic tool/extractor policy.
- The accepted archive-index contract is schema 2 with a complete sorted
  inventory, one ordinary zstd frame, and a narrow POSIX PAX dialect. Target
  resource ceilings stay unset until a complete filtered candidate and clean
  disk baseline are measured; publication and restore remain disabled until
  explicit limits are enforced in both Client and CI. The Platform contract's
  stale schema-1 wording was corrected to match this decision.
- The shared target-native snapshot remains the single optional bootstrap for
  Developer and ephemeral CI. It is not a continuously synchronized cache;
  Cargo incremental work remains local. The sccache/WebDAV lane is removed.
  Candidate production, restore, measured portability, and legacy CLI setup
  cleanup remain open; Player install and launch do not depend on them.

## Historical decoder boundary checkpoint — 2026-11-29

This dated checkpoint records the state before the archive, activation, and
managed lock-refresh evidence below. At that point, the installed Vapor runtime
did not expose a working lock-refresh command; the source-built Vapor CLI later
cleared this gate, as recorded in the resolved checkpoint above.

- Supersedes the earlier statement that no managed zstd decoder exists. Vapor
  Core consumes the source once while copying and hashing into a fresh,
  caller-created private spool under canonical Vapor User Data, then opens
  one zstd frame from that exact verified copy. It streams decoded bytes under
  explicit caller-provided output/window limits and rejects trailing or
  concatenated frames when drained to EOF. The pinned pure-Rust decoder is
  `ruzstd` 0.9.1. The verifier does not choose a system temporary directory.
- At that checkpoint the managed decoder tests passed; it did not establish a
  working lock-refresh command or runtime restore. Later checkpoints add tar/PAX
  validation and Linux activation. HTTP integration, Developer bootstrap, and
  CI consumption remain absent.
- Existing approved SSH request/grant flows can provide time-bounded host
  administration for deployment tasks. They do not replace the separate
  snapshot-signing trust/key boundary; do not reuse the SSH or App Release
  private key for snapshot signatures.

## Tar inventory validation checkpoint — 2026-11-29

- Vapor Core now validates the decompressed archive as a streamed USTAR
  sequence against the verified schema-v2 inventory. `snapshot.json` is first;
  following members exactly match the sorted inventory by path, kind, mode,
  and size. Directory names require one trailing slash. Only regular files,
  directories, and one bounded local PAX header with unique `path`/`size`
  overrides are accepted. UIDs, GIDs, mtimes, and device fields are required
  to be zero, keeping host filesystem metadata out of the portable identity.
  Links, special members, global PAX, unsupported metadata, nonzero padding,
  missing/extra members, invalid checksums, and malformed end markers are
  rejected.
- The validator drains the archive through its two zero end blocks and EOF,
  so the single-frame zstd reader also checks for trailing compressed data.
  Payloads are streamed/skipped; only the size-limited index and one bounded
  PAX header are held in memory. Validation still creates no filesystem paths
  and grants no extraction or activation authority.
- The full `test --project vapor` suite passed after adding valid USTAR/PAX,
  order/type/checksum/padding/extra-member fixtures. The parser is not yet
  tested against an actual Build Cache candidate produced by the future
  canonical builder. Target limits remain measured inputs; no defaults or
  production restore path exist.
- Cargo artifact portability remains an unproven empirical contract. No
  cross-machine snapshot restore, Cargo invalidation measurement, CI reuse, or
  setup-time improvement has been demonstrated.

## Tar writer compatibility checkpoint — 2026-11-29

- Added a real fixture from Vapor Core's existing managed Rust `tar` library
  using USTAR headers and explicit deterministic metadata. It exposed and
  fixed two format assumptions in the validator: the library's checksum is
  seven octal digits plus NUL, and its unused device-number fields are
  NUL-filled. Both forms now validate alongside the compact POSIX fixture's
  checksum and explicit-octal zero device fields.
- Added rejection coverage for PAX size/header bounds and member/end-marker
  truncation. `test --project vapor` passed through the managed shell.
- At this checkpoint, compatibility covered short-path USTAR only; the later
  PAX writer correction below adds a forced long-path fixture. Neither an
  actual Cargo output archive nor restored Cargo reuse has been measured.

## PAX writer interoperability correction — 2026-11-29

- A forced path with one component beyond USTAR's name field showed that
  `tar::Builder::append_data` emits a GNU long-name header. The signed archive
  contract rejects it, as intended. The production writer must explicitly emit
  the narrow local PAX `path`/`size` dialect; it must not rely on the tar crate's
  automatic long-name fallback.
- A fixture built with `tar::Builder::append_pax_extensions` now proves that
  PAX form parses. The parser permits the managed writer's NUL-filled unused
  mode/owner/time fields only for the local PAX metadata header. Ordinary
  indexed member headers retain their strict canonical numeric fields.
- The full managed `test --project vapor` suite passes with the PAX writer,
  extraction success/mode, and failure cleanup cases. No actual Cargo output
  archive or relocated target build has been exercised yet.

## Inactive extraction and portability risk — 2026-11-29

- Vapor Core now shares one streamed member-validation loop between validation
  and extraction. Extraction requires a new caller-selected staging directory,
  creates only inventory-declared paths, applies indexed modes after the stream
  reaches its validated end, and removes the partial tree after any parse or
  write failure. It does not activate or replace a Cargo target root.
- Managed `test --project vapor` passed after adding extraction success,
  Unix executable-mode, and failure-after-write cleanup cases. This is unit
  evidence for the archive contract, not an OS-level restore or Cargo reuse
  experiment. The following PAX checkpoint records the forced long-path writer
  result.
- Cargo target snapshots may be relocatable under the exact host/toolchain and
  recipe contract, but that is an empirical hypothesis. Dep-info paths and
  build-script environment/output (`OUT_DIR`, manifest paths, link directives)
  can cause safe fingerprint invalidation; native compiler/SDK/ABI and CPU
  policy can also matter. Rust path remapping is not a universal fix. Keep
  compatible runner identity, user, home, and checkout path out of restore
  keys, but measure a cold build against archive transfer, verification,
  restore, and the next build on a different clean machine. Record reused and
  rebuilt units and separate Cargo-home dependency availability from target
  snapshot reuse. See [Cargo build cache](https://doc.rust-lang.org/cargo/reference/build-cache.html),
  [Cargo fingerprints](https://doc.rust-lang.org/stable/nightly-rustc/cargo/compiler/fingerprint/index.html),
  [build scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html),
  and [rustc path remapping](https://doc.rust-lang.org/rustc/remap-source-paths.html).
- Read-only inspection of the 18 current Vapor-managed `vapor_core` dep-info
  files found crate-relative source paths and no absolute Client checkout root.
  That narrows one path-sensitivity hypothesis but proves nothing about Cargo
  fingerprint reuse, build-script outputs, or another physical host.

## Managed Cargo target path diagnostic — 2026-11-29

- A broader read-only scan of the actual legacy managed Cargo cache at
  `cache/build/x86_64-unknown-linux-gnu/x86_64-unknown-linux-gnu/debug`
  supersedes the narrower `vapor_core` observation above. It contained 582
  dep-info files; all included an absolute machine path and 45 also named the
  current Client checkout. The target still has only the legacy direct
  `debug/` layout, so it is not a complete declared-project-root candidate
  and was not packaged or changed. The separate `core/` root is outside the
  current recipe, as resolved in the latest checkpoint below.
- The same tree contained 633 Cargo fingerprint JSON files, only one with an
  absolute machine-path mention and none with the Client checkout root. Of 64
  build-script output files, four contained absolute managed-output paths; none
  named the Client checkout. This is concrete evidence that Cargo's target
  tree contains both path-neutral metadata and builder-root-sensitive state.
- Cargo documents dep-info source paths as absolute by default (with a
  `build.dep-info-basedir` option), and says its build-dir layout is internal
  and may change. Build scripts persist output under `OUT_DIR` and can emit
  linker search paths. Rust path remapping is best-effort; external build
  tools and Cargo metadata have caveats. These mechanisms may allow useful
  reuse, but neither the manifest identity nor path remapping alone proves a
  copied target works. See the upstream [Cargo build-cache reference](https://doc.rust-lang.org/cargo/reference/build-cache.html),
  [build-script reference](https://doc.rust-lang.org/cargo/reference/build-scripts.html),
  and [rustc path-remapping reference](https://doc.rust-lang.org/rustc/remap-source-paths.html).
- The required next experiment is a real Vapor-managed candidate restored
  under a different User Data root and checkout path, followed by a normal
  managed build. It must record which units Cargo reuses, which build scripts
  rerun, whether emitted native link paths resolve, correctness, and elapsed
  time; keep Cargo-home dependency availability separate. No cross-home restore
  or Cargo invalidation result has been measured yet.
- Extraction now rejects indexed files without owner read/write permission and
  directories without owner read/write/execute, so a signed but unusable tree
  cannot be activated as an incremental Cargo cache. Rollback normalizes
  read-only extracted files before removal and reports cleanup failure alongside
  the original extraction failure instead of silently hiding leftover staging
  data. `test --project vapor` passed after adding these invariants; the suite
  still reports pre-existing warnings from unrelated Vapor setup/uninstall and
  Steam code.

## Local capture preparation — 2026-11-29 (historical root set; superseded)

The next-step and “not yet” statements in this dated checkpoint describe the
state before the 2026-11-30 local capture command was connected. The current
gate is clean-baseline candidate capture followed by restore/build portability
measurement, as recorded under Current evidence.

- Vapor Core now has a read-only local inventory pass derived from the declared
  `VaporWorkspace`, canonical User Data root, and existing Cargo path resolver.
  The first draft covered `core/` plus every registered
  `projects/<stable-id>/` root and emitted a deterministically sorted schema-v2
  index. This `core/` inclusion was later removed from the production recipe
  after review found no stable Developer/CI consumer for that generated-workspace
  root. The current inventory covers the seven declared project roots only.
  It enforces caller-supplied inventory
  ceilings, and rejects missing roots, symlinks/special files, non-UTF-8 or
  non-portable paths, Windows path collisions, and unusable permissions. It
  does not serialize local absolute paths or modify target data.
- Vapor Core also has a streaming `ruzstd` Fastest encoder boundary. Because
  the pinned encoder unwraps I/O errors, latching adapters capture source,
  partial-write, zero-write, and flush failures and return them after encoding;
  the caller must discard any partial destination on error. Round-trip and
  injected I/O failure tests cover this boundary. No Cargo target archive or
  candidate writer is connected yet.
- `fmt --project vapor` and full `test --project vapor` passed through Vapor on
  Linux after these changes. No Windows test, actual target-tree inventory,
  archive size/time measurement, candidate, restore/build round-trip, or Cargo
  reuse evidence exists yet.
- The live User Data tree still has a legacy direct `debug/` subtree alongside
  `projects/`, and the canonical `core/` root is absent. The inventory must
  reject this as incomplete; no existing state was moved or packaged. A
  clean Vapor-managed build that populates the declared roots is still needed
  before a real candidate capture can begin.
- Big-picture review found the inventory API's exclusive-lock contract was
  only prose: a caller could scan without holding the Cargo host lock, then
  package files while Cargo changed them. `inspect_local_snapshot_inventory`
  now consumes a `CargoSnapshotHostLock`, validates its exact User Data root
  and build-host scope, and retains the guard in the returned inventory for
  the later file-read/pack step. A wrong-host lock is covered by a regression
  test. This is still an inventory primitive, not authority to publish a
  candidate.
- Candidate orchestration must resolve `VaporWorkspace` from the registered
  canonical Superworkspace, bind the exact project/root set into its recipe,
  and state the profile coverage it promises. The current inventory lists
  present files beneath declared roots; it does not prove that both `dev` and
  `release` artifacts exist or constitute a complete CI seed. The eventual
  writer must enforce the compressed archive byte ceiling as well as the
  inventory's expanded-file/index/entry/path ceilings.
- Big-picture scope check: standalone Player setup/release (#3) remains
  independent; clean Developer source/tool bootstrap (Vapor #4) is adjacent
  and must stay Vapor-owned; shared snapshots (#12) serve both persistent
  Developer setup and ephemeral CI with a cold managed fallback; portability
  measurement (#13) remains queued until a real candidate can be restored.
  No sccache/WebDAV compiler cache, Platform server capacity expansion, Steam
  work, or branch-governance cleanup was pulled into this tranche.

## Recipe-bound capture scope — 2026-11-29

- Added a versioned `Vapor-Build-Snapshot.toml` at the Vapor-Client container
  root. It explicitly covers all seven Cargo workspaces declared in that
  container's `.gitmodules`, the Developer `root build` command, the stable
  release-CI `root build --release --release-targets` command, both Cargo
  `debug` and `release` profiles, declared runtime targets, and Vapor-managed
  tools only. Its canonical serialized descriptor produces the recipe digest.
- Core's registered capture-context resolver starts from the discovered Vapor
  Installation, persisted Superworkspace root, and Vapor-resolved registered
  source context. It requires the recipe to belong to the direct
  `sources/Vapor-Client` checkout, validates the recipe's exact workspace set
  against that container's `.gitmodules`, loads each declared Vapor Workspace,
  and does not use `.vaporignore` as membership authority. Missing submodules,
  workspace manifests, or unsupported command/profile policies fail closed.
- The public local inventory entrypoint now derives User Data and workspace
  membership itself, acquires the exclusive host lock internally, and checks
  for nonempty outputs from both declared profiles for every
  `projects/<stable-id>/` root. Core's reserved `core/` target root is
  deliberately excluded: the declared shared `root build` commands do not
  promise to populate that separate Core-owned root. The lower-level fixture
  helper is private.
- Big-picture review agreed this is the right ownership boundary: generic
  Superworkspace discovery remains a local active-view API; its ignore rules
  must not define a published snapshot. The Superworkspace manifest is not a
  complete workspace roster, so the source-controlled candidate recipe owns
  the promised Client workspace/profile set.
- `fmt --project vapor` and full `test --project vapor` passed through Vapor's
  managed shell on Linux after the recipe, registration, and profile guards.
  `git diff --check` passed for the parent checkout; the nested Vapor diff was
  checked separately. No archive was created and no target data was changed.
- The current local target state is still ineligible: the legacy `debug/`
  layout cannot substitute for the seven
  recipe-declared project roots or the required `release/` outputs. The next
  step is to run a complete candidate recipe through Vapor-managed builds,
  estimate disk headroom, then add the bounded deterministic unsigned local
  archive path; signing, publishing, restore wiring, and portability remain
  separate later gates.
- Scope review again confirms Player release #3 is independent, Developer
  source/tool bootstrap Vapor #4 is adjacent, cache restore/build Client #12 is
  the current owner, and Client #13 portability stays queued until a real
  candidate can be restored. No sccache/WebDAV, Platform host expansion, Steam
  work, or broad branch cleanup was pulled into this slice.

### Focused contract review correction — 2026-11-29

- The first reviewer follow-up caught two issues in the original checkpoint:
  the production inventory took caller-selected host/target strings, and the
  profile gate included Core outputs not produced by the declared root build.
  The API now derives its host from the installed Vapor-managed toolchain,
  checks that toolchain and requested target are installed, and accepts only a
  target explicitly listed in the shared recipe. Project roots are the only
  recipe roots; Core's unrelated native/generated-workspace target root is out
  of scope.
- A second review caught that `App-Source.vapor.toml` belongs to Loo-Cast's
  Steam product. It is not authoritative for a Vapor Client snapshot. The
  recipe now owns its own sorted target matrix and its digest; targets are
  validated against Vapor's supported runtime matrix and the installed
  managed toolchain. No Loo-Cast manifest determines Client snapshot coverage.
- Nonempty debug/release output directories are only a readiness preflight,
  not evidence that the complete managed recipe finished successfully. A real
  candidate still requires successful Vapor-managed builds, a bounded archive,
  and restore/build evidence. No archive or target data was created or changed.

## Managed snapshot build operation correction — 2026-11-29

- Big-picture review found the recipe's earlier `root build` command labels were
  incorrect: that CLI command builds the active source workspace, while the
  recipe promises all seven registered workspace roots. No candidate build was
  started from that incomplete recipe.
- The recipe now names one semantic operation,
  `vapor-managed-registered-workspace-build`, with targets and profiles as its
  matrix. Vapor Core exposes that operation over the already-resolved registered
  capture context, preflights that all workspace toolchain pins match, and calls
  the same per-project managed Cargo executor with explicit target/profile
  values and stable Vapor target roots.
  It does not change active-source selection, capture an archive, or publish.
- A focused managed command test covers explicit debug/Linux and
  release/Windows target arguments. After the correction, Vapor-managed
  `fmt --project vapor`, full `test --project vapor`, and
  `check --project vapor` all passed on Linux. The semantic operation is not
  yet wired to a Developer UI/CLI entrypoint or the release CI workflow, so
  local Developer and ephemeral CI do not yet consume it. No snapshot-matrix
  build or archive was run; the managed Vapor test/check commands did update
  their normal test outputs under Vapor User Data.
- An independent big-picture review found no scope drift: this remains the
  shared Developer/CI snapshot operation owned by Client #12, while Player
  release #3 and managed source bootstrap Vapor #4 remain separate. The review
  also confirmed the key limitation: this is implemented groundwork, not a
  connected bootstrap flow or a proven snapshot candidate. Snapshot value,
  archive size, portability, and cross-machine Cargo reuse remain unproven;
  sccache/WebDAV stays removed.

## Native-target correction — 2026-11-29 (historical status)

The status and next-step statements in this section were recorded before the
local candidate operation was connected on 2026-11-30. They remain evidence
about the host/target contract, not the current implementation state.

- A follow-up big-picture review found that the operation still attempted all
  recipe targets on whichever host invoked it. This could mix host-built
  build-script/proc-macro outputs into the wrong target candidate.
- The operation now selects only the declared runtime target matching Vapor's
  managed native runtime target and rejects hosts with no matching recipe
  target. The recipe names this policy explicitly; Linux and Windows builders
  must run separately to prepare their respective candidates.
- Inventory inspection enforces the same rule: a recipe-declared but
  non-native target cannot be inventoried on this host, preventing a stale
  cross-target tree from being mistaken for a native candidate.
- Vapor-managed `fmt --project vapor` and full `test --project vapor` passed
  after the correction. The reviewer confirmed this preserves the shared
  Developer/ephemeral-CI goal while keeping Player release #3 and Git bootstrap
  Vapor #4 separate. The standalone release docs set the Linux ABI ceiling at
  glibc 2.35, but the snapshot's builder environment does not yet bind that
  floor; the minimum Windows OS baseline and stable environment identity are
  unresolved, so matching triples alone do not authorize reuse.
- The operation remains disconnected from candidate capture, restore, Developer
  setup, and CI. No matrix build, archive, Windows execution, or cross-machine
  reuse is proven. Bind Linux builders to the documented glibc 2.35 floor,
  choose the minimum Windows baseline and stable environment digest, and check
  full-recipe space/archive bounds before starting capture; Windows activation
  remains unproven.
- Live builder-host evidence: this checkout is running on Arch Linux x86_64
  with glibc 2.44 and only about 29 GiB free on the Vapor volume. That host is
  not the documented Ubuntu 22.04/glibc 2.35 Linux release baseline, and the
  current free space is not enough to safely start the full seven-workspace,
  two-profile recipe based on the existing output footprint. Do not publish or
  treat a snapshot captured here as the Linux baseline candidate. The next
  useful step is to define the signed baseline identity and measure/prepare the
  candidate on a clean baseline-capable runner; do not evict unrelated local
  output trees just to force a capture.

## Snapshot baseline identity gate — 2026-11-29

- The recipe now declares a Linux snapshot builder identity of Ubuntu 22.04 /
  glibc 2.35. Vapor derives a stable SHA-256 environment identity from that
  canonical descriptor; it contains no checkout path, username, or runner ID.
- The snapshot build operation and candidate inventory call the same live
  environment resolver before using managed Cargo roots. It checks the live
  `/etc/os-release` ID/version and reads the already-mapped GNU libc image to
  identify its embedded version, without invoking an ambient host executable.
  It fails closed when the host does not exactly match the declared baseline.
- Windows remains eligible for ordinary Vapor-managed builds, but has no
  snapshot baseline declared. Its snapshot path stays gated until a minimum
  Windows builder baseline is selected and experimentally shown to restore and
  reuse outputs. This does not change the standalone Client runtime floor.
- The big-picture reviewer confirmed that the Linux gate supports the shared
  local Developer + ephemeral CI snapshot and remains separate from Player
  release #3 and managed-source bootstrap Vapor #4. The reviewer emphasized
  that OS/ABI identity is not portability proof: only a clean Ubuntu 22.04
  candidate plus cross-home restore/build measurements can establish reuse.
- Vapor-managed `fmt --project vapor` and full `test --project vapor` passed.
  The test suite exposed a parser edge case in glibc's trailing release
  punctuation and the absence of `VERSION_ID` on rolling distros; the parser
  now handles the former and treats the latter as an unsupported identity.
  Added tests cover recipe validation, exact host identity matching,
  stable target-specific digesting, live mapped-libc detection, and the fact
  that a build target can exist without snapshot eligibility. No candidate was
  built, archived, restored, or published; this Arch host correctly cannot
  produce the Linux candidate.
- Restore-side comparison of this digest to the signed manifest, producer
  wiring, clean-runner candidate creation, Windows baseline, and empirical
  cross-machine reuse remain open.

## Native provider unification — 2026-11-29

- Linux x86_64 Cargo builds now select the pinned Vapor-managed Zig 0.16.0
  compiler, linker, and archiver through stable wrapper command names and a
  Vapor User Data `PATH` prefix. Developer workspace operations, Core build/run
  and snapshot operations, Client release builds, and Rustdoc use that same
  provider. The snapshot recipe's provider identity binds the archive SHA and
  wrapper contract.
- Zig readiness now checks the recorded wrapper contract and exact generated
  wrapper contents. An older or modified installation is repaired instead of
  being accepted as compatible. Developer setup progress text now describes
  native as well as cross-target use.
- Vapor-managed `fmt --project vapor` passed. The full
  `test --project vapor` compiled and exercised the changed provider tests, but
  still fails the previously recorded Player-service role test because this
  machine is already configured as Developer. The changed Linux provider tests
  passed. `git diff --check` passed in the parent and nested Vapor checkout.
- This closes a tool-selection inconsistency, not the shared snapshot feature.
  There is still no usable candidate from this Arch/glibc 2.44 host, no restore
  call in Developer or ephemeral CI, and no cross-home or clean-runner Cargo
  reuse evidence. A second general SDK `vapor workspace` path accepts arbitrary
  user workspaces and is outside this Client snapshot provider tranche; its
  native-tool coverage remains a separate Vapor-owned follow-up, especially
  for Windows MSVC hosts.

## Local deterministic archive capture — 2026-11-29

- `LocalSnapshotInventory` now retains its canonical User Data and registered
  target-root mapping while it owns the exclusive Vapor Cargo host lock. Its
  archive writer streams inventory-ordered USTAR/PAX data into one Zstandard
  frame through a bounded channel, hashes the exact compressed bytes, and
  enforces a caller-provided compressed-size ceiling. It emits the existing
  schema-v2 `snapshot.json` contract and does not produce a signed manifest or
  publish anything.
- Capture rechecks regular files and directories against the inventory as they
  are serialized, rejects links/path escapes, and requires callers to discard
  partial output on any error. A deterministic archive/parser/signature-fixture
  roundtrip test and an empty-directory replacement regression test were added.
- Vapor-managed `check --project vapor` passed after the writer landed. The
  full managed `test --project vapor` compiled the changed workspace but stops
  at the known Player-role integration test
  `player_service_rejects_workspace_run_configuration_without_developer_setup`
  (machine is configured as Developer), before the new `vapor_core` archive
  tests execute. The targeted regression therefore remains unconfirmed; no raw
  Cargo invocation was used to bypass Vapor's current test surface.
- The independent big-picture review found the slice aligned and bounded; it
  highlighted the directory revalidation gap, which is now addressed. This is
  still only a local producer primitive: no candidate identity/manifest,
  production signature, upload/handoff, Developer or ephemeral-CI consumer,
  published snapshot, clean-baseline run, cross-home restore, or Cargo reuse
  result exists. The current Arch/glibc 2.44 host remains ineligible to produce
  the declared Ubuntu 22.04/glibc 2.35 Linux baseline candidate.

## Local archive writer correction — 2026-11-29

- The first Vapor-managed full test run exercised the new capture tests and
  exposed two test/writer defects: the roundtrip fixture allowed a smaller
  Zstandard window than the managed encoder emits, and the USTAR writer
  stripped required trailing slashes from directory member paths. The fixture
  now permits the encoder's 128 KiB window. USTAR path selection and header
  emission now preserve directory slashes, including PAX fallback for long
  directory names.
- A subsequent full `test --project vapor` passed through Vapor's managed
  shell on Linux, including the deterministic archive/strict-parser roundtrip
  and the regression proving a failed compressed sink stops reading target
  data early. `git diff --check` passed in the Client and nested Vapor trees.
- This proves the local writer/fixture contract only. There is still no
  snapshot fetch/restore caller, test-key capture/restore/build experiment,
  production candidate, Developer/CI API integration, or Cargo reuse result.
  The current host is Arch/glibc 2.44 and cannot produce the declared Ubuntu
  22.04/glibc 2.35 candidate.
- Big-picture and implementation review resolved the root-set question:
  Client #12 must describe only the seven registered
  `projects/<stable-id>/` roots. Core crate outputs are already built within
  those registered workspaces; the separate `core/` target root is reserved
  for generated-composition/native Core operations, but no production consumer
  is currently evidenced for this shared recipe. Add that root only when a
  real declared consumer and reproducible input contract require it. The
  GitHub connector rejected the attempted issue-body update with 403, so live
  Client #12 still incorrectly says the `core/` root serves generated
  composition/native operations; the local spec and workstream are corrected.
- A second independent review confirms that a production consumer command is
  not yet actionable: no candidate exists, no production Build Cache key is
  pinned, Windows has no declared/verified restore baseline, and the current
  release CI build runs on Windows while only Ubuntu 22.04/glibc 2.35 is
  snapshot-eligible. Developer reconciliation provisions tools but does not
  initialize builds. Do not add a production Developer/CI caller until a
  bounded clean-Ubuntu capture/restore/build proves value and the trust/baseline
  contract is settled. Client #3 signed release/lifecycle and Vapor #4 managed
  Git source bootstrap remain the adjacent immediate workstreams; snapshots
  must not gate Player setup.

## Big-picture re-review — 2026-11-30

- Two independent read-only reviews confirm the proposed next slice remains
  within Client #12: a local-only capture/sign/verify/restore experiment, with
  no production key, network write, publication, Developer/CI integration, or
  Player gate. The review also confirms that existing fixture tests already
  cover signed verification and Linux activation separately; another synthetic
  fixture test would not prove portable Cargo reuse.
- Meaningful portability evidence requires the full registered seven-project,
  two-profile capture and a Vapor-managed follow-up build from a distinct
  checkout path and isolated User Data root, with identical source identities.
  The signing key may exist only in memory for this experiment; all synthetic
  manifest identity values must be labeled test-only and cannot be presented
  as production lock/source identity.
- The current Arch/glibc 2.44 host cannot provide the declared Ubuntu
  22.04/glibc 2.35 baseline, and its existing mixed target data/free-space
  evidence makes a broad local rebuild unsuitable. Windows restore remains
  cold-build-only. The next honest empirical gate therefore needs a clean,
  adequately provisioned Ubuntu 22.04 runner; do not add a consumer or claim
  reuse until that run demonstrates it.
- Clarified the Core API documentation: `build_registered_snapshot_workspaces`
  prepares the complete candidate matrix and is not the shared consumer
  bootstrap operation. The eventual Developer and ephemeral-CI path must call
  one restore-then-requested-build API with managed cold-build fallback.

## Big-picture review checkpoint — 2026-11-30

- A fresh independent review confirmed the source-provenance tranche stays
  inside Client #12: it records audit provenance without turning source
  revisions into a compatibility selector, and it does not revive sccache or
  WebDAV. Client #3 remains Player release/install, Vapor #4 owns managed Git
  and blank-machine Developer source bootstrap, Platform #3 owns candidate
  orchestration, and Client #13 owns portability measurement.
- The immediate gap is still end-to-end use, not more identity/schema design:
  no supported clean-baseline capture, published candidate, network restore
  caller, or shared Developer/CI restore-build entrypoint exists. The current
  Arch/glibc 2.44 host cannot produce the declared Ubuntu 22.04/glibc 2.35
  baseline. The standalone release workflow's Linux job only packages the
  Windows-runner outputs; it does not bootstrap and build Vapor on Linux.
- Next proof should use an Ubuntu 22.04 runner and the signed standalone setup,
  keep source checkouts under Vapor's canonical `sources/`, and run every
  tool/build operation through Vapor. Any temporary source seed must remain
  explicitly temporary and must not normalize into a permanent toolchain
  bypass. Then capture and restore against a separate checkout and User Data
  root before wiring the same API into Developer setup and ephemeral CI.
- Reviewer caution: pre/post Git provenance comparison rejects source changes
  that persist across the build, but cannot detect an edit-and-revert during
  compilation. A future signed candidate producer must build an immutable
  source view or otherwise enforce source immutability, and reject dirty
  provenance before signing. This limitation does not authorize local
  diagnostic archives for publication.

## Cross-workstream release review — 2026-11-30

- Independent payload/pin and big-picture reviews confirm the standalone
  archive is scoped to Vapor, not the Steam game tree: it copies the target
  binary directory, launcher, tool scripts, toolchain metadata, and standalone
  app marker, while excluding workspace state and Alpha/MadMax/Workshop/SSH
  content. It is not yet a per-file allowlist. Do not prune staged binaries or
  tool scripts until their product/runtime closure is traced.
- Client #3 remains the nearest user-visible gate. Run #39's candidate expired
  and proved package/ABI checks, not Windows lifecycle behavior. Current `dev`
  cannot safely be merged to `main`: it is 142 commits ahead, the successful
  build is tied to the complete seven-submodule tuple, and `main` publication
  is automatic. Keep #12 out of the Player release gate; it still lacks a
  clean baseline candidate and restore consumer. Keep Vapor #4 separate as
  Developer-only managed source/tool bootstrap.
- The next release proof is a committed, exact-source candidate with its
  root config, workflow, all seven pins, and temporary bridge recorded, then
  clean Windows lifecycle validation before promotion. The Linux package is
  already ABI-checked on the declared baseline; runtime lifecycle remains
  unproven. `libunwind.dll` is still required by the workflow package contract;
  do not call it removed or unnecessary based on the current import check.

## Big-picture review checkpoint — 2026-11-30 (restore-path precision)

- Independent Atlas, source-path, and server-contract reviews agree that the
  ownership split and seven-workspace snapshot recipe match Client #12 and
  Platform #3. There is still no supported candidate, production trust pin,
  network restore caller, shared Developer/CI consumer, or portability result.
- Live Platform #3 still says a separate `core/` root serves generated
  composition/native Core operations, while Client #12, the checked-in recipe,
  and the current Atlas decision exclude that root until a real consumer and
  reproducible input contract exist. The connector rejected a body update
  with 403; a verified browser comment now records the correction. The issue
  body itself remains stale and should be reconciled when its body can be
  updated.
- Core now exposes `restore_registered_snapshot_from_signed_archive`, which
  derives compatibility, roots, host, and User Data from the active Vapor
  installation and activates verified bytes under the exclusive host lock.
  Resource ceilings remain explicit; the Vapor-managed test suite compiles the
  entry point and verifies registered-root derivation, but no end-to-end call
  with an actual candidate has run. A clean-baseline proof can exercise it
  through a bounded Vapor-managed diagnostic/test path; no user-facing restore
  command exists yet. Do not wire ordinary setup/CI to it before baseline,
  resource limits, and production trust are established.
- The next useful evidence remains clean Ubuntu 22.04/glibc 2.35 capture,
  restore into different canonical User Data and checkout roots, and a normal
  Vapor-managed build recording archive size, restore/build time, Cargo reuse,
  invalidation, and correctness. The Arch/glibc 2.44 workstation remains
  ineligible. No sccache or separate CI cache lane is justified absent a
  measured snapshot-specific reuse gap.
- A separate shared-Core review recommends implementing the canonical
  restore wrapper against signed fixtures before candidate production, while
  keeping network transport, production trust, measured limits, and Developer/
  CI wiring disabled until the clean-baseline proof. This fits Client #12's
  explicit allowance for fixture-backed API development without asserting
  that a production restore path or user-facing command exists.

## Restore primitive review — 2026-11-30

- A fresh read-only big-picture review reconfirmed that this remains Client #12
  work: one restore/build path for persistent Developer initialization and
  ephemeral CI. Client #3 Player setup stays independent; Vapor #4 still owns
  Developer source/tool bootstrap; Platform #3 owns candidate production; #13
  remains queued for measured portability. No generic provider expansion,
  disaster-recovery work, or sccache lane was pulled into this tranche.
- Core's registered restore primitive now verifies and extracts before taking
  Cargo's exclusive host lock, then re-derives compatibility, roots, and the
  canonical User Data root under that lock before activation. A prepared
  candidate cleans its staging tree on every pre-journal exit; after journal
  ownership transfers, recovery retains the transaction state. This avoids
  blocking Cargo for multi-gigabyte archive work while rejecting stale inputs.
- The API remains a Core primitive: caller-supplied archive bytes, keys, and
  limits; no pinned production Build Cache trust source, HTTP transport,
  shared restore-then-build consumer, or managed cold-build fallback exists.
  Do not wire ordinary Developer setup or CI to this entry point yet.
- Vapor-managed formatting passed. `test --project vapor` compiled the change,
  but the workspace command exits on the existing
  `player_service_rejects_workspace_run_configuration_without_developer_setup`
  process test. The Vapor-built Core unit-test executable passed all 146 tests,
  including pre-journal staging cleanup. This is code/test evidence only: no
  actual signed candidate restore, supported-baseline capture, or
  cross-machine reuse has been exercised.
- Next step remains the shared Vapor workspace-build restore/fallback API with
  signed fixture coverage, after separately resolving production trust and
  supported-baseline/resource-limit gates. The latest independent review found
  no new ownership or scope conflict.

## Cross-path cache identity checkpoint — 2026-11-30

- A read-only integration review found that ordinary root builds keyed Cargo
  targets by the enclosing App source identity and root-relative manifest,
  while snapshot roots used each registered workspace's identity and
  workspace-relative manifest. The identical hash function did not make those
  different inputs compatible; a restored archive would miss the root build's
  target directories.
- The provider now resolves one canonical Cargo target identity from each
  registered workspace marker and its root Cargo manifest. Workspace builds,
  root builds, release artifact lookup, and project locks use that identity.
  Markerless legacy children retain the old root-derived identity. Explicit
  cache cleanup locks both canonical and legacy IDs in stable order and removes
  both directories; ordinary builds do not migrate or delete old caches.
- Regression fixtures prove the registered `Vapor` workspace and its root
  build select the same identity, while a markerless root child preserves its
  prior identity. A cleanup regression proves canonical and legacy cache
  directories are removed once each while an unrelated project cache remains.
  Vapor-managed `fmt --project vapor` and
  `test --project vapor` passed; the latter compiled on the current host in
  2m12s before the cleanup-test addition; the final full managed test rerun
  passed after it. `git diff --check` passed. This proves code and local
  fixture behavior, not archive restoration or measured Cargo reuse.
- A big-picture subagent review initially missed the distinction and corrected
  its finding after tracing exact inputs. The boundary remains Client #12;
  Client #3 Player release, Vapor #4 managed Git bootstrap, Platform #3
  candidate production, and Client #13 portability measurement stay distinct.
  Production restore/CI wiring remains disabled until a signed candidate,
  trust configuration, resource limits, and supported-baseline evidence exist.

## Trust and transport boundary review — 2026-11-30

A separate read-only architecture review checked whether the App Release
manifest should carry the Build Cache endpoint, trust key, and restore limits.
Keep the endpoint fixed to the existing Build Cache route in Vapor code unless
endpoint migration becomes a real requirement. Keep verifier resource ceilings
inside Vapor; signed candidate metadata must not choose its own limits, and
target-specific ceilings remain unset until candidate and supported-host
measurements exist. The already signed App Release manifest is a suitable
future authenticated delivery channel for the Build Cache public key alone,
but adding it requires a coordinated manifest-schema rollout. Persisting a
verified key is not required if explicit bootstrap re-verifies immutable
metadata on demand. This is not needed for fixture work yet; the separate Build
Cache signing authority remains an owner decision, and neither the App Release
nor VPS SSH key may be reused.

The review recommends the next #12 slice stay on fixture-backed transport and
one shared restore-to-managed-build caller, with trust, identity, and limits
injected by the test harness. No app-release schema change, production key,
HTTP-to-production restore, or cache-size policy is enabled by this checkpoint.
The Client provider restore/build seam remains uncalled by local Developer
bootstrap and CI, so the acceptance path is not complete.

**Big-picture review checkpoint — 2026-11-30 (ongoing review requested):** two
fresh read-only reviews reconfirmed the same ownership boundaries and found no
reason to revive sccache or widen this into generic tool provisioning. They
also rechecked the adjacent urgent work: Client #3's exact-release Windows
setup smoke is present only after publication and has not run, so it remains a
separate user-visible release gate; it does not make snapshots a Player
prerequisite. Client #3 still cannot be promoted from the current dirty `dev`
tree wholesale because the successful release candidate is tied to its full
source/submodule tuple and publication is automatic on `main`.

For #12, the missing layer is now precisely bounded: derive current request
identity from the registered Vapor installation in Core, then exercise the
existing restore-before-managed-build seam through fixture transport. Keep
that path non-authoritative until a real candidate, independently provisioned
Build Cache public key, and measured archive/index ceilings exist. A routine
Developer build must not contact the service; CI and first-time/explicit
Developer seeding must converge on the same API when their bootstrap callers
are wired. Linux baseline capture and managed-Git distribution remain blocked
by the known host and licensing/tool-payload gates; Windows snapshot activation
remains cold-build-only. No production transport, trust key, quota, CI caller,
or user-facing restore command was added by this review.

**Fixture transport review — 2026-11-30:** the fixed-route provider adapter is
now implemented as an explicit API, with caller-supplied Build Cache trust
keys and resource limits. It obtains the request's product version from the
active standalone release and derives lock/toolchain identity through Core's
registered snapshot resolver. Signed fixture tests cover route/headers,
verification before archive fetch, size bounds, status classification, and
exactly-one managed-build fallback. Independent review found no scope drift:
there is still no ordinary-build polling, production trust, configured quota,
Developer/CI caller, or server publication change.

This slice does **not** prove registered activation or Cargo artifact reuse:
the hermetic fixture cannot create a legitimate registered source/toolchain
without bypassing Core's checks. Tests were not run because the available
Vapor-managed test command selects the entire workspace; root and nested
`git diff --check` passed. A follow-up made response-body reads
cancellation-aware and added a fixture test for the interrupted-read boundary.
Request connection/header waits remain bounded by the caller-supplied timeout
and are checked for cancellation immediately afterward. Keep activation and
cross-machine reuse as explicit open evidence gates.

## Trust-delivery compatibility review — 2026-11-30

An independent read-only review traced the proposal to distribute Build Cache
public keys through the signed immutable App Release manifest. The trust
separation is sound: the app-release key authenticates the delegation, while a
distinct Build Cache key signs snapshot manifests. Fetching only during explicit
Developer/CI bootstrap preserves cold-build fallback and keeps Player install,
update, and launch independent.

Do not publish schema 3 directly. The current Client verifier is strict and
accepts release schemas 1/2; the Artifact live-bundle validator and Admin
release audit currently require schema 1. Existing installed updaters could
reject the new latest manifest before upgrading. Before changing the release
schema, either ship a schema-1/2 bridge release that teaches the updater and
server validators the new contract, or define a separate compatibility-safe
delegation resource authenticated by an already trusted key. Validate old
schema-1/2 installation and update paths. Any delegation must be typed,
purpose-scoped to Build Cache snapshot manifests, reject duplicate key IDs,
and retain fixed endpoint and Vapor-owned resource limits. Artifact unavailable
or missing delegation means no restore and one ordinary Vapor-managed build.

The shortest no-stranding path for an initial empirical proof is a dedicated
Build Cache public key pinned in the new Client release. If independent key
rotation is needed, prefer a separate versioned, signed delegation resource
over expanding the current strict App Release schema. An extra metadata file
inside the signed archive is not sufficient by itself: extracted files are not
re-verified when bootstrap reads them. This review does not widen fixture
transport: it proves neither a registered restore caller, real candidate, nor
artifact reuse. Keep trust consumption and key provisioning behind those gates;
never reuse the App Release or VPS SSH private key. Review again at the next
call-site boundary.

## Generation-consistent current reads — 2026-11-30

The current-snapshot transport now pins its three HTTP reads to one manifest
generation. The server returns a strong manifest ETag, requires it as
`If-Match` for signature/archive reads, and returns `412` when the pointer no
longer names that generation. Per-target read/write locks coordinate those
reads with promotion and cleanup; archive streaming owns its read guard until
the body finishes or is dropped. Client restarts the full bounded sequence on
generation changes and refetches once when restored archive size/digest
verification disagrees. Client also verifies that the manifest ETag is the
SHA-256 digest of the exact signed manifest bytes. Unavailable/rejected restore
remains an optional seed and the shared composition proceeds to one
Vapor-managed build. No ordinary build or Player launch is wired to this
transport.

An independent big-picture review found no concrete race or ownership issue in
this slice. It reaffirmed that Client #12 is still not active acceleration:
there is no Developer/CI production caller, production trust or measured
resource limits, compatible signed candidate, or cross-machine reuse proof.
The change remains transport/fixture groundwork; keep Player release #3,
managed Git bootstrap Vapor #4, Platform candidate production #3, and
portability evidence #13 as separate gates. `git diff --check` passed for the
Client, Platform, and Build Cache Server worktrees. Tests were not run: the
available `vapor` resolves to the Steam depot launcher, and its earlier
managed invocation resolved Steam's replaceable App Instance as Vapor home
instead of the canonical User Data home. No raw Cargo/Rust command was used.

## Updated managed test evidence — 2026-11-30

The standalone Vapor Shell can be invoked directly from its immutable release
with explicit canonical app and User Data roots; the generic `vapor` on PATH is
still the Steam launcher. Vapor's own `resolve-lockfile --project vapor`
completed offline after `test --project vapor` correctly rejected a stale
lockfile. The managed test then compiled the workspace and exposed missing
module imports, a direct `ring` dependency requirement, a moved cancellation
callback, and a fixture-test mutability error in the new transport slice; those
were corrected in the authored adapter and manifest. The managed workspace
test compiled the adapter and reached integration tests. The
`vapor_client_service --test process` target reported 12 passed and 1 failed:
`player_service_rejects_workspace_run_configuration_without_developer_setup`.
The live canonical role is `ecosystem-developer`, while the installed shell
reports Developer tools not installed, so the failure is likely host-state
sensitive. The overall workspace test command is not green; the 12/1 count is
for that integration target, not the whole workspace. No cross-machine restore
or Cargo reuse was measured. Vapor still owns all Cargo resolution and test
execution; no raw Cargo/Rust command was used.

The big-picture review remains unchanged: #12 owns shared Developer/ephemeral
CI bootstrap, while Player release #3, managed Git bootstrap #4, candidate
publication, and portability #13 remain separate gates. No Developer or CI
caller, production trust key, measured ceiling, or production snapshot is
enabled by this transport checkpoint.

## Big-picture sequencing review — 2026-11-30

An independent scope review evaluated adding durable Cargo `fresh`/rebuild
counters now. The counters are required evidence for Client #13's first real
restored-versus-cold snapshot comparison, but no compatible signed candidate
or production restore caller exists yet. Implementing them now would mostly
measure ordinary managed builds and would not advance standalone Player
install/update/repair or validate snapshot portability. Defer the metrics API
until the experiment can compare an actually restored snapshot with a cold
managed build.

When that experiment is ready, keep measurement opt-in and limited to that
run. Count Cargo `compiler-artifact` compilation-step events (not filenames),
preserve per-invocation boundaries, classify missing freshness as unknown,
and mark truncated/malformed artifact records incomplete. Report reuse
separately from restore/download/extraction/build timings; do not claim the
snapshot caused reuse without a cold comparison. Do not add ordinary-build
polling, cache-server workspace-freshness authority, a CI-only path, or
sccache.

The nearer user-facing gate remains Client #3: current issue evidence says
run #39 passed build/package checks but did not publish, and run #41 is still
pending. The user asked us not to poll that run; wait for their update. Do not
promote broad `dev` into auto-publishing `main`, which would include unrelated
integrated work. Continue with bounded release work that does not depend on
the run result; keep #12/#13 active but behind actual candidate and restore
evidence.

## Big-picture review correction — 2026-11-30

Two fresh read-only reviews found that the architecture remains aligned, but
some earlier status text is now stale. Core-derived request identity,
fixture-backed HTTP transport, and shared restore-before-managed-build
composition exist. They remain groundwork only: no production Developer/CI
caller, production trust configuration or measured limits, compatible
published candidate, or cross-machine reuse evidence exists. Keep restore
optional and production-disabled; the next snapshot proof should use the
existing composition on a supported clean baseline and measure real Cargo
reuse. Do not create a second cache path or revive sccache.

The independent review also approved a narrow Developer-tool follow-up to
remove host `tar` from Core cross-target and Tracy archive extraction. This is
managed-tool ownership (#8 for Tracy), not a Player release or snapshot change.
Legacy Developer teardown and release-CI's incidental SteamCMD acquisition
remain separate open findings. Client #3, Vapor #4, Platform-Server #3, and
Client #13 retain their distinct owners and acceptance gates.

## Persistent cache continuation — 2027-01-02

- State: foreground implementation; Linux identity is configured, signed publication and a production consumer run remain.
- User direction: implement durable snapshot reuse despite prior docs/issues; ordinary build workflows may cold-build when cache is unavailable. Initial capacity baseline is GitHub Ubuntu 22.04; Windows is deferred until a native producer and lifecycle smoke gate exist.
- Completed this continuation: Actions environment `vapor-build-cache` is restricted to custom branch `main`; a dedicated Ed25519 signer and private PKCS#8 key are stored only in that environment. Public key (raw Ed25519, base64) is `n6iUSgpTVCsh5JffA+ith2z7WyAoZ3NYsMPsfDeAe10=`; key ID is `vapor-build-cache-2027-01-02`. A separate SSH key is restricted to local forwarding for `127.0.0.1:7117`; GitHub Actions holds its private half. The primary host’s `vapor-build-cache.service` is active and the authenticated tunnel health check succeeded.
- Host evidence: public status reports Linux `configured=true`, `current=false`; Windows remains unconfigured. `/srv/vapor-storage` is mounted from the Storage Box, with no service credentials or secret values read.
- Existing measured baseline is Actions run `53271628724` (job `164973372297`): Ubuntu 22.04, 7 snapshot roots, 54,130 entries, 20,337,732,608 expanded bytes, 8,417,840,127 compressed bytes, 2,173 seconds. The unsigned diagnostic artifact remains available; it is not a published cache.
- Vapor restore implementation is merged to Vapor main as PR #22 (`edc16961be8ea9bb02650fd92064920358d43e29`). It pins the Linux Build Cache trust key and measured limits, invokes restore before ordinary workspace builds, reports cache hits and cold fallbacks, and keeps non-Linux targets on their managed build path.
- The Vapor-Client measurement PR #79 is being extended with the protected `snapshot-publish` mode. It preserves the proven Linux source pin and managed Rust 1.101.0 install, validates exact candidate identity, signs with the dedicated key, and publishes through a one-use ticket over the restricted tunnel.
- Remaining proof: finish and merge PR #79; publish the exact Linux snapshot through the protected workflow; confirm cache status becomes current; then run a fresh Vapor-managed build and verify a cache hit and cold fallback. Windows remains deferred. The real user checkout and unrelated dirty worktrees are preserved.
