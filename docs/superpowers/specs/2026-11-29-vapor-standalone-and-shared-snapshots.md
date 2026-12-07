# Vapor Standalone and Shared Build Snapshot Direction

Status: owner-directed architecture for the current pre-alpha implementation program. This records desired behavior; repository issue state and executable proof remain authoritative for what is implemented.

> **Git ownership update (2026-12-06):** Git is an OS-owned Developer
> prerequisite. The earlier managed-Git design below is superseded: Vapor
> uses compatible system Git through its provider and does not build, acquire,
> bundle, or remove Git. See the current `standalone-vapor-runtime` checkpoint.

## Product boundaries

- **Vapor Client setup** installs, upgrades, repairs, changes the local role, and removes Vapor for a user without requiring Steam. Player launch of an already installed Loo-Cast composition remains direct through Steam.
- **Vapor Client developer setup** provisions Vapor-managed source, toolchain, and development state in Vapor-owned canonical locations. Its bootstrap is separate from the Player installation path.
- **Vapor Platform Server recovery setup** is a distinct future workstream for rebuilding the Platform monolith after catastrophic host/data loss. It is not part of the Client installer milestone.
- **Loo-Cast** remains content and runtime managed by Vapor; it has no separate standalone bootstrap requirement in this program.
- Ordinary app uninstall and an explicit erase-all are separate operations. Ordinary uninstall preserves Vapor User Data and authored source; erase-all removes every registered Vapor-owned data/source root after clearly showing its scope. It must not delete neighboring user files merely because they share a parent directory.

## Program structure and ownership

This is one coordinated Vapor program, not one cross-repository implementation
or one completion gate. Work can proceed in parallel where its contracts are
already clear; each repository still owns its behavior and evidence.

| Package | Owner | Acceptance boundary | Relation |
| --- | --- | --- | --- |
| Client standalone setup and release | Vapor-Client; Vapor tools/provider as dependencies | Signed Windows and Linux setup can install, update, repair, change role, and uninstall without Steam; Player does not need Git or build tools | Client issue #3. Developer setup has additional tool and source gates. |
| Developer source bootstrap | Vapor Client/Core + compatible system Git | Clean Developer setup obtains source through Vapor's Git provider under `Vapor/sources`; Git itself is installed and owned by the host OS | Vapor issue #4; related to #3, but must not gate Player setup. |
| Shared target snapshot storage | Vapor-Build-Cache-Server | Verify signed archives/candidates, expose factual current availability, retain one current snapshot per target, and atomically promote a verified candidate | Server owns bytes and snapshot contract, not workspace freshness or build scheduling. |
| Snapshot production and operation lifecycle | Vapor-Platform-Server | Record desired/building/published identities and bounded operation state; run an eligible isolated candidate build and submit it to Build Cache | Does not build on the bandwidth VPS, choose workspace policy, or publish around Build Cache validation. |
| Snapshot restore and build use | Vapor-Client/Vapor Core + CLI; same entrypoint in CI | Fetch, verify, safely stage/activate, and report the same snapshot facts; then invoke the ordinary managed build. Missing/incompatible/unavailable snapshot falls back to the managed cold build. | One implementation for developer setup and ephemeral CI; not a prerequisite for Player install. |
| Managed external-tool facility | Vapor Core/SDK/CLI | Acquire and verify pinned tools, retain provenance, probe capabilities, select the Vapor-owned realization, and run it with declared environment/IO behavior | Cargo keeps its specialized managed path. Git is explicitly outside this facility as a host-owned prerequisite; SteamCMD and compiler adapters remain Vapor-managed tools. |
| Platform Server bootstrap | Vapor + Vapor-Platform-Server | Provision and run the server's own pinned Linux build/deploy tools through Vapor | Separate future package; not the Client installer and not a Client release gate. |
| Root build selector | Vapor CLI | Select one declared project/submodule for focused build/debug; preserve current all-project behavior as the default | The current source parses and routes `root build --project`; the installed Steam-side CLI still omits it from `--help`, so verify the standalone release/runtime candidate before treating the user-facing path as delivered. |
| Branch/workflow governance | Client, Platform, and Loo-Cast separately | Persistent `main`/`dev` rules and CI/CD checks agree with each repository's integration and deployment owner | Separate cleanup package; not a Player-release or snapshot-restore dependency. |

The dependency spine is `signed Client bootstrap → managed Developer tools/source
bootstrap → candidate recipe through Vapor → Build Cache verification/promotion
→ one Vapor restore/build path in developer setup and CI → portability evidence`.
The Client Player lifecycle can complete independently of Git and snapshots.
Platform Server disaster-recovery setup, Workshop taxonomy, Steam depot cleanup,
and branch pruning are not pulled into that spine.

### Historical implementation checkpoint — initial layout/lock state (2026-11-29)

The snapshot-status statements in this checkpoint describe the earlier layout
and pre-archive implementation stage. Later workstream checkpoints supersede
them: archive validation and Linux journaled activation are fixture-tested,
while network restore, production trust, candidate production, and
Developer/CI integration remain open.

- Vapor now derives stable per-workspace Cargo roots below the shared
  build-host/runtime-target parent, selects the managed Rust target explicitly,
  materializes declared outputs under the target-qualified staging path above,
  and ignores legacy `debug/` and `release/` directories when enumerating
  target-specific caches for cleanup. Cross-process locks coordinate
  build/run/clean/materialization: independent workspace builds share a host
  lock, same-workspace mutations serialize, and snapshot activation takes the
  exclusive host lock. Deployment retains locks until promotion consumes the
  built files.
- `fmt --project vapor` and `check --project vapor` passed through the installed
  Vapor CLI. One earlier full test run failed the role/environment case
  `player_service_rejects_workspace_run_configuration_without_developer_setup`
  under the current Developer-configured Vapor home; the immediate full-suite
  rerun passed, so that failure was not reproduced. The latest full
  `test --project vapor` also passed after adding the path validator below.
  This does not prove snapshot restore; no restore consumer, candidate
  producer, or portable snapshot exists.
- The locking code compiles through Vapor's managed toolchain and includes
  concurrency coverage. Windows lock behavior and snapshot activation have not
  been independently validated; Linux activation is fixture-tested in the
  later workstream checkpoint.
- At this earlier checkpoint, secure restore was not ready to implement
  against the live service contract:
  the Client has no canonical `Vapor.lock` implementation, no pinned
  Build-Cache-specific public key, and no Vapor-managed zstd decoder. Cargo's
  `Cargo.lock` is present but is not silently substituted for the separately
  specified Vapor lock. Resolve these inputs at their owning boundaries before
  accepting a snapshot identity.

## Linux installation boundary

- The normal Linux installation is a per-user Vapor-managed install using the XDG data/config/state/cache roots and requires no root privileges. The existing signed setup binary is the canonical near-term delivery path; native distro packages may later wrap the same manager, but are not a prerequisite.
- The operating-system package database is not Vapor's installer. A future `.deb`, RPM, AUR package, or similar may deliver the same Vapor manager; it must not create a second tool store, update authority, or install lifecycle. Ordinary setup does not invoke `sudo`, `pkexec`, or a distro package manager.
- Vapor owns and pins the tools it provides. If a host already has one of those tools, normal setup and build flows ignore that copy and use Vapor's managed version. CI and reproducible Developer setup do not use ambient PATH tools.
- The host owns its kernel, libc, drivers, graphics stack, and distro package database. Vapor declares a supported minimum host baseline and diagnoses any extra host prerequisite. It does not silently modify the host or run a package manager with elevated privileges.
- Authored repositories remain under the Vapor Superworkspace sources root; installed product/runtime data remains in the OS-appropriate Vapor data root. These paths have different lifecycles and are not arbitrary duplicates.
- The registered Superworkspace root is `~/Vapor` or `%USERPROFILE%\\Vapor`; repository checkouts live under its `sources/`. It is separate from both the active versioned App Instance and XDG/AppData User Data. Core must never derive authored source ownership from the immutable release directory.
- Install/update/removal must keep a durable association with the chosen app and data roots so a later change to `XDG_DATA_HOME` or its Windows equivalent cannot silently orphan an older Vapor installation. The explicit erase-all path must discover every registered root; normal uninstall preserves user data.
- If Vapor explicitly provides a tool or runtime, setup and ordinary operations ignore any host copy, including a matching version already on `PATH`. Only the declared minimum host ABI and hardware/runtime capabilities may be assumed; the exact Linux libc and graphics baseline must be derived from release dependencies and clean-machine evidence.
- An explicitly configured external provider is distinct from ambient discovery. It must never satisfy the managed release/CI/clean-bootstrap contract. Any retained local-only override must be deliberate and visible; it cannot silently take authority from the managed tool.

## Shared signed Cargo target snapshots

- One signed, strictly identified current target snapshot is the shared bootstrap artifact for both developer machines and ephemeral CI runners. It seeds Cargo's target directory; each consumer then runs its normal Cargo operation through Vapor's pinned toolchain.
- A persistent Developer installation treats restoration as bootstrap, not background synchronization: attempt it when the target workspace is first initialized (or through an explicit Vapor refresh/recovery action), record the outcome against the compatible local identity, and never contact Build Cache on every ordinary build. If there is no compatible snapshot or the service is unavailable, continue with the managed cold build and leave the initialized workspace independent of later server availability. An ephemeral CI workspace uses the same restore/build implementation and naturally starts a fresh bootstrap each run.
- A developer workspace remains usable after restoration without continued Build Cache Server availability. If CI cannot fetch or restore a snapshot, it falls back to a cold Vapor-managed build.
- Build Cache Server stores, verifies, promotes, and distributes opaque signed snapshot archives. Platform orchestration owns candidate build scheduling/execution and progress. Vapor owns identity evaluation, safe restore, local diagnostics, and managed Cargo invocation. Git/workspace synchronization policy remains in Vapor's source-management layer.
- Keep one published current snapshot per supported target and exact compatibility matching. Do not add historical generations, branch-specific snapshots, continuous sync, distributed compiler-result caching, or workspace policy to the cache server.
- Declare one supported build-host OS/ABI baseline for each target snapshot. Physical runners that satisfy that same host/target/environment contract may share its snapshot; a different host OS/ABI cold-builds until portability evidence justifies another supported baseline. Do not multiply current snapshots by runner or host without demonstrated need.
- Candidate builders and portability tests start from a declared minimum-supported OS image for that host/target baseline, without incidental third-party build tools or development dependencies. The baseline records the supported OS release/ABI floor and irreducible OS substrate; every additional compiler, linker, archive utility, SDK, or build dependency Vapor requires is provisioned by its pinned Vapor-owned provider. A runner image is not compatible merely because the needed tool happens to be preinstalled. The stable environment identity describes this declared image/substrate plus the Vapor-provisioned tool set, not the physical runner instance.
- Prefer target-native initial baselines (Linux host for the Linux target; Windows host for the Windows target) so local developers and CI on each OS can share. Other host OS/ABIs cold-build. The current Windows-only release job cross-builds Linux and cannot establish the Linux-native snapshot contract.
- A snapshot recipe must describe a complete root inventory for every build/profile it claims to accelerate. Each builder invocation builds all seven registered Vapor-Client workspace project roots for every declared profile, but only for the recipe target matching that builder's native Vapor-managed compiler host. Linux builders prepare the Linux baseline; Windows builders prepare the Windows baseline. The recipe owns the supported target set, while each published host/target pair is produced natively; never cross-build a purported target-native snapshot on another host. This is a recipe-owned semantic operation; the existing `root build` command is active-source scoped and cannot stand in for it. Vapor Core's separate `core/` target root belongs to Core's internal generated-workspace/native operations and is deliberately outside this initial Developer/CI snapshot. Use one Vapor-managed snapshot parent at `<User Data>/targets/<host-label>/<target-label>`, with isolated Cargo target roots named by the full stable workspace ID directly under that parent. The labels are short explicit storage aliases (`linux-gnu`, `win-msvc`, `win-gnu`); exact Rust triples remain authoritative in compatibility metadata and Cargo commands. Keep independent workspaces' Cargo outputs isolated to prevent same-named binaries from colliding; share the snapshot parent, not one Cargo output namespace. Derive a collision-safe stable workspace ID from the explicit identity declared by that workspace's Vapor marker and the validated Cargo manifest location relative to that workspace; never use display names or absolute checkout paths. Snapshot builds pass the selected runtime target explicitly, so each child root has stable Cargo layout. After each successful project build, materialize only its declared binaries and runtime libraries into `output/{dev|release}/{project}/{runtime-target}/{debug|release}` staging paths. The signed archive contains every declared project root and both promised profiles for its native host/target. `--project` may limit the requested build after restore but must not narrow snapshot coverage. Restore stages the whole parent root beside its destination and performs a rollback-safe replacement while holding Vapor's host lock. Because ordinary directory rename replacement is not a single cross-platform atomic operation, a durable activation journal and startup recovery must prevent Cargo use until an interrupted swap has restored the old tree or completed the new one. Measure each target-filtered compressed archive against Build Cache's 16 GiB limit before enabling a combined Developer+release snapshot.
- The current tar.zst schema-1 index names roots only and is insufficient for bounded extraction. Before any candidate is published, schema 2 has exactly `schema_version`, `build_host_triple`, `target_triple`, `roots`, `entries`, `total_file_bytes`, and `total_entry_count`. Each sorted entry has exactly `path`, `kind`, `size`, and `mode` for a payload file/directory (excluding `snapshot.json` and PAX control headers). Vapor checks every streamed member against this inventory and the canonical recipe roots; a signed digest authenticates the index but does not waive parsing or resource limits. Do not publish or restore schema 1.
- Snapshot compression is exactly one ordinary zstd frame: no dictionary, skippable/concatenated frame, or trailing bytes. The deterministic archive dialect is POSIX PAX with only regular files, directories, and one per-entry `x` header for `path`/`size` when needed; reject global PAX, other PAX keys, GNU extensions, links, special files, and unknown type flags. Validate effective path/size/mode before writing, follow canonical inventory order, require directories before children, and allow only zero padding after the tar end marker.
- The client now has a pure `canonicalize_archive_path` routine, schema-v2 inventory parser, signed compressed-archive verifier, bounded zstd frame reader, and streamed USTAR/PAX-to-inventory validator. They preserve exact UTF-8 path spelling, reject absolute/traversal paths, backslashes, empty components, control and Windows-reserved characters, device names, and trailing dots/spaces, and compare deterministic Unicode-uppercase collision keys across entries. The validator enforces the signed host/target expectation, exact canonical roots, sorted complete parent-directory inventory, portable permission bits, exact counts/totals, and caller-supplied measured index/entry/file/path/frame limits. It accepts both the compact fixture's POSIX checksum form and the managed Rust tar writer's seven-octal-digit-plus-NUL form; zero device fields may be all NUL or explicit octal zero. A separate extractor creates a fresh inactive staging tree and does not activate it. No target-specific quotas are configured, and neither HTTP nor candidate production is connected; platform-specific filesystem APIs must not change acceptance results.
- Payload file modes must include owner read/write permission and directory modes owner read/write/execute. This rejects signed archives that cannot support an owner-operated incremental Cargo cache. Extraction rollback clears readonly attributes before removing staged files and reports a cleanup failure together with the original error, rather than silently leaving residue.
- Inventory-derived counts and byte totals make per-entry accounting exact but do not by themselves cap memory/disk use. No candidate has been measured, so numeric expanded-byte, entry-count, index-size, path-length, and zstd-window ceilings are not yet justified. Measure a complete target-filtered candidate and define target ceilings from that evidence, supported clean-install disk baseline, and explicit growth headroom. Enforce identical hard ceilings in local Vapor and CI, and check that staging-volume free space can hold the staged replacement while retaining the current tree. Until those values exist, the target is ineligible for publication and restore; never infer quotas from a candidate or compression ratio.
- Current public reads use three separately fetched `current` routes. A promotion may occur between requests; the client must hash/signature-check the exact bytes and, on a manifest/signature/archive mismatch or transient missing archive, restart the complete read sequence rather than combine responses. The service's opaque-byte contract does not establish that the payload is valid zstd or tar, so Vapor validates the frame and every archive entry locally before activation.
- Protect that shared tree with Vapor-owned cross-process locks outside snapshot data. Workspace Cargo operations take a shared host lock plus an exclusive stable-project lock; unrelated projects can proceed concurrently, while build/clean/materialization for the same project serialize. Snapshot replacement takes the exclusive host lock, preventing activation from racing any target operation, including one for a newly declared target. Keep the lock guard alive through output materialization or deployment promotion while those operations still consume target artifacts.
- Cache identity always uses the managed Rust compiler's host triple separately from the runtime target triple. On Windows GNU/LLVM builds, Cargo host-side build scripts use `x86_64-pc-windows-msvc` while the runtime target is `x86_64-pc-windows-gnullvm`; Core, workspace, SDK Cargo, and lock paths must resolve the same pair. `vapor workspace` Cargo entry points participate in the same workspace lock contract.
- The target snapshot covers Cargo build outputs, not the managed Cargo home, package source archives, registry index, Git checkouts, or config. Clean ephemeral CI makes locked dependencies available through Vapor's managed Cargo workflow before restoring/building. Measure dependency-fetch cost separately; include a warmed-Cargo-home comparison and test offline operation only after dependencies are locally available. Add a distinct dependency-bootstrap artifact only if measurements show it is necessary; do not bundle the entire Cargo home by assumption.
- Cargo may invalidate restored artifacts when fingerprints, source/build-script inputs, environment, paths, timestamps, or compiler identity differ. This is a possible loss of reuse, not assumed corruption. Measure reuse and correctness across clean homes, changed checkout locations, supported host baselines, and representative CPUs before claiming portability.
- The sccache/WebDAV lane is removed. Reconsider compiler-result caching only if the portability experiment identifies a concrete artifact-reuse gap that this mechanism uniquely solves.

Snapshot compatibility must separate **reusable build inputs** from
**provenance**. The signed manifest compatibility identity is the Vapor lock
digest, toolchain lock digest, `build_recipe_sha256`, build-host triple, target
triple, and stable builder-environment digest. The signed `vapor_version`
field records the producer release as provenance; rolling the Client release
does not invalidate an otherwise compatible target snapshot. Client API access
still requires the currently supported release, and the candidate operation
pins the exact producer release. The
recipe digest is SHA-256 over a canonical, fully resolved recipe descriptor:
profile, features, target flags, environment policy, managed commands, and
output layout. A friendly recipe name may be retained for display, but cannot
select compatibility. The recipe owner must derive the digest from that
descriptor; the Build Cache validates and compares the digest but cannot
establish how it was produced. The environment digest has the same ownership
boundary: configuration generation hashes a canonical descriptor of the
artifact-relevant host ABI and provisioned tools, excluding runner, user, and
path identity.

For this snapshot contract, `Vapor.lock` is the canonical ecosystem build-input
lock: it records stable registered workspace identities and the SHA-256 of
each exact per-workspace `Cargo.lock` byte sequence as named inputs, without
pretending to replace or reinterpret those Cargo lockfiles. Entries are sorted
by stable workspace identity; checkout paths, usernames, release versions, and
Git commit/submodule revisions do not enter this digest. Source revisions and
clean-source status belong in the signed `source_manifest_sha256` provenance
record so source-only edits remain for Cargo to evaluate normally. Core derives
these bytes from the registered snapshot recipe and existing workspace
manifests; it does not create a second hand-maintained workspace list.

The separate toolchain lock owns the shared `Workspace.vapor.toml` Rust pin,
the exact verbose version identity reported by Vapor-managed Cargo, and the
already-pinned target native-provider identity. It uses the existing provider
pin source rather than maintaining a second version/checksum table. Build-host
and runtime-target triples remain explicit manifest fields. The builder
environment digest owns only the declared minimum OS/ABI identity; it excludes
the native provider, which is validated against its pin and represented in the
toolchain lock. The recipe digest owns registered workspace paths, profiles,
target matrix, managed build operation, build policies, and output layout; it
excludes OS/ABI and provider pins. This prevents one provider update from
silently changing recipe, environment, and toolchain identities at once.

The stable `Vapor.lock` digest therefore changes when the registered
workspace/dependency input graph changes, while source-only edits remain for
Cargo to evaluate normally. This resolves the older 2026-11-02 draft's source
revision wording in favor of the current signed schema and shared-snapshot
reuse contract. Producing the lock digests is not yet signed-manifest or
source-provenance production; those remain later gates.

The signed manifest also carries a source-manifest digest for immutable
repository and submodule pins plus clean-source status. It is provenance, not a
branch or source-commit restore selector: the one published snapshot remains a
shared baseline, and Cargo decides which units to rebuild for the consumer's
source revision. Platform's operation record retains the human-auditable source
revision map. Candidate operations pin this full identity when issued so a
long-running build cannot be accepted against mutable configuration that
changed mid-operation. A producer must also ensure that the source identity
still matches after the snapshot build (or build from an immutable source
view); recording only the pre-build identity cannot prove which source
produced the resulting artifacts.

## Snapshot identity producer checkpoint — 2026-11-30

- Core now derives canonical ephemeral Vapor.lock and toolchain-lock JSON bytes
  and SHA-256 digests from the seven recipe-registered workspaces. Vapor.lock
  contains stable workspace identity and each exact Cargo.lock digest. The
  toolchain lock contains the shared managed Rust pin, verbose identity from
  the Vapor-managed Cargo executable, and the provider pin already declared
  and validated by the snapshot baseline.
- Candidate build reports expose both lock digests. The local measurement CLI
  prints them with the recipe/environment digests. This does not sign a
  manifest, calculate source provenance, publish a candidate, or add a restore
  caller.
- Identity ownership is disjoint: Cargo lock bytes affect Vapor.lock; Rust,
  Cargo, and native-provider pins affect toolchain lock; OS/ABI affects the
  builder environment digest; build semantics and output layout affect the
  recipe digest. Release version, branch/ref, checkout path, user, and physical
  runner remain excluded from these reusable inputs.
- Candidate snapshot builds use Cargo's `--locked` option through Vapor's
  managed build path. The pre-build dependency-lock digest therefore describes
  the exact graph used to produce the candidate, and a lockfile that needs
  mutation fails closed.
- Core now derives a canonical source manifest for local candidate reports
  through Vapor's system-Git provider. The recipe explicitly names the Vapor-Client
  container repository; each registered workspace pin contains its canonical
  repository ID, source-relative path, parent gitlink commit, and checked-out
  commit. Capture fails if a submodule HEAD differs from its parent gitlink.
- Source cleanliness includes tracked changes, untracked files, and ignored
  files in the container and each registered submodule. Dirty source is
  explicitly marked diagnostic-only and cannot be published. The canonical
  JSON sidecar and its SHA-256 are retained beside the unsigned local archive;
  branch names, remotes, absolute paths, usernames, and runner IDs are omitted.
  Git identity inspection clears inherited repository/config redirection
  variables and uses only the compatible system-Git provider.
- This produces auditable local provenance, not a signed or server-accepted
  candidate. Platform still needs to bind the clean-source result and manifest
  bytes into its candidate operation; no signing, upload, publication, restore
  consumer, clean-baseline capture, or cross-machine reuse has been proven.
  Windows snapshot baseline and cross-machine portability remain unproven.
  Client #3 Player and Vapor #4 system-Git readiness/bootstrap gates
  remain independent.

The physical runner ID, username, home path, checkout path, and job identity
are not snapshot identity. Each target declares one supported build-host
OS/ABI baseline; qualifying physical runners may differ while sharing that
declared host/target contract. A different host OS/ABI is a cold-build case,
not a reason to create an implicit host-specific current pointer. The
builder-environment digest must encode stable,
artifact-relevant facts, not incidental runner-instance details. It accounts
for the supported host OS/ABI and relevant native dependencies not already
identified by the exact Vapor-managed toolchain and recipe. The explicit host
triple distinguishes host-side outputs in Cargo's target directory. Different
physical runners with the same supported host/target contract must match.

A Cargo target directory can contain host-built build scripts and proc-macro
outputs alongside target artifacts, especially during cross-compilation. A
matching host/target triple therefore does not prove the whole directory is
portable. Before publishing production snapshots, inventory these host-side
outputs and test whether Cargo safely reuses or rebuilds them on another
supported builder. Expand the stable environment identity or partition/exclude
artifacts only if evidence requires it. Do not include physical runner IDs or
user/path data to paper over that distinction.

## Empirical portability gate

Start with the one declared OS/ABI baseline per target and the same toolchain
on distinct ephemeral machines, users, homes, and checkout paths. Restore and run the same Vapor-managed Cargo
operation, including a small source edit and an offline-after-restore build.
Then test each supported OS/target baseline, a second Linux distribution only
if it is in the declared support set, and representative CPUs. Capture cold
build time, archive size/download, signature/hash verification, extraction,
post-restore Cargo time, actual reused/rebuilt units and invalidation reasons,
and a correctness smoke result. Do not invent a reuse percentage before a cold
baseline exists; reject the mechanism for a scenario if restore costs more than
it saves or most of the graph rebuilds after a multi-gigabyte download.

Cargo's documented layout separates final target artifacts from internal build
state, and its fingerprint implementation says it strives to preserve
artifacts after a project directory is renamed ([Cargo build cache](https://doc.rust-lang.org/cargo/reference/build-cache.html), [Cargo fingerprint internals](https://doc.rust-lang.org/stable/nightly-rustc/cargo/compiler/fingerprint/index.html)). This makes same-OS, same-recipe relocation plausible, not guaranteed. Rust path remapping is best-effort; generated code and external tools can still introduce absolute paths ([rustc path remapping](https://doc.rust-lang.org/rustc/remap-source-paths.html)). Therefore, remapping paths or pinning Cargo alone cannot establish portability; the restore/build measurements above remain the acceptance test.

Cargo fingerprint invalidation is expected behavior when tracked inputs differ;
it is not by itself a corrupt snapshot or an incompatible Cargo install. Cargo
and its toolchain are Vapor-managed and exact. Diagnostics should distinguish
no snapshot, preparing candidate, available match, identity mismatch, managed
toolchain readiness, transport/verification failure, and successful restore
followed by partial Cargo rebuild.

## Managed tools and build entry points

- Vapor owns one durable provider lifecycle for tools it promises: pinned identity, acquisition, integrity/provenance verification, managed storage, capability/readiness checks, repair, and controlled invocation. Tool-specific archive formats, trust rules, and license notices remain with each realization; do not force unlike installers into a universal downloader.
- Existing facilities are useful but fragmented: Cargo has a specialized managed-toolchain path; Git is a compatible system prerequisite and has no Vapor acquisition path; Zig and LLVM-MinGW have pinned but tool-specific acquisition; and the legacy `vapor-installer dev-env install` `app_setup` sequence separately installs SteamCMD from Core Developer reconciliation. The primary Installer role flow already uses Core's `DeveloperEnvironment::reconcile`, so it is not a second reconciler to rewrite. Replace only the overlapping legacy `vapor-installer dev-env install` path with a thin entrypoint into that Core lifecycle, and bring SteamCMD under the same declared Developer capability instead of maintaining a shell-owned install/readiness record. Each Vapor-managed tool keeps its own verified installer, licensing, and activation requirements. Do not add a universal package-manager abstraction before a real consumer needs it.
- Developer bootstrap still invokes host `curl`, `sha256sum`, and `tar` on Linux for downloads, digest checks, and extraction; SteamCMD also uses host `tar`. These tools are outside the minimum OS substrate and violate the managed clean-bootstrap contract. Reuse the existing in-process bounded HTTPS/download, digest, and archive machinery from standalone setup where its contract fits; otherwise extend a Vapor-owned facility. PowerShell/OS APIs remain only if declared in the minimum Windows baseline. A host tool's presence must never silently satisfy a Vapor-provided tool requirement.
- If Vapor explicitly provides a tool, normal setup, build, and CI use that managed realization even when a system copy is present. An explicitly linked external provider may remain available for deliberate operator-directed commands, but it cannot satisfy managed readiness or the clean-bootstrap contract. Cargo keeps its specialized lock, environment, and target-directory ownership; a generic raw-tool command must not bypass those checks.
- Developer source acquisition uses Vapor's system-Git provider. The CI bootstrap may select the runner's installed Git for an older published bootstrap CLI; this does not build, acquire, or package Git and can be removed once that bootstrap is replaced.
- Current source accepts `vapor root build --project <PROJECT>` while preserving the complete installable matrix as default, and parser coverage exists. The installed 0.1.1 CLI lacks the selector, while CI still requests the full matrix. Bootstrap the matching Vapor CLI before CI uses the selector; this focused build option is independent of cache compatibility.

## Source-root ownership status

Current Vapor Core resolves the canonical Superworkspace separately from the
versioned App Instance, and `sources_root()` resolves to that Superworkspace's
`sources/` directory. Ecosystem, storage, and uninstall consumers use the
registered accessor; `<old installation>/sources` in `source.rs` is a legacy
migration location, not the current default. Source-root ownership is therefore
not a demonstrated blocker for this snapshot tranche. Keep registered-root
migration and erase-all safety as separate lifecycle acceptance checks, and
revisit this only if runtime evidence shows a consumer bypassing the canonical
accessor.

This distinction does not change the standalone Player boot path or add
distro-specific packaging.

## Release and repository workflow

- Pre-alpha stays on the pinned `0.5.0-pre-alpha-<inner SemVer>` form. The first standalone release is not complete until the signed Windows and Linux payloads, download feed, and install/update/repair/uninstall lifecycle are verified on both supported platforms.
- Keep only persistent `main` and `dev` channels in Client, Platform Server, and Loo-Cast. Existing protection rules are partial; required checks and release/deploy workflows must be verified per repository. Governance cleanup is a separate integration package, not a prerequisite for the standalone installer or snapshot restore implementation.
- Update Atlas with accepted architecture and evidence after implementation packages and ownership are synchronized. Atlas records decisions; repository issues and code remain the source for live implementation status.

## Build Cache signing trust

Build Cache needs an independently trusted public key before it can accept a
production candidate. The key must remain separate from Artifact app-release
signing and VPS SSH. Its private-key custody and the Client's authenticated
trust-distribution path are still owner decisions: a protected signing job is
one candidate, not an approved choice. Current deployment scripts omit the
public-key configuration, and candidate publication stays fail-closed until
the owner selects and provisions the trust path. The local capture/restore
experiment can use fixtures or an explicitly local test key; that must not be
mistaken for production trust or silently become a release key.

## Historical decoder boundary checkpoint — 2026-11-29

This records the decoder stage before the later Linux activation checkpoint.
Its lock-refresh statement was not runtime-proven: the installed Vapor SDK
at that checkpoint exposed no working managed lock-refresh command. This gate
was later resolved on 2026-11-30 with `sdk workspace resolve-lockfile` through
the source-built Vapor CLI; see the active workstream evidence.

- Vapor Core now has a schema-v2 inventory validator and a decoder boundary for
  an archive whose compressed size and digest have already been checked
  against the signed manifest. The decoder accepts exactly one ordinary zstd
  frame, requires explicit caller-supplied output and window limits, streams
  output instead of buffering the expanded archive, and rejects trailing or
  concatenated frame data when read to EOF. The managed dependency is pinned to
  `ruzstd` 0.9.1; no system zstd executable or native C library is required.
  Verification consumes the source once while copying and hashing into a
  fresh, caller-created private spool under Vapor User Data, so
  post-verification changes to the source cannot alter the bytes later
  decoded. The storage owner must create that spool in the canonical managed
  data root; the verifier does not select an OS temporary directory.
- The full `test --project vapor` run succeeded after adding the decoder and
  adversarial frame fixtures. A later full managed test run also passed the
  signed-index-to-USTAR/PAX validator and fresh inactive staging extractor.
  Extraction writes only indexed paths, preserves Unix executable modes, and
  removes a partial stage after failure. Later work fixture-tested Linux
  activation/recovery; portability across machines and setup-time improvement
  remain unproven.
- The frame reader, index validator, and inactive extractor are not yet
  connected to HTTP acquisition, Developer setup, or CI. The frame must be
  drained and checked through EOF before a future consumer can treat it as
  complete. No target-specific limits have been chosen; they remain blocked on
  measuring a complete candidate and supported clean host baseline. Publication
  and restore stay fail-closed.
- Existing SSH request/grant machinery is available for approved, time-bounded
  host administration and may support authorized deployment/configuration
  tasks. It does not provide the cryptographic trust anchor for snapshots or
  make a host-access key suitable as the Build Cache signing key. Keep SSH,
  App Release, and snapshot signing identities separate.

## Streamed archive and inactive extraction checkpoint — 2026-11-29

- The signed compressed archive is decoded as one bounded zstd frame, then its
  schema-v2 index and every tar member are checked in sorted order. Only regular
  files, directories, and a single bounded local PAX header with `path`/`size`
  overrides are accepted. The managed Rust writer's explicit PAX API is
  required for long names: its default `append_data` long-name fallback emits a
  GNU extension that the contract deliberately rejects.
- The parser accepts the managed writer's checksum/device encodings and its
  NUL-filled unused fields only for PAX metadata headers. Tests cover short
  USTAR, forced PAX long paths, malformed/truncated archives, and PAX size
  mismatches.
- A separate extractor writes the checked inventory to a fresh, inactive
  caller-selected staging directory, applies declared modes after the full
  stream validates, and removes partial staging on failure. Full managed Vapor
  tests pass. There is still no HTTP acquisition, production candidate builder,
  target activation/recovery, configured trust key, or measured Cargo reuse.
- Portability remains unproven. Cargo dep-info and build-script outputs may
  contain paths or environment-dependent state and cause safe fingerprint
  rebuilds across machines. Validate the same signed snapshot on different
  compatible clean hosts, report reused/rebuilt units and time each phase, and
  separate managed Cargo-home availability from target-directory reuse before
  setting support expectations.

## Explicitly separate or deferred

- Full Platform Server disaster-recovery installer and recovery drill.
- APT/RPM/AUR/AppImage distribution adapters, automatic privileged package-manager changes, and broad distro detection.
- Steam Workshop taxonomy/republication, Loo-Cast depot cleanup, and other content distribution work.
- Per-compile compiler caching, distributed compilation, and cache-server workspace freshness enforcement.
- A general package-manager abstraction before a real Vapor-owned tool requires it.

## Superseded recipe-bound capture checkpoint — 2026-11-29

This checkpoint predates the root-set review recorded in the current workstream
and the later implementation checkpoint below. Its `core/` inventory requirement
and statements that the local cache lacks that root are obsolete. The active
recipe captures the seven registered full-hash workspace roots only; Core
crate outputs are covered through those workspaces. The separate `core/` root
is reserved for generated-composition/native Core operations and is outside this shared
Developer/CI recipe.

- `Vapor-Build-Snapshot.toml` now explicitly lists the seven Vapor-Client
  Cargo workspaces and the Developer/release-CI managed build commands. Its
  canonical descriptor includes both Cargo `debug` and `release` profiles,
  the declared runtime-target policy, Vapor-managed-tools-only environment
  policy, and the versioned Cargo-root output layout.
- Snapshot scope resolution is distinct from generic Superworkspace
  discovery. It starts from Vapor's discovered installation, persisted
  canonical Superworkspace root, and Vapor-resolved source context; it then
  validates the recipe against the direct `sources/Vapor-Client` container's
  `.gitmodules`. It requires every declared submodule exactly once and loads
  each workspace directly, so `.vaporignore` cannot silently narrow candidate
  membership. Missing checkouts or incompatible manifests fail closed.
- The then-current public local-inventory entrypoint derived Vapor User Data
  and the recipe workspace set itself, took the exclusive Cargo host lock, and
  checked for nonempty `debug/` and `release/` output directories. Its original
  `core/` check was later removed when the production root set was resolved to
  the seven registered project roots only.
- Managed `fmt --project vapor` and full `test --project vapor` passed on Linux
  after these changes. This established source compilation and fixture
  behavior only. At that checkpoint no archive or target data was created or
  modified. The current local-cache eligibility and next proof are recorded in
  the current snapshot workstream checkpoint, not here.
