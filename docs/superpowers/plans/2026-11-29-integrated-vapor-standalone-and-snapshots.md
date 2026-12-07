# Integrated Vapor Standalone and Shared Snapshot Work Plan

> **Status:** owner-directed work map. It reconciles the current issue graph,
> local source, snapshot contract, and the clarified cross-platform direction.
> It is not a claim that any acceptance gate below has passed.
>
> **Superseded Git decision:** this plan's managed-Git acquisition and
> distribution steps are historical. The current policy uses compatible
> system Git through Vapor's provider; it does not build or bundle Git. Follow
> `docs/superpowers/plans/2026-12-04-vapor-developer-setup-recovery.md` for the
> current setup work.

## Current evidence and constraints

### Standalone setup checkpoint — 2026-11-30

Two independent reviews confirm the no-argument `vapor-setup` GUI already
owns signed install/update, repair, local version selection, ordinary
uninstall, and explicit erase-all through the shared Installer API. Adding a
second set of headless lifecycle commands would duplicate that interface and
would not close the user-facing release gate. The stable bootstrap and the
Developer/snapshot work remain separate: this change does not add Git, Cargo,
SteamCMD, or Steam dependencies to Player setup.

The unresolved Windows question is whether the separately signed
`vapor-setup.exe` can start, fetch and install the published signed release
without a neighboring `libunwind.dll`. Client CI now includes a post-publication
smoke design that downloads the immutable setup URL only after verifying the
Ed25519 manifest, checks signed size/SHA-256, requires the bootstrap directory
to contain only that executable, and installs/repeats installation under an
isolated `LOCALAPPDATA`. It exercises the exact published stable pointer; it
cannot run before publication without testing the previous release. The
workflow and three verifier fixtures are locally authored and Python-tested,
but the Windows job has not run. A failure will be detected after the stable
pointer has advanced, so this is pre-alpha production validation, not a
pre-publication gate. It proves install/bootstrap only; GUI repair, role
promotion, uninstall, Linux runtime, Developer Git bootstrap, and snapshot
restore remain unproven.

The local workflow now adds pre-publication process-start checks for both
staged setup binaries: Windows runs the `.exe` from a one-file directory with
System32-only `PATH`, and Ubuntu 22.04 runs the Linux binary from a one-file
directory with a clean environment and base OS tool paths. These check loader
and help startup before candidate upload. They do not test release download,
signature verification, extraction, data-root writes, GUI lifecycle, or the
published feed, and neither has run on GitHub Actions yet.

### Big-picture boundary review — 2026-11-30

An independent review rejected a clean Linux Developer/snapshot CI job as the
next proof: Vapor #4 still has no distributable signed Git payload, the local
Linux machine is outside the declared snapshot ABI, and a generic Ubuntu job
would not prove Vapor-owned source/tool bootstrap. Keep Client #3 as the
nearest user-visible gate because Player setup does not require Git or Build
Cache. Continue #12 through fixture/local-capture work or bounded runner
capacity measurement; wait for managed Git and a feasible host before claiming
clean Developer/snapshot proof.

The companion source audit distinguished the two Developer setup routes:
primary role promotion already uses Core `DeveloperEnvironment::reconcile`,
while legacy `dev-env install` still duplicates setup and has host
`curl`/`sha256sum`/`tar` assumptions. Several Core Developer providers also
invoke host `tar`, and Linux Tracy can fall back to host CMake/compiler tools.
These are Developer-tool ownership issues, not Player-installer requirements.
Do not relabel them as #3 regressions or widen #12 into a generic tool
framework. Vapor #4's signed Git redistribution/source evidence remains a
real gate; the temporary runner-Git seed stays temporary and cannot qualify as
clean-bootstrap proof.

**Promotion-scope review — 2026-11-30:** GitHub confirms `main` is
`bda3b37` and `dev` is `44078c0`, 142 commits ahead with 70 changed files.
The range includes Alpha, MadMax, Workshop, Steam, and Platform SSH work.
Any successful `main` workflow run signs and publishes, and there is no open
release-only PR. Keep `main` unchanged; do not merge `dev` wholesale. Run #39
is build/staging/package evidence only; its candidate artifacts have expired,
the feed remains `0.5.0-pre-alpha-0.1.1`, and Windows runtime lifecycle is
unproven. The current local workflow also has an uncommitted build/stage split,
so it is not byte-for-byte the workflow that produced #39.

Manifest audit confirms the intended roles are distinct: `root build` loads
the source authority from `App-Source.vapor.toml`, while standalone staging
copies `Standalone-App.vapor.toml` to the packaged `App.vapor.toml`. The
repository's regular `App.vapor.toml` is the Loo-Cast/Steam product manifest;
it is not the standalone Vapor package identity. This removes the suspected
manifest ambiguity, but it does not establish that a release-only promotion is
ready. A focused promotion still needs an explicit allowlist of root config,
workflow, and transitive Vapor/CLI/Installer pins matching the successful
candidate, followed by a fresh hosted validation. The temporary Developer
role/Git bridge remains in that pipeline; it cannot satisfy final managed-tool
bootstrap acceptance.

**Payload and pin review — 2026-11-30:** run #39's exact candidate expired, so
the audit is source-policy evidence rather than a byte-for-byte reconstruction
of that hosted payload. The archive script currently copies the entire staged
target directory and the complete `resources/vapor/tools` tree. That includes
the Vapor CLI/Installer/GUI/IDE/service binaries, Steam entrypoint and
Steamworks runtime, both production and development tool scripts, launch
wrapper, and metadata. Alpha, MadMax, Workshop, and Platform SSH implementation
are not packaged; the Platform release-preparation script is a separate
candidate file. Do not describe the current archive as a minimal Player-only
payload until runtime dependency tracing produces an allowlist.

Run #39 is tied to the complete seven-submodule `dev` tuple. Six changed pins
own staged outputs or the temporary role bootstrap; Vapor-Examples has no
promoted binary, but the only successful root build covered all seven, so
dropping it is unproven. Retaining the full tuple is the smallest evidence-
preserving candidate recipe. `main` lacks the release workflow/product config,
and a successful `main` run publishes automatically. No safe narrow promotion
is established. The newest GUI pin also says static unwinder flags do not
guarantee a self-contained setup executable, while the workflow still requires
and verifies bundled `libunwind.dll`; package checks are not Windows runtime
proof. Keep main and the public feed unchanged until a fresh exact-source
candidate and Windows lifecycle evidence resolve that seam.

### Big-picture review — 2026-11-29

The work has three separately owned gates, ordered by user value:

1. **Standalone Client distribution and lifecycle (Client #3):** the current
   hosted proof is run #39 on `dev`. It passed managed build/staging and
   Windows/Linux package validation, but stable signing/publication were
   skipped and no Windows runtime lifecycle was exercised. This is the nearest
   Player-facing release gate and does not depend on snapshots.
   The promotion-scope audit found `dev` 142 commits / 70 changed files ahead
   of `main`, including Alpha, MadMax, Steam, and Platform SSH work alongside
   standalone changes. A successful `main` run signs and publishes
   automatically, so this comparison is not a focused Player release
   candidate. Run #39's one-day candidate artifacts have expired. Do not merge
   all of `dev` to satisfy #3: isolate the minimal standalone changes and
   required Vapor pins, rebuild a fresh candidate through Vapor, then promote
   that release set through the established gate. No PR or `main` change was
   made.
2. **Developer/CI bootstrap (Vapor #4 and the Client release workflow):** the
   primary Installer role UI already routes through Core's
   `DeveloperEnvironment::reconcile`. The separate legacy
   `vapor-installer dev-env install` command still overlaps provisioning and
   writes its own receipt. Resolve that legacy path and finish managed Git
   bootstrap before removing the temporary CI source seed. This does not gate
   Player setup.
3. **Optional shared target snapshot (Client #12, Platform producer #3):**
   verify one complete candidate by restoring it under a different User Data
   home and source checkout, then run the normal Vapor-managed build and report
   actual Cargo reuse, invalidation, correctness, size, and elapsed time. It
   accelerates Developer and ephemeral CI only; it never gates Player or the
   cold-build path.

The user-visible root project selector is already implemented in source. The
currently installed shell rejects `root build --project vapor`; this is a
source-versus-installed-release mismatch, already recorded for a later release
pass. It is deliberately not being repaired by a whole-root rebuild here.
Additional archive parser work is also paused until a real candidate experiment
shows a concrete gap.

- Vapor-Client #3 owns standalone Client setup and release. It is OPEN + ACTIVE.
  The current issue body records hosted run #39 succeeding through build,
  staging, and Linux/Windows package validation; publication was skipped on
  `dev`, and the run is not runtime lifecycle proof. Use its current remaining
  gates rather than earlier role-bootstrap and ABI failures in historical
  discussion.
- Vapor #4 owns managed Git and clean Developer source bootstrap. It is OPEN +
  ACTIVE. Its current relation to Client #3 is related; Git blocks only clean
  Developer source bootstrap and CI steps that need managed source acquisition,
  never Player install or launch.
- Vapor #8 is an existing ACTIVE Tracy/tool-substrate issue. Reuse only its
  relevant host/tool acquisition machinery; Tracy itself stays outside the
  Player-release and snapshot gates, and the broad generic tool rollout is
  deferred until real Git/SteamCMD/compiler consumers require it.
- Build Cache Server already validates signed candidates and atomically serves
  one current snapshot per target. Client now has a fixture-tested transport
  adapter and shared restore-before-managed-build composition, but no
  production Developer/CI caller or compatible published candidate. The
  Platform candidate producer/orchestrator remains unproven. The production
  VPS is storage/control-plane capacity, not a target-build machine.
- The sccache/WebDAV compiler-result-cache tranche was removed from active
  implementation. Historical plans may mention it, but no live build path,
  secret, quota, or endpoint should depend on it.
- Local Linux User Data measurement on 2026-11-29 found 90 GiB in all
  `output/dev` trees and 17 GiB in all `output/release` trees. The five
  installable Client component roots account for about 67 GiB dev and 16.7 GiB
  release before target filtering or archive compression. These are existing
  disk-usage observations, not candidate archive estimates; a clean target-root
  archive must be measured after the shared-root recipe is implemented.
- A fresh read-only inspection of the native Linux target parent found the
  mixed layout still present: `projects/` is about 4.7 GiB, legacy `debug/`
  about 6.8 GiB, and the adjacent host-level legacy `debug/` and `release/`
  trees about 12 GiB and 2.4 GiB. The target parent has no `core/` root. With
  about 30 GiB free on the filesystem, a full all-project dev+release rebuild
  is not an appropriate diagnostic step before filtering and sizing are known.
- The issue graph now has focused owners: Platform-Server #3 produces and
  publishes candidates; Client #12 restores them through Vapor for Developer
  setup and CI; Client #13 is the queued cross-machine portability experiment.
  Client #3 remains standalone Player release, while Vapor #4 remains
  Developer-only managed Git bootstrap.
- All source builds, Rust/Cargo operations, packaging, and release preparation
  stay behind Vapor. The previously approved runner Git seed is temporary and
  must be removed once Vapor-managed Git is available in the signed Developer
  bootstrap. No local/system Cargo or arbitrary CI Cargo fallback is allowed.
- `Vapor-CLI` source already supports `root build --project <PROJECT>` with the
  full installable matrix as default, and has parser coverage. The currently
  installed 0.1.1 CLI lacks that option; CI must use the corresponding current
  source CLI before depending on project selection.
- Pre-alpha compatibility version remains `0.5.0-pre-alpha-<inner SemVer>`.

## Work packages

### Integration review gate

At each tranche boundary, have an independent big-picture review compare the
current issue graph, source/runtime evidence, and proposed change against the
immediate Vapor program. Keep Client #3 Player release, Vapor #4 Developer
source/tool bootstrap, and Client #12 shared snapshots as distinct acceptance
paths: a dependency may connect them, but snapshot availability must not gate
Player, and Player release must not silently absorb Developer-only setup.
Explicitly identify queued or parked work that would be pulled in by a branch,
submodule pin, or deployment change, and hold it out unless a demonstrated
dependency requires it. Re-review after evidence changes; report what remains
unproven before declaring a tranche complete.

### A. Standalone Player bootstrap and lifecycle — Client #3

**Owners:** Vapor-Client Installer/CLI and signed Artifact/Downloads path.

1. Refresh the exact stable bootstrap and hosted-run evidence; keep the
   published release distinct from later local/source-built candidates.
2. Break the first-source/role cycle through a Vapor-owned bootstrap handoff.
   Keep the temporary CI source seed clearly bounded and remove it when managed
   Git is in the signed Developer path.
3. Resolve the Linux bootstrap ABI against the declared minimum Linux baseline
   and resolve the Windows Installer's PE dependency closure, including
   `libunwind.dll` packaging or eliminating that dependency through the
   canonical Vapor build recipe.
4. Publish signed Linux and Windows candidates through Vapor, then verify
   clean install, update, repair, uninstall, and reinstall on both platforms.
5. Keep Steam optional for obtaining Vapor; keep all Vapor data, tools, logs,
   source, and game-specific state in canonical Vapor-owned locations. Preserve
   user data on ordinary uninstall, expose an explicit erase-all that covers
   every registered Vapor data/source root, and keep root registration stable
   if the user's XDG/AppData override changes later.

**Done when:** a clean Player can install and launch without Git, Cargo, source
checkout, Steam, or development setup; lifecycle behavior is verified on both
supported platforms; ordinary uninstall preserves user data and the explicit
erase-all removes all registered Vapor-owned user state. This package does not
wait for the Build Cache.

### B. Managed external-tool ownership — Vapor #4/#8 plus focused issue work

**Owners:** Vapor Core/SDK/CLI providers; each tool retains its format and
licensing adapter.

1. Make the default resolver select only the pinned Vapor realization for tools
   Vapor provides. An existing host installation never changes resolution.
2. Separate the normal managed path from any explicit local-only diagnostic or
   operator override; neither override can satisfy clean-bootstrap, release,
   or CI acceptance.
3. Keep the primary Installer role flow on Core's existing
   `DeveloperEnvironment::reconcile`; do not rewrite it as a convergence step.
   Replace the overlapping legacy `vapor-installer dev-env install` path with
   a thin entrypoint into that reconciler. Bring SteamCMD under the same
   declared Developer capability lifecycle instead of a shell-owned install
   and separate readiness record. Preserve each tool's own verified
   acquisition, licensing, and activation implementation; do not create a
   general package manager layer without a real consumer.
4. Remove implicit Linux bootstrap dependencies on host `curl`, `sha256sum`,
   and `tar` by reusing/extending Vapor's in-process bounded download, digest,
   and archive facilities. Keep only explicitly declared minimum-OS APIs as
   host assumptions; an ambient copy of a Vapor-provided tool never satisfies
   its managed requirement.
5. Complete Git acquisition, provenance, notices, readiness/repair, activation,
   and invocation in Vapor User Data. Complete Linux/Windows redistribution
   evidence before publishing payloads.
6. Correct the root boundary before clean Developer bootstrap: Core's active
   App Instance is versioned under Vapor User Data, while the Superworkspace
   defaults to `~/Vapor` / `%USERPROFILE%\\Vapor` and checkouts to `sources/`.
   Use the registered Superworkspace for source management, deploy targets,
   inventory, and erase-all; never derive source ownership from the release
   directory. Preserve a registered legacy path and stop for explicit
   conflict-aware migration rather than silently moving or unregistering it.
7. Keep Cargo on its specialized toolchain command and target-directory
   ownership. No generic process facility may bypass its lock/identity checks.
8. Add SteamCMD, C compiler, and cross-tool providers only when real workflows
   require them; use the same request/acquire/verify/resolve/run responsibility
   boundary without prematurely forcing identical installers for unlike tools.

**Done when:** a clean Developer setup uses provisioned, verified tools and
source under Vapor roots regardless of unrelated host copies.

### C. Signed snapshot production and publication

**Owners:** Platform Server operation lifecycle + Build Cache Server snapshot
format/storage/promotion. Candidate execution must use a capable ephemeral
builder; do not compile on the low-capacity public VPS.

1. Reconcile the existing snapshot manifest and signed archive contract. Preserve
   one current snapshot per target and strict compatibility checks. Prefer the
   target-native host OS/ABI for the initial baseline (Linux for Linux, Windows
   for Windows), so same-OS developers and CI can share it; other hosts cold-
   build. Record source/build provenance without branch/history selectors.
   Build candidates and run portability checks from a declared minimum-supported
   OS image for each baseline, without incidental third-party build tools. Record
   the OS/ABI floor and irreducible substrate; provision every extra compiler,
   linker, archive utility, SDK, and build dependency through pinned Vapor-owned
   providers. Existing runner installations do not satisfy this contract.
2. Resolve the live output-layout mismatch with one snapshot parent at
   `targets/<host-label>/<target-label>`, where Vapor maps supported compiler
   host and runtime triples to short storage aliases. Keep isolated Cargo roots
   under `<project-id>` for the seven registered Client
   workspaces in this recipe; do not add the separate `core/` root for ordinary
   native Core Cargo operations unless a real declared Developer/CI consumer
   and reproducible input contract require it. Do not share a Cargo output namespace
   across independent workspaces, since same-named binaries can collide. Pass
   the runtime target explicitly, including native builds. After each
   project's successful build, materialize its declared binaries/libraries to
   `output/{dev|release}/{project}/{runtime-target}/{debug|release}`; retain the runtime-target directory for native builds because the target is passed explicitly to Cargo. Restore stages
   and performs a rollback-safe replacement under the host lock. Since
   directory replacement is not one cross-platform atomic rename, a durable
   activation journal and startup recovery must resolve interrupted swaps
   before any Cargo use. A snapshot always covers
   the full declared project/profile inventory; `--project` only limits the
   work requested after restore. Filter by target and measure the actual
   compressed archive against the Build Cache 16 GiB limit before enabling
   snapshots for both Developer and release CI profiles.
   Resolve the compiler-host triple independently from the runtime target
   triple everywhere; SDK `vapor workspace` Cargo operations must take the
   same cross-process project locks as root builds. Windows GNU/LLVM runtime
   builds use the pinned MSVC Rust compiler host for host-side build outputs.
3. The signed compatibility identity is `Vapor.lock`,
   toolchain lock, `build_recipe_sha256`, build-host ABI/environment, and
   target. Signed `vapor_version` records the candidate producer release but
   is not a restore selector; the current client-release header and candidate
   issuance remain exact. The recipe owner derives that digest from a canonical resolved
   descriptor covering profile, features, flags, environment policy, managed
   commands, and output layout. Build Cache validates/equates the digest; it
   does not derive or attest the descriptor. The environment digest likewise
   comes from a canonical stable descriptor of artifact-relevant ABI and
   provisioned tools. Exclude ephemeral runner ID, user, home, checkout path,
   and CI job ID. Source baseline remains signed provenance, not a restore key.
4. Inspect cross-target `Cargo target/` contents for host-built build scripts
   and proc-macro outputs. Test their behavior on another compatible builder
   host; retain them only if Cargo safely reuses or invalidates them. Resolve
   the snapshot boundary from that evidence before signing production
   candidates.
5. Add Platform-owned `desired`, `building`, and `published` operation identity
   and progress. A new candidate can fail or remain pending without removing
   the last verified current snapshot.
6. Run the canonical build and snapshot archive recipe through Vapor on a
   capable clean environment. Candidate submission is operation-bound; the
   Build Cache service alone verifies and promotes.
7. Retain cold Vapor builds and service deployments when the optional builder
   or snapshot service is unavailable.

**Done when:** a candidate is reproducibly built through Vapor, verified by the
Build Cache service, and atomically promoted while prior publication survives
pre-promotion failures; distinct compatible ephemeral builder instances can
produce and restore it without runner-specific identity mismatches.

**Implementation checkpoint (2026-11-29):** the Vapor path foundation is
implemented: stable per-workspace roots under the shared host/target parent,
explicit target selection, target-qualified output staging, and cleanup that
ignores legacy profile directories. Vapor now coordinates workspace build,
run, clean, materialization, deployment promotion, and whole-snapshot
replacement through cross-process host/project locks outside snapshot data.
Different projects remain concurrent; same-project mutations serialize, and
snapshot activation takes an exclusive host lock. `fmt --project vapor` and
`check --project vapor` passed through Vapor. A prior full Vapor test run
failed one service process role/environment test under the current Developer
home (`player_service_rejects_workspace_run_configuration_without_developer_setup`;
expected `Rejected`, got `OperationAccepted`); the latest full test run passed,
so that earlier result is not currently reproduced. Restore, candidate
production, and cross-machine evidence are not implemented; Windows lock
  semantics have not been independently validated. The Client still lacks
  canonical identity/recipe generation and a production Build-Cache trust pin.
  At this checkpoint the zstd decoder, archive validation, and inactive
  extraction existed, but did not yet form a network restore or activation
  path. The later Linux activation checkpoint below supersedes that status.

**Implementation checkpoint (2026-11-29, Linux activation):** Vapor Core now
has fixture-backed prepare/extract, canonical target activation, and recovery
for interrupted rename states. Every Cargo workspace lock checks for pending
activation and recovers under an exclusive host lock before retrying; the
activation API verifies its supplied lock belongs to the same User Data root
and compiler host. `fmt --project vapor` passed, and the full
`test --project vapor` passed through Vapor on Linux after one unrelated
intermittent `Text file busy` process-fixture failure on the first run. Windows
snapshot preparation fails closed because no supported directory-namespace
durability strategy has been verified. Current status is Linux activation
implementation, Windows cold-build-only, and cross-platform restore
unproven. Recovery selects a tree from the journaled rename state and does not
re-hash the activated tree. Candidate capture, canonical identity, HTTP,
production trust, Developer/CI callers, and Cargo reuse measurements remain
open.

**Implementation checkpoint (2026-11-29 continued):** added a dedicated
Vapor Core schema-v2 Build Cache manifest verifier. It rejects unknown fields,
validates signed digest formats, verifies the signature over exact manifest
response bytes against an explicitly supplied Build-Cache-specific key set,
and compares the exact compatibility identity while excluding source
provenance. Archive verification streams exact size and SHA-256 checks against
that verified manifest handle. `fmt --project vapor` and the full
`test --project vapor` command passed through Vapor. This does not enable
  restore: canonical lock/recipe/environment identity, a pinned production
  key, candidate archive packing, network client, and Developer/CI bootstrap
  integration remain open. Linux fixture activation/recovery is implemented;
  Windows activation durability and recovery remain unverified. Inventory
  validation, zstd decoding, and inactive staging extraction are fixture-tested.
The selected policy is one target-native OS/ABI baseline per target; different
physical runners may share it only after the stable environment identity and
Cargo reuse are empirically proven.

**Implementation checkpoint (2026-11-29, managed-tool routing):** SDK
SteamCMD status/login now resolve the managed User Data installation by
default; an explicit `--steamcmd` remains a visible override. The same ordered
provider-root lookup is used by Client publishing, and SDK Rustup no longer
falls back to a host `PATH` copy. Vapor-managed `check --project vapor`
passed. One `test --project vapor` run reported a `Text file busy` error in an
existing `vapor_client` process fixture; an immediate full rerun passed across
the workspace, including the new managed-default and explicit-override
resolution tests. This shows the first failure was transient; it does not prove
SteamCMD runtime or snapshot restore behavior. SteamCMD setup/reconciliation
and its Linux host-`tar` dependency remain open.

**Implementation checkpoint (2026-11-29, archive path primitive):** Vapor Core
now has a pure path validator that preserves exact UTF-8 spelling, rejects
absolute/traversal and Windows-invalid components, and returns a deterministic
case-collision key. Table-driven fixtures cover separators, traversal, device
names, trailing dots/spaces, and Unicode case collisions. The full
`test --project vapor` command passed through Vapor. This is a parsing
primitive only: it was not yet connected to an inventory parser, archive
extraction, or restore activation at that checkpoint.

**Implementation checkpoint (2026-11-29, schema-v2 inventory validator):**
Vapor Core now parses the schema-v2 index with explicit caller-provided limits
and validates identity, exact roots, sorted inventory, parent directories,
portable mode bits, path syntax, Windows collision keys, and exact totals. The
full managed `test --project vapor` suite passed after an observed Greek
sigma/final-sigma collision exposed a gap in lowercase keying; the key now uses
uppercase mapping. A preceding full run also hit the known intermittent
`Text file busy` fixture, which passed on rerun. This parser is not connected
to the signed manifest, zstd/PAX stream, extraction, or activation, and no
measured target limits are configured.

### D. One restore/build path for developers and CI

**Owner:** Vapor-Client Core/provider and CLI. Both consumers call the same
Vapor implementation.

1. First define the candidate archive index as schema 2: a complete sorted
   payload-entry inventory plus exact total file bytes and entry count. Specify
   the single-frame zstd and deterministic POSIX PAX subset. Measure a complete
   target-filtered candidate and set explicit target resource ceilings from
   that evidence and the supported disk baseline. Until then, publication and
   restore stay disabled for that target. Then fetch current
   manifest/signature/archive; verify the pinned key, exact manifest
   bytes/signature, lock and target identities, compressed size/hash, frame,
   inventory, and all resource limits before activation.
2. Resolve the complete host/target parent bundle internally. Stage it on the
   same volume and activate only after complete verification/extraction, using
   an OS-safe backup/rollback sequence while holding the Vapor build-layout
   lock. Persist an activation journal and recover it at startup before any
   Cargo operation can access the target tree; a crash during multi-rename
   replacement must finish activation or restore the previous complete tree.
   Failure leaves all previously active roots intact.
3. Report factual outcomes: no snapshot, pending candidate, compatible current
   snapshot, identity mismatch, unavailable transport, signature/archive
   failure, restored, and restored-but-Cargo-rebuilt-some-units.
4. Keep the signed snapshot limited to Cargo target outputs. Make locked
   dependencies available through Vapor's managed Cargo home before Cargo
   uses restored outputs. Do not archive the entire Cargo home; measure
   dependency-fetch cost separately and add a distinct dependency bootstrap
   only if the results establish a need.
5. Make restore an optional seed. If missing, incompatible, offline, or failed,
   run the ordinary Vapor-managed cold build. Once restored and dependencies
   are available, a developer build remains usable without Build Cache Server
   availability.
6. CI obtains source under `<Vapor Superworkspace>/sources` through the same
   Vapor Git boundary, calls the same snapshot restore/build API, and runs the
   requested normal build through Vapor. No direct Cargo, sccache, or CI-only
   snapshot protocol.

**Done when:** Developer setup and ephemeral CI invoke the same API and emit the
same compatibility/restore facts; neither requires the snapshot server for
correctness.

### E. Portability experiment and support contract

**Owner:** shared Vapor snapshot workstream; runner matrix is evidence, not a
new cache architecture.

1. Establish a cold-build baseline on each declared target/toolchain/OS
   environment, starting from the declared minimum-supported OS image with no
   incidental third-party build tools; provision extra dependencies through
   Vapor's pinned providers.
2. Restore the same signed snapshot on a distinct machine/user/home/checkout
   path with the same supported OS ABI and Vapor-managed tools.
3. Run the same canonical Cargo command, including a changed source file and
   offline-after-restore test. Capture compiled/reused units and Cargo
   invalidation causes.
4. Repeat on clean supported OS installs and representative CPUs. Test another
   Linux distribution only if it is in the explicit support matrix.
5. Compare cold time against download + verify + extract + post-restore build;
   include archive bytes and correctness smoke. Do not set an arbitrary reuse
   threshold before collecting a real baseline.
6. Revisit compiler-result caching only if measurements expose a concrete
   failure that target snapshots cannot solve and it demonstrably improves the
   same dev+CI path.

**Done when:** actual supported machines show useful setup-time reduction,
correct builds, offline operation after restore, and clear reject/fallback
behavior for unsupported environments.

**Portability risk to measure:** Cargo fingerprints can depend on absolute
paths, build-script outputs and environment, native compiler/linker details,
timestamps, and host ABI. Rust path remapping is not proof that all generated
artifacts are relocatable. Keep compiler-host build-script/proc-macro outputs
in the trial when the production target directory contains them; report which
units Cargo reuses and rebuilds. Separate a warmed managed Cargo home from
target-directory snapshot reuse so dependency downloads do not masquerade as
portable artifact reuse. The acceptance decision is total setup time and a
correct next build, not an assumption that every unit survives relocation.

### F. Independent productivity and ecosystem packages

- Keep the existing `vapor root build --project <declared-project>` source
  selector and full-matrix default. Verify the matching CLI version is the one
  bootstrapped before CI uses the selector; the installed 0.1.1 binary is too
  old.
- Reconcile Platform CI/build/deploy with Vapor's managed Linux tools in its
  own package. Do not conflate Platform disaster-recovery installer with the
  Client setup application.
- Reconcile persistent `main`/`dev` protection and required checks separately
  in Client, Platform, and Loo-Cast. Do not make branch cleanup a release gate.
- Loo-Cast content remains built and packaged through Vapor; it has no separate
  bootstrap project in this plan.
- Steam Workshop taxonomy/republication and full Platform disaster recovery
  remain deferred.

## Cross-cutting invariants

- Do not treat target triple alone as proof of Cargo artifact portability.
- Do not treat a Cargo fingerprint miss as cache corruption or toolchain
  incompatibility. It is safe invalidation that may still erase the performance
  benefit.
- Do not silently widen the snapshot server into workspace synchronization,
  Git policy, release hosting, distributed compilation, or a generic build
  scheduler.
- A validated build snapshot is not an application release; Artifact remains
  the signed Vapor release authority.
- No work package closes because code exists; record CI, clean-install, restore,
  runtime, and performance evidence at the level actually observed.

## Immediate sequence

Client #3 is the next Player-facing release gate, but the packages below are
parallel owner paths, not a strict dependency chain. Keep the temporary order
as value priority only: snapshot fixture work may proceed without waiting for
Player publication or production candidate orchestration, and Vapor #4 gates
only clean Developer source acquisition/CI—not Player installation or
launch.

1. For Client #3, produce a fresh signed standalone candidate through the
   established main release path and verify install/update/repair/uninstall on
   both operating systems. The current `dev` range is too broad to promote as a
   whole; isolate the standalone files and required Vapor pins, and hold out
   unrelated Alpha/MadMax/Workshop/Platform SSH work. Do not make Player wait
   on snapshots or managed Git.
2. Client #12 has now completed the fixture-backed verifier, bounded decoder,
   index validator, inactive extraction, and Linux journaled activation/recovery
   slice in Vapor Core. Keep this local mechanism separate from production
   trust, network restore, Developer setup, CI, and Player release.
3. Finish the production identity contract before issuing any candidate. The
   current schema requires `vapor_lock_sha256`, `toolchain_lock_sha256`, and
   `source_manifest_sha256`, but the live repositories have no canonical
   aggregate `Vapor.lock`, serialized toolchain lock, or source-provenance
   digest producer. All seven registered workspaces do have separate
   `Workspace.vapor.toml` pins and Cargo lockfiles; do not relabel Cargo lock
   hashes as Vapor identity. Use verified Vapor release metadata for the
   pre-alpha release value and derive toolchain identity from Vapor-owned
   pins. The current snapshot spec resolves the older draft conflict:
   `Vapor.lock` will name stable workspace identities and each workspace's
   Cargo dependency-lock digest, while exact source revisions remain in
   provenance and do not select compatibility. Do not rename a Cargo lock hash
   as the aggregate Vapor lock digest. Keep absolute source/home/runner paths
   out of compatibility identity.
4. Local capture machinery now exists as `vapor snapshot prepare-local`: it
   performs the complete seven-workspace × two-profile managed build matrix,
   inventories the declared roots, and writes bounded unsigned archive bytes.
   The managed source CLI lock was refreshed using Vapor's source-built CLI;
   no raw/system Cargo was used. The actual command has not run because the
   local Arch/glibc 2.44 host is ineligible for the declared Ubuntu
   22.04/glibc 2.35 baseline. First establish a manual Linux proof workflow
   using Vapor-managed source/tools and measure available disk, duration, and
   compressed size. Standard `ubuntu-22.04` hosted runners provide 14 GB SSD,
   so do not attach the 14-build matrix to ordinary pushes or assume it fits.
5. Once a supported candidate is captured, run capture → verifier → extractor
   → activation with a test-only key under different User Data and checkout
   paths, then run the ordinary Vapor-managed build and record actual
   reuse/rebuild, correctness, elapsed time, archive size, and staging space.
   Existing fixture tests prove parser/activation mechanics only, not Cargo
   reuse across homes. If reuse is low or the result is net-negative, fix only
   the demonstrated cause and reassess.
6. After a cross-home experiment demonstrates value, add the target-native
   Platform producer, then wire persistent Developer bootstrap and ephemeral CI
   through the same restore/build path with managed cold-build fallback. Keep
   Build Cache opaque and never compile on the low-capacity public VPS.
7. Complete Vapor #4's managed Git provenance/licensing and blank-machine
   bootstrap as a parallel Developer/CI gate; remove the temporary CI Git seed
   only when the signed managed Git payload is available. Keep Player
   lifecycle independent throughout.

## Remaining evidence before production publication

- The signed manifest uses Vapor/toolchain lock digests,
  canonical `build_recipe_sha256`, build-host and target triples, and a stable
  artifact-relevant environment digest for compatibility. The signed producer
  release and source-manifest digest are provenance only; the API still
  requires the current Client release and no branch/commit selector is added.
  The current cache has no configured or published target snapshots, so there
  is no live v1 archive to migrate.
- Candidate issuance pins the complete expected manifest identity and source
  provenance in its operation record. Build Cache checks a candidate against
  that issued identity and promotes it only after verification; a long-running
  build does not consult mutable global identity.
- The stable environment descriptor's exact provisioned ABI/native inputs and
  Cargo target contents still require inventory and experiments, especially
  host build-script and proc-macro outputs in cross-target builds.
- Candidate ingestion verifies a manifest with the configured Build Cache
  public key, which Build Cache copies into its one-use operation ticket. The
  service has no private-key use. Production signing custody is still an owner
  decision, not a settled implementation choice. A dedicated protected signer
  separate from Platform and the builder is one candidate direction, but defer
  choosing or provisioning that key until the local capture/restore experiment
  demonstrates useful value. No production key or trust pin is configured.
- The archive protocol must pair the signed outer manifest with the Client's
  inventory-bearing index-v2 contract, single-frame zstd rules, constrained
  PAX dialect, and measured shared extraction/disk ceilings. Build Cache stores
  opaque bytes and does not enforce those inner-format rules.
- What exact ephemeral builder environment is available for each target while
  respecting the server's near-zero CPU/RAM capacity and Vapor-only build path?
- Does the current Client bootstrap restore/use the target root under the same
  canonical Vapor-managed path for native and cross builds?
- The installed Vapor shell is behind source in specific commands: it rejects
  `root build --project` although checked-out Vapor-CLI source has the selector.
  This source/release mismatch is recorded for a later focused promotion; do
  not run a whole-root build solely to repair it. All Cargo operations and
  dependency changes remain behind Vapor-managed commands.

**Implementation checkpoint (2026-11-29, inventory edge coverage):** added
fixture cases for unknown index fields, reserved index-path self-reference,
special permission bits, symlink members, and missing parent directories.
The full `test --project vapor` suite passed through the interactive Vapor
shell. The installed binary's `sdk workspace --help` lists only `status` and
`sync`; source-only lock refresh is still unavailable in the installed
0.1.1 CLI. No decoder dependency or lockfile was changed.

**Implementation checkpoint (2026-11-29, archive-to-inventory validation):**
Vapor Core now streams a narrow USTAR/PAX archive and checks every member
against the signed schema-v2 index before accepting it. It requires
the embedded index first, sorted inventory order, exact path/kind/mode/size,
bounded local PAX `path`/`size` overrides, regular files/directories only,
zero padding, and canonical end markers through EOF. Valid USTAR and PAX
fixtures plus ordering, special-member, checksum, padding, and extra-member
rejections passed through `test --project vapor`. Extraction now writes only
indexed entries into a caller-selected fresh inactive staging directory, with
indexed permissions applied after validation and cleanup on failure. It does
not activate a snapshot, perform HTTP acquisition, or derive release quotas.
No measured Cargo artifact portability or time savings yet.

**Implementation checkpoint (2026-11-29, tar writer interoperability):**
Added a fixture generated by Vapor Core's existing managed Rust `tar` library
(`Header::new_ustar` with explicit deterministic metadata), plus PAX-size
mismatch, oversized-PAX, and truncation-boundary rejection cases. The first
run exposed two real serialization differences: the Rust writer encodes
checksums as seven octal digits plus NUL, and leaves unused device-number
fields NUL-filled. The validator now accepts those exact zero/checksum forms
as well as the compact fixture's POSIX checksum form and explicit-octal zero
device fields. A forced long-name fixture then showed that
`tar::Builder::append_data` falls back to GNU long-name headers, which the
contract correctly rejects. The accepted managed-writer path uses its explicit
local PAX extension API; NUL-filled unused metadata fields are allowed only on
that extension header. The PAX fixture, USTAR writer fixture, inactive
extraction success, Unix executable mode, and failure-after-write cleanup all
pass through `test --project vapor`. This proves the selected narrow PAX writer
form, not a production snapshot packager or restored Cargo reuse. Extraction
does not activate a snapshot.

**Local Cargo artifact inspection (2026-11-29):** the 18 current Vapor-managed
`vapor_core` dep-info files under the `output/dev/vapor` target contain
crate-relative source paths; none contains the absolute Client checkout root.
This weakens the specific hypothesis that these `.d` files alone encode the
checkout location. It does not establish relocation: fingerprints, build-script
outputs/environment, proc-macro outputs, native compiler/SDK state, and
cross-machine reuse still need measurement.

Answer these through existing source/API inspection and bounded experiments;
do not block unrelated standalone Player fixes on them.

**Implementation checkpoint (2026-11-30, Developer tool ownership and review):**
Core now provisions SteamCMD under canonical Vapor User Data with bounded
downloads and in-process, path-checked ZIP/tar.gz extraction. Installer
`dev-env install` and `toolchain install` converge on Core reconciliation;
legacy duplicated Rust/Zig/LLVM/SteamCMD install routines were removed, and
the status display now reads Core's readiness model. Client Steam publishing
resolves SteamCMD only from User Data, preserving the no-app-local-state rule.
Vapor-managed Core tests and Installer workspace tests pass; no live SteamCMD
download or Windows runtime setup was exercised. An independent architecture
review confirms the Player/Developer/snapshot boundaries remain separate, and
flags remaining work: Core cross-target and Tracy bootstrap still invoke host
`tar`, CI's broad Developer promotion now fetches SteamCMD even when that job
does not use it, and Developer teardown still has a separate legacy cleanup
implementation. These are recorded follow-ups, not claimed solved here. Valve's
SteamCMD archive remains mutable and has no signed version/digest metadata.
