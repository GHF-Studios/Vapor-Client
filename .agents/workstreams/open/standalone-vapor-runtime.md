# Workstream — Standalone Vapor and Packagepack-Only Steam Mount

## Current checkpoint — protect Windows SSH authorization state — 2026-12-15

- Vapor now creates the selected-root SSH access directory with a protected
  Windows DACL for the current user and SYSTEM from the first instant, so key
  and status-proof files inherit that boundary. Existing key/proof files are
  secured before reading, and symlinked state paths are rejected by the path
  validator. Linux retains its 0700/0600 protections.
- Regression coverage: the policy test asserts protected Windows ACL entries; a
  Linux test verifies a symlinked bearer proof is rejected. `vapor_client_application`
  library tests pass 30/30, selected-root tests 5/5, typed manifest tests 15/15,
  and package-receipt tests 8/8. Windows cross-target `cargo check` passes
  using the already-installed managed target/compiler. No Windows-native runtime
  test or release was run, so the ACL application still needs execution on
  Windows before claiming cross-platform completion.
- All checks reused the selected `/mnt/storage_alpha/Vapor` debug target.
  No root, target, profile, or live installation was moved.

## Current checkpoint — remove repository-local Rustup scratch script — 2026-12-15

- The selected-root audit found a tracked, unreferenced `Vapor/aaaaaaaaaa.sh`
  diagnostic that ran `sudo rm -rf .vapor` and created repository-local Cargo
  and Rustup homes. No active caller or matching scratch directory exists; the
  script is removed so this one-off path cannot be mistaken for Vapor's
  supported toolchain setup. Existing root-managed Rust/Cargo homes and targets
  were untouched.

## Current checkpoint — RustRover guide follows root ownership — 2026-12-15

- Rewrote `docs/rustrover-setup.md` to match the current selected-root
  implementation: toolchain paths derive from `<VAPOR_ROOT>`, Cargo manifests
  are reconciled in `.idea/workspace.xml`, repository roots in `.idea/vcs.xml`,
  and Vapor task run configurations under `.run/Vapor/`. Clarified that Vapor
  does not generate `modules.xml` or a Vapor module per crate, and described
  the actual ongoing source/setup/Installer reconciliation triggers.
- Source evidence: `Vapor/crates/vapor_core/src/ide.rs`, Installer RustRover
  status/sync operations, and CLI source registration hooks. The old guide's
  `~/Vapor`, XDG/User Data location, and one-time-only framing were stale.
- `git diff --check` passes. No runtime code changed; pending commit/push.

## Current checkpoint — Remove obsolete shell PATH writer — 2026-12-15

- Removed the unreferenced `Vapor-CLI/crates/vapor_cli/scripts/register-vapor-path.sh`,
  which edited `$HOME/.profile` and `$HOME/.bashrc` to expose Vapor outside its
  selected root. The current Installer writes and launches through
  `<VAPOR_ROOT>/bin`; source search found no caller or other reference to the
  removed helper. Historical uninstall cleanup for previously created marked
  profile entries remains intentionally separate so uninstall can remove old
  Vapor-owned entries without altering unrelated profile content.
- Verification: the release contract suite passed 20/20; source search found no
  remaining helper references; `git diff --check` passed. Pushed Vapor-CLI
  `c9ca2bc` and Client gitlink/workstream update `0eee0f9` to their existing
  `dev` branches. No binary rebuild or release was needed for deleting an
  unreferenced helper.

## Current checkpoint — Steam branch naming and release-marker regression — 2026-12-15

- Steam development-branch configuration is `dev`. Loo Cast's
  `Steam-Delivery.vapor.toml` declares `development-branch = "dev"`; its local
  and remote branch refs are only `main` and `dev`. A boundary-aware search of
  the source checkouts found no stale Steam development-branch label. Leslie is
  changing the Steamworks dashboard branch separately.
- The published `0.5.0-pre-alpha-0.1.16` release exposed a stale duplicate
  validator in shared Installer tools: it accepted the retired `[vapor] id`
  release marker and rejected the canonical `[home] product` marker. Added a
  semantic TOML identity check and regression tests (canonical accepted,
  retired shape rejected). The new test first reproduced the published-release
  failure, then the complete Installer suite passed 37/37 on the existing
  `targets/linux/f5a9ad66645cce1da80a600de9ea3291ab0da4e865b2ed4fa8f4f7dd7ae13309`
  debug target. A fresh rerun with the managed Rust 1.97 toolchain reused that
  target, fetched the missing lockfile-pinned crates into the selected-root
  Cargo cache, and again passed all 37 tests. No target/profile was added.
- Built a debug Installer from the changed source and ran `dev-env install`
  against the existing `.1.16` release. A fresh run completed without the
  manifest error and reported Player setup ready plus Developer environment
  already ready. Status reports managed OpenSSH missing; source shows it is
  acquired lazily by the Platform SSH operations that need it through
  `ensure_installed`, not by general Developer setup. No OpenSSH payload was
  installed by this check.
- The stable `.1.16` release itself is unchanged. The validator fix was
  committed as Vapor-Installer `6abfa2e`, is included in current `dev` at
  `5d03435`, and is pinned by Client `658bede`; all affected trees are clean.
  The published `.1.16` release remains unchanged. Send this fix through a new
  paired Linux/Windows candidate before claiming it is in a published build.

# Current checkpoint — Source/product identity split — 2026-12-15

- Client now declares source identity in `Source.vapor.toml` and shipped Vapor
  product identity in `Product.vapor.toml`. The provider parser has distinct
  typed `Source` and `Product` roles; only source identity is a source-root
  marker. Ordinary `Workspace.vapor.toml` discovery remains supported.
- Client source discovery and Core's first-party Client lookup now use the
  source role. `Standalone-App.vapor.toml` remains only as the current package
  template until the next migration task replaces package receipt generation.
- Verification on the existing HDD debug target: all 100 provider library
  tests and all 350 Core library tests pass. Scoped `rustfmt --check` and
  `git diff --check` pass. The tests reused the existing target; no new target
  or profile was created. Existing dead-code/unused-variable warnings remain.
- Task 1 of the manifest-role plan is complete locally. Task 2 will replace
  the old package template with explicit release policy and an installed
  `Vapor-Instance.vapor.toml` receipt before removing the old file.

# Current checkpoint — Root-local release context pushed — 2026-12-15

- Root-local launch context changes are now committed and pushed, not pending:
  Vapor `544cb1a`, Vapor-CLI `7b4d1de`, Vapor-Installer `b86ef7b`, and Client
  parent `5c9fc25` are each at `origin/dev`. The Client plus all recursive
  submodules report clean working trees.
- The selected-root launcher at `/mnt/storage_alpha/Vapor/bin/vapor` can list
  the Client's four repository tasks with `VAPOR_ROOT` and
  `VAPOR_INSTALL_ROOT` unset. Its normal log write succeeds when the HDD is
  accessible outside Codex's default read-only mount sandbox.
- Local SDK checks and 96 release-contract tests passed before these commits;
  the Client was locally rebuilt and deployed to the existing `.1.12` App
  Instance. Existing targets and the explicit root remain in use; the HDD has
  about 816 GiB free.
- Hosted evidence is older: Actions run #140 succeeded on Client `main` at
  `2e560a7`, before the root-local context commits. The stable-release workflow
  is `workflow_dispatch`-only, so the new `dev` push did not start a run. No
  current paired hosted gate or public release validates this checkpoint.
- Next: continue the shared selected-root/setup lifecycle work, then run the
  appropriate hosted Linux/Windows gates against the exact candidate before
  publishing. Windows-native runtime behavior remains unverified.

# Current checkpoint — Root-local release context — 2026-12-15

- Shared setup/development tools now distinguish `VAPOR_ROOT` (the selected,
  relocatable root) from `VAPOR_INSTALL_ROOT` (one active app release beneath
  that root). The active release resolver no longer falls back to a home path,
  current directory, home locator file, or `setx`; it verifies the release is
  physically inside the selected root's marked `apps/vapor/releases/` tree.
- Linux and Windows root-local launchers pass both path contexts separately;
  generated Superworkspace metadata and current tools documentation use the
  same names. Installer lifecycle hooks no longer create/remove a second
  machine locator.
- Verification: five selected-root runtime contract tests, 20 candidate-
  publication contract tests, all five repository SDK checks on existing debug
  targets, Rust formatting/parser checks, Linux launcher shell syntax, Windows
  CRLF preservation, and `git diff --check` pass. The first SDK run exposed three
  shared-tool compile errors; stale resolver calls and a duplicate parameter
  were fixed, then the full five-workspace task passed.
- The Client was rebuilt and locally deployed through `vapor client deploy
  local` into the existing `0.5.0-pre-alpha-0.1.12` App Instance. Installed the
  root-local launcher at `/mnt/storage_alpha/Vapor/bin/vapor`; it resolved the
  release and listed Client tasks with both Vapor path variables unset and an
  unrelated temporary `HOME`. No additional Cargo profile/target was created;
  the HDD has about 816 GiB free.
- Removed the obsolete `~/.local/bin/vapor`, `~/.vapor-root`, the unused
  `<root>/data/state/home.path`, and only the marked Vapor PATH blocks from
  `.profile`, `.bashrc`, and `.bash_profile`. The root-local launcher still
  passes after cleanup. Existing app releases, Cargo targets, sources, and user
  data were not moved or deleted.
- Local submodule commits: Vapor `544cb1a`, Vapor-CLI `7b4d1de`, and
  Vapor-Installer `b86ef7b`. The parent Client changes remain to be committed.
- Next: consolidate and review the accumulated changes, then use the paired
  native Linux/Windows release gates. Windows runtime behavior remains untested;
  no public release was published.

## Current checkpoint — Source identity / Steam delivery split — 2026-12-15

- Removed App-Source.vapor.toml as a source identity role. Vapor Client source
  remains Standalone-App.vapor.toml; ordinary Loo-Cast source identity comes
  from Workspace.vapor.toml.
- Renamed Loo-Cast's App-Source.vapor.toml to Steam-Delivery.vapor.toml.
  Delivery policy uses top-level [steam], [steam.depots.*], and [runtime],
  requires schema = 1 and product = "packagepack", and no longer duplicates
  repository identity. The old nested [root.steam] shape is rejected; no
  filename alias was added.
- Updated source discovery/parser, Steam staging diagnostics, current CLI and
  Vapor docs, plus the architecture map. Historical design checkpoints remain
  historical.
- TDD evidence: source-marker regression failed against App-Source, then passed
  after removal. All 95 vapor_client_provider library tests pass. A first local
  CLI smoke test found that strict parsing also needed to accept schema = 1;
  after correcting it, the deployed CLI reports Loo-Cast workspace and Steam
  distribution ready with no diagnostics.
- Platform Server's task recipe was briefly given `task-version 1`; CI run
  #362 showed the signed stable Vapor 0.1.15 bootstrap does not parse the new
  header yet. Windows recovery and all 232 Linux helper tests passed, then the
  Linux task step failed at parsing. Commit `0375bec` removes the header for
  now; run #363 is validating the correction. Re-enable task-file versioning
  after publishing a bootstrap with the task parser.
- The Client was rebuilt incrementally and locally deployed to the existing
  0.1.12 install. Tests reused the existing Linux debug target
  targets/linux/fe96664249db5832db6aa9cb994e7019c29bb489d3ab28a2cef37179defcdff5.
  No new build target/profile or data move.
- The provider/CLI/Loo-Cast slice was pushed: Vapor `4e131a4`, Vapor-CLI
  `a69a6a9`, Loo-Cast `cd3f03e`, and Client parent `b07eda5`.
- Follow-up review found RustRover still classified the retired
  `App-Source.vapor.toml` as an app-source document. It now classifies
  `Steam-Delivery.vapor.toml` as its own IDE domain and leaves the retired
  filename generic. The workbench map now marks the source identity mismatch
  as resolved rather than current.
- TDD: the new IDE-domain regression failed before the classifier change and
  passed afterward. All 122 `vapor_ide_ui` library tests pass; scoped fmt
  check passes. This reused the existing Linux debug target. The test build
  surfaced pre-existing dead-code warnings in Steam uninstall helpers and one
  unused Steam provider parameter; these are a separate cleanup candidate.


## Current checkpoint — Root-path authority and manifest ownership — 2026-12-15

- Centralized selected-root paths for SteamCMD, Zig, LLVM-MinGW, cross-tool
  wrappers, Steam state, staging, installed Vapor scripts, content, and output.
  Core/Client linker providers, SteamCMD discovery and environment reporting,
  CLI readiness/candidate output, content storage, and Installer staging now
  use `VaporRootLayout`. Source-controlled scripts remain repository-relative.
- Commits: Vapor `025c242`, `d61e9fd`, formatting-only `0fb1ff5`, and `0734bb1`
  for development-session paths; Vapor-CLI `76950e5`, Vapor-Installer
  `2adc99d`, Client parent `701bea0` (newer parent checkpoint pending). These
  are local, unpushed changes.
- Verification on the existing HDD target: root-layout regression passed;
  Core's nine cross-toolchain tests passed; `cargo check` passed for Core,
  Client Provider, SDK, CLI, and Installer. Development-session paths now use
  `VaporRootLayout`. The full shared Vapor workspace format check passes after
  a formatting-only import reorder in Core's `uninstall.rs`; changed Rust files
  also pass scoped rustfmt.
- `vapor client deploy local` then built and locally deployed the current Client
  source into `/mnt/storage_alpha/Vapor/apps/vapor/releases/0.5.0-pre-alpha-0.1.12`.
  The deployed CLI's `source list` smoke check succeeded and showed the Client,
  shared Vapor, Loo-Cast, and Platform Server source roots. This was a local
  deployment only; no release was published.
- Manifest taxonomy was open because the user found the current
  `App.vapor.toml`, `App-Source.vapor.toml`, and related `*.vapor.toml` files
  confusing, conflated, and redundant. The target contract is now recorded in
  the architecture map: declare each entity identity once; lifecycle documents
  reference their source, workspace, product, or service; model non-one-to-one
  relationships directly; preserve typed content and registry identities; and
  remove old aliases during migration. The existing manifest-schema document
  now labels itself as implementation baseline, not target design. No parser or
  manifest filename was renamed this turn. First concrete reference migration:
  `Vapor-Standalone.toml` keeps one Vapor product ID and now uses
  `[ecosystem].reference` for the registry ecosystem; the parser rejects the
  ambiguous former `[ecosystem].id`. A full Vapor workspace test was observed
  red against the new fixture and green after the parser/manifest update using
  the existing HDD debug target; no new target/profile was created. Exact
  canonical filenames and the remaining references still need to be selected
  from the complete consumer/fixture map.
- Managed Cargo application PATH now derives tool paths from
  `VaporRootLayout` instead of duplicating relative joins. Updated its path
  regression fixtures to model toolchain and inherited tool entries under the
  same selected Vapor root. The full Vapor SDK workspace test passed through a
  temporary Vapor task using the existing Linux debug target
  `targets/linux/fe96664249db5832db6aa9cb994e7019c29bb489d3ab28a2cef37179defcdff5`;
  its initial test-profile compile took 2m26s, and reruns reused the target.
  Scoped pinned-rustfmt and diff checks pass. The temporary task recipe was
  removed. No release or data move occurred.
- Continued selected-root centralization in shared Vapor: `VaporRootLayout`
  now owns the build-snapshot candidate base; snapshot candidate resolution,
  managed-tool installation roots, and source-migration staging use its
  accessors instead of repeating `cache/...`, `tools/...`, and `tmp` joins.
  The full Vapor SDK workspace test passed after the new layout assertions
  first failed on the missing accessors. Scoped rustfmt and `git diff --check`
  pass. Verification reused the existing Linux debug target
  `targets/linux/fe96664249db5832db6aa9cb994e7019c29bb489d3ab28a2cef37179defcdff5`;
  no target/profile was added. The HDD currently reports 821 GiB free.
- The tested Client workspace was then locally deployed into the existing
  `0.5.0-pre-alpha-0.1.12` App Instance. `vapor installation` resolves that
  instance, and `vapor task list --workspace .../Vapor-Client` lists all four
  release tasks. No public version was created and no hosted workflow started.
- Windows self-deploy handoff state now derives from the selected root: its
  PowerShell coordinator is staged in `tmp/deployment-handoff/`, and its log is
  stored in root-level `logs/`, rather than beneath a versioned App Instance.
  The deployment authority now carries the selected Vapor root explicitly.
  A regression first failed because the path helper was absent; the full Vapor
  SDK workspace test then passed through the existing debug target. The build
  was locally deployed again into `0.1.12`, and installed-root/task-list smoke
  checks passed. This Linux run does not execute the Windows PowerShell path;
  paired native Windows validation remains required. HDD free space is 819
  GiB; no new target/profile was created.
- User clarified the selected HDD is mounted read/write. Codex’s normal
  workspace-write scope excluded the mount, but an elevated access request was
  approved and a create/delete probe succeeded; no mount or host permission
  changes were made.
- Next: settle canonical role filenames and TOML reference keys against every
  parser, release task, discovery path, packaging rule, docs index, and fixture;
  then migrate all first-party manifests and consumers together without a
  compatibility alias layer.

## Current checkpoint — Stable candidate version collision preflight — 2026-12-14

- The live downloads page reports stable Linux and Windows at
  `0.5.0-pre-alpha-0.1.15`. Run #140's verified candidate was also `.1.15`
  (source `d5cf83d`), but carried different bytes; run #141 therefore correctly
  stopped at the server's immutable-release guard. No release was published.
- Candidate validation now computes the next version from both signed stable
  feeds and rejects a stale or skipped version before artifact upload, signing,
  or either native installation gate. Its verification scratch files stay in
  the job's explicit `$RUNNER_TEMP/Vapor/tmp`. The publisher's immutable check
  remains the final race-safe guard.
- Added version-selection and collision regressions, plus workflow-order
  coverage. All 85 `release/test_*.py` tests pass; Python syntax and diff checks
  pass. Two stale recipe assertions were updated to include the already-required
  `task-version 1` header.
- This change is local on Client `dev`; the branch still has its prior seven
  unpushed commits. It has not been merged to `main`, run through hosted gates,
  or used to publish anything.

## Current checkpoint — Selected-root relocation cancellation — 2026-12-14

- Root relocation now checks cancellation before scanning, during directory
  traversal, between every content-hash chunk, during copy, and through staged
  verification. A cancellation removes only its staging directory; it cannot
  activate a partial destination or repoint the external launcher locator.
- Added regressions for cancellation before staging and between hash chunks.
  The hash regression was observed failing with chunk polling removed, then
  passed with polling restored.
- Verification on the existing HDD Cargo target: Vapor Core 347/347 tests;
  Installer CLI 36/36; Installer GUI 9/9. Windows cross-target test checks for
  Core and Installer/GUI pass. This is compile-time validation, not native
  Windows runtime proof. The new relocation module passes scoped rustfmt and
  `git diff --check`.
- Commits: Vapor `777e193`, Vapor-Installer `e38b6ca`, and Client integration
  `fd1c64e`. The Client pins both committed submodule revisions and its working
  tree is clean; these commits are local and are not pushed yet.
- Vapor's source-authoritative Linux local deployment completed into the
  existing `0.5.0-pre-alpha-0.1.12` App Instance. The installed Installer CLI
  help exposes `app relocate-root`; the Installer GUI binary was also replaced
  by the deployment. This is local testing only, not a signed publication.
- No root was migrated and no data was moved. No extra Cargo target or profile
  was created. Build axes remain `debug`/`release` and Linux/Windows; the
  legacy `path-reform` directory was not selected or touched. Existing Linux
  root and Cargo target remain selected.
- Next: push through the user's browser-based GitHub workflow, run the paired
  Linux/Windows gates, and get native Windows runtime evidence before deciding
  whether to publish a testable release. Keep the broader Workbench and
  Delivery Reform active.

## Current checkpoint — GUI and CLI share repository-task execution — 2026-12-14

- Verified the task flow in current source: both GUI and CLI list recipes through
  `vapor_client_application::list_workspace_tasks` and dispatch the same
  `WorkspaceAction::RunTask` through the local Vapor Client service. The
  service parses the recipe, previews it or calls the shared cancellable
  `run_workspace_task_with_context` executor, and owns operation progress and
  history. GUI cancellation and operation snapshots use that same service
  state; CLI waits for the operation result and renders it in the console.
- Therefore the earlier note below saying GUI task files were only directly
  runnable through CLI is stale and superseded. No duplicate GUI task engine or
  new UI is needed for this capability. Any later UI work should improve task
  discovery/presentation while continuing to dispatch through the shared
  service operation.
- No code change or new build was needed for this audit.

## Current checkpoint — Cargo root dimensions — 2026-12-14

- Reconciled the target map with the actual managed path: one Cargo root per
  build host and workspace, while Cargo owns profile and explicit runtime
  target-triple directories beneath it. Added a regression assertion that a
  cross-target build reuses the same Vapor workspace root; no target or profile
  directory was created or moved.
- Updated `VaporRootLayout` map wording and the shared Cargo path comments to
  say the two selection axes directly: Cargo profile (`debug`/`release`) and
  runtime target (Linux/Windows). The legacy `targets/path-reform` cache remains
  untouched and is not a build dimension.
- Verification: the focused Cargo-root test and `cargo fmt --check` pass using
  the existing HDD target. No build, deploy, publish, or filesystem migration
  occurred.
- Next: commit this correction locally, then continue reconciling the selected
  root's setup and delivery operations. The workstream remains active.

## Current checkpoint — Candidate publish collision — 2026-12-14

- Browser review of Client run #140 (`49351750735`) confirms exact draft
  candidate validation succeeded, including native Linux and Windows signed
  candidate lifecycle gates. Run #141 (`49352563939`) was a publish-only
  dispatch; those gates were intentionally skipped because publication reused
  the validated artifact.
- #141 stopped at the server's immutable-release check:
  `existing immutable release differs from the signed candidate`. No new
  release was published. Do not overwrite that version. The next publication
  needs an unused version, and the workflow should detect a version collision
  before handing the bundle to the remote publisher.
- Candidate publish remains distinct from task-schema work below. Current local
  commits are not pushed; use the browser-preferred GitHub path.

## Current checkpoint — Versioned repository task recipes — 2026-12-14

- Repository task recipes now require `task-version 1` as their first
  non-comment line. Vapor stores the version in the parsed task and includes it
  in the preview; missing, unsupported, duplicate, or misplaced declarations
  fail validation. Client and Platform Server recipes and CLI documentation
  were updated.
- Local commits: Vapor `fbe6dd9`, Vapor-CLI `836be7f`, and Platform Server
  `dcb3af1`. Formatting and all 10 task parser/catalog tests pass using the
  existing Linux Cargo target at
  `/mnt/storage_alpha/Vapor/targets/linux/b1cab842520c8ccf708123990f5adce15464e7dbe9360fc2dce95aaac91531b8`.
  No new Cargo profile or target was created.
- Build axes remain Cargo profile `debug`/`release` and runtime target
  Linux/Windows. The legacy `targets/path-reform` directory is only a target
  cache location; it is not a profile or selected build target, and it was not
  modified.
- Next: commit the Client task recipes, submodule pointers, and this checkpoint;
  then refresh the paired candidate's hosted status through the browser before
  deciding whether its release gate can proceed. The larger root, setup,
  workbench, GUI, and delivery reform remains active.

## Current checkpoint — Candidate draft identity — 2026-12-14

- The local paired candidate from Client commit `69db125` is still blocked before
  platform validation because the browser-created draft stores `dev` in
  `target_commitish`; the candidate manifest itself carries the exact full
  source commit and recursive submodule gitlinks.
- The verifier no longer treats GitHub's presentation-only `target_commitish`
  field as source identity. The manifest's exact commit remains authoritative:
  the verifier checks out that SHA, requires it to match `HEAD`, verifies
  reachability from `origin/main` or `origin/dev`, and checks every recursive
  submodule gitlink. Added tests proving a `dev` draft target is accepted while
  a manifest/source checkout mismatch is rejected.
- TDD evidence: the new branch-target test failed first with
  `release source must be an exact commit`; after the verifier change, both new
  regressions and all 44 candidate verifier/publication tests pass. Python
  syntax compilation and `git diff --check` pass. Only the two intended release
  verifier files are modified.
- Windows service startup diagnostics are already present in current Client
  `dev` source, but run #134 used the older stable App Instance and cannot
  validate them. The next paired check must use an App Instance containing
  current source, not rerun the previous stable binary.
- Next: commit/push this verifier change through the browser-preferred GitHub
  path, merge it into protected `main`, and re-run candidate validation. Then
  publish a paired App Instance containing the already-added Windows service
  diagnostics and repeat the native workspace checks.


## Current checkpoint — Run #134 and Windows startup diagnostics — 2026-12-14

- Run [#134](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49290691479)
  confirmed Linux `release-workspace-check` passes all five tasks with Xvfb
  active for the whole invocation. Windows completed signed install, Developer
  setup, and exact-source checkout, then its workspace task failed after the
  Vapor Client service exited with status 0 at the 15-second mark.
- The Windows service log was empty. Its installed stable App Instance is
  `0.5.0-pre-alpha-0.1.14`, which predates the new service lifecycle
  breadcrumbs, so this run does not reveal whether the service listened,
  accepted the task client, or received the task request. The cause remains
  unproven.
- Added a startup-specific exit error that carries both the persistent
  service-log tail and the last IPC connection error instead of reducing every
  early exit to `ServiceExited(Some(0))`. This should identify why Windows
  failed to reach the named-pipe service. The regression test failed before
  the implementation and passes afterward. All 24 `vapor_client` library
  tests pass; formatting passes. Verification reused
  `/mnt/storage_alpha/Vapor/targets/path-reform/debug`.
- This change improves the next diagnosis; it does not yet fix or explain the
  Windows failure. The updated shared Vapor source must be included in a newly
  built signed App Instance before another paired workspace check can test the
  diagnostics on Windows. Do not retry against the old stable App Instance.

## Current checkpoint — Paired workspace task diagnosis — 2026-12-14

- Client run #133 (`49287690788`, commit `4030e2b`) completed signed installs,
  Developer setup, and source checkout on both native runners. Linux setup now
  succeeds with Xvfb, but `release-workspace-check` failed because the task
  itself was launched after the temporary display had stopped. The precise
  error was Tracy's `no X11/Wayland display capability was detected`.
- Updated the Linux task invocation to keep `xvfb-run` active for the whole
  task, and added a regression assertion. All 19 candidate-publication tests
  pass; diff checks pass. No Cargo build/profile/target was created.
- Windows still fails with `Vapor Client service exited unexpectedly (Some(0))`
  about 15 seconds after task start. The service log was present but empty. The
  source intentionally exits after 15 idle seconds, so timing alone does not
  explain why the task client or operation became idle. Added privacy-safe
  service lifecycle breadcrumbs (listen, connect, request outcome, disconnect,
  and idle exit) to the existing log; this source change has not yet been built
  into the signed release used by hosted checks.
- Next: format-check, run focused workflow tests, commit/push this focused
  diagnostic fix, and publish a paired candidate containing the service logs
  before retrying Windows workspace-check. Keep the existing root and Cargo
  targets; no unrelated profile or build work.

## Current checkpoint — Native workspace-check bootstrap fix — 2026-12-14

- Client run #131 (`49284837424`, commit `e20255a`) selected and installed the
  signed Vapor 0.1.14 App Instance under each runner's explicit temporary root,
  created the Superworkspace, and checked out the pinned Client and Platform
  Server sources on both native runners.
- Linux failed for the known reason: the lane installed only Rust/Cargo, while
  `release-workspace-check` requires Developer role. Windows reached the same
  task, but the CLI reported that the Vapor Client service exited with status
  0; the job log does not include that service's own log, so this remains a
  separate unresolved failure rather than a proven role issue.
- Updated both lanes to dry-run and then apply the published Installer's full
  `dev-env install` operation before source checks. On Windows, resolve the
  host-owned Git executable and add its directory to `PATH` before Developer
  setup, since that setup may need Git; source cloning keeps its own explicit
  provider setup.
- Updated the Linux root assertion to the current `$RUNNER_TEMP/Vapor` contract
  and added workflow assertions for full Developer setup on both lanes and
  Windows Git availability before setup. All 18 candidate-publication tests
  pass; extracted shell blocks and hosted execution are the remaining checks.
  No Cargo target/profile or local build was created.
- Next: commit and push this focused workflow/test correction, then run paired
  native workspace checks. If Windows repeats the service exit, add or retrieve
  the service log before changing client-service lifecycle behavior.

### Paired rerun findings and Linux display prerequisite

- Run #132 (`49286732951`, commit `9bacb01`) verified that the explicit roots,
  signed installs, source checkout, and full Developer setup all succeeded on
  Windows. Its workspace task still failed with
  `Vapor Client service exited unexpectedly (Some(0))`; the Windows lane did
  not print the service log, so the failure remains unlocated.
- Linux failed earlier in Developer setup because Tracy selects a Linux
  artifact using detected display capabilities, while `workspace-check` skipped
  the virtual X11 prerequisite used for candidate builds. The exact error was
  `no X11/Wayland display capability was detected`.
- The current uncommitted fix moves the Xvfb availability check before Linux
  Developer setup and runs setup under `xvfb-run`, including dry-run. Windows
  task failure handling now prints the last 120 lines of the service log (if
  present), without masking the original exit status. Focused workflow tests,
  extracted Bash syntax checks, and `git diff --check` pass. These changes have
  not yet been pushed or run in Actions.
- Next: push this diagnostic/Tracy prerequisite fix, then repeat the paired
  workspace check. Use the resulting Windows service log to diagnose that
  failure before modifying service lifecycle code.

## Current checkpoint — Client task manifests and paired publication — 2026-12-14

- Client PR #66 merged `dev` into `main` as `197114a`; its source commit is
  `e956966`. The local `dev` checkout is clean and matches `origin/dev`.
- The Client now keeps build and workspace-check recipes in `tasks/*.vapor`;
  both CLI task execution and hosted Actions invoke those versioned recipes.
  Actions retains hosted setup, artifact transfer, signing, native validation,
  and publication responsibilities.
- Client run #125
  built and locally deployed the paired `0.5.0-pre-alpha-0.1.12` candidate,
  then passed hosted signing and native Linux/Windows install lifecycle gates.
  Publication completed in run #126; both platform downloads are available.
  This closes the candidate-to-publication gate for this revision, but does
  not prove every root path or clean-install/restore flow on both OSes.
- No new Cargo profile/target, filesystem migration, or full rebuild was
  needed for this integration checkpoint. Preserve the selected HDD target.
- Next focus: continue the explicit-root/workbench integration and keep the
  shared task path usable from GUI and CLI. In particular, GUI currently
  exposes curated workspace actions while repository task files are only
  directly runnable through the CLI; assess a shared task-dispatch path before
  adding task-specific UI.
- Fixed a task dry-run hole in Vapor-CLI: command files are now fully parsed
  and checked against the allowed-command policy before preview or execution.
  A malformed or forbidden later line can no longer be hidden by `--dry-run`
  or discovered only after earlier commands already ran. Added regressions for
  unterminated quoting and forbidden publish commands. Verification on the
  existing selected-root target: Vapor-CLI tests 170/170 and SDK CLI tests
  2/2; candidate publication contract tests 17/17; `git diff --check` clean.
  The source-built Client was then deployed locally; its installed CLI previewed
  the paired release task with both platform steps. No release was published.
  Deployment built the normal workspace debug artifacts beneath the selected
  HDD root; no profile was added.

### Canonical staged-output contract — 2026-12-13

- Removed release promotion's reads from both retired staging layouts. Binary
  and library promotion now resolves only
  `output/<debug|release>/<project>/<runtime-target>/<file>`; absent staging
  reports the canonical missing path and the Vapor task can restage from the
  existing Cargo target.
- Updated current CLI, manifest, Steam development, content, and Windows
  cross-build documentation to use the canonical path. The cleanup inventory
  still recognizes `output/dev` solely as removable generated data; it is not
  an input to builds or promotion.
- Verification: first the new test failed on the old fallback, then all four
  promotion tests and all 90 `vapor_client_provider` tests passed. Changed Rust
  files pass scoped rustfmt. Tests reused `/mnt/storage_alpha/Vapor/targets/path-reform`;
  no new target/profile, Client app build, deploy, publication, or data move.

## Current status — 2026-12-14

- The signed Client `0.5.0-pre-alpha-0.1.10` candidate was built locally,
  validated and published for Linux and Windows. Runs #116 and #117 passed
  provenance/signing/native install gates and publication/post-publication
  Windows smoke. Client PR #62 merged the reform into `main` (`f0100da`).
- Client PR #63 fixed the malformed Windows `workspace-check` shell prelude
  and merged it to `main` as `85df42f`.
- Client PR #64 merged operation-aware Linux/Windows job labels into `main` as
  `81f0067`. Run [#122](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49193606956)
  was manually dispatched on `main` with `workspace-check`; the validation log
  explicitly confirms that operation. Linux workspace checks passed in 4m36s
  and Windows checks passed in 7m33s. Candidate verification, packaging,
  signing, native install, and publication jobs were correctly skipped. This is
  a complete paired workspace-check, not a release build or release CI pass.
  The earlier cancellations (#120/#121) remain historical; no build/deploy or
  publication occurred in this workflow-label slice.
- Local regression tests for the operation-aware labels and Windows shell fix
  passed before merge; run #122 now verifies the paired workflow path on `main`.
- After the paired check, `vapor client deploy local` completed from Client
  `dev` (`e81ee29`) and refreshed the Linux Client binaries beneath the
  selected root, reusing the existing `dev` target. `vapor source status`
  confirms the active checkout and seven workspaces. This is a local
  source-authoritative deployment, not a published release; the installed
  instance remains under its existing `0.1.9` release directory.
- Candidate packaging is now a single Vapor operation,
  `root package-release-candidate`. It validates the two independent target
  stages, advances the candidate version from both signed bootstrap versions,
  packages both standalone archives, and assembles the OpenSSH payloads and
  trusted helpers into a fresh output directory. The workflow retains only
  hosted prerequisite setup/OpenSSH acquisition, downloaded-file mode repair,
  Linux ABI/runtime checks, Python contract tests, and artifact upload around
  the Vapor operation. The old shell version calculator and its test were
  removed so version policy has one implementation.
- The assembly test uses synthetic Linux/Windows stage trees and verifies all
  eleven candidate assets. The release-workflow contract test and full
  Vapor-CLI suite (166 tests plus 2 SDK CLI tests) pass. All Cargo work reused
  the existing selected-root `debug` targets; no new target or profile was
  added. `vapor client deploy local` completed in 43 seconds and updated the
  13 Linux binaries and `libsteam_api.so` under the existing `0.1.9` app
  directory. The installed command's `root package-release-candidate --help`
  smoke passed.
- Vapor-CLI commit `72bf21e` contains the packaging operation; Client commit
  `cb9799b` contains the workflow change and updated submodule pin. Both are
  pushed to `dev`, and both working trees are clean.
- A local paired release candidate was built from `cb9799b` as
  `0.5.0-pre-alpha-0.1.11` for `x86_64-unknown-linux-gnu` and
  `x86_64-pc-windows-gnullvm`. The archives are approximately 116 MB and 115
  MB; the candidate manifest binds both SHA-256 digests and all seven source
  submodule commits. `tar -tzf` completed for both archives, and the digests
  match `candidate.json`. The unsigned candidate is at
  `/mnt/storage_alpha/Vapor/output/candidates/0.5.0-pre-alpha-0.1.11-cb9799b08568-1797218290153112255`.
- The full paired Release build completed through Vapor's local candidate
  operation using existing selected-root Cargo targets. The slowest observed
  work was the cross-target GUI/installer dependency graph; later runs should
  reuse the populated Linux and Windows Release targets. No new Cargo profile
  or target root was created. Candidate package/publication contract tests
  pass (18 tests).
- Candidate `6660a3ee024a90572590dd5a619e5e7972ff2f482f84c9aa6c62c89d61c16fea`
  was submitted without rebuilding. Run [#123](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49205322794)
  verified that exact candidate, signed both platform bundles, and passed the
  native Linux and Windows install lifecycles. The signed artifact digest was
  `109feaf44508e8720100a097733e872723fc131082497e9ba377001d1bc8753d`.
- The explicit `publish-candidate` operation completed in Run
  [#124](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49205665737).
  It published Vapor `0.5.0-pre-alpha-0.1.11` for both `linux-x86_64` and
  `windows-x86_64`; the post-publication detached Windows setup smoke and
  temporary role-bootstrap retirement also passed. The downloads page now
  lists `0.1.11` for both platforms. This was a publish-only run: build,
  candidate verification, signing, and candidate install jobs were skipped
  because they had already passed against the exact artifact in Run #123.
- After the build, `vapor client deploy local` succeeded and refreshed the
  local source-built Client under the existing `0.1.9` installation path.
  This is a local deployment only; it does not install candidate `0.1.11` or
  change the signed stable release. The normal sandbox initially exposed the
  selected root as read-only; the same deploy succeeded once the required
  filesystem access was granted.
- After Run #124 published the stable pair, the signed stable updater installed
  `0.5.0-pre-alpha-0.1.11` into `/mnt/storage_alpha/Vapor` and made it active.
  The selected-root `vapor` launcher reports the 0.1.11 installation and its
  app-local binary directory; its launch log is also beneath the selected root.
  This updates the standalone Vapor runtime while the source-deployed Client
  binaries remain in the separate 0.1.9 product instance. No Cargo target or
  profile changed; the HDD still has about 857 GiB free.
  The workflow still owns hosted OpenSSH acquisition/build prerequisites and
  Linux-only ABI/runtime checks; defer moving those into Vapor until the shared
  task contract is ready to own hosted prerequisites explicitly.

## Current status — 2026-12-13

- Selected-root cleanup removed `VaporUserDataLayout`, its accessors and
  facade exports, and the `VAPOR_USER_DATA_ROOT` fallback. Core, providers,
  client process setup, source state, Cargo, toolchain, content, and uninstall
  flows now pass the selected root directly; no nested `user-data/` root is
  supported. Client/Core discovery also no longer treats `VAPOR_HOME` as a
  selected-root fallback; explicit root, marked executable ancestry, and the
  registered root pointer remain. Vapor `dev` commits `df6abf3`, `707f07a`,
  `bad1b09`; Client `dev` commits `09c5eba`, `2b8ad98`, `82c3d43` pin and
  document the cleanup. Linux Core (336) and product-layout (32) tests passed,
  a Windows GNU/LLVM Core check passed, and scoped formatting/diff checks passed
  using existing target state. The follow-up Linux Core (336) and provider (90)
  suites pass after removing the `VAPOR_HOME` fallback. No local Client
  build/deploy or release was performed in this cleanup slice.
- Cargo target audit (2026-12-13): managed code writes workspace targets under
  `<root>/targets/<build-host>/<workspace-id>`; Cargo adds profile and explicit
  target-triple directories beneath that. Five workspace target IDs currently
  occupy about 33 GiB. The separate manually selected `targets/path-reform`
  cache occupies about 34 GiB and is not selected by managed build code. Its
  fingerprints contain many of the same crate names, but that does not prove
  the compiled artifacts are interchangeable or reused. Neither tree was
  moved or deleted; keep both until the target-tree ownership decision is made.
- The selected-root path increment is pushed to shared Vapor `dev` as
  `66cfc9e`; this Client update pins that commit and records the canonical path
  authority in the workbench map. Before this increment, Client `dev` was at
  `c0d3a19`.
- A local `vapor client deploy local` completed from this checkout. It built
  the twelve distribution binaries through the existing per-workspace Cargo
  `debug` targets below `/mnt/storage_alpha/Vapor`, then promoted them into the
  selected app instance. The HDD remains the only target location; the existing
  `targets/path-reform` cache was neither moved nor removed. Disk space after
  deployment: 867 GiB free.
- Installed CLI smoke: `vapor --help` launches the deployed command, and
  `vapor source status` resolves the active checkout to
  `/mnt/storage_alpha/Vapor/sources/Vapor-Client`, reports seven Cargo
  workspaces and 17 saved sources. The reported identity
  `ghf-studios/loo-cast` comes from the top-level `App.vapor.toml`, which
  declares the Loo Cast composition hosted by this Vapor-Client Superworkspace;
  it is not a source-registration mismatch.
- GitHub Actions run #111 succeeded at commit `be10b798`, which predates the
  integrated reform commit `7f04f587`. It built/staged and packaged the paired
  Linux/Windows outputs and passed the Linux sidecar-free setup smoke. Its
  Windows standalone `--help` smoke ran in the Windows build job; the separate
  Windows native smoke, signing, signed install-lifecycle, and publication jobs
  were skipped because this was the build-only `candidate` operation. This run
  therefore does not validate `7f04f587` or prove the complete signed native
  release gate. No new Actions run or public publication followed `7f04f587`.
- Structural lessons from the former Linux setup are recorded in the workbench
  map and the owner clarification below. The old directory structure is not a
  compatibility target; no legacy tree was restored or copied during this
  checkpoint.
- The selected root is `/mnt/storage_alpha/Vapor`. The old Linux XDG Vapor data
  tree and the duplicate `/home/leslieghf/Vapor/sources` checkout were removed
  after their structural lessons and source contents were accounted for. The
  canonical Client sources and existing Cargo target live under the selected
  root. Do not treat earlier timeline entries saying the copies remained as
  current state.
- The first Vapor-task vertical slice moves the workspace-check and
  Linux/Windows/both build-stage command sequences into versioned `.vapor`
  scripts. Both Linux and native Windows release jobs invoke the matching task;
  SDK paths resolve relative to the selected source context. A Windows-only
  UTF-16 parser type error was fixed; the full Vapor workspace suite and
  Installer workspace suite (34 Installer + 9 UI tests), 161 CLI library tests,
  80 release-helper tests, formatting, diff checks, the Windows task dry-run,
  and a Windows GNU/LLVM target check pass using existing selected-root
  targets. The existing debug target is now 31 GiB; no target root or Cargo
  profile was added.
- The IDE Run menu now uses the shared workspace task service and supports all,
  installable, or one named Cargo project. The mapping and all 120
  `vapor_ide_ui` tests passed; the local Client deployment contains the new
  controls. Vapor-GUI `b090169` and Client pointer `eaa80b0` are pushed to
  `dev`. This verifies the Linux GUI task-dispatch slice, not the full task
  contract. Package semantics, paired signed release gates, Windows runtime
  installation/recovery, and clean-install restore remain unverified.
- The detailed entries below are dated investigation history. Where an older
  snapshot conflicts with this block, this current status and the workbench map
  are authoritative.

### Owner clarification: old layout is evidence, not the target — 2026-12-13

- The previous Linux/Windows installation structures are not compatibility
  targets and do not need to be preserved after their structural lessons are
  captured. Use them to understand ownership, workspace/source relationships,
  expensive Cargo state, and the OS integration pointers; implement the
  canonical selected-root hierarchy directly instead of cloning old trees or
  adding long-lived legacy paths.
- A clean pre-alpha reinstall into the explicitly selected root is acceptable.
  Do not silently migrate legacy state. Reuse an existing artifact only when
  its ownership is understood and reuse avoids meaningful waste; the current
  Cargo target is an optimization, not a design constraint. This supersedes
  older notes below that treated preserving the existing layout as a goal.
- Captured in the workbench map and explicit-root design. Existing files and
  the current install have not been deleted or moved by this clarification.

### Selected-root operational temporary files — 2026-12-13

- Production simulator workspaces now live under `<VAPOR_ROOT>/tmp`; creation
  uses the shared root-temp helper, which creates the directory and rejects a
  symlinked root or temp directory. The managed child-process setup reuses that
  helper for `TMPDIR`, `TEMP`, and `TMP`.
- Fixture workspace checks accept existing paths only after canonicalization
  beneath either the selected root's `tmp` or the OS temp directory. For a
  not-yet-created fixture path, the request guard permits only an absolute,
  parent-traversal-free lexical child of those temp roots; canonical checks
  still run once a path exists. This preserves expected invalid-path errors
  without weakening the fixture boundary.
- Verification: `test --project vapor` passed across the full Vapor workspace,
  including the process fixture scenarios and the new selected-root temp tests.
  The run reused the existing selected-root Cargo target; no new target/profile,
  cache copy, cleanup, root migration, publish, or deploy was performed.
- An initial run exposed that the pre-validation guard rejected a missing path
  inside a temp root before canonicalization could return the intended
  `InvalidRequest`. The request/existing-path checks are now separate and the
  complete managed test workflow passes. Scoped rustfmt and `git diff --check`
  pass for this change.
- This closes the simulator temp leak only. Continue the production-path audit
  for other runtime temp consumers; test-only OS temp usage and the documented
  uninstall-worker exception remain distinct.

### Release-tool temp-path audit — 2026-12-13

- The remaining Rust production call sites found by the temp-path search are
  already root-derived: documentation staging uses `<VAPOR_ROOT>/tmp`, and
  managed Steam child processes receive the selected root's temp directory.
  The only direct Rust runtime use of OS temp is the documented Windows
  self-removal handshake, which must survive deletion of the selected root.
- Python release helpers use Python's `tempfile` API, which honors inherited
  `TMPDIR`/`TEMP`/`TMP`; Vapor-launched local operations provide those variables
  through the shared managed-process helper. GitHub Actions currently invokes
  some of those helpers directly and stages handoff artifacts in runner temp.
  That is an unresolved delivery boundary: when Actions are reduced to invoking
  Vapor tasks, each hosted task must establish an explicit ephemeral
  `VAPOR_ROOT` and route task temp/staging beneath it. Do not treat runner temp
  as the local developer root or add another persistent cache there.
- The broad search also found OS-temp usage in test fixtures, not production
  paths. No further runtime temp change was indicated by this audit.

### Selected-root source-state recheck — 2026-12-13

- With writable access to the selected root, `vapor source status` ran from the
  installed `0.5.0-pre-alpha-0.1.7` Client and reported the active checkout at
  `/mnt/storage_alpha/Vapor/sources/Vapor-Client`, seven Cargo workspaces, and
  one saved source. It identifies the source as `ghf-studios/loo-cast`; verify
  that semantic identity before changing it.
- The persisted `sources.toml` still points its Superworkspace to
  `/home/leslieghf/Documents/ChatGPT/Spacetime Engine Work`; `active` and
  `known` are root-relative. `/mnt/storage_alpha/Vapor/Superworkspace.vapor.toml`
  exists with an empty `[superworkspace]` table. `source status` did not repoint
  it. Reconcile this canonical-root registration before calling the source
  lifecycle fully root-contained.

### Duplicate home source removal — 2026-12-13

- Removed `/home/leslieghf/Vapor/sources` after checking the complete tree
  against `/mnt/storage_alpha/Vapor/sources`: no home-only paths remained, and
  both copies had matching repository commits, branch/ref object IDs, and the
  same Client stash. Content-level review found the only home-side additions
  absent verbatim from the HDD copy were older tests and status output
  superseded by later selected-root Superworkspace behavior.
- The structural layout findings are captured in the explicit-root design and
  workbench map. The selected root, source checkouts, and Cargo targets were
  not moved or deleted. `/home/leslieghf/Vapor` and its IDE files, manifests,
  user state, and private keys remain untouched.
- Verification after removal: home source path absent; HDD `Vapor-Client` and
  `Vapor-Root.toml` present.

### Root-source migration and local deployment — 2026-12-13

- Fixed the source-home migration's Superworkspace repoint decision. The
  previous comparison suppressed the update when the selected root differed;
  the corrected comparison resolves persisted relative paths against that root
  and makes a repeat migration a no-op.
- Vapor Core workspace tests passed (330 tests), Vapor-CLI tests passed (156),
  and `fmt --project vapor` passed. The checks reused existing HDD target
  trees; no new Cargo target or profile was introduced.
- Locally deployed the current Client workspace into the existing
  `/mnt/storage_alpha/Vapor/apps/vapor/releases/0.5.0-pre-alpha-0.1.7` app
  instance. A fresh Vapor shell starts from the updated binaries. This is a
  local test deployment, not a versioned release or publication.
- Live source discovery still reports the `Vapor-Client` checkout as
  `ghf-studios/loo-cast`; `source repair` currently stops because that checkout
  has no root `Workspace.vapor.toml`, while `sources.toml` still names the old
  Documents Superworkspace path. The preview made no changes. Resolve this
  existing source/Superworkspace contract before claiming the source/root
  lifecycle is reconciled.

### Workbench/root/delivery reform checkpoint — 2026-12-13

- The active umbrella target map is
  `docs/superpowers/specs/2026-12-13-vapor-workbench-and-delivery-map.md`.
  Keep the user goal active; do not close or replace it.
- Client `dev` is clean at `0514770`; Core and CLI submodules are pinned to
  merged commits `d94ee70` and `af7371a`.
- Client candidate run #111 completed successfully: both build/stage lanes and
  Vapor-owned archive packaging/validation passed. The two signed native
  lifecycle gates, signing, publication, and post-publication smoke were
  skipped because this was candidate mode; do not call it a completed release.
- The selected root is `/mnt/storage_alpha/Vapor`; preserve
  `/mnt/storage_alpha/Vapor/targets/path-reform`. At the initial inventory the
  root `sources/` was empty and registrations still pointed to
  `/home/leslieghf/Vapor/sources`; the later source-home migration below now
  records the completed copy and registry repoint.
- Preserve `/mnt/storage_alpha/Vapor/targets/path-reform`; no new target or cold
  build is permitted for this migration work.

### Source-home migration — 2026-12-13

- Core now implements `migrate_source_home`; CLI exposes a preview by default
  and an explicit `--write` apply. It copies registered source homes to the
  selected root, verifies content and relative Git references, updates only
  registrations inside the moved home, and keeps the original as fallback.
- Ran the preview against the live home and found one registered source root.
  Applied the migration: `/home/leslieghf/Vapor/sources` was copied to
  `/mnt/storage_alpha/Vapor/sources`, verified, and the registry now stores
  `active = "sources/Vapor-Client"`. The old tree remains intact. Both copies
  are 287 MB with the same four top-level checkouts and working-tree changes;
  only Git stat-cache indexes differ after inspection.
- The first copy attempt was stopped after per-file `fsync` proved too slow for
  the 14,401-file tree. Only that temporary partial was removed. The final
  implementation avoids per-file syncing, verifies a full tree digest, and
  completed the copy in seconds. No Cargo target/output was copied or moved.
- Core source tests pass 18/18; the CLI builds incrementally on
  `/mnt/storage_alpha/Vapor/targets/path-reform`; a repeated migration reports
  already-migrated without overwriting later edits in the destination. The
  copy preserves file modification times, and an idempotent reconciliation
  restores timestamps only for content-identical files; it leaves newer file
  contents alone.
- Existing installed Client service is older than root-relative source-state
  support and currently needs an explicit `VAPOR_WORKSPACE` override for the
  CLI to resolve the migrated source. Next: refresh the local Client runtime
  from the canonical root checkout, then verify GUI/CLI source resolution and
  RustRover workspace integration before removing the old fallback copy.

### Legacy source registry path repair — 2026-12-13

- Vapor Core PR #18 merged to `dev` as merge commit `d94ee70`; it adds an
  idempotent preview/apply operation that converts only absolute source paths
  already inside the selected Vapor root to root-relative paths. External and
  already-relative paths are preserved, and only registry metadata is written
  atomically; source checkouts are never moved.
- Vapor-CLI PR #5 merged to `dev` as merge commit `af7371a`; `source repair`
  previews the same operation and `source repair --write` applies it.
- Core source tests pass (16/16), and the CLI check passed against the Core
  implementation. Both used the existing HDD target
  `/mnt/storage_alpha/Vapor/targets/path-reform`; no target/profile was added.
- The Client integration branch `codex/source-registry-repair-2026-12-13` now
  pins the actual merged submodule commits (`d94ee70` and `af7371a`) and records
  this follow-up in the workbench map. Client PR #56 merged as `fd29044`.
  None of these PRs had configured GitHub checks; focused local tests and the
  CLI check passed. No live source registry was migrated by this code work.

### Root-relative source registry paths — 2026-12-13

- Source registrations now serialize paths inside the selected Vapor root as
  relative paths; external project paths remain absolute. Relative entries are
  resolved against the selected root, so a copied and repointed root keeps its
  registered Superworkspace and managed source roots.
- Added a move regression covering the root, managed sources, and an external
  project. All 15 `vapor_core::source::tests` pass with the existing
  `/mnt/storage_alpha/Vapor/targets/path-reform` target; no new Cargo target or
  profile was created.
- The full workspace formatter check still reports pre-existing formatting
  differences in other crates; `source.rs` itself passes the pinned rustfmt
  check. No unrelated files were reformatted.
- This handles newly saved source registrations only. Existing absolute
  registrations need a deliberate migration path; source checkout relocation,
  whole-root move/repoint, and the broader root-owned path audit remain open.

### Standalone archive packaging integration — 2026-12-13

- The packaging change is merged to `dev` across all three repositories:
  - Vapor PR #16 → `dev`, merge commit `d04938ad0681493b285673b1bb7b77960d6564ec`.
  - Vapor-CLI PR #4 → `dev`, merge commit `1c596c16ca6138196eb11e3d190a1f937d2c4aee`.
  - Vapor-Client PR #54 → `dev`, squash commit `be10b798d482bf5c00a4851559c1bc55d59bc38d`.
- The three PRs had no GitHub checks configured; local focused tests passed before merge. This is merged integration, not yet a hosted validation of the new archive command.
- Client stable-release run [#110](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49058709133) succeeded in 39m50s on pre-merge Client commit `f2bade1`. It built/staged and packaged a candidate using the prior workflow; signing, exact-candidate verification, Linux and Windows signed-install gates, publication, and post-publication smoke were skipped. Linux setup smoke passed; the Linux runner's Windows smoke was skipped as inapplicable. Run #110 therefore does not validate PR #54's new packaging call and is not a full release.
- Focused local Client verifier/packaging tests passed 12/12 using the existing HDD target. No new Cargo profile/target, publication, or deployment was created.
- Next release-specific check is one candidate run from `dev` against the merged Vapor/Vapor-CLI/Client commits, then inspect every job conclusion. Do not select `validate-candidate` or `publish-candidate` from `dev`; the workflow explicitly reserves those operations for `main`.
- Candidate run [#111](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49064939030) is now running from `dev` in default candidate mode against the merged package command. It is not a stable publication.
- Path Reform remains foreground: this package merge only centralizes archive creation. It does not resolve source-checkout relocation, the explicit-root lifecycle, or the wider root-owned task-output audit.

### Build/publish/deploy design — 2026-12-12

- Proposed lifecycle: **build → package → optional local deploy/test → submit
  for hosted validation/signing/native Linux+Windows gates → explicit
  publish**. These transitions remain distinct and resumable; submission is
  not publication.
- Local deploy/test is only for a host-compatible build and changes a local
  test installation. It has no public release or Platform Server effects.
- Platform Server has its own lifecycle: build/package/local smoke, then an
  explicit deployment request to a named server environment and its protected
  health-check path. It is not coupled to Client publication.
- Client publication names its destination. Vapor downloads/updates and Steam
  depot publication are separate providers; neither implies the other.
- The live candidate CLI currently violates the intended seam: `--submit`
  dispatches `publish`, combining verify/sign/native gates/publication. The
  updated lifecycle design and implementation plan now call for separate
  hosted validation and explicit promotion of the exact signed candidate.
- Path Reform remains a prerequisite for any local activation: build, candidate,
  package, and temp outputs must stay under the selected Vapor root. Do not
  redirect or delete the existing `targets/path-reform` cache.
- Fixed the shared application discovery precedence so explicit `VAPOR_ROOT`
  or a root marker from the running executable wins over a stale legacy
  `VAPOR_HOME`. The regression cases passed (6/6), and the incrementally built
  CLI resolved the `.1.7` app under `/mnt/storage_alpha/Vapor` both with and
  without the explicit root environment variable.
- The first paired-candidate attempts now reach the selected `.1.7` app and
  source context, but stop before Cargo starts with `Vapor User Data has no
  managed Cargo executable`. The standalone Installer independently reports
  Rust 1.97 and both targets ready under the same root. No release target was
  created; diagnose this provider/CLI readiness mismatch before another build.
- No bootstrap or local app activation was run; candidate preflight stopped
  before compilation. No Client publication or Platform Server deployment was
  run.

### Local candidate and Path Reform continuation — 2026-12-12

- The local build/deploy/publish stages remain distinct: build and package a
  paired unsigned candidate locally; optionally deploy it into the selected
  local Vapor root for hands-on testing; submit the same source/build candidate
  for protected signing, Linux and Windows native gates, and explicit release
  publication. Signing is the expected hosted transformation; local deploy is
  not publication.
- A read-only audit confirmed `targets/path-reform` is a 29 GiB debug-only
  Cargo target, not a compatible replacement for Vapor's per-workspace target
  layout. Current workspace locks, cleanup, and snapshot ownership depend on
  those isolated target roots. A shared target override would be a separate
  path architecture change, not a candidate-only workaround.
- For this candidate, use Vapor's existing canonical per-workspace targets
  under `/mnt/storage_alpha/Vapor/targets` and create the paired release
  profile there once. Preserve the existing bootstrap target without copying
  or deleting it. If the build stops, keep partial canonical outputs for an
  incremental retry.
- Source trees remain under `/home/leslieghf/Vapor/sources`; the selected root's
  `sources/` is empty. Source migration and moving the Superworkspace config
  remain part of the major Path Reform and must be reconciled before claiming
  the full root migration complete.
- Current download page still lists `0.5.0-pre-alpha-0.1.7`; next candidate is
  `.1.8`. Candidate source commits are local ahead of remote and the parent
  repo has two pending edits (submodule pointer and plan); no paired candidate,
  draft, workflow run, or public release exists yet.
- Next: commit the reviewed local plan/pointer state, align source identity with
  the selected root without losing any checkout, then run one candidate through
  the normal Vapor target paths. Review and push the exact candidate-related
  commits through the authenticated GitHub browser flow, then verify both
  native gates before publication.

### Local candidate end-to-end checkpoint — 2026-12-12

- Tasks 1–3 are implemented on Client `dev` through `cad647d`; the candidate
  CLI is at `d78bd4436e893b8e2cef04501e597bfd03badce9`. Task 4 is **blocked
  before paired compilation**, not an end-to-end release success.
- Provider package validation already has separate Linux and Windows missing-
  provider regressions; both pass unchanged. The full release Python suite
  passes 66/66. Actual candidate archive contents cannot yet be inspected because
  no paired candidate was generated.
- Built the complete updated CLI once, incrementally and offline/locked, using
  only `/mnt/storage_alpha/Vapor/targets/path-reform`. The build passed in
  1m03s and produced `debug/vapor`; `root candidate --help` confirms the new
  command is integrated. Existing warnings remain. No clean, target deletion,
  or second Cargo target was used; existing outputs are preserved.
- Storage blocker: `root candidate` delegates to `root build`, whose provider
  unconditionally overrides inherited `CARGO_TARGET_DIR` with
  `<selected-root>/targets/linux/<64-hex-project-id>`. For the selected root
  `/mnt/storage_alpha/Vapor`, CLI resolves to
  `targets/linux/b1cab842520c8ccf708123990f5adce15464e7dbe9360fc2dce95aaac91531b8`
  and Core to
  `targets/linux/fe96664249db5832db6aa9cb994e7019c29bb489d3ab28a2cef37179defcdff5`.
  These absent per-project trees differ from the existing `targets/path-reform`.
  The resolver requires 64 hexadecimal characters, so `path-reform` cannot
  already be the project identity. Paired execution was stopped before it could
  create these additional trees.
- Exact code contract: CLI `command/root_commands.rs` calls the ordinary build;
  provider `workspace_build.rs::cargo_target_directory` calls Core
  `cargo.rs::workspace_cargo_target_dir`, then `run_step` sets the resulting
  `CARGO_TARGET_DIR`. Standalone staging consumes the provider's corresponding
  release outputs, so an override must remain coherent through staging.
- GitHub browser authentication is available; saved `gh` authentication is
  invalid. Live protected `main` was observed at `a585059` (PR #53), newer than
  the local remote-tracking ref. No branch integration, push, draft creation,
  asset upload, privacy probe, dispatch, signing, or publication was performed
  during this checkpoint. There is no candidate identity or run URL yet.
- Changed paths in this checkpoint: this workstream and the local-candidate
  design spec. Package provider tests required no change. Pending parent-owned
  CLI gitlink and plan progress edits remain intact.
- Smallest next action: add and verify a deliberate existing-target selection
  shared by build and staging, preserving `targets/path-reform`; then commit and
  push coherent candidate source, integrate only candidate-related changes onto
  protected `main`, and run the paired candidate once. Authentication, private
  draft access, both native lifecycle gates, and protected publication remain
  unverified. Stable release state was not changed.

### Explicit movable root — 2026-12-11

- Foreground owner request supersedes the older default-home design in
  `vapor-single-home`: first setup must ask for an explicit absolute folder on
  any mounted drive; there is no HOME, XDG, or LocalAppData default.
- Full-root scope: Linux and Windows share one relative tree containing all
  Vapor-owned app releases, managed tools and their state, Rust/Cargo homes,
  downloaded/extracted tool payloads, canonical `sources/` checkouts, setup and
  app state, logs, caches/targets, output, configuration, content, and
  production staging/temp work. Do not scatter this across OS-default data or
  cache folders. Host OS registrations/dependencies, Steam-owned products,
  website bootstrap, and explicitly opened user projects outside `sources/`
  remain ownership exceptions, not alternate Vapor data roots.
- Preserve existing Linux data during implementation. Do not migrate, delete,
  or reinstall live data until the full path contract works and the owner
  chooses/validates the destination. A source folder opened outside the root is
  not made movable by this design; the reproducible canonical Vapor checkout
  home is `<root>/sources`.
- The new disk is `/dev/sdb1`, mounted at `/mnt/storage_alpha` as Btrfs and
  verified `rw` with roughly 930 GiB free. The selected root is
  `/mnt/storage_alpha/Vapor`; its marker and `targets/` directory exist. No
  existing Vapor data or source checkout has been moved.
- Do not create another large Cargo target or run a clean/full build in this
  pass. One focused path-test target already exists under
  `/mnt/storage_alpha/Vapor/targets/path-reform`; preserve it. The focused
  `vapor_product_layout` test passed 20/20 using this same target, which is now
  about 23 MiB. Any later one-time install/bootstrap validation must be a small
  explicit step, with
  generated output directed to this root. Current SSD free space was about
  78 GiB at the last check.
- Design and implementation plan:
  `docs/superpowers/specs/2026-12-11-explicit-vapor-root-design.md` and
  `docs/superpowers/plans/2026-12-11-explicit-vapor-root.md`.
- Mutation scope: shared product layout, Core installation path resolution,
  every production root-relative writer, child process environments, external
  launch handoffs, standalone Installer CLI/GUI, and canonical docs. This is
  part of the existing foreground workstream.
- Current path audit found two blockers before claiming a complete pivot:
  (1) fresh-root state uses `data/state`, while a few Client/provider/status
  paths still assumed top-level `state`; those readers now use the shared state
  resolver, retaining its legacy fallback; (2) Steam depot launch scripts are
  outside the selected root, so a root moved to another drive must be supplied
  explicitly through `VAPOR_ROOT` or a future user-selected Steam handoff.
  Generated Linux and Windows toolchain activation scripts now reject an
  invalid explicit root rather than silently accepting or climbing away from
  it. These changes have not yet had a full Rust test run.
- Next action: finish the production-path inventory, settle the Steam handoff
  boundary, and run narrowly scoped Vapor-managed checks without creating a
  second large Cargo target. The selected root currently contains only its
  marker, path skeleton, and a 13 MiB focused test target; existing installation
  and checkout data remain untouched.

## Umbrella goal checkpoint — 2026-12-06

### Foreground selection — 2026-12-07

- The user selected Vapor Git workflows before Cargo snapshot implementation.
  This foreground slice owns the related CLI, GUI, and branch workflow docs
  until its next checkpoint. The snapshot workstream is queued and its path
  claim is narrowed in its own checkpoint so the two active areas do not edit
  the same paths concurrently.
- Live local Vapor inspection reports a valid Developer role, complete source
  graph with six registered checkouts, and compatible system Git 2.56.0. Rust,
  Rust Analyzer, Linux/Windows GNU targets and linkers, SteamCMD, Tracy, and
  Tracy analysis are ready. Managed OpenSSH is absent but provisioned on demand
  by the platform-access operations; setup inspection reports no diagnostics.
- The deployed local app still identifies itself as `0.5.0-pre-alpha-0.1.1`.
  This is behind the public Windows release `.1.5` and Linux release `.1.4`; the
  next paired release identity should be `0.5.0-pre-alpha-0.1.6`.
- GitHub Actions run [#78](https://github.com/GHF-Studios/Vapor-Client/actions/runs/47759276279)
  built and signed the `.1.6` candidate, but both native install gates failed
  before publication. Its Windows log shows the verifier called the removed
  `vapor-setup app install` grammar; `vapor-setup` exposes `install` directly.
- The release workflow already starts automatically for every `main` push and
  only publishes after the signed Linux and Windows lifecycle gates both pass.
  It does not publish `dev` commits or failed candidates, and it has not yet
  proved reliable in practice.
- Locally corrected the verifier's setup command grammar and Windows detached
  maintenance-log discovery. Windows GUI-subsystem binaries can return no
  stdout, so the verifier now identifies the new log under the isolated Vapor
  User Data `logs` directory. Both release-verifier test suites pass (15 tests).
- The verifier fix and signed-bundle setup support in the Vapor GUI/Installer
  checkouts remain local and uncommitted; Client `dev` is ten commits behind
  `origin/dev`. No new run or publication occurred. The local installed version
  remains `.1.1`; `.1.6` is unavailable until compatible source changes reach
  `main` and both native gates pass.
- Independent read-only reviews found two branch-list presentation defects:
  the symbolic remote `origin/HEAD` pointer is shown like a branch, and branch
  names are printed without terminal-control escaping. Fix these before
  continuing to broader GitHub collaboration. Snapshot review confirms that
  restore/build composition exists but has no production Developer or hosted
  CI caller; the next snapshot proof remains a manually dispatched, bounded
  Ubuntu 22.04 measurement capture.

- Keep this as one umbrella goal, but advance it through small, ordered
  checkpoints rather than activating every connected thread at once:
  (1) recoverable/coherent Developer lifecycle and preserved machine state;
  (2) Vapor-guided everyday local Git/GitHub work; (3) practical build reuse
  and explicit cross-platform release flows. Storage Box/server-bootstrap,
  broad repo reshaping, and Windows layout migration stay parked unless they
  directly unblock one of those checkpoints.
- Immediate foundation: move portable Developer restore behind a Core-owned
  lifecycle operation. Resolve system Git before side effects, stage and verify
  missing checkouts, preserve existing checkout contents, and make activation
  and source registration either rollback-capable or report partial completion
  precisely. Then route CLI/setup entrypoints through it and prove a disposable
  Linux restore without clean builds or touching live source roots. Native
  Windows install/restore remains an explicit user-machine verification gate.
- The active goal is to make Vapor a recoverable, local-first workbench across
  Linux and Windows: coherent setup/repair/role-change/source/tool/IDE flows;
  Vapor-guided Git/GitHub work; local offline-capable build/test/package; and
  optional signed Cargo snapshots for Developer bootstrap and hosted builds.
  Hosted Actions must not dispatch work back to a developer machine. Steam
  desktop is not required; SteamCMD remains a managed Developer tool; Git is
  supplied by the host OS; the self-hosted runner path is retired.
- Product delivery has two supported channels: Steam-registered applications
  may use Steam for distribution and updates, while standalone applications
  use Vapor's signed release and download/CDN path. The delivery channel is a
  product-level choice; it does not make Steam a prerequisite for Vapor or
  standalone Vapor apps.
- Current local test evidence: Vapor-managed CLI tests passed (62 CLI tests
  plus 2 SDK CLI tests); Core workspace tests passed; Installer tests passed
  (16 core + 9 UI); Studio tests passed (19 UI tests) after refreshing its
  lockfile through Vapor. A follow-up Installer test also passed after
  removing the stale “stopping runner” status text. Existing compiler warnings
  remain in Core; no failures remained in these runs.
- Parallel read-only audits found: (1) setup export/restore exists, but restore
  still owns separate CLI orchestration instead of fully sharing setup/repair/
  promotion lifecycle operations; native Windows install/repair/restore has
  not been verified and Windows path mapping is still provisional; (2) branch
  status and saved local task start/attach/preview/integrate exist. At that
  checkpoint, remote refresh and commit/push/PR/workflow editing were absent;
  the refresh and local commit/push paths are implemented below. PR/workflow
  editing and cross-machine task state remain future work. (3) Cargo snapshot
  validation/signature/activation primitives exist,
  but no normal Developer or CI restore consumer is connected, Windows
  activation is unsupported, the server has no configured signer/published
  snapshot, and cross-machine reuse has not been measured.
- Focus next on setup lifecycle convergence and a usable local Vapor workflow.
  Preserve the established Linux source/XDG layout and user data. Do not spend
  effort on repeated clean builds, revive runner dispatch, or treat snapshot
  portability as proven. Keep the Cargo snapshot work behind a concrete
  restore/build measurement on a compatible Linux baseline and a later Windows
  path.

### Restore lifecycle progress — 2026-12-06

- Added a disposable Core restore test around a temporary Vapor home, isolated
  state root, real host Git, and a local bare repository. It exercises profile
  validation, clone-to-staging, pinned commit/origin verification, no-replace
  activation, registration of a valid Vapor workspace as both known and active
  source, staging cleanup, and a repeated restore that preserves the matching
  checkout. Developer provisioning and
  RustRover reconciliation use private test callbacks, so the test cannot
  modify the live setup or IDE. This verifies the source-restore lifecycle,
  not successful real tool provisioning or native Windows behavior.
- Core formatting and the Vapor workspace test suite pass through Vapor's
  managed shell. The test run also confirms there is no clean build step in
  this path; the existing managed debug target was used. Full end-to-end
  Developer provisioning, RustRover writes, and the native Windows restore
  remain verification gates.

- Hardened restored-source registration after a failure-window review. New
  Superworkspace markers are now written atomically without replacing a marker
  another setup may have created. If saving User Data fails after this call
  creates a marker, the error explicitly reports that partial initialization
  and confirms the previous source-state file was left unchanged; an existing
  marker is never removed as rollback. A failure-injection test covers the
  newly-created-marker case. Vapor-managed workspace formatting and tests pass
  (247 Core tests); no clean build or live setup mutation ran.

- Added Core's `register_restored_sources` operation. It validates safe relative
  source paths, verifies each restored Vapor workspace and optional active
  source, then updates the Superworkspace, known-source set, and selected source
  in one state save while preserving registrations from other workspaces.
- Source validation now happens before the Superworkspace manifest is created;
  a regression test caught and verified this ordering. The CLI restore now calls
  this shared Core operation instead of separately configuring the workspace,
  remembering each source, and opening the active source.
- Vapor-managed `test --project vapor` passed the full Core workspace (including
  228 `vapor_core` tests). `test --project vapor-cli` passed 62 CLI tests plus 2
  SDK CLI tests. The new registration tests were first observed failing before
  implementation/fix, then passed with the full suites. Existing unrelated
  Core/Steam dead-code warnings remain.
- Restore cloning and multi-directory activation are still CLI-owned; they can
  still leave activated source trees if later registration or RustRover
  reconciliation fails. Git preflight ordering is now fixed below. Native
  Windows and a disposable end-to-end restore remain unverified. No source
  checkout, role, user data, cache, release, or deployment was changed.
- Follow-up review caught and fixed four restore consistency defects: system Git
  is now resolved before Developer tool provisioning; pre-existing checkout
  destinations are preserved only when their root/nested commit pins and root
  origin match the portable profile; dirty matching checkouts are preserved and
  identified as such. New source clones are staged before Developer tool
  provisioning, and failures after activation report the exact new trees that
  remain. Source-state loading happens before Superworkspace initialization,
  persistence uses a same-directory atomic replacement, and a profile with no
  active source clears any previous selection. Regression tests cover invalid
  prior state, absent active source, uppercase commit IDs, dirty checkout
  preservation, and mismatched pins. Vapor-managed Core and CLI workspace tests
  pass after these fixes. A later registry failure can still leave activated
  trees (now named in the error), and an IDE reconciliation failure leaves
  registered sources in place (the error names that completed phase). Native
  Windows and a disposable end-to-end restore remain unverified.

## GitHub self-hosted runner retirement — 2026-12-06

- Owner decision: fully retire the GitHub self-hosted runner listener,
  registration flow, and GitHub-to-local dispatch. Local builds start from
  Vapor; retained CI uses GitHub-hosted runners. Machine provenance for
  publishing remains a separate concern.
- Runner ID 21 (`vapor-linux-x64-host`) was removed in the GitHub browser; the
  runner settings page confirmed there are no configured runners. The
  repository-only `Vapor Actions Bridge` installation was also queued for
  uninstall and the organization page then showed no installed GitHub Apps.
- Removed the exact Linux runner unit and its dedicated 675 MB
  `~/.local/share/vapor/integrations/github-actions` payload/auth directory.
  Its `_work` directory was empty. Vapor source checkouts and Cargo caches
  were preserved.
- Implementation plan:
  `docs/superpowers/plans/2026-12-06-retire-github-self-hosted-runner.md`.
  The local-first platform spec is the current architectural authority;
  2026-12-04 runner proposals are historical and marked superseded.
- Source cleanup is complete across Vapor Core, Client Application, CLI,
  Studio, Installer, and the hosted workflow. The only code-level
  `GITHUB_ACTIONS` reference identifies hosted release CI; there are no
  runner lifecycle APIs, commands, profile fields, UI, installer hooks, or
  self-hosted workflow selectors.
- Focused CLI and Studio checks passed, and touched Rust files were formatted.
  Core/Installer Cargo checks could not run through Vapor because the local
  service returned sandbox read-only/endpoint errors. No clean rebuild or long
  hosted CI run was started. All retained workflow jobs use GitHub-hosted
  runners; Linux and Windows native smoke jobs remain.
- Local cleanup removed the runner-only Linux service and its 675 MB
  payload/authorization directory. No source checkouts or Cargo targets were
  removed. GitHub confirms runner ID 21 is absent and no GitHub Apps are
  installed in the organization. The app definition was later permanently
  deleted; the refreshed organization GitHub Apps page showed “No GitHub Apps.”

## Latest Linux checkpoint — 2026-12-06

- The approved `Vapor Actions Bridge` GitHub App definition was permanently
  deleted after its installation and runner had already been removed. A page
  refresh confirmed the organization has no GitHub Apps.
- Reconciled the local installed commands with the current source checkout via
  Vapor's incremental `client deploy local` path. The current source-built
  binaries are now active in the existing Linux App Instance; its historic
  directory/version label remains `0.5.0-pre-alpha-0.1.1`. The dev profile was
  already warm; the deploy did not trigger a clean rebuild.
- Current `vapor provider git status` resolves host `/usr/bin/git` 2.56.0.
  `vapor-installer dev-env status` reports Developer, managed Rust/Cargo
  1.97.0, both target/linker pairs, SteamCMD, Tracy, and current RustRover
  integration (15 Cargo projects). OpenSSH is absent, but is on-demand rather
  than a Developer-role gate.
- The current source graph contains the four registered top-level roots
  (`Vapor-Client`, `Loo-Cast`, `Vapor-Registry`, and
  `Vapor-Platform-Server`). Vapor's source status reports no graph diagnostics.
  `vapor provider git run ... submodule status --recursive` shows every
  Platform-Server submodule at its parent gitlink; the older report of three
  mismatches is historical and no longer reproduces.
- A first local deploy attempt was interrupted while waiting for its authority
  handoff; it left three generated, non-running helper executables (about 300
  MB), which were removed. The retry completed and the active `vapor` command
  now reports system Git ready. No user data, source checkout, Cargo target,
  remote branch, public release, or server deployment was changed.
- Windows restore/install behavior remains unverified because this session is
  on Linux. Preserve the current source dirt and continue with the local-first
  setup/recovery and branch-workflow program; do not return to the retired
  runner listener or managed-Git build.

## Vapor-native branch management — 2026-12-06

- Current implementation slice (2026-12-07): ordinary local branch list,
  create, and checkout commands in `Vapor-CLI`. Scope is limited to the
  registered Superworkspace and existing local Git provider. Listing may show
  cached remote-tracking refs but must not fetch; create adds one local ref
  without checkout; checkout only switches to an existing local branch after
  clean-worktree and active-operation checks, with ignored-file protection.
  No task-record mutation, branch deletion, fetch, or push is included.

- Owner direction: Vapor should be the user-facing layer for Git branch work
  across its declared workspace, guiding and recommending workflows while Git
  remains the underlying provider. Both persistent and temporary branches are
  welcome; `main` and `dev` are useful channels, not a two-branch restriction.
- Durable overview and scope are in
  `docs/superpowers/specs/2026-12-06-vapor-branch-management-overview.md`;
  implementation sequence is in
  `docs/superpowers/plans/2026-12-06-vapor-branch-management.md`.
- First slice: add read-only `vapor branch status` across the repositories
  Vapor already recognizes in its Superworkspace. It reports branch, clean or
  dirty worktree, upstream, and ahead/behind counts, and makes inspection
  failures visible. The current Superworkspace API omits declared submodules
  that are not checked out, so those are outside this first inventory. It does
  not change local or remote branches.
- Follow-up implemented: `vapor branch task list` and `vapor branch task start`
  now model one task across explicitly selected workspace repos. Start checks
  every selection for cleanliness, a base commit, and an absent branch before
  changing anything; it records relative repo names and base refs under Vapor
  User Data. On later failure it only rolls back branches this invocation
  created and that remain at the base commit and clean. Persistent/temporary
  remain descriptive retention intent, with no automatic deletion.
- Follow-up implemented: `vapor branch task show ID` reads each linked repo in
  the registered workspace and reports missing refs/repos, checkout and dirty
  state, and ahead/behind commit counts relative to the task's saved base. It
  does not fetch or modify any repo.
- Existing refs can now be registered with `branch task attach ID
  --repository NAME --branch BRANCH --base BASE`; attaching is metadata-only,
  requires exact local refs, and can extend one task across repositories.
- Local integration is now implemented through `branch task preview ID` and
  `branch task integrate ID --confirm-plan TOKEN`. Preview classifies every linked branch as
  already integrated, fast-forwardable, mergeable, or blocked. Integration
  preflights the full selected set, checks merge-tree conflicts, and only
  consumes saved task links. It switches clean checkouts to each recorded base
  branch, retains task branches, and never fetches or pushes. `--strategy
  ff-only` refuses divergent history. A successful preview prints a
  confirmation token bound to selected repositories, strategy, branch tips,
  and checkout state; integration requires a matching token. Target switching
  refuses to overwrite ignored local files.
- The status inventory showed 17 recognized repositories. Exact labels include
  `sources/Vapor-Client/Vapor-CLI`; task start rejects short/unknown labels and
  refuses dirty repos. A smoke attempt against the intentionally dirty CLI repo
  stopped before any ref creation.
- The Vapor-managed CLI formatter completed, and its test suite now passes with
  63 CLI tests (plus two SDK CLI tests), including existing-branch attachment plus direct-command routing
  and scratch Git scenarios for
  fast-forward, already-integrated, merge-commit, conflict refusal, dirty
  worktrees, ff-only refusal, stale-preview refusal, ignored-file protection,
  and whole-selection preflight.
  Earlier runs passed 43, then 44 after persistence replacement coverage. Scratch Git
  tests confirmed branch creation/rollback returns to the original branch and
  dirty preflight preserves uncommitted files. The focused managed build also
  succeeded. Existing unrelated Core dead-code and Windows-only warning output
  remains.
- The changed CLI workspace built successfully through Vapor's managed
  incremental build. The freshly built branch status command sees the registered
  17-repository workspace; current checkouts are on `dev` or detached submodule
  pins, with the active Client/Core/CLI worktrees dirty. The live Vapor task
  inventory has zero saved tasks, so no task was eligible for integration.
  Preview against an unrecorded task is refused without creating state.
- Local Developer tools reported ready in this session, so validation ran
  through the interactive Vapor shell without direct Cargo/Rust commands. The
  previous active `vapor` source was restored afterward.
- No publish, deploy, branch creation in the real Superworkspace, integration,
  deletion, or cleanup occurred. The only live inventory read found no saved
  task to merge, so the new integration path was exercised entirely in scratch
  repositories. Next: add task completion/temporary-branch retirement only
  after lifecycle semantics are explicitly defined.

## RustRover integration follow-up — 2026-12-06

- Owner-approved direction: RustRover integration should be visible in Vapor's
  Developer experience and kept current over time, not left as an obscure
  one-shot setup action. Vapor owns project/toolchain reconciliation; it must
  not modify global IDE settings or commit personal `workspace.xml` state.
- Current truth: the Core `ide` module writes Cargo project roots,
  `RustProjectSettings`, managed toolchain/environment paths, VCS roots, and
  run configurations. Developer setup/repair and Vapor source acquisition
  already invoke reconciliation. RustRover's Cargo model reloads changes to
  members of an attached Cargo workspace. Separate workspace roots must be
  represented by Vapor's workspace/superworkspace topology before attaching.
- Local feasibility check: RustRover 2026.1.3 is installed but was not running.
  The Client root `.idea/modules.xml` registers the single root IntelliJ
  module; the personal ignored `workspace.xml` currently lacks generated
  Cargo/toolchain components. The installed setup reports managed tools ready
  but still suggests a separate IDE patch command. No IDE files were changed.
- Scope: surface IDE health and sync in the Developer setup CLI/GUI and keep
  reconciliation tied to Vapor-owned setup/source/workspace changes plus
  visible Installer refresh. Do not recursively attach arbitrary manifests or
  add a permanent background daemon. Keep the existing root IntelliJ module;
  Cargo roots belong in RustRover's Cargo project model.
- Mutation paths: Installer shared status and CLI under
  `Vapor-Installer/crates/vapor_installer/**`; GUI status/action under
  `Vapor-Installer/crates/vapor_installer_ui/**`; `docs/rustrover-setup.md`,
  this record, and the RustRover spec/plan. Core discovery/reconciliation is
  reused without modification. Parent checkout is `dev` at
  `59369042c890d4d61dfcc1d75f9d6954a43fd32b`, clean at checkpoint start; Core
  submodule is pinned to `5e4af9443f044f9e700d305b8fd4dbd121ac9d33`.
- Implemented in Installer: shared RustRover health and sync APIs, visible
  `vapor-installer ide status` and `ide sync`, RustRover state in general setup
  status, and a Developer-panel background reconcile every 15 seconds while
  that panel is open. Concurrent Installer actions are disabled during sync;
  Player mode does not poll. Existing Core reconciliation is reused without a
  Core source change.
- Cargo members inside an attached workspace remain RustRover-managed. A new
  independent Cargo workspace must be registered through Vapor's source
  workflow; existing lifecycle hooks then reconcile it. No arbitrary Cargo
  manifest scan or always-running daemon was added.
- Docs and plan are updated. Vapor-managed Rust/Cargo 1.97.0 ran focused tests:
  21 Installer tests and 9 GUI tests passed; modified Rust files pass rustfmt.
  Existing unrelated dead-code warnings from `vapor_core` remain.
- Live RustRover verification is blocked by this machine's old installation:
  `VAPOR_HOME` points at the Steam app directory, which has no standalone
  `Vapor-Home.toml`; the shipped installer predates the new CLI. No local IDE
  files were changed. Windows runtime verification is also pending.
- Remaining: commit/push Installer and parent documentation/pin changes to
  `dev`, run repository CI, and later validate the new integration in a
  standalone Vapor home on Linux and Windows before any release publication.
- Smallest resume action: check source diffs, commit Installer, advance the
  parent submodule pin plus docs/workstream, then push and run CI.

## Current checkpoint — system Git pivot and Developer setup — 2026-12-06

- Git is a host prerequisite for Developer setup. Vapor detects compatible
  system Git (minimum 2.30.0); if absent or too old, setup reports host package
  manager guidance. Vapor does not build, download, bundle, activate, upgrade,
  or uninstall Git. System package changes remain operator/OS-owned.
- The managed-Git build, MinGit acquisition, release payload, and Git-only
  cache/runtime work are retired. Their code, signed release production path,
  and exact Git-only local cache were removed. The small legacy private-Git
  cleanup remains so uninstall can remove copies made by older Vapor versions;
  it never targets system Git. Cargo/Rust caches were preserved.
- At the prior source checkpoint, Vapor built incrementally and staged the
  standalone release output. Its `provider git status` reported `/usr/bin/git`
  2.56.0 ready, and Developer setup inspection reported managed Rust/Cargo,
  target/linker pairs, Tracy, and SteamCMD ready. OpenSSH was absent, and the
  source inventory reported three nested Platform repo pins differing from
  their parent pins. The runner was registered and online at that checkpoint;
  see the live-state correction below for its current status.
- The portable setup profile now exports the observed source/submodule pins,
  excluding dirty contents and credentials; it explicitly marks Cargo outputs
  non-transferable. This is a local export, not a clean-machine restore proof.
- Vapor-managed `sdk test` passed across the complete Vapor workspace after the
  pivot: 227 `vapor_core` tests passed, with all other workspace unit and doc
  tests also passing. The first run exposed a wording mismatch in the missing-
  Git guidance; it now clearly says “Install Git (`git`)” and the cached rerun
  passed. Existing unrelated compiler warnings remain.
- The old managed-Git inventory, source-build, redistribution, and MinGit
  research checkpoints below are historical evidence only. They are not open
  tasks or release gates. The stable release still needs the ordinary Linux
  and Windows parity gates before publication; Windows cannot be inspected from
  this Linux session, so no Windows readiness or cross-platform recovery claim
  is made.
- Audit confirmed there is no active Git builder, MinGit acquisition path, Git
  release-payload producer, or Git-only cache/runtime left in the code path.
  The remaining legacy manifest/schema readers preserve compatibility with
  already published releases; uninstall cleanup only removes a prior
  Vapor-managed Git copy. The stable-release bootstrap still selects the host
  runner's Git for its older published CLI, without bundling or provisioning it.
- Next setup work stays on the broader recovery bracket: continue Linux
  recovery validation, close the OpenSSH/source-pin gaps, and verify the shared
  RustRover reconciliation path. Keep the established Linux layout; do not move
  or delete user data or broad Cargo caches.

## Live-state correction — 2026-12-06

- The older overview's “Git missing / immediate blocker” is superseded. Git is
  now an explicit system prerequisite, the source pivot is recorded above, and
  Vapor issue #4 is closed and retitled as retired history. Do not resume the
  managed-Git build, MinGit, payload, or licensing work.
- The installed Steam-depot `vapor` and `vapor-installer` are older than the
  dirty source checkout. `vapor-installer status` reports the Steam app root,
  Vapor User Data, SteamCMD, Rust/Cargo 1.97.0, and Zig as ready. The installed
  `vapor` provider status reports `/usr/bin/git` ready from `PATH`; metadata
  reports Developer tools ready and selects only the `Vapor` Core submodule as
  its active workspace (17 Cargo packages). It predates the current source
  changes; its status is not evidence that the retired runner exists.
- The installed source status selects the Core submodule, reports one Cargo
  workspace, zero registered Vapor projects, and 18 saved sources. Its list
  includes `/home/leslieghf/Vapor` and the Platform parent as “unavailable
  source,” while the Client parent is identified as `loo-cast`; Core and nested
  submodules are listed separately. Vapor's report-only `source repair` says
  there are no metadata repairs to apply. Treat the mismatch as an unresolved
  question about how the current CLI represents the whole Superworkspace, not
  as proof of corrupt metadata or a reason to relocate checkouts.
- `vapor validate` was attempted through the installed CLI but requires the
  interactive Vapor shell, so no current validation result was obtained.
- GitHub runner ID 21 (`vapor-linux-x64-host`) was removed on 2026-12-06; the
  repository settings page confirmed no configured runners. The Vapor Actions
  Bridge app installation and app definition were removed; the refreshed
  organization page showed no installed GitHub Apps. The prior sentence saying
  deletion was still pending is superseded by the completed action recorded in
  the later Linux checkpoint above.
- The Linux runner service and its dedicated 675 MB payload/authorization
  directory were removed. The Client checkout is now on `dev`, with authored
  changes across the parent and nested repositories. Preserve all unrelated
  work. Windows remains uninspected in this Linux session, and portable restore
  is still not proven on a clean host.
- The old overview called shared snapshots parked, but the live workstream
  registry still marks `shared-vapor-build-snapshots` as an active component
  of the integrated program. It is separate from the immediate Player install
  gate; keep its actual status distinct from setup recovery.
- Next setup work stays on the broader Developer recovery goal: reconcile the
  current Linux setup and source/provider state, then validate Windows when
  that OS is available. Preserve the established Linux layout; do not move
  user data or rebuild clean profiles just to inspect state.

## Historical checkpoints (superseded by the current checkpoint above)

## OpenSSH signed release transport checkpoint — 2026-12-05

- Updated the Platform receiver for the signed OpenSSH asset trio: all three
  files must be present, then the publisher verifies manifest signatures and
  hashes. Focused tests cover complete and partial trios. Git assets are not
  part of the current release contract.
- No release, publication, or deployment occurred in this checkpoint.

## Standalone package completeness checkpoint — 2026-12-05

- The standalone release packager previously accepted Linux and Windows
  archives without `vapor-steam-provider[.exe]`, although the app manifest,
  distribution contract, and standalone updater require that provider. Added
  it to both platform package gates so an incomplete app cannot become a
  signed release candidate.
- Added behavioral packaging checks for both targets. They failed before the
  change because packaging succeeded without the provider, then passed after
  the required-file gate was fixed. No Cargo build, release, publication,
  deployment, role change, or data movement occurred.
- Separate Platform publisher source already contains fixes for the observed
  embedded-Python syntax failure and for preserving the incoming archive on
  stdin; its focused syntax, receiver-stream, and manifest/publish tests passed
  locally. Those Platform changes were already present and dirty before this
  checkpoint; they were not edited here and remain unpublished.
- Re-ran the Vapor-owned Git checks against the existing canonical cache: the
  Linux Git 2.56.1 candidate is still a cache hit (25,409,663-byte payload,
  68,682,713-byte source bundle), and the pinned Windows MinGit 2.56.1.windows.1
  archive still hashes to `4a92850b…dfeafd`. MinGit remains inventory-only;
  neither platform's provider was activated. The Linux candidate explicitly
  remains ineligible for redistribution while its component/source/license
  attribution is incomplete. A sandboxed runtime-dependency probe was blocked
  by the sandbox; the same Vapor-managed cache check passed when escalated, so
  no Git rebuild occurred.
- Next: resolve Git's signed-release payload gate using the pinned Git/MinGit
  sources and per-component attribution; do not activate or publish the
  existing Linux candidate until its stated redistribution gate is cleared.


## Player-role build bootstrap checkpoint — 2026-12-05

- Rechecked the installed app through `vapor-installer`: it is still Player.
  Managed Rust 1.97.0, both GNU target/linker pairs, SteamCMD, and Tracy report
  ready; managed Git and OpenSSH are missing; the source graph is incomplete.
- Revalidated the Linux Git candidate using `vapor sdk git build`. It reused
  the existing cache entry `7b7c34dcc2f7b7d9a186a10b01cd67f1d18a87837662c85b339c9c969fb792a4`
  (Git 2.56.1, static musl payload, 25,409,663 bytes; exact source bundle,
  68,682,713 bytes). It remains cache-only and ineligible for redistribution.
- `vapor source status`, `vapor source list`, the interactive Vapor shell, and
  `vapor root build --project vapor-cli --host-only` all correctly refuse to
  run in Player mode. No raw Cargo command or role-state bypass was used, so
  the current source cannot yet be built/tested through the supported local
  Developer workflow.
- The source documents and tests a build-only release profile for Player, but
  even `vapor root build --release --project vapor-cli --host-only` was refused
  by the installed 0.1.1 Client service with the same Developer-role message.
  The managed release target cache already exists, so this is not a missing
  build-cache problem; the installed bootstrap/service is older than the source
  contract or otherwise not exposing that build-only path.
- Vapor's explicit Git-provider command reported no linked or managed Git.
  The cached candidate was used only as a temporary explicit provider for
  read-only checkout/submodule inspection; no provider link or managed
  installation was persisted. Existing dirty root/submodule changes remain
  untouched. Disk has about 38 GiB free; no cache/data cleanup ran.
- **Next:** update the local bootstrap to a currently published compatible
  Vapor build or establish the already documented Vapor-owned source-bootstrap
  path. Then provision managed Git and enter Developer mode before attempting
  source tests/builds. Keep the release signing/distribution gate separate from
  local setup acquisition; preserve both Linux and Windows implementation
  paths and do not publish one platform alone.

## Portable Developer setup profile — 2026-12-04

- `vapor setup export --portable` now emits a host-independent desired-state
  profile distinct from the host-path diagnostic inventory. It records
  relative source paths and exact committed repository/submodule pins, managed
  tool versions, role/capability state, and cache presence without exporting
  absolute roots or secrets. Dirty source contents are intentionally omitted;
  Cargo outputs are marked non-transferable.
- Missing, unsafe, or untrusted root pins remain reportable but prevent the
  profile from claiming source completeness. Local inventory export remains
  available for machine-specific diagnostics.
- Added `vapor setup restore --profile PATH [--super-workspace PATH]` for
  validated Developer profiles. It provisions the managed Developer toolchain,
  restores only missing roots at exact commits via Vapor-managed Git, verifies
  recursive submodule pins, registers source state, and reconciles RustRover
  project files. Existing trees are preserved unchanged; host credentials and
  runner registration are not copied.
- Vapor-managed Linux format and full tests passed for Vapor Core. Vapor-CLI
  format and its 29-test workspace suite passed. End-to-end restore remains
  unverified because managed Git and Developer tools are absent in the current
  local setup. No clean build, data move or deletion, runner registration,
  publication, or deployment occurred. Windows-native setup and runner checks
  remain unverified.

## Installer and RustRover lifecycle — 2026-12-04

- Developer setup now reconciles RustRover project settings after the managed
  toolchain is ready. `vapor-installer ide repair` and the compatibility alias
  use Core's reconciler; source clone refreshes the same settings. The
  first-time global configuration guide is `docs/rustrover-setup.md`.
- Ordinary app uninstall checks for a registered local Actions runner and
  stops it through the installed Vapor CLI before Core removes runtime files.
  A stop failure cancels uninstall. Authorization-only state does not trigger
  the stop; runner registration and payload remain in preserved User Data.
- Vapor-managed Installer format, tests (18 Installer, 7 UI), and incremental
  build pass. No clean build, data removal, publish, or deploy occurred.
- Still open: portable setup restore, native Windows inventory and runner
  task verification, cross-host local workflow, and paired release validation.
- The setup inventory now queries the Windows `Vapor Actions Runner` task
  read-only, with an explicit unknown result if PowerShell cannot inspect it.
  Linux managed Vapor tests and incremental build pass; native Windows
  behavior remains unverified.

## RustRover setup checkpoint — 2026-12-04

- RustRover now belongs to the same Developer setup lifecycle. Installer setup
  reconciles the canonical Superworkspace's `.idea/workspace.xml`, `.idea/vcs.xml`,
  and supported `.run/Vapor` configurations after the Vapor-managed toolchain
  is ready. Source clones into a Developer Superworkspace refresh those files.
- The explicit `vapor-installer ide repair [--super-workspace PATH]` operation
  uses Core's existing reconciler; `ide patch-rustrover` remains a compatibility
  alias instead of a second implementation.
- Added `docs/rustrover-setup.md` for first-time global preferences and the
  managed Rust/Cargo locations. Vapor deliberately leaves RustRover's global
  settings directory untouched; project-level files hold Vapor's toolchain and
  environment configuration. Linux Installer tests pass (15 Installer, 7 UI);
  native Windows behavior is still unverified.

## Unified setup/repair lifecycle checkpoint — 2026-12-04

- Treat this as a required sub-goal, not a UX polish item: Vapor Setup/Manager
  must present one coherent install, repair, role promotion/demotion, and
  uninstall experience. CLI, GUI, and installer/bootstrap are entrypoints into
  the same Core-owned operations and state model.
- Core Developer reconciliation is shared, and Installer role promotion and
  setup use the same Developer setup boundary. The earlier split-brain status
  issue is fixed: Installer and GUI status now render Core's managed inventory
  against the selected canonical User Data root. Repair and ordinary app
  uninstall now use the same Installer facade in CLI and GUI.
- Current source-built Vapor setup inventory: role Developer; Rust 1.97.0,
  rust-analyzer, Linux and Windows GNU targets/linkers, SteamCMD and Tracy are
  ready. Vapor-managed Git and OpenSSH are missing; source graph is incomplete
  (6 known roots, some absent from the graph). Git cannot be silently replaced
  by ambient Git. The local Actions runner payload is present but no runner is
  registered. `actions enable-runner` correctly refused because the complete
  Developer readiness gate is not met.
- The Installer's `dev-env status --app-root` diagnostic now reads the same
  Core `inspect_developer_setup` inventory as Vapor CLI, using the explicit
  installation to resolve canonical User Data. A stale app-local report that
  contradicted the actual managed tool locations is removed. Vapor-managed
  Installer CLI and GUI now share one status formatter over that inventory.
  Vapor-managed Installer tests passed (12 unit tests plus 6 UI tests),
  formatting passed, and the incremental development build passed. A live run
  against the active `.1.1` release root now reports installed shared tools as
  ready and Git/OpenSSH as missing.
- Developer teardown now stops the optional local runner before removing
  tools, records the Player role, and leaves source checkouts and Cargo targets
  intact. GUI exposes Developer-tool removal as an explicit action. Continue
  validating that role transitions and data-removal scopes are presented
  consistently before treating the whole setup lifecycle as complete.
- The Runner payload installer was exercised through the source-built Vapor
  CLI and successfully verified/extracted the actual 2.338.2 archive. This is
  local installation only; runner registration/start did not occur.
- Vapor-managed Linux dev builds passed for CLI, Client service, and Installer.
  Disk currently has about 44 GiB free. No clean/release build, source/cache
  deletion, runner registration, publication, or deployment occurred.

## Consolidation checkpoint — 2026-12-04 (latest)

- The active goal remains end-to-end recovery of the Developer setup across
  Linux and Windows, with the established Linux layout as the reference and
  no unnecessary clean builds. Keep `~/Vapor/sources`, XDG
  `~/.local/share/vapor`, and the separate small `~/Vapor/user-data` tree;
  do not migrate or flatten them. Windows roots stay provisional until its
  actual installation is inventoried.
- The dirty recovery-profile implementation now records registered source
  roots and recursive submodule pins, marks missing/external roots incomplete,
  and omits local/unknown remote URLs. Its portable restore command is now
  implemented but not yet exercised end to end because the current local
  installation is missing Developer tools and managed Git. Absolute local
  paths and partial tool and runner metadata remain intentionally host-local.
- `vapor-installer role promote developer` now uses the same Installer setup
  boundary as `dev-env install`: Player prerequisites first, Developer
  reconciliation second. Sequence and failure-short-circuit tests pass via
  Vapor-managed test. The code review found no important issue. GUI still adds
  its PATH/machine integration before invoking the same Core reconciler.
- Developer teardown now disables the optional Actions runner through the
  installed Vapor CLI before removing Rust/Cargo/Git/toolchain paths. It keeps
  the runner registration and payload for later re-enable; when Actions state
  exists but the CLI is missing or shutdown fails, teardown refuses to remove
  its prerequisites. Vapor-managed formatting and Installer tests pass with
  the new ordering and failure-short-circuit cases.
- Linux managed `fmt` and Installer tests passed incrementally. No clean build,
  cache deletion, path move, runner enrollment, publication, or deployment ran.
- The local Actions workflow still executes only on Linux (Bash, Linux
  labels/paths). Windows lifecycle code exists but lacks a Windows workflow
  adapter and native proof. The restore executor has no successful network
  restore proof yet.
  Vapor-managed Git provider is implemented, but no signed payload can be
  shipped: Linux licensing/attribution review is incomplete, and Windows
  MinGit lacks an activation-ready payload and complete source/notices mapping.
  Tracy is also incomplete. Do not silently use ambient Git.
- Integrated dependency order: unblock managed Git/Tracy; exercise portable
  restore on a disposable target; finish lifecycle teardown and prove Linux
  runner lifecycle;
  inventory Windows before changing paths or implementing its workflow
  adapter; run native parity checks on both OSes; then prepare a paired-gate
  release candidate. The existing managed targets/output remain the cache
  source of truth.

## Developer setup recovery checkpoint — 2026-12-04 (previous)

- The active recovery plan is
  `docs/superpowers/plans/2026-12-04-vapor-developer-setup-recovery.md`.
  Linux keeps its established `~/Vapor/sources`, XDG managed data, and
  separate small `~/Vapor/user-data` tree. Existing source/data/build roots
  remain untouched; no clean build or cache deletion was run.
- Vapor-managed `toolchain install` repaired the Linux linker. Managed status
  now confirms pinned Rust/Cargo, Rust Analyzer, Linux and Windows GNU targets
  and matching linkers, and SteamCMD. Git and Tracy are still missing. Do not
  use ambient system Git or an unverified payload as a fallback.
- A separate read-only review found `vapor-installer dev-env install`
  reconciles Developer tools but does not persist the Developer role;
  `dev-env uninstall` removes those tools but leaves the role as Developer.
  The intended fix is a shared idempotent Core ensure-Developer operation
  (reconcile and verify before persisting), while keeping explicit
  `role promote` strict. Teardown must demote before deleting tools and preserve
  sources/Cargo build targets. This implementation has not started yet.
- The current source test/build entrypoint is blocked: the stable feed lacks a
  signed Git payload, Tracy is not installed, the installed `.1.1` shell cannot
  parse the current `developer` role, and the source-built shell refuses its
  task graph while Developer readiness is incomplete. Latest setup-profile
  linker inventory changes are therefore unverified. No raw Cargo command was
  used to build or test.
- Windows-native layout, setup/repair, runner lifecycle, and release payload
  checks remain unverified. No runner was registered, release published, or
  machine data moved/deleted.
- Immediate order: solve the Vapor-owned Git distribution/acquisition blocker
  (including provenance/licensing and Windows activation); restore the managed
  incremental build/test path; implement and validate shared role setup/repair
  and teardown; connect runner stop before cleanup; run native Windows parity;
  only then consider a candidate gated on Linux and Windows.

## Developer setup recovery checkpoint (2026-12-04)

- The recovery design and dependency plan are recorded at
  `docs/superpowers/specs/2026-12-04-vapor-developer-setup-recovery-design.md`
  and `docs/superpowers/plans/2026-12-04-vapor-developer-setup-recovery.md`.
  The Linux source layout remains `~/Vapor/sources`; managed data remains in
  XDG `~/.local/share/vapor`; the separate small `~/Vapor/user-data` tree is
  preserved. Windows source and LocalAppData roots are represented in the
  shared resolver but still need native verification.
- Read-only setup inventory and secret-free recovery-profile export are
  implemented in Vapor Core/CLI. Export records reproducible pins and managed
  state; it is not an import/restore operation.
- Runner lifecycle hardening and the Linux workflow are in source, but the
  runner is not registered, local Windows dispatch is missing, Windows native
  service/task behavior is unverified, and Developer teardown/full erase do
  not yet coordinate with an enabled listener. Do not describe the local
  Actions bridge as operational until those lifecycle and native-host gates
  pass.
- Vapor-managed Linux formatting and the full Vapor workspace test suite pass.
  The suite first reproduced an absolute Windows path mismatch; all three CMD
  entrypoints now normalize forward slashes before validating an override.
  Native Windows testing is still required. No clean build, data migration,
  cache deletion, release, or publication occurred. Approximately 49 GiB
  remains free on the Linux development filesystem.

## Actions dispatch bridge boundary — 2026-12-04

GitHub Actions is a dispatch and status layer. Vapor remains the execution
owner: source checkout, provider/tool selection, checks, builds, and persistent
Cargo output all go through Vapor's existing local task graph. A self-hosted
runner is an optional listener managed by Vapor, not another Developer
toolchain. Runner files and authorization live in a separate Vapor User Data
area; remove the bridge without removing Developer tools, source trees, or
Cargo targets.

A private GitHub App `Vapor Actions Bridge` has been created with Device Flow,
no webhook, and only mandatory Metadata read plus repository Administration
write permission. The owner installed it only on `GHF-Studios/Vapor-Client`.
No device authorization has been completed, and no runner registration token
has been requested. Implement local enable/disable/removal for Linux and
Windows before registering the developer machine or relying on the local
workflow.

## Explicit local-build and cross-platform CI direction — 2026-12-04

- Keep the task graph fixed and expose two independent per-run choices:
  execution location (`github-hosted` by default, or explicit `local-build`)
  and target OS (`current`, `other`, or `both`, relative to the runner). Linux
  and Windows cross-compilation are both intended; macOS is out of scope.
  Local mode is not a permanent setting and must not silently fall back to a
  hosted runner. Do not create a tag name for every scenario.
- CI must follow the actual repository graph: start from the exact
  Vapor-Client root revision, honor its pinned `.gitmodules` graph recursively,
  and build the declared root product through Vapor. Do not treat each
  submodule as an unrelated checkout/workflow or bypass Vapor-managed
  Git/Cargo.
- Cross-compilation only establishes that a target payload was built. Release
  acceptance still requires native Linux and Windows runtime/install
  validation for their respective payloads. Signing/publication/deployment
  depends on both target-native validations, regardless of where compilation
  ran or which cross-target toolchain produced the payload.
- Target-native checks can run on a matching physical host, a full VM running
  the target OS, or a native hosted runner. A container sharing the host kernel
  is not cross-OS runtime proof. A local `both` request must arrange both native
  environments or fail the missing platform gate.
- Current evidence: `.github/workflows/vapor-stable-release.yml` builds/stages
  both targets from Windows (including Windows-to-Linux cross-compilation) and
  packages both archives on Ubuntu, but its full setup-install smoke is
  Windows-only and runs after publication. The local workflow now exposes
  hosted/local execution and current/other/both targets on its Linux runner,
  covering Linux-to-Windows cross-compilation. Its local runner is not
  registered yet and is currently Linux-only. Each selected target's exact
  staged artifact is handed to a matching native GitHub-hosted runner; these
  jobs do not rebuild. They run only a sidecar-free setup `--help` startup
  smoke, not a full setup/install test. The stable release workflow still lacks
  pre-publication native install validation on both OSes. No
  release/deploy/publish may proceed until both target-native validations
  pass.
- Existing untracked work on the local branch includes
  `.github/workflows/vapor-local-build.yml` and `docs/ci/`; preserve and
  reconcile these files as part of this workstream. `.idea/` is unrelated and
  remains untouched. No GitHub Actions self-hosted runner is registered yet.
- Cargo incremental outputs on a local runner stay in canonical Vapor User
  Data. Vapor Developer setup already owns the toolchain and build machinery;
  developers can invoke the same local build/check task graph directly without
  Actions. A self-hosted Actions runner is only an optional dispatch bridge,
  managed by Vapor with one-button enable/disable/removal. Unregistering and
  removing that bridge must preserve Vapor tools, source checkouts, and Cargo
  outputs. Local workflow jobs reuse the existing Developer setup rather than
  bootstrapping/reconciling it each run. This does not change the signed shared-
  snapshot design and does not add sccache or remote compiler caching. Do not
  register a production runner, publish, or deploy before the platform gate is
  implemented and satisfied.

- Platform SSH client workflow (2026-12-03): implemented the approved shared
  request/status/connect/exec service, CLI and Studio adapters, request-scoped
  status proof, HTTPS-published host fingerprint review/pinning, and signed
  managed OpenSSH acquisition for Linux and Windows. Platform and Artifact
  contracts, release packaging, and docs are updated. Managed workspace tests
  pass locally; release publication, deployment, Windows runtime proof, and a
  live SSH round trip remain outstanding. See the current evidence at the end
  of this record and `docs/superpowers/plans/2026-12-02-vapor-platform-ssh-operations.md`.

- Provider lifecycle checkpoint (2026-12-01, current): `ManagedToolStage` owns staging and activation for Git, SteamCMD, Tracy profiler, Tracy csvexport, and LLVM-MinGW; each adapter retains its own acquisition and trust/readiness checks. Rustup/Cargo and Zig remain specialized for their different state/path contracts. The complete Vapor-managed workspace test passes: 182 passed, 0 failed. Independent code review found no concrete correctness blocker. Vapor code commit `1ffafe5` and follow-up checkpoint docs are pushed to `dev`; the Client parent pointer is committed locally but not pushed. No fresh-install or cross-machine candidate has been published. Next: owner review of the proposed one-home layout; do not begin root changes before that checkpoint is resolved.

- State: foreground
- Goal: make Vapor independently installable and removable while keeping installed versions and mutable state in OS-appropriate Vapor data locations, authored checkouts under `~/Vapor/sources`, and Loo Cast playable directly from Steam without Vapor setup; include Vapor-managed Git provisioning and clean-machine source bootstrap as part of Developer readiness.
- Ordered successor: return to `workshop-content-superpass` after the standalone lifecycle and product-source boundaries reach an implementation checkpoint.
- Depends on: current owner-approved lifecycle design in `docs/superpowers/specs/2026-11-24-vapor-standalone-lifecycle-design.md`, the earlier product-boundary design, Platform's signed Artifact release contract, and Vapor identity/source work.
- Semantic mutation claim: Vapor-owned install/update/uninstall lifecycle, home paths, local setup role/tool readiness, managed Developer Git acquisition/build/provisioning and clean-machine source bootstrap, Steam locator handoff, and generic source/launch contracts. Loo Cast depot implementation belongs to Loo Cast/Steam owners; Mad Max adapter implementation belongs to MM-Building-System.
- Path claims: `Vapor/**`, `Vapor-CLI/**`, `Vapor-GUI/**`, `Vapor-Installer/**`, `Vapor-Steam-Entrypoint/**`, `resources/vapor/tools/production/app_setup/**`, `resources/vapor/tools/_shared/vapor_tools/app_setup.rs`, `resources/vapor/tools/_shared/vapor_tools/entrypoints.rs`, `resources/vapor/shell-scripts/**`, `tasks/**`, `.github/workflows/vapor-stable-release.yml`, `.github/workflows/vapor-local-build.yml`, `docs/ci/**`, `release/pre-alpha-version.sh`, `release/package-vapor-standalone-archive.sh`, `release/test_package_vapor_steam_provider_required.py`, `release/verify_published_windows_setup_install.py`, `Standalone-App.vapor.toml`, `../Vapor-Platform-Server/.github/workflows/ci.yml`, `../Vapor-Platform-Server/tasks/**`, `../Vapor-Platform-Server/deploy/scripts/prepare-vapor-release-bundle.sh`, `../Vapor-Platform-Server/deploy/scripts/publish-vapor-release-bundle.sh`, `../Vapor-Platform-Server/Vapor-Artifact-Server/src/lib.rs`, `../Vapor-Platform-Server/Vapor-Homepage-Server/**`, `../Vapor-Platform-Server/docs/vapor-app-release-api.md`, `../Vapor-Platform-Server/src/admin.rs`, `../Vapor-Platform-Server/Workspace.vapor.toml`, `../Vapor-Platform-Server/docs/superpowers/specs/2026-11-26-ssh-request-entry-points-design.md`, `../Vapor-Platform-Server/docs/superpowers/plans/2026-12-02-vapor-platform-ssh-operations.md`, `AGENTS.md`, `README.md`, `App.vapor.toml`, `App-Source.vapor.toml`, `Vapor-Client.vapor.toml`, `.agents/workstreams/README.md`, `.agents/workstreams/open/standalone-vapor-runtime.md`, `docs/superpowers/specs/2026-11-03-vapor-standalone-runtime-and-products-design.md`, `docs/superpowers/plans/2026-11-03-vapor-standalone-runtime-and-products.md`, and the 2026-11-24 lifecycle spec/plan.
- Current owner decisions (2026-11-24): versioned application files and mutable runtime data belong in the OS-appropriate Vapor data root; authored sources belong under `~/Vapor/sources` (and the Windows user-home equivalent). Ordinary uninstall preserves both. Explicit erase-all previews and removes registered Vapor roots while preserving unknown neighboring files. Steam Play stays a direct Loo Cast launch; creator handoff is separate.
- Windows standalone setup proof (2026-11-30): independent ownership review confirmed the downloadable `vapor-setup` GUI already owns install/update/repair/version selection/ordinary uninstall/erase-all through shared Installer operations. No duplicate headless lifecycle commands were added. Client release CI now has a post-publication Windows smoke design that verifies the exact run's signed stable manifest and detached `vapor-setup.exe`, requires no neighboring DLL, and installs/repeats install under an isolated `LOCALAPPDATA`. A follow-up review caught a mutable `latest.json`/signature fetch race; the verifier now checks that the stable pointer byte-matches the signed immutable manifest for this run's version before downloading setup. Four Python verification tests pass locally and `git diff --check` passes. This has not run in GitHub Actions or on Windows; because it follows publication, failure detects an exposed bad pre-alpha build rather than preventing publication. No issue or GitHub state was updated.
- Big-picture checkpoint (2026-11-30): independent reviews confirm this remains a narrow Client #3 Player release gate; keep Git/Developer bootstrap in Vapor #4 and shared Developer+CI snapshots in Client #12 / Platform #3. No snapshot candidate or restore consumer is available, so portability is still unproven and sccache remains unjustified. Keep the setup smoke labeled local-only until a hosted Windows run. The earlier 142-commit/70-file branch-delta warning is stale: after Client PR #14 merged, the live local graph has only two dev-only commits and one merge commit on main; the focused diff is the Vapor-GUI lockfile pin and one release-workflow test-discovery line. Re-evaluate this graph before future branch promotion.
- Standalone setup process-start checkpoint (2026-11-30): Client release CI now checks both staged setup binaries before candidate upload. Windows runs the `.exe` from a directory containing only that file with System32-only `PATH`; Ubuntu 22.04 runs the Linux binary from a one-file directory with a clean environment and OS tool paths. These cover loader/help startup only, not signed feed acquisition or install lifecycle. Independent big-picture review kept this work in Client #3 and confirmed it does not pull in Developer-only Git or snapshots. `bash -n` for the Linux step and `git diff --check` pass locally; YAML/PowerShell parsers and hosted runtime evidence are unavailable here. Do not describe either platform check as run until CI reports it.
- Completed: standalone erase-all is available from Vapor Core, Installer CLI, and setup UI even after normal app removal. It previews User Data, registered checkouts, owned workspace metadata, and preserved neighbors; execution refuses if the reviewed path set changes. Normal standalone removal also clears its managed PATH/environment integration while preserving data and source. This source compiled successfully in a Vapor-managed host build; no tests were run in this continuation. The Homepage download page reads the Artifact stable feed for Linux and Windows; this pass adds the setup executable as its primary link.
- Verification/evidence: the Artifact contract defines signed immutable manifests with exact-byte Ed25519 signatures, size/SHA-256, and version URLs. The dedicated signing key now exists at `~/Vapor/keys/`; its private Ed25519 key file is mode `0600`, outside repositories and the VPS. The matching public key is pinned in the Installer verifier (key ID `vapor-release-2026-11-24`, SHA-256 `6560933ce5adeb11362cb01b070d6a5142d430d51de867c79e1c4bb2b9a8dd63`). This continuation confirmed the SSH agent has the approved key loaded, but the client could not resolve the Platform hostname; an earlier sudo inspection also required an interactive terminal. No remote host command ran in this continuation. The user explicitly asked to keep and use the grant; do not revoke or remove its temporary key. `Vapor-Client#3` remains open/BLOCKED, with current release trust-root state already recorded.
- Current local implementation (2026-11-25): shared `vapor_product_layout` owns canonical OS user-data roots, `releases/`, safe active-pointer read/write, release listing, and creator entrypoint resolution. Installer source has bounded HTTPS manifest/signature acquisition, pinned-key verification, safe archive extraction, immutable staging, activation, repair, installed-version selection, normal removal with integration cleanup, and a reviewed full wipe available without an installed App Instance. A setup-only `vapor-setup` GUI target exposes standalone lifecycle without Steam/app-root setup screens. The signed manifest and Artifact/Homepage/release scripts now carry a separate setup executable; the Steam source manifest excludes it. The Vapor and Vapor-CLI workspaces compiled through Vapor-managed Cargo. The Vapor-GUI lockfile refresh was corrected to `cargo update --workspace --offline`, preserving already-locked registry versions while adding three workspace-required entries; the refreshed GUI workspace then compiled through Vapor-managed Cargo, including `vapor-setup`, Installer GUI, Launcher, Studio, IDE, and Vapor GUI. The CLI and GUI workspaces now track their Cargo.lock files so `--locked` builds can reproduce this resolution from checkout. This is compile evidence only; no tests, release archive, clean-machine install, or runtime verification occurred. Platform integration has not been compiled. No Artifact release exists.
- Current local implementation (2026-11-25, continuation): Artifact Server now exposes a stable per-platform `versions.json` index derived from complete immutable release bundles, and the Homepage renders prior stable setup downloads beneath the latest primary download. New signed stable bundles appear in this history without a separate homepage edit. Both changed Platform service workspaces compiled successfully through the Vapor shell using the app-managed toolchain; no tests or runtime checks were run. The website history source is written but not deployed.
- Current local implementation (2026-11-25, continuation): Vapor-Client now has `root stage-standalone`, which copies already-built release outputs into a fresh standalone app root under Vapor User Data, materializes `metadata/toolchain.toml` from the canonical Vapor workspace pin, and copies the Vapor-only manifest, launchers, and tools without deploying into the active app root. The source-built CLI has a narrowly scoped startup path for this operation, so release staging does not require an App Instance deploy. Vapor-managed `root build --release --release-targets` completed at 100% for Linux and Windows; `root stage-standalone --release-targets` staged 24 artifacts; both platform archives then assembled locally (113 MB Linux, 98 MB Windows). Structural archive inspection confirmed the required per-platform runtime, launcher and canonical toolchain metadata, and no Loo-Cast or authored-source payload. No tests, signatures, publication, or Steam deployment occurred.
- Ownership: Vapor-Client builds, stages and packages standalone Vapor. Vapor-Platform-Server owns immutable signed release preparation/publication, Artifact serving and the Homepage latest/history view. Loo-Cast owns its Steam-delivered game payload; it is intentionally absent from the standalone Vapor archives. No Loo-Cast source or Steam install files changed in this tranche.
- Remaining architectural concern from owner: most Vapor CLI startup still requires an installed App Instance. The standalone stage command bypasses that requirement only for its own operation. Treat this as follow-on decoupling work at the command/provider ownership boundaries, not as a permanent exception or a reason to route builds outside Vapor.
- Owner path-resolution clarification (2026-11-25): canonical Output and User Data locations should be inferred by Vapor from the active installation or source checkout/product layout. Standalone release staging now resolves both inside the release provider; the CLI supplies only the source checkout, manifest, and target selection.
- Current continuation (2026-11-25): removed Output and User Data path parameters from standalone release staging and made the provider resolve the canonical User Data root and derive `output/` itself. `vapor root build --host-only` completed successfully through the installed Vapor service and managed toolchain. The source-built CLI then staged the host payload and the full Linux/Windows target matrix (24 artifacts) under `/home/leslieghf/.local/share/vapor/output/standalone/release`; this exercised inferred paths without deploying into Steam. The source-built CLI needed Steam's shipped `libsteam_api.so` on its runtime library path; the standalone archive packages it for Workshop integration.
- Bootstrap automation checkpoint (2026-11-25): `vapor-setup` keeps its GUI behavior when invoked without arguments and now accepts `install [--channel stable]` to use the same signed acquisition/activation path without a window. The Vapor-managed Linux host and Windows release-target builds compiled the updated Vapor-GUI workspace, and the staged Linux binary's `--help` displayed the new command. No tests or live install ran. This makes the setup artifact callable by a future managed runner; it does not yet solve first-run feed seeding or install the Developer toolchain on a runner.
- Signed release candidate evidence (2026-11-25): the local release private key remains mode `0600` under `~/Vapor/keys`, and its public half matches the key pinned in the Installer. The Vapor-managed `0.5.0` Linux and Windows archives were signed into separate immutable bundles. Platform's publisher accepted both and updated both channel pointers in isolated temporary storage; signatures and manifest metadata were checked from the published tree. This verifies local preparation and publisher behavior, not live Artifact publication or clean-machine installation. No production service or Steam App Instance changed.
- Owner release policy (2026-11-25): publish stable releases automatically after the default-branch build, all required checks, and release packaging succeed. Signing uses a protected CI secret; publication uses a restricted SSH identity. Standard GitHub-hosted runners do not require repository self-hosted runner registration. The first signed release must seed the feed before the bootstrap-driven workflow can install Vapor on a fresh runner. Do not move the local private key into repository files or claim CI signing is configured.
- Current repo state: the standalone lifecycle tranche is committed and pushed on `codex/standalone-lifecycle-2026-11-24` across Vapor-Client (`924e9f7`), Vapor (`98455c3`), Vapor-CLI (`47f0f76`), Vapor-GUI (`857602d`), Vapor-Installer (`07d24a3`), Vapor-Steam-Entrypoint (`df62ce2`), Platform Server (`2483f41`), Artifact Server (`17c5e2f`), and Homepage Server (`87e65b7`). The feature branches are pushed; no default branch was changed. No release was uploaded, no deployment was requested, and no server files, Steam depot, or local user data changed.

- Owner version clarification (2026-11-26): pre-alpha keeps compatibility at
  `0.5.0`; standalone product releases carry an inner SemVer as
  `0.5.0-pre-alpha-<inner SemVer>` (initial release `0.5.0-pre-alpha-0.1.0`). The `stable` channel
  is the rolling distribution feed, not a claim that the SemVer has no
  prerelease component. CI allocates rolling patch versions on inner train
  `0.1`. The previously prepared `0.5.0` bundles must be regenerated before
  publication. Local Artifact and Homepage changes now accept the pinned
  pre-alpha form and order history by its inner SemVer; those submodule edits
  remain uncommitted, uncompiled, and undeployed.
- Latest feature-branch additions (2026-11-25): Vapor-GUI `e4cb2ef` adds the headless `vapor-setup install` entrypoint; Vapor-Installer `67984a4` and Platform Server `4b081f0` update the owner docs. Vapor-Client's parent pointer, lifecycle plan, and workstream record are being synchronized on the same feature branch. The new code was included in Vapor-managed Linux/Windows release builds; the default branch, live Artifact storage, and Steam remain untouched.
- CI bootstrap/release checkpoint (2026-11-25): Vapor-Client adds `.github/workflows/vapor-stable-release.yml`. On `main`, the workflow fetches and verifies the signed stable Linux `vapor-setup`, installs Vapor, provisions the managed Rust/Cargo/cross toolchain, creates the canonical `~/Vapor/sources` workspace, clones pinned Client/Platform commits through Vapor's source command, and uses Vapor to build/stage before packaging/signing and publishing through Platform's restricted forced-command receiver. Vapor-Installer adds `toolchain install`; Vapor-GUI adds `install --print-root`; Platform adds publisher install/receive scripts. Artifact exposes stable version history and Homepage renders latest plus prior stable downloads. The Client Linux/Windows release-target compiler build succeeded via Vapor's managed build path; Platform `bash -n` and `git diff --check` passed. No tests ran. Workflow YAML was inspected but not run on a hosted runner. It wraps the runner's Git executable through Vapor; full Git provisioning policy remains queued in Vapor#4. Draft PR creation and issue comments through the GitHub connector returned 403, so the issue update was posted in the signed-in browser; no PRs are open.
- The Installer's role selector and shared Core role model now expose only Player and Developer; Developer is the single all-tooling role. No migration/compatibility parsing for the former local roles was added, matching the pre-alpha design.
- Remaining: merge the pushed feature branches in dependency order; seed the live stable feed with the locally prepared signed Windows/Linux 0.5.0 bundles; provision Platform's restricted publisher receiver and GitHub's protected signer/publisher environment; enable the release workflow on the default branch; then verify live Homepage latest/history links and clean install/update/repair/uninstall. The Installer's published-version history picker remains follow-on work. The release workflow is written but not hosted-run validated. No live Artifact release exists; #3 remains OPEN + BLOCKED. Direct Steam Play and the Steam app folder were untouched.
- Earlier resume action (superseded): merge dependencies, install the restricted receiver, seed the feed, and configure CI credentials. The dependencies and receiver are now deployed, and the GitHub environment is configured; the current gate is publisher SSH authentication, then seed publication and Client workflow integration on `main`.

- Current implementation (2026-11-26, SSH request entry points): Vapor CLI now supports `platform ssh request` using a Vapor User Data Ed25519 identity and Identity confirmation; `/admin/ssh-access` now has a public-key-only request form using that same confirmation and single-use Platform request route. Existing root approval remains separate. Vapor-managed CLI tests passed (25), Platform tests passed (152 + 3 SSH CLI surface tests), and both source workspaces built successfully. A final review found and led to fixes for OpenSSH fingerprint parsing, reuse of a complete default keypair, browser-opener fallback, and Admin cancellation/uncertain submission messaging. No live SSH request/grant, host command, deployment, or release publication occurred in this tranche. `Vapor-Client#3` remains OPEN + BLOCKED pending release publication setup; these entry points do not by themselves seed or publish the stable feed.
- Current continuation (2026-11-26, standalone bootstrap): The repository default-branch workflow still begins by installing the latest signed stable release; it cannot produce the first feed seed by itself. Existing local `0.5.0` signed bundles are explicitly invalid for the chosen version policy. The current installed Steam-launched Vapor binary cannot run the managed release build: with access to Vapor User Data it fails on persisted role `ecosystem-developer` (the current role contract intentionally accepts only Player/Developer), and `vapor client deploy local` ultimately identifies the Steam app root as Vapor Home. No role state, Steam file, or release feed was changed. A source-layout lookup still assumed `Vapor-Client/Vapor`; it was corrected to `sources/Vapor-Client/Vapor` and the direct Vapor-managed debug build compiled, but local deployment then stopped at the missing `Vapor-Home.toml` in the Steam root. This confirms the app-instance dependency is now a concrete obstacle to regenerating the first standalone seed locally.
- Current GitHub state: Client #10 is closed without merge; the release workflow exists on `dev`, while GitHub reports no Actions runs and no published repository releases. Platform's Artifact and Homepage source submodules have local prerelease-history edits and remain uncommitted. No live Artifact release exists. Keep #3 OPEN + BLOCKED. The restricted publisher installation/seed remains gated on a fresh approved host grant; no SSH request or server mutation was made in this continuation.

- Current continuation (2026-11-26, Rust/Cargo path reconciliation): the setup helper provisions Rustup and Cargo beneath `<Vapor User Data>/tools/{rustup,cargo}`, while Core, SDK activation, CLI readiness/discovery, IDE setup, and shared setup scripts previously mixed app-root and flat legacy paths. `VaporUserDataLayout` now owns the canonical `tools/cargo/home`, `tools/rustup/{bin,home}`, `cache/build`, and `output` paths; those consumers now use the same layout. The XDG policy rejects relative overrides to match generated Unix activation. Vapor-home initialization no longer creates toolchain/cache/output directories inside the app instance. A Vapor-managed debug build compiled the changed Core, SDK, Client provider, and CLI workspaces; the local-deploy phase then rejected the Steam directory because it has no `Vapor-Home.toml`, as expected. The managed build cache under Vapor User Data changed; Steam and release artifacts did not. No tests ran. This closes the path mismatch but not the first-release bootstrap cycle or wider installed-app startup dependency.
- Current handoff (2026-11-26, verified in GitHub and the live download page): Vapor-Client PR #10 is closed without merging to `main`; its release workflow is integrated on the persistent `dev` channel. `main` remains the stable/default release channel. The live `/downloads` page still reports no stable Windows or Linux release. Platform's restricted publisher receiver is deployed and healthy, but the Artifact feed is not seeded. The locally signed `0.5.0` bundles do not satisfy `0.5.0-pre-alpha-0.1.0`. The local Rust/Cargo path reconciliation remains uncommitted in the existing dirty `dev` worktree and nested Vapor/Vapor-CLI checkouts; do not treat it as part of PR #10 or as remotely available. Issue #3 received the compile/guard evidence and remains OPEN + BLOCKED.
- Current safe next step: finish a source-level review of the canonical User Data consumers and their legacy migration/repair contract, then compile through Vapor's managed command only if the invocation can resolve a genuine Vapor Home. Do not set `VAPOR_HOME` to the Steam product or create a marker there. The first release must use the selected pre-alpha identity; no feed publication, SSH host change, or credential transfer has occurred in this continuation.

- Latest release pass (2026-11-26): resolved the affected workspace lockfiles through Vapor's managed `resolve-lockfile` command, then `root build --release --release-targets` completed at 100% for Linux and Windows. The rebuilt source CLI staged 24 artifacts under canonical Vapor User Data without deploying to an App Instance. The observed staging defect was a wrong assumption about Cargo's output layout: host artifacts are emitted directly beneath the profile directory; cross-target artifacts use a target-triple directory. The provider now resolves those two cases explicitly.
- Prepared the first signed candidate as `0.5.0-pre-alpha-0.1.0`. Linux and Windows archives and setup binaries were built from that stage; independent verification validated both Ed25519 signatures against the pinned public key and matched signed manifest identities, hashes, sizes, and stable pointers. This remains local output only. Live `/downloads` still shows no release. The GitHub connector denied comment creation, so the evidence was recorded through the signed-in browser on Vapor-Client#3, which remains OPEN + BLOCKED.
- Fresh access check: the `vapor-stable-release` environment lists the expected three secrets and two publisher variables, is restricted to `main`, and exposes only secret names/timestamps in the settings page; no hosted run has validated values. The local release publisher private/public keypair matches, but a no-payload SSH probe was rejected as `Permission denied (publickey)`, so no bundle was sent and the forced receiver did not run. GitHub CLI reauthentication reached a fresh passkey/authenticator/email confirmation screen and was stopped there for the owner. A read-only comparison also showed GitHub `dev` still has the old `0.5.<run>+ci` version generator, while the local dirty workflow uses the chosen `0.5.0-pre-alpha-<inner SemVer>` policy. The local Homepage copy now describes implemented Player/Developer setup instead of calling it planned; Homepage and prerelease-history edits remain local, uncompiled, and undeployed. Steam was not changed.
- Current external gates (2026-11-26): the protected `vapor-stable-release` environment already lists all three expected secrets and both publisher variables, but their values have not been inspected and no hosted run has validated them. The local restricted publisher keypair matches; the no-payload SSH probe was rejected with `Permission denied (publickey)`, so the receiver was not invoked and no bundle was sent. GitHub CLI sign-in reached a fresh owner-only 2FA check. The remote Client `dev` workflow still has the old run-number version generator; the selected pre-alpha workflow and other ongoing changes remain dirty locally across Client and nested Vapor/Platform submodules. Signed `0.5.0-pre-alpha-0.1.0` Linux/Windows candidates are local only. The live `/downloads` page has no published builds and still shows the earlier planned-setup copy; the corrected Homepage source is local, uncompiled, and undeployed.
- Next gating actions: after owner-only GitHub reauthentication, commit and push the coherent local `dev` changes and nested repository revisions. Install the restricted publisher account using the deployed Platform installer and the two public key files, then confirm the no-payload SSH probe succeeds before sending a bundle. Seed Artifact with the signed `0.5.0-pre-alpha-0.1.0` pair, integrate the release workflow onto `main`, and run it there. Verify the live latest/history page and clean-machine install/update/repair/uninstall. Keep wider removal of installed-App-Instance requirements and Steam-folder parity outside this release bracket unless a concrete release failure proves they block it; Steam payloads have not been changed.

- Publisher access follow-up (2026-11-26): read-only SSH reached the VPS as `leslieghf`. The publisher account is absent and the live Artifact release manifest count is zero. The two public bootstrap files are present under `/tmp/vapor-release-publisher-bootstrap/` and parse correctly; their public publisher-key fingerprint matches the expected key. The approved non-interactive attempt to invoke `/opt/vapor-platform-server/deploy/scripts/install-vapor-release-publisher.sh` stopped with `sudo: interactive authentication is required` before the script ran; no host state changed. The operator SSH page also requires a separate operator sign-in, so no grant was created or approved. The owner action is to run that deployed installer with `sudo` and the two staged public-key paths, then tell me when it finishes so the seed can be published through the restricted account.
- Current GitHub truth (2026-11-26): the connected GitHub API confirms Client PR #10 is closed without merging, `dev` has the old run-number version workflow, and `main` has no `vapor-stable-release.yml`. The updated pre-alpha workflow/version script remain local and uncommitted; GitHub CLI auth is invalid in this shell. The signed `0.5.0-pre-alpha-0.1.0` bundles are present locally, with build outputs newer than the latest runtime-source edits. The current Platform publisher accepted both bundles in a temporary local store, verified and wrote their stable pointers, and the temporary store was removed. The live feed and download page remain unchanged; Steam was not touched.
- This continuation's validation: `git diff --check` passed across the Client, Platform, Artifact, and Homepage worktrees; `bash -n` passed for the release/version and publisher scripts; the version allocator reports `0.5.0-pre-alpha-0.1.1` after the seed. No Cargo/build/test command or live publication was run in this continuation.
- Issue sync (2026-11-26): the default-branch prerequisite findings, isolated publisher proof, and exact interactive-sudo gate were posted and visibly verified on Vapor-Client#3. The issue remains OPEN + BLOCKED; no PR was reopened or merged.
- Promotion boundary (2026-11-26): GitHub compares `dev` as 53 commits ahead of `main` and zero behind; the delta spans 59 paths, including queued Alpha, Mad Max, and single-home workstream material. Committed `dev` has the standalone manifest/archive packager and source revision helper, but its tracked release workflow still uses the old run-number version. The chosen pre-alpha workflow changes are dirty and `release/pre-alpha-version.sh` is untracked. `main` lacks the standalone bootstrap files and source revision helper entirely. A blanket `dev` → `main` promotion would include unrelated queued scope and still omit the uncommitted version fix; no PR or branch mutation was made. Selective promotion needs a clean authored change boundary, while first publication is independently gated on installing the VPS publisher account with interactive sudo.

- Release automation continuation (2026-11-26): added `release/pre-alpha-version.sh` on GitHub `dev` (commit `e5d707c`) to allocate `0.5.0-pre-alpha-<inner SemVer>` and advance only the inner patch. Updated the `dev` workflow (commit `3547b29`) to validate that policy, seed the next patch from the signed stable manifest, select the cloned Client checkout with `VAPOR_WORKSPACE`, and continue using Vapor-managed toolchain/build/stage/package commands. A follow-up commit (`f8d1d4d`) moves the version-format check before writing it to `GITHUB_ENV`. Local CLI checks cover the initial version, patch rollover (`0.1.9` → `0.1.10`), and invalid compatibility-version rejection. No hosted Actions run or build was performed.
- Current integration boundary: the GitHub compare now reports `dev` 56 commits ahead of `main`, zero behind, with 59 changed paths, including queued Alpha, Mad Max, and single-home work. `main` still lacks the standalone release workflow and its source/build/package prerequisites. No broad branch promotion was made. The workflow is limited to `main` pushes/manual runs and the protected environment only permits `main`, so these `dev` commits cannot publish a release yet. The feed remains unseeded; the VPS restricted-publisher installer remains staged but requires interactive `sudo` before any host change.
- Owner action remains: run `/opt/vapor-platform-server/deploy/scripts/install-vapor-release-publisher.sh` with `sudo` and the two staged public-key files in `/tmp/vapor-release-publisher-bootstrap/`. Then verify the restricted SSH identity and seed the already signed `0.5.0-pre-alpha-0.1.0` Linux/Windows bundles. Afterward, assemble a focused path from `dev` to `main` that carries the standalone dependencies without unrelated queued scope, then run the hosted workflow and clean-machine install lifecycle. Keep #3 OPEN + BLOCKED until live download/install/update/repair/uninstall behavior is confirmed.
- Release-history integration (2026-11-26): Artifact `dev` now contains SemVer-aware ordering for `0.5.0-pre-alpha-<inner SemVer>` plus the final pinned `0.5.0` (`f51c26b`); Homepage `dev` now presents Developer setup as implemented and accepts the pinned pre-alpha history format (`ba3ac2c`). Platform `dev` documents the pinned release/channel contract (`88d55de`, `5cdf848`) and now pins both service commits (`f40b4ac`). These are remote `dev` changes only: no service deployment, feed seed, hosted release workflow run, or clean-machine install has happened. The existing Platform checkout still has its older gitlinks and dirty source/doc work; Client still has its pre-existing dirty lifecycle/release work. Neither checkout was overwritten or cleaned.
- Homepage history guard follow-up (2026-11-26): committed `3b54cf164806d845c61d58ac774298d225d33d8d` on Homepage `dev`. Its visible-history filter now accepts strict stable SemVer and only the pinned `0.5.0-pre-alpha-<inner SemVer>` form, matching Artifact's contract. The existing Vapor-Client#3 compatibility comment was edited in place to include the commit. This remains undeployed and unbuilt; the feed is still empty.
- Focused promotion handoff (2026-11-26): GitHub comparison confirms Artifact and Homepage `dev` are each exactly two release-related commits ahead of `main`; Platform is 17 commits ahead and Client 56, so neither broader branch is suitable for wholesale promotion. Opened and marked ready-for-review Artifact PR #2 and Homepage PR #2, with no CI checks present and no local build/tests run. Neither was merged or deployed. Vapor-Client#3's existing compatibility comment now links both PRs; #3 remains OPEN + BLOCKED.
- Live download-page check (2026-11-26): `/downloads` still reports no stable Windows or Linux release and displays the old planned-setup wording. This confirms the two ready-for-review PRs have not reached the live service; no publication or deployment occurred.
- Client branch consolidation recheck (2026-11-26): GitHub PR #10 is CLOSED without merge and its feature branch has been deleted; its standalone release implementation history is integrated into persistent `dev`. Remote comparisons still show Client `dev` 56 commits and Platform `dev` 17 commits ahead of `main`, so those broad refs are not safe promotion branches. Vapor-Client#3 now records this correction and links the two narrow service promotion PRs.
- Release-history promotion (2026-11-26): Artifact PR #2 merged into `main` as `78183eb985143d6c31864e9a0725b1fc3b107fad`; Homepage PR #2 merged into `main` as `f6d9019349952656d197cd469afe69b3acd81cef`. GitHub showed zero checks and no review on either PR; no build or tests ran. Platform `main` still pins the prior service commits. A focused two-gitlink commit `c07bd2e9732e7bee9513c846fa7e7a758fae5767` is prepared on `codex/release-history-pins-2026-11-26`, but no PR was opened because Platform CI still invokes raw Cargo, contrary to the owner's Vapor-only toolchain direction.
- Post-merge live-page check (2026-11-26): `/downloads` still reports no stable Linux or Windows release and retains the old planned-setup copy. The Artifact and Homepage `main` merges are not live because Platform `main` still pins the previous submodule commits; its deploy workflow also runs the raw-Cargo CI recipe.
- Installed-app bootstrap reproduction (2026-11-26): the Steam-installed `vapor root build --host-only` fails before dispatch because its bundled CLI rejects the persisted `developer` role (`expected player, composer, content-developer, ecosystem-developer`). The current source-built CLI launches but correctly refuses its raw build-output layout as an uninstalled Vapor application. The packaged standalone stage launches and its help works, but `root build` stops at the missing `Vapor-Home.toml` marker. No role state or app files were changed. This confirms that the current release tool cannot compile Platform promotion work or install itself without first having a valid standalone App Instance; the first seed remains gated on the VPS publisher account installer requiring interactive `sudo`.
- CI/toolchain continuation (2026-11-26): Platform's old CI directly installed Rust with `dtolnay/rust-toolchain`, ran `cargo build` for the node-agent bundle, and called raw `cargo test` for the root plus seven service workspaces. Added a Vapor SDK `build-release` operation, Vapor-managed full-SHA fetch for `source clone --revision`, and a temporary Client release-workflow credential helper scoped to `https://github.com/GHF-Studios/*`. Reworked Platform Linux and Windows CI to verify/install the signed Vapor bootstrap, clone its exact source revision under `~/Vapor/sources`, use Vapor SDK for Cargo operations, and keep node-agent package output under inferred Vapor User Data. These edits remain local and uncompiled/unhosted; `git diff --check` and `bash -n` passed, but no tests or build ran. The initial stable feed/publisher bootstrap remains the prerequisite for hosted CI to install Vapor; Platform still needs an optional read token if its cross-repository submodules are private.
- Bootstrap/CI contract correction (2026-11-26): inspection of Client `dev`'s committed `source_workspace.rs` showed that `source clone` first cloned directly into the destination, then cloned into a staging directory and attempted to rename over that destination. The local source change removes the duplicate first clone and fetches a pinned SHA before detached checkout; this is needed for exact-revision acquisition to work. Client's release workflow now sends its scoped read token to the private Platform commit API request as well as Git credential helper calls. SDK `check`, `build`, `build-release`, and `test` now preserve authored lockfiles with Cargo `--locked`, retaining the previous Platform test recipe's lockfile guarantee while keeping Cargo routed through Vapor. Embedded Linux/Windows Python and Linux helper syntax parsing, `bash -n`, and `git diff --check` passed. No Rust build, tests, Actions run, publication, or VPS mutation occurred.
- Remaining bootstrap sequence risk: Platform CI now requires `sdk build-release`, which was added in this local continuation and is not in the previously signed seed unless that candidate is regenerated from these SDK sources. Before enabling this Platform CI on `main`, publish a seed that contains both the corrected source-clone implementation and the SDK operation; otherwise the bootstrap dependency cannot run the new workflow. The present checkout has no active standalone Vapor App Instance, so I did not substitute the Steam App Instance or raw Cargo.
- Live-state recheck (2026-11-26, 11:53 CET): the public download page still has no stable Windows/Linux release and still describes Player/Developer setup as planned. The local `0.5.0-pre-alpha-0.1.0` Linux/Windows manifests both verify with the pinned release public key, and both setup files match signed size/SHA-256; they were built before today's later Client/SDK edits, so they are valid older artifacts, not a current release candidate. Live Client `dev` is `f8d1d4d4f9c40888c4144d02060c12af8a0bfbcb`; Platform `dev` is `5cdf848c62f1144b36356109380e154ab71e0f99`; the local checkouts remain three commits behind each with dirty authored work preserved. A focused GitHub contents update was rejected 403 (`Resource not accessible by integration`); local `gh` authentication is invalid. The staged-clone fix remains local/unpushed, no build or publication ran, and no Steam or server state changed.
- Source-clone checkpoint (2026-11-26): the focused pinned-clone correction was committed directly to Client `dev` from the logged-in GitHub browser as `ae54e835dab85a7c7d226587c49dbf5cbe9fed65`; the exact uploaded blob matched the local authored file. It has not been compiled or hosted-validated. The Client checkout remains dirty and its local remote-tracking ref is stale, so do not infer the current remote tip from `git status`. GitHub contents/comment connector writes returned 403; browser UI successfully updated Client #3 and added a source-provider finding to Vapor #4. Fresh source inspection confirmed `source_workspace.rs` launches `git` directly while Vapor-CLI's `git_provider` separately resolves `VAPOR_GIT`, linked state, PATH, or common locations. The release workflow calls this helper for pinned Client and Platform checkouts, so provider execution remains a real CI blocker. Whether Vapor should provision the Git executable itself versus keep it as a linked/host provider remains unresolved; no build/tests ran and no Git, Steam, or server state was changed during this inspection.
- Git-provider work state (2026-11-26, 13:10 CET): Vapor#4 is now ACTIVE (replacing QUEUED) because its provider-policy/ownership work blocks the standalone CI source path. Its comment records the confirmed mismatch and keeps Git provisioning versus linked/host-provider policy unresolved. The only discovered `vapor`/`vapor-installer` executables resolve into the Steam Loo Cast install (`VAPOR_HOME` also points there), while canonical `~/.local/share/vapor` has no installed executable; no Vapor command was run, so no build/test or source operation bypassed Vapor. The next useful step is to trace the shared provider API and source-helper call graph, then settle a minimal ownership-preserving interface before editing; the signed release must be rebuilt only after those source changes and the missing independent Vapor tool home are addressed.

- Provider-boundary implementation (2026-11-26): Vapor-CLI now exposes `provider git run -- ARG...`, resolving the same configured Git provider as `provider git status/link/clear` and preserving child stdio/exit status. The Installer's pinned source clone, fetch, checkout, submodule update, and source-status paths now invoke that Vapor CLI from the installed Vapor Home instead of spawning `git` directly; argument handling preserves non-Unicode paths. This closes the discovered direct-provider bypass in the CI source-checkout helper while keeping Git as an explicitly linked/discovered external provider. `git diff --check` is the only validation run; no tests or build ran because this machine has no independent installed Vapor Home and the Steam installation is not an acceptable build route. Vapor#4 remains ACTIVE for the still-open question of whether Git itself should be provisioned or remain an external provider. No release, feed, server, or Steam state changed.
- Release workflow provider follow-up (2026-11-26): removed the workflow's direct `git config` calls. Temporary private-submodule credentials now use process-local `GIT_CONFIG_COUNT` variables, avoiding a dependency on the newly added `provider git run` command in the older local bootstrap candidate; source operations in the current Client source helper still go through the installed Vapor provider. A static search found no direct Git/config or Cargo/Rust commands in the release workflow, and `git diff --check` passed. The local source/workflow changes remain dirty and uncompiled. The live `/downloads` page still has no Linux/Windows release and still shows planned-setup copy; no service deploy, feed publish, Steam change, or runtime action occurred. Client `dev` remains three commits behind its remote-tracking ref, and no independent Vapor Home is installed, so the next build must not use the Steam app binary or raw Cargo.
- Standalone staging and Developer bootstrap recheck (2026-11-26): Vapor's `root stage-standalone` omitted the required `Vapor-Home.toml`, making the staged home unrecognizable; the staging owner now copies the canonical marker from `release/Vapor-Home.toml`. The Installer CLI now exposes `role status|promote|demote` over Vapor Core's existing role API, and the release workflow promotes the clean install to Developer before building. A Vapor-managed host and Windows development build completed; the staged home now recognizes its role and toolchain. Release-profile builds are intentionally restricted to the designated GitHub Actions distribution job, so final Windows release linkage must be verified there. Import-table inspection still shows `libunwind.dll` in `vapor-setup.exe`: this target's llvm-mingw path selects the shared unwind runtime, and a target `-static` flag experiment did not remove the import. Keep the DLL packaging requirement until a tested Vapor-owned link policy removes it. No Steam deploy or new stable publish occurred in this checkpoint.

- Windows setup single-file follow-up (2026-11-26): the signed release exposes `vapor-setup.exe` by itself, but the full app archive separately carries `libunwind.dll`; PE inspection proved the old setup binary imported it. Added a Vapor-GUI target-specific `-C target-feature=+crt-static` policy and documented the bootstrap contract. A Vapor-managed Windows development build completed successfully; `llvm-mingw` import inspection shows the new setup executable no longer imports `libunwind.dll` (Windows/UCRT system DLL imports remain). This is compile/link evidence only; Windows runtime behavior and optimized release output remain unverified. Keep `libunwind.dll` in the full app archive for other binaries until their imports are separately proven. The restricted publisher probe now authenticates and returns the receiver's expected `publish linux-x86_64 or publish windows-x86_64` usage; no payload was sent. No release was published and Steam was untouched.
- Distribution-job gate follow-up (2026-11-26): a local attempt to validate the optimized Windows/Linux release build was rejected before building, as intended. Vapor's release provider requires `CI=true`, `GITHUB_ACTIONS=true`, and the explicit `VAPOR_DISTRIBUTION_JOB=steam-release-v1` marker; GitHub supplies the first two, but the committed standalone workflow omitted the third. The local managed build invocation now supplies that documented marker alongside the one-shot `VAPOR_WORKSPACE` selection. This does not bypass Vapor's guard. `git diff --check` passes; the hosted job remains unrun. At this checkpoint no first-run bootstrap was published; see the later live-feed recheck below.
- Live-release recheck (2026-11-26): the live downloads page now lists `0.5.0-pre-alpha-0.1.1` for both Windows and Linux, superseding earlier empty-feed reports. Its Windows setup metadata is 41,998,336 bytes with SHA-256 `0297fe0578c0b71aa949a4bb18e1aafacdbb82300869e7b9aa373f95708c92b2`, exactly matching the local signed `0.1.0` seed candidate; Vapor-managed LLVM PE inspection of that exact file confirms it imports `libunwind.dll`. The live download timed out, so the remote bytes/signature were not separately fetched. The local `+crt-static` development output has no such import, but the release-profile guard prevents local optimized verification. GitHub's main Actions page currently lists no workflows; release workflow and marker correction remain local/dev-only. Client #3's current-truth body now reflects the live feed and the likely still-broken Windows bootstrap. Player/Developer setup copy on the live page remains stale. No Steam files or content changed.


- Standalone install/repair proof (2026-11-26): ran the locally staged Linux `vapor-setup install --channel stable --print-root` against the live signed feed. It installed `0.5.0-pre-alpha-0.1.1` into `~/.local/share/vapor/apps/vapor/releases/`, wrote the active pointer and both app/home markers, and did not target the Steam app. Then the installed, standalone `vapor-installer app repair` re-downloaded, verified, and reactivated the same release successfully. This proves Linux download, signature verification, extraction, install, activation, and repair for the current live release; update-to-newer-version remains unproven. The installed CLI is the older `0.1.1` build and does not expose the newer `role status` command; that is version lag, not a failure of setup. The Windows published setup still imports `libunwind.dll`, while the current staged Windows release predates the GUI static-link config; no corrected optimized Windows release has been built or published. Root workflow integration and promotion to `main` remain outstanding.
- Normal uninstall/reinstall proof (2026-11-26): the installed `vapor-installer app uninstall --confirm` removed the release pointer/program version and shell integration while preserving `~/Vapor/sources` and Vapor User Data `output`; the signed Setup reinstalled and reactivated the same release. It reported one preserved `apps/vapor/staging` entry. Inspection shows that directory is empty and created by the standalone install transaction. The local Installer now preflights it as a real directory and removes it only when empty; managed compilation passed. The user-data full-erasure action was not run.
- Managed-build bootstrap check (2026-11-26): `vapor-installer toolchain install` through the installed standalone release reported the managed Rust/Cargo and cross-toolchain ready. An initial SDK build inherited `VAPOR_HOME` pointing at the Steam app and was rejected as non-Developer. The subsequent diagnosis found that role state was incorrectly resolved under each release while toolchains use canonical Vapor User Data; see the canonical state correction below. No role-state edit or raw Cargo/Rust command was used. The managed-build path from a CLI binary launched directly out of its build cache remains unverified.
- Canonical state ownership correction (2026-11-26): `VaporInstallation::state_root()` now resolves to `<Vapor User Data>/state`, matching the existing toolchain/cache/output ownership. The first state access migrates legacy `<App Instance>/data/state`, merging only safe regular files and retaining the old tree if conflicts or unsafe paths are found. Standalone activation migrates state from the previous release before switching versions; normal uninstall preserves/migrates state before removing release files. Role and source-state readers share this migration path. Core, Installer, and CLI were rebuilt through Vapor-managed SDK; read-only `role status` reported `Developer` from canonical `~/.local/share/vapor/state/role.toml`. A disposable `/tmp` legacy-state smoke confirmed schema-1 Developer state migrates to canonical User Data and the old tree is removed after success. No real role data, Steam files, release feed, or server state changed. No Rust tests or optimized release build ran. Full signed distribution workflow and live cross-version migration remain outstanding.

- Scope fold (2026-11-27): the owner explicitly folded active Vapor#4, “Provision Vapor-managed Git for blank-machine source bootstrap,” into this foreground standalone-runtime workstream. This stream now owns the managed Git build and acquisition path, Developer setup provisioning, signed Git payload references, and blank-machine source bootstrap. Existing `Vapor/**` and `Vapor-CLI/**` path claims cover the implementation; added documentation claim: `docs/superpowers/plans/2026-11-26-vapor-managed-git-distribution.md`.
- Managed Git checkpoint (2026-11-27): Vapor Core and Vapor-CLI compiled with Vapor-managed Cargo. Their `sdk git build` now produced a static x86_64-linux-musl Git 2.56.1 candidate with pinned Make, zlib, OpenSSL, and curl sources; the candidate reused its validated cache and passed provider-mediated version, checkout-read, and HTTPS tag-resolution checks. It remains in build cache with `distribution_eligible=false`. Commits pushed to persistent `dev`: Vapor `fb62548`, Vapor-CLI `1651db7`, Client `657f03c`; all three trees were clean and synchronized at the checkpoint. Issue #4 received the current evidence and remains ACTIVE.
- Remaining managed Git work: the Linux bundle now includes its exact Core builder source and recipe-source digests in the cache identity, but full invocation/toolchain evidence, binary-to-component mapping, and legal review remain open. Next complete Windows MinGit source/notice review, extend signed release/Artifact assets, add Developer install/repair while preserving Player setup, and prove blank-machine bootstrap through Vapor. No tests ran, no Git provider was activated or published, and Steam was untouched.
- Linux source-bundle continuation (2026-11-27): the Core builder now keeps bundle generation in a dedicated source-bundle module, packaging five exact source archives, twelve extracted license/notice files, `THIRD_PARTY_NOTICES.txt`, and a digest-bearing `components.json`. Recipe `2026-11-27.16` produced bundle SHA-256 `cdcc76fff04c2113e9103cf21226291347f54182a3e83857ceb79270b18a72d5` (68,884,480 bytes); independent inspection validated 41 safe members and every embedded source/notice digest. Repeat `sdk git build` reused cache key `9e2aa0b0c43ed5bc0a35f8468f345c820bbc702e0cbccde409195eeb1cd630fc`. License mapping/review is expressly incomplete; candidate remains in build cache and ineligible for release. Vapor SDK build passed; no tests, install, publication, or Steam change.
- Linux recipe-source cache identity (2026-11-27): the schema-2 bundle includes the exact Vapor Core builder and bundle-generator source files with byte counts and SHA-256 digests; the source digests also participate in cache-key derivation and schema-5 marker validation. Vapor-managed Core/CLI compilation passed. `sdk git build` produced Git 2.56.1 under cache key `412d5b73951ed310fcaef16cad2d08a1b9a1d4e4dcad472463fb22ab6b10c711`; its 68,956,160-byte bundle hash is `db4b69e8ebb1f27ce5178385fc80ec51611a705d88e314a785b47656c59caeed`. Independent inspection verified 46 safe members, all five source archives, twelve notice digests, and both recipe-source digests. Repeat build reused the cache. The bundle remains cache-only and `distribution_eligible=false`; full toolchain/invocation evidence, binary-to-component mapping, legal review, Windows inventory, signed release references, Developer provisioning, and blank-machine bootstrap remain open. No tests, install, publication, or Steam change.

- Explicit bootstrap-provider transition (2026-11-27): the standalone release workflow now sets `VAPOR_GIT` to the runner Git executable only for the two pinned `vapor-installer source clone` operations. Those clone operations and their fetch/checkout/submodule work still execute through Vapor's `provider git run` boundary; the workflow does not invoke Git directly, and it unsets the override before build/stage/package steps. This is an explicit bootstrap provider selection for the signed setup version that predates Git provisioning, not proof that managed Git is installed or available on a blank machine. Static inspection and `git diff --check` passed; no hosted workflow run or release occurred. The current standalone release's provider command interface was verified. The Linux cache candidate occupies about 60 MiB of allocated data despite 226 command/file paths because the command aliases preserve hard links; packaging must preserve the path/argv0 dispatch contract. Managed Git payload activation, Developer provisioning, signed Git assets, Windows closure, and blank-machine proof remain open.
- Linux payload attribution checkpoint (2026-11-27): the source bundle now records every staged payload path, kind, size, digest, mode, Git source attribution, and deterministic hardlink target. The installed self-deploy completed through Vapor-managed build/deploy; `sdk git build` produced cache key `5f920eee07c63a6c9876f69a648a49db7a2179ce8e59cc3240c83fe3b6aba4c4`, bundle size 69,048,320 bytes, SHA-256 `fc6af53d894803472582d2f2c5e11392cf9024be4f602078c3a3d872729108db`. Independent inspection found 226 mapped installed paths (163 ELF images, 155 hardlink aliases) and no missing component attribution; an unchanged rerun reused cache. The inventory explicitly leaves per-ELF static-library contribution and all redistribution review open. Candidate remains cache-only and `distribution_eligible=false`; no tests, provider installation, publication, or Steam change.

- Shared Developer Git provisioning checkpoint (2026-11-27): Vapor Core now owns the pinned signed-release verifier used by the standalone Installer too. Core verifies the stable manifest and bounded Git artifact, extracts regular files/directories plus contained hard links into same-volume staging, health-checks Git, and transactionally activates it under canonical Vapor User Data `tools/git`. A working explicit provider is preserved; a broken explicit link fails clearly. Developer role reconciliation and Installer `dev-env install` share this Git acquisition path; their broader tool provisioning is still split. Player setup remains Git-free, and Developer teardown removes only the managed Git payload. Core and Installer release builds passed through the installed Vapor SDK after matching the extractor to the Linux archive's hardlink aliases. No tests or runtime installation ran. The Linux candidate remains `distribution_eligible=false`, Windows MinGit source/component/notices review is incomplete, and no Git payload was activated, signed into a release, or published.

- Integration checkpoint (2026-11-26): the standalone release workflow, archive marker, pinned-source clone path, and provider-routed source status are merged and pushed to `Vapor-Client/dev` (`99931c8`). Nested Vapor, CLI, GUI, Installer, Steam Entrypoint, and Studio pointers target their reconciled `dev` commits. The restored local edits consolidate canonical User Data ownership and managed toolchain setup; they are being committed separately. No Cargo build/test or hosted release run was performed in this cleanup pass. The live feed, Windows setup dependency, `main`, Artifact publication, and player-facing downloads remain unchanged.
- Linux archive packaging checkpoint (2026-11-27): the Vapor-managed Git recipe now emits deterministic gzip PAX runtime and corresponding-source archives from the validated cache tree. Tar/gzip versions participate in cache identity; timestamps and ownership are normalized, PAX atime/ctime metadata is removed, and Git's hardlink aliases are retained. Core/CLI compilation and `diff --check` passed through Vapor. Final candidate key `57dd2420c7c55e3ade61b69b32941c7bc548d4ef98010b022209be13582296d5`; runtime archive 25,409,496 bytes, SHA-256 `4f2dac08c10d5cb9cadbaed336772270367f684985cf756170a1c828d357522d`; source archive 68,679,466 bytes, SHA-256 `3b6b9d588d934bcb9711bf868d9b5eb3bb6319273e7bea199e5d96ea133dc0b5`. Independent archive inspection found 155 hardlinks, safe member paths, exact payload inventory coverage for 226 records, and compiler-invocation evidence for all 163 ELF images across 9 invocations. The source bundle has five pinned archives, 12 extracted notice files, and four recipe files; it explicitly states actual static archive-member inclusion and legal redistribution review are unresolved. A bounded attempt to add per-binary linker maps failed during Git configure because Vapor-managed Zig rejects `-Wl,-Map=...` as an unsupported linker argument; the map path was fully removed, and the previously validated recipe/cache key was restored. An unchanged build reused the validated cache and reports `distribution_eligible=false`. No tests, Git provider installation, release, or Steam change. Windows MinGit inventory, complete legal/component review, Developer install/repair, signed-asset wiring, and clean-machine bootstrap remain open. Issue #4 received the evidence update and candidate correction on the signed-in browser; its connected integration returned 403, but the issue remains ACTIVE.

- Release-source pin correction (2026-11-27): the Client workflow previously resolved Platform `main` during each run, allowing a mutable branch to change release preparation between identical Client commits. GitHub's current Platform comparison identifies deployed `main` as `5ad1adae67f9a3b527f03ab8f9737474e7e9fc9d`; the workflow now pins and validates that exact commit before Vapor clones it. Updating the release-preparation implementation now requires an explicit Client workflow change. Static inspection only; no hosted workflow run occurred.
- Hosted bootstrap diagnosis (2026-11-27): Client run #8 (`46030257466`) failed before Git started because the published Windows bootstrap still resolves installed Vapor binaries from the Rust compiler host target (`x86_64-pc-windows-msvc`), while the package only ships the runtime target (`x86_64-pc-windows-gnullvm`). Client `dev` commit `4fdf5a4` corrects installed-binary path selection, but cannot affect the already-published bootstrap used by CI. Workflow commit `fc36af4` bridged that one-version cycle by acquiring exact Client and Platform revisions through `vapor provider git run` into temporary paths under `~/Vapor/sources`; run #9 reached this command and stopped at Vapor's Developer-role guard before Git started. Workflow commit `25e6385` adds a Developer promotion call and temporarily selects runner Git as Vapor's explicit provider for source operations. This is a transitional seed attempt, not the final managed-Git path; the invocations remain behind Vapor, but their executable is runner-provided rather than installed under Vapor User Data. Run #10 (`46033950175`) verified the signed bootstrap and completed Vapor-managed toolchain setup, then failed before Git because the published 0.1.1 Windows `vapor-installer` reports `unknown command 'role'`. The new role command exists in current source but not the bootstrap in use. No hosted run has proved the provider seed, and no source checkout, build, candidate artifact, signing, or publication occurred. Vapor#4's Linux and Windows Git bundles remain unavailable for distribution pending their component/source/legal gates; managed Git publication and a compatible bootstrap handoff are prerequisites. Release remains OPEN + BLOCKED.

- Windows hosted bootstrap failure follow-up (2026-11-27): run `46062276272` verified and extracted the temporary role bundle, completed the signed 0.1.1 Developer setup, then failed in Developer promotion with `certutil` exit `0x80070020` (sharing violation). The error lacked the artifact path; the only managed-artifact hash helper spawned `certutil`/`sha256sum`. Replaced it with streaming `ring` SHA-256 in Vapor Core so verification stays in-process and file-access errors identify their path. Vapor commit `dc5a20d` was built for `x86_64-pc-windows-gnullvm` through `vapor root build` in the dev profile and pushed to Vapor `dev`; no tests ran. The public role-bootstrap asset is still the old build and the Client workflow still pins its old digest; rebuild/re-pin it before rerunning CI. Release remains OPEN + BLOCKED.

- Temporary role-bootstrap refresh (2026-11-27): rebuilt `vapor-installer.exe` from source revision `1a57a19f0754373db0c04a4826445e5c84fc5c86` through Vapor-managed `vapor root build --target x86_64-pc-windows-gnullvm` in the dev profile. The updated binary SHA-256 is `b1ec507424f70f9dd31d4845a3196a7df8f5dcabdf6bf3d79d4ade25f56556e6` (42,735,616 bytes); its managed `libunwind.dll` remains 204,288 bytes with SHA-256 `8d9f60801f50c0a6cb7beb7fd2e121f98bf39ebe40e6c7e07a8a39fccb817c03`. Published the exact four-file internal bundle as pre-release `temp-vapor-role-bootstrap-1a57a19f` (9,950,063 bytes, SHA-256 `1340a158918e13ba413e9ff7f0abc75cad3c15e5f28d2a99357a931d20ba543f`); GitHub reports the same uploaded digest. The Client workflow, successful-stable cleanup, and date-expiry cleanup now pin or retire only these two exact temporary tags (the new bundle and its old fallback). The old bundle remains until the replacement completes hosted CI. The schedule is still inactive until the workflow reaches default branch `main`; no run has used the refreshed bundle yet. Release remains OPEN + BLOCKED.

- Deferred Vapor CLI follow-up (2026-11-28): the `vapor root build --target x86_64-pc-windows-gnullvm` invocation needed for the temporary role-bootstrap binaries also built unrelated root applications; the completed build log includes `vapor-gui`, `vapor-installer`, and `vapor-entrypoint`. This adds avoidable time when a bootstrap consumes only a subset of root outputs. Later, inspect the root-build command contract and add a Vapor-owned focused selection/recipe if it is not already available. Explicitly deferred by the owner; no root-build behavior changed in this pass.

- Rustup failure diagnostics (2026-11-28): hosted run `46089232667` reached Vapor-managed Developer setup but `rustup-init.exe` exited 1 without its output in the workflow log. Vapor Core now captures at most 8 KiB of that process's stdout/stderr for nonzero-exit errors while retaining the existing live `OperationContext` forwarding; this is diagnostic instrumentation, not a presumed Rustup fix. Vapor-managed `root build --target x86_64-pc-windows-gnullvm` completed successfully, including the CLI, Installer and other root applications. The new development-profile CLI and Installer outputs are 87,237,120 bytes (`4883c1a1c0e6c33d67dd7f56752130b5fc30615eb31fb406b45f7f4c8ff2f993`) and 42,917,888 bytes (`571a48be82a68c6f6b67ce34993cb006dd0552dec96cf66727a46e1f877a0dbc`); they use the existing managed `libunwind.dll` (204,288 bytes, SHA-256 `8d9f60801f50c0a6cb7beb7fd2e121f98bf39ebe40e6c7e07a8a39fccb817c03`). Vapor commit `3af3935` is pushed to `dev`. The binaries have not run on Windows and hosted CI has not yet exercised this diagnostic build.

- Hosted bootstrap diagnosis follow-up (2026-11-28, run #30): run `46090820916` used the previously pinned `temp-vapor-role-cli-bootstrap-e258dbc7` bundle, so it repeated the `rustup-init.exe` exit-1 failure without the new captured output. The diagnostic bundle `temp-vapor-role-cli-bootstrap-b197e429` is published and independently digest-checked; the Client workflow now pins its exact archive and binary digests, and both stable-retirement and date-expiry lists include the tag. The next hosted run is the first that can expose Rustup output. No Rustup cause is established yet; issue #3 remains OPEN + BLOCKED.

- Rustup bootstrap filename root-cause fix (2026-11-28, run #31): Client run `46091802315` exposed Rustup stderr: `unknown proxy name: .rustup-init-…staging`. Vapor had invoked `rustup-init.exe` from a temporary filename, so Rustup interpreted argv[0] as an unsupported proxy command. Core now stages the executable in a unique private directory under its canonical `rustup-init.exe` basename and removes that directory afterward. Vapor commit `3e9b8f860b49a3abe6e2d66653c6d8983893b847` is pushed to `dev`; the Vapor-managed Windows gnullvm cross-build completed successfully. Built CLI/Installer outputs are 87,235,584 bytes (SHA-256 `da3ca594728f4272d8be9acee76a9275d7976d0daf0996b6c0ea71fc73bca014`) and 42,919,936 bytes (SHA-256 `348aacbd7ff9a1771d43f30e4a3939eb5c99dce84ba53469677db0330152adfc`); `libunwind.dll` is 204,288 bytes and unchanged. Published temporary, non-latest pre-release `temp-vapor-role-cli-bootstrap-b1b56c2` from Client `b1b56c2` plus Vapor `3e9b8f8`; uploaded archive is 28,287,848 bytes with GitHub digest `626644de47353f432426097ebbd86a7a4fee4dc028e75f5e3d0287da02e9ba4a`. The workflow now pins these exact archive and payload digests, and both cleanup lists include the tag. The next hosted run is the first to exercise the fix. No tests ran; Windows runtime behavior remains unconfirmed and issue #3 remains OPEN + BLOCKED.

- Hosted bootstrap follow-up (2026-11-28, run #32): run `46093549267` verified and installed the signed stable bundle and App Instance, confirming the Rustup filename fix passes that boundary. Developer setup then rejected the pinned temporary bundle because its manifest records Vapor revision `3e9b8f8` as Git's abbreviated object ID, while the workflow compared it to the full pinned commit `3e9b8f860b49a3abe6e2d66653c6d8983893b847`. The archive and every payload remain independently pinned by exact size/SHA-256. Client workflow validation now accepts only a 7–40 character lowercase hexadecimal abbreviation that is a prefix of the full pinned Vapor commit, preserving source identity while matching the manifest's Git abbreviation format. The next hosted run must verify this path; no build, signing, or publication occurred in run #32. Issue #3 remains OPEN + BLOCKED.

- Hosted bootstrap follow-up (2026-11-28, run #33): run `46093880127` exercised the revised identity check but its embedded Python block raised `NameError: name 're' is not defined` before checking the manifest; `re` had not been imported in this independent workflow step. Added the missing local import. The next run will verify the prefix check and continue to the next stage; no source clone, build, signing, or publication occurred in run #33. Issue #3 remains OPEN + BLOCKED.

- Hosted bootstrap follow-up (2026-11-28, run #34): run `46094004798` passed signed App Instance install, Developer setup through the temporary role bootstrap, and exact source acquisition through Vapor. The build step then failed because the temporary CLI resolves `vapor-client-service.exe` beside its own executable, but the small role-bootstrap archive does not include that service. The signed App Instance is the complete runtime and its packaging contract includes the sibling service. The workflow now keeps the release CLI from that installed App Instance and uses the temporary bundle's Installer for role and Superworkspace setup; it also checks the installed service before continuing. Local installed Linux CLI help confirms `root build`, `root stage-standalone`, and `provider git run` are available, but Windows execution of those commands remains unproven. Next hosted run must verify the signed Windows runtime path. Issue #3 remains OPEN + BLOCKED.

- Hosted bootstrap follow-up (2026-11-28, run #35): run `46094872642` passed signed bundle verification and App Instance installation, then completed Developer promotion and Superworkspace creation through the current temporary Installer. Source acquisition failed when the older signed App Instance CLI rejected the resulting Developer role state. This establishes that mixing the newer Installer with the older CLI is not a working bootstrap pairing; it does not yet establish the precise state-reader mismatch. Rebuilt the temporary bootstrap through Vapor with a matched CLI, Installer, and Client Service plus `libunwind.dll`; it deliberately excludes Steamworks runtime DLLs, which CI resolves from the verified signed App Instance. Client workflow pins this exact bundle and selects the matched CLI for provider-routed source acquisition/build while the bootstrap is active. The temporary release is non-latest and has a hard expiry of 2026-12-11 UTC. Next hosted run must validate this matched pairing. Issue #3 remains OPEN + BLOCKED.

- Hosted bootstrap follow-up (2026-11-28, run #36): run `46099490367` passed signed bootstrap verification, Developer setup, and provider-routed source acquisition, then failed during `vapor root build --release --release-targets`. The Windows provider resolved Vapor-installed Linux target wrappers as `.exe`, while the canonical Developer setup installs and Core's runtime resolver uses `.cmd` wrappers (`x86_64-unknown-linux-gnu-zig-cc.cmd`, `zig-ar.cmd`). Vapor provider commit `766a9cf` now delegates Windows-hosted Linux linker configuration to that shared Core resolver and reports the installed wrapper suffix in inspection. Run #36 did not reach release staging, signing, or publication. Issue #3 remains OPEN + BLOCKED.

- Windows cross-wrapper bootstrap refresh (2026-11-28): rebuilt the matched CLI, Installer, and Client Service through installed Vapor's managed `root build --target x86_64-pc-windows-gnullvm`, using Vapor Core/provider commit `766a9cf` and Client parent commit `2a4cc95`. The resulting temporary bundle is 46,804,753 bytes, SHA-256 `c652c365e1c48f1fc9040a59a7d9001ec40dafead7f81181ff0702bb85e30c65`; GitHub shows the matching asset digest on non-latest pre-release `temp-vapor-role-cli-bootstrap-2a4cc95` (hard expiry 2026-12-11). Client workflow pins that exact archive and all four payload digests, and both stable-retirement and hard-expiry cleanup include its tag. Hosted validation of the corrected linker path is pending; issue #3 remains OPEN + BLOCKED.

- Hosted build timeout diagnosis (2026-11-28, run #37): run `46101860621` passed the signed bootstrap/App Instance setup, Developer provisioning, and exact source checkout. The managed Windows-hosted release build then ran for 30 minutes, continuously forwarding Cargo output and building GUI/application libraries, before failing with `Vapor Client service timed out during waiting for a response`; no compiler or linker error appeared. Vapor-CLI `send_client_action_inner` applied a fixed 30-minute absolute deadline even while the matching operation emitted progress/output. Vapor-CLI commit `ff3afe4` now refreshes that bounded deadline only on matching operation progress/output, retaining a 30-minute silent-stall limit. The patched CLI's Windows target compiled successfully through the installed Vapor App Instance; no tests ran. The workflow's Windows verification and Linux package/ABI job were skipped, so Windows staging and Linux package validation remain unproven. Issue #3 remains OPEN + BLOCKED.

- Hosted staging root-cause fix (2026-11-28, run #38): run `46140287308` completed the Vapor-managed Windows release build in 1h39m, then staging looked for `output/release/vapor/release/vapor-ide-host.exe` and failed. `workspace.build-release` always passes Cargo `--target`, including when the selected runtime equals the build host, so Cargo wrote `output/release/vapor/x86_64-pc-windows-gnullvm/release/...`; promotion had incorrectly removed the triple directory based only on host identity. Vapor provider now distinguishes native implicit-host builds from explicit-target builds; standalone staging always consumes the explicit target layout while normal deployment retains its existing layout contract. Vapor commit `c882131f81fd1cbd6971c8fb70b925e589a54a4f` is pushed to `dev`. The patched Windows CLI compiled successfully through installed Vapor's managed `root build` in 1m10s; no tests ran. A replacement expiring role-bootstrap archive is prepared and pinned locally, but its GitHub release upload, Client commit/push, and rerun remain pending. Windows staging, Linux validation, and publication remain unproven; issue #3 stays OPEN + BLOCKED.

- Big-picture checkpoint and managed tests (2026-11-30): an independent review reconfirmed Client #3 release isolation as the next delivery gate: `dev` remains 142 commits / 70 files ahead of `main`, mixes standalone work with unrelated Alpha/MadMax/Steam/SSH changes, and successful `main` runs auto-publish. Run #39's temporary artifacts expired; no standalone release was published. Do not promote the full branch or add more snapshot activation plumbing until a release-only source and submodule-pin set is identified. Shared snapshots remain optional for Player release and still need a real Developer/CI caller, trust/limits, a compatible candidate, and portability evidence.

  The managed Vapor workspace test reproduced one host-sensitive integration assertion. This machine's saved role is legacy `ecosystem-developer` (decoded as Developer), with Developer tools incomplete; the process test incorrectly required the Player-role-specific message. Exact Player-role rejection is now covered by an isolated session test with an explicit Player role, while the process test checks the stable `ActionUnavailable` contract. `vapor test --project vapor` then completed successfully through the installed Vapor Shell against the current local workspace. This is local test evidence only; changes remain dirty and no release candidate, branch promotion, or publication occurred.

- Linux managed-Git redistribution evidence (2026-11-30): added exact archive resolution for static libraries found through captured compiler `-L` paths. The local source-bundle inventory now records the resolved archive path class, byte length, and SHA-256 per staged ELF, and separately lists requested selectors that were not resolved through those explicit paths. Focused tests cover search-path precedence, exact `-l:` selectors, digests, path redaction, and implicit libraries remaining unclaimed; the full managed `vapor test --project vapor` run passed.

  Candidate regeneration first exposed a shell-root mismatch: the Steam-launched shell pointed at the replaceable Steam app root and reported `missing_rustup`. Re-running from the standalone Vapor CLI with `VAPOR_HOME` set to the immutable installed release and `VAPOR_USER_DATA_ROOT` set to canonical User Data resolved the managed toolchain. Vapor refreshed the registered `vapor-cli` lockfile offline, built that workspace through its managed command, then `sdk git build` produced Git 2.56.1 under cache key `8436be70bcfdd85338a094b48f41ade37c214d8975024837fc164321cc5416af`. Candidate payload: 25,409,499 bytes, SHA-256 `102c1aa8df1c686d384476ceda644f0deba884ecbb67901702c4c3135d84a2bc`; source bundle: 68,682,734 bytes, SHA-256 `bbf904e82f83c8ef3d058238e1bfa91e307d177694b92f56127de6ef0856da7e`. The generated schema-4 inventory contains 226 payload records, nine link invocations, 18 resolved archive records, and nine unresolved explicit selectors. It still does not map implicit Zig sysroot inputs or archive members actually selected, so it does not complete legal review. `distribution_eligible=false`; no payload was activated or published. A source-built CLI help check confirms `root build --project <PROJECT>` exists; the scoped command reached the service boundary but was rejected because Developer setup is incomplete. `provider git status` identifies the concrete missing capability: no managed Git is installed or explicitly linked. Installer status reports Rust/Cargo, Zig/Cross, and SteamCMD ready, but does not establish Git readiness. No raw Cargo fallback was used.

- Big-picture release/cache review (2026-11-30): an independent review confirmed Client #3 remains the nearer user-facing delivery gate. The current issue records run #39 as package validation only, with no publication, and run #41 pending; the user asked that run not be polled. Freshness telemetry belongs with the first compatible signed-snapshot restore-versus-cold proof, not an ordinary build. Do not merge broad `dev` into auto-publishing `main`; the previous promotion audit found unrelated integrated work in that delta. Continue with bounded #3 work independent of run #41 and keep #12/#13 snapshot work separate until a candidate can be restored.

- Standalone lifecycle repair follow-up (2026-11-30): the big-picture review kept the work on Client #3's standalone delivery path and identified that the existing Windows self-repair/uninstall path could mutate the version directory containing its own running executable. The setup and Installer entrypoints now stage the existing signed setup worker outside the release, wait on the caller's process handle, clear Steam/app-root inheritance, retain a result log under canonical Vapor User Data, then reuse the established repair or data-preserving uninstall operation. Linux-side managed tests cover path ownership, generated PowerShell contract, and quoting; managed GUI tests and Python verifier tests pass. Windows execution of the process/file-lock handoff and post-publication smoke remains pending; no release was published or branch promoted.

- Independent big-picture checkpoint (2026-11-30): Client #3 remains the immediate user-facing gate; this Windows repair/uninstall handoff is bounded support for its lifecycle acceptance, not completion, and still needs Windows runtime evidence. Keep shared Developer/CI snapshots (#12), portability measurement (#13), and managed Git/source bootstrap (Vapor#4) as separate concerns; none is required for Player install or launch. Do not add sccache or more cache plumbing without restore-versus-cold evidence. The local registry calls #12 active, while live GitHub #12 and #13 have no workflow labels; preserve that discrepancy for explicit reconciliation instead of silently changing issue state. Repeat this read-only independent scope review at coherent architecture boundaries, not for every local edit.

- Developer capability integration checkpoint (2026-11-30): an independent review confirmed the Player/Developer/snapshot ownership boundaries remain aligned and surfaced three concrete follow-ups: Core cross-target and Tracy setup still invoke host `tar`; broad Developer role promotion in release CI now acquires SteamCMD even though that job does not use it; and legacy Developer teardown still has separate hard-coded cleanup ownership. In this tranche, SteamCMD now installs under canonical User Data through Core with bounded HTTPS download and in-process path-checked extraction; Installer `dev-env install` and `toolchain install` converge on Core reconciliation, legacy duplicate install routines were removed, status reads Core's readiness model, and Steam publishing no longer accepts app-local SteamCMD copies. Vapor-managed Core tests, Vapor workspace type-check, and Installer workspace tests passed. No SteamCMD live download, Windows runtime, clean-machine bootstrap, release, or Steam publish was exercised. Valve's archive has no signed version/digest metadata, and partial existing installs are preserved but not repaired. Keep the three review findings open rather than treating this as full standalone completion.

- Platform CI bootstrap failure checkpoint (2026-11-30): Platform CI run #303 (`46436982887`, commit `8f11ba0`) fails both OS jobs before tests. Linux's currently published stable `0.1.1` setup executable was inspected locally and imports `GLIBC_2.44`, so it cannot start on the hosted minimum runner. The current source pin builds the Linux target through Vapor-managed Zig with a glibc 2.35 target; Platform Linux CI remains blocked until that candidate is signed and published. Windows runs the GUI-subsystem `vapor-setup.exe` with `install --channel stable --print-root`; its successful `println!` output is not attached to the calling shell, so the captured root is null. Platform CI and the release bootstrap now install without relying on captured GUI stdout, resolve the immutable App Instance from the signed manifest version and canonical OS data path, then require `active.version` to match. The post-publication Windows lifecycle verifier uses the new `--print-root-file` setup option because it runs the just-published executable. Do not work around this with runner Cargo/Git or fixed user-data paths. No cache implementation is part of this repair. CI job logs: Linux `141911481735`, Windows `141911480982`.

- CI bootstrap repair implementation (2026-11-30): Client release bootstrap and Platform CI no longer assume `vapor-setup.exe` has capturable stdout, and remain compatible with the currently published 0.1.1 CLI. Both verify installed App Instance identity against the signed manifest version. The Windows published-setup smoke uses the new file-output option and has seven passing local Python tests. The changed Vapor GUI setup target compiled through Vapor-managed Cargo. Windows runtime and hosted workflow behavior remain unverified; the Linux Platform CI job cannot start until a new signed Linux setup binary with the managed glibc 2.35 baseline replaces 0.1.1.

- Release run #44 follow-up (2026-11-30): after PR #14 merged, Windows bootstrap, Developer setup, and exact source cloning all succeeded. Vapor then failed in the `vapor-gui` workspace because the merged Client tree pinned a GUI submodule revision whose `Cargo.lock` omitted the newly pinned `zip` dependency; Cargo's required `--locked` build correctly stopped rather than rewriting it. Current `dev` already pins the GUI commit with the refreshed lockfile. This is the narrow release-CI repair; it does not require changing Cargo policy or bypassing Vapor.

- Shared managed-tool lifecycle checkpoint (2026-12-01): `Vapor/crates/vapor_core/src/managed_tool.rs` now owns confined staging under Vapor User Data, per-provider setup serialization across readiness/acquisition/activation, explicit preserve-or-replace policy, staged and active validation, rollback, and typed error chaining. `managed_git.rs` and `steamcmd.rs` use this transaction while retaining separate signed-release versus mutable-HTTPS acquisition and payload checks; Developer reconciliation remains the existing entry point. `Vapor/docs/superpowers/specs/2026-12-01-managed-tool-provider-lifecycle-design.md` and `Vapor/docs/superpowers/plans/2026-12-01-managed-tool-provider-lifecycle.md` capture the contract. Tracy, Rustup/Cargo, and cross-toolchain acquisition were intentionally not migrated. Vapor-managed workspace build succeeded; latest `vapor sdk test` compiled all targets and reported 170 passed plus one unrelated stale Build Cache recipe identity expectation. Independent review found no correctness blocker; Windows runtime and process-crash recovery are unproven, and replacement has a documented brief active-path gap. `git diff --check` passes. Disk audit found 25 GB free and no cache Vapor itself marked eligible for cleanup; no cache was deleted. The six-file implementation is commit `34965bd` pushed to Vapor `dev`. Client commit `a048b8b` updates the `Vapor` gitlink and this workstream note on Client `dev`; the changes are pushed but not included in a release. Next: update the existing Client #16 PR and run its candidate packaging path before considering stable publication.

- Player build-gate repair (2026-12-01): Candidate run #52 used the older temporary Vapor bootstrap and failed before building because the preparatory `workspace.open` action still required the full Developer role, even though the subsequent release-build action correctly requires only the managed Rust toolchain. `workspace.open` now has Developer workflow classification without the Developer-role gate; file edits, workspace tools, and other developer actions retain their gates. A service-level regression test and domain profile assertions cover the Player-with-managed-Rust case. Vapor-managed workspace tests report 170 passed and one unrelated pre-existing snapshot-recipe identity failure; the new service regression passes. Both the updated Vapor service and Vapor CLI were built via Vapor-managed release workflows, then the exact `root build --project vapor --release --target x86_64-pc-windows-gnullvm` route completed locally under the documented distribution-job context and produced the Windows service and IDE host. Vapor commit `d05818f` and Client gitlink commit `53b9a37` are pushed to `dev`; the live Client #16 branch now contains the fix. No hosted candidate run or fresh-install test has been launched yet. The disposable CLI/service pairing remains under generated cache pending cleanup.

- Shared provider-lifecycle follow-up (2026-12-01): Extended `ManagedToolStage` transactions to Tracy profiler, Tracy csvexport, and LLVM-MinGW while leaving their distinct signed-download/source-build/archive acquisition and tool-specific readiness contracts in place. Tracy now rechecks payload-and-license readiness after taking its provider lock, avoiding a redundant reinstall when another setup completed during lock wait; added regression coverage. LLVM-MinGW activation has integration coverage for replacing an existing bundle through the shared verified lifecycle. Vapor-managed full workspace tests compiled all crates and reported 179 passed, 1 failed. The sole failure is the existing Build Cache snapshot recipe expecting the old Zig provider identity, while Vapor pins the glibc-2.35 Zig identity; unrelated to this provider work. `git diff --check` passes in both Client and Vapor. Removed the 3.5 GB test-generated Vapor output tree after the test process exited (68 GB available on `/` afterward). Changes remain local and uncommitted in the Vapor submodule; the Client workstream note is also local. No release, deploy, or cross-machine install test has occurred. Owner review checkpoint: review the provider-lifecycle extension before beginning the separately deferred canonical-home/location redesign.
- Provider-lock validation update (2026-12-01): Added a subprocess regression test for serialization across separate Vapor processes. The next Vapor SDK full workspace run reported 180 passed, 1 unrelated failure in the same stale Build Cache Zig snapshot identity test. The 3.5 GB generated output was removed after the process exited; `git diff --check` passes. This supersedes the earlier provider-lifecycle test count above.
- Tracy readiness review fix (2026-12-01): Independent review found `analysis_installed()` treated any existing csvexport file as ready, so a non-executable payload would skip reconciliation repair. Readiness now calls the same managed-executable validator used during activation, with a regression test for a present but non-executable file. The first rerun reported 181 passed and one stale snapshot recipe failure; the Client recipe identity was updated to the current Vapor-pinned glibc-2.35 Zig provider identity. The complete Vapor-managed suite now passes: 182 passed, 0 failed. The 3.5 GB generated output was removed after test completion. The existing Windows candidate run #53 verified bootstrap, managed toolchain setup, and pinned source checkout, then failed the Vapor release build because MSVC could not create an output under the current long `%LOCALAPPDATA%/Vapor/cache/build/...` path. That run predates these local provider changes. Changes remain local; a fresh candidate is deferred until review of canonical home/path changes.
- Canonical-home path evidence (2026-12-01): Candidate #53's failed MSVC output path measured 261 characters beneath `%LOCALAPPDATA%\Vapor\cache\build\...`. The old product-layout policy resolved Windows data to `%LOCALAPPDATA%\Vapor` and Linux to `$XDG_DATA_HOME/vapor` (default `~/.local/share/vapor`). Owner approved one outer home with separately owned children; implementation now uses `%USERPROFILE%\Vapor\user-data` / `$HOME/Vapor/user-data`, while sources remain under `Vapor/sources`. This keeps the Windows managed path shorter than the old Local App Data path while preserving the Superworkspace/data ownership boundary. No existing files were moved. Local Vapor, CLI, and Installer test suites pass; Windows runtime and fresh-install behavior remain unverified. The approved layout checkpoint is resolved; prepare a candidate only after final diff review.

- Managed test invocation correction (2026-12-01): The shell in this environment exports `VAPOR_HOME` as the replaceable Steam app root. Calling that Steam-installed CLI's `sdk test` therefore reports `missing_rustup`, even though the pinned Rustup toolchain exists under canonical Vapor User Data. Running the immutable standalone release CLI with `VAPOR_HOME` set to its release directory and `VAPOR_USER_DATA_ROOT` set to `~/.local/share/vapor` completed the full suite: 182 passed, 0 failed. This is an entrypoint/environment mismatch, not evidence that the managed toolchain is missing. Use the standalone CLI and its managed environment for future local verification; the shared-provider changes are pushed to Vapor `dev`, but not released or validated on another machine.

- Shared-home implementation checkpoint (2026-12-01): Owner approved one outer `~/Vapor` / `%USERPROFILE%\Vapor` home with `sources/` and `user-data/` as distinct owned children. Rust path policy, installation/source ownership checks, launch wrappers, activation scripts, and path documentation now use the shared home. Source cleanup filters out repositories under `user-data/`; explicit full erase previews and removes existing historical XDG/AppData data/config roots, but never silently adopts or migrates them. No files were moved or caches deleted. Vapor-managed tests pass: Vapor workspace 186, CLI workspace 22, Installer/UI 11. Linux wrapper syntax and `git diff --check` pass. Windows runtime, fresh-install, and published-candidate validation remain open; the previous `~/.local/share/vapor` install/toolchain remains available for current managed builds via an explicit test override. No release or Steam state changed.
### Platform SSH requester operations checkpoint (2026-12-03)

Implemented a shared requester-side SSH flow across Platform, signed managed
OpenSSH packaging, Vapor Core, the client application service, CLI, and Studio.
The service owns a dedicated User Data key and per-request status proofs,
consumes the exact requester-only status route, requires an active unexpired
grant, and pins only the HTTPS-published host fingerprint after explicit
confirmation. Both frontends call the same application service. Linux and
Windows OpenSSH runtime/source/notices payloads are staged for schema-3 signed
releases; the Windows upstream payload is currently the upstream preview
10.4.0.0p1 and remains a pre-alpha limitation.

Local verification: Vapor and CLI managed workspace suites pass, Studio
managed tests pass (19/19), Platform Server passes, Artifact Server passes
(8/8), and the package helper passes (2/2). No Windows runtime test or live
Platform SSH round trip has been performed. The source changes have not yet
been released or deployed; the stable release workflow only publishes after
the change is merged to `main` and its normal checks succeed.

### Actions bridge implementation checkpoint (2026-12-04)

The shared Client application API handles GitHub Device Flow and
repository-scoped runner list/registration/removal-token endpoints. Windows
refresh-token state is protected with DPAPI; Linux retains owner-only file
permissions. Current dirty source also contains pinned official Linux/Windows
runner payloads, CLI install/enable/disable/remove commands, and Studio
authorization/status controls. Registration now records recoverable pending
state before runner configuration, status surfaces local state and service
manager errors, Linux service paths are validated/escaped, and short-lived
runner tokens are passed through the pinned runner's input environment rather
than process arguments.

These additions have not yet been built or tested in this consolidation pass.
The existing machine is not registered, no GitHub Device Flow authorization
was performed, and the runner must not be described as operational. Studio's
full runner lifecycle controls, native Linux and Windows service/task behavior,
and the local Windows dispatch path remain to be verified. See
`docs/superpowers/plans/2026-12-04-local-build-platform-parity.md` for the
remaining gates.

### Developer setup recovery and local runner consolidation — 2026-12-04

This workstream now also owns reconciling fresh setup, repair, Developer
promotion, managed tools, workspace identity, and the optional local Actions
runner into one recoverable setup model. See
`docs/superpowers/specs/2026-12-04-vapor-developer-setup-recovery-design.md`
and the implementation plan of the same date.

Owner clarification supersedes the older one-home checkpoint above for the
Linux data root: preserve the established `~/Vapor/sources` workspace and the
active `~/.local/share/vapor` runtime/tool/build tree. The small
`~/Vapor/user-data` tree also contains unique SSH/Studio state and remains a
separate owned root; do not merge or move it. The current dirty source checkout
now resolves Linux managed data to absolute `VAPOR_USER_DATA_ROOT` when set,
otherwise `XDG_DATA_HOME/vapor` (or `~/.local/share/vapor`). Windows resolves
large managed data to `%LOCALAPPDATA%\Vapor`, sources to
`%USERPROFILE%\Vapor\sources`, and reserves `%APPDATA%` for small settings.
Launchers and generated environments have been updated in source; native
Windows and fresh-install verification are still pending.

Latest owner clarification (2026-12-04): the existing Linux layout is the
desired reference and must remain intact; the current Windows layout looks
fragmented and is not approved merely because the resolver implements it.
Inventory the actual Windows Developer setup and reconcile it against the
Linux reference before calling `%LOCALAPPDATA%\Vapor` canonical or changing
roots. Do not move/delete existing files. The resolver also overloads
`VAPOR_HOME` across outer source-home and active app-release meanings; track
explicit source/superworkspace, app-instance, and managed-data names as a
compatibility cleanup so one path decision cannot silently rewrite another.

The runner is optional per-machine Developer capability. Preserve its dirty
payload/lifecycle/API/UI/workflow changes; reconcile the stale notes that say
the lifecycle does not exist. Recovery records the pinned runner capability but
not a portable runner registration or secret. No runner registration,
publication, deployment, or cleanup of current roots has occurred. Existing
incremental build outputs must be retained, and at most one clean build per
OS/profile is permitted.

Managed Linux validation update (2026-12-04): Vapor workspace formatting and
`check` pass; its full workspace tests pass after fixing the unloaded-systemd
unit matcher and rejecting Windows drive/ADS colons in runner ZIP paths.
Vapor-CLI formatting, `check`, full workspace tests, and an incremental debug
build pass after an offline Vapor-managed lockfile refresh. Setup inventory and
CLI inspect/export parser tests pass; export is a secret-free inventory, not a
restore/import workflow. No Cargo clean ran; no data or build roots were moved
or removed. Disk has 50 GiB free.

Still open: setup and repair have shared pieces, including Core's
`DeveloperEnvironment::reconcile`, but Player setup, app repair, role promotion,
and the recovery profile are not yet one end-to-end reconciliation workflow.
Developer teardown does not disable an enabled runner; Windows local dispatch
and native Windows lifecycle checks are absent; Linux runner availability may
depend on an interactive login. Windows CMD path guards now normalize
forward-slash absolute overrides like the Rust resolver; that closes the
source-level mismatch, while native CMD behavior remains unverified. The
installed `.1.1` release cannot run the new setup command as a fresh-release
test. Do not publish until the native Windows gate and remaining setup/runner
lifecycle work are resolved.

Later consolidation checkpoint (2026-12-04): Core/Installer role transitions
now reconcile Developer capabilities before saving the role, and Developer
teardown marks Player before tool removal. The optional anchor path is now
reported by the shared writer rather than assumed non-optional. Vapor-managed
Installer tests passed (13); the Vapor workspace passed after isolating both
the production-service role gate and Core role unit tests from the host's live
`VAPOR_USER_DATA_ROOT`. No clean build ran and no user data or caches were
moved/deleted. Linux remains split as the owner prefers: `~/Vapor/sources`,
XDG-managed Vapor tools/builds/state, and a distinct small `~/Vapor/user-data`
for existing SSH/Studio state. A live Windows filesystem is not accessible in
this session; old Windows path notes are untrusted history, so `%LOCALAPPDATA%`
is still provisional. Windows local runner workflow support remains absent:
the current local workflow uses Linux labels and Bash-only steps. See
`docs/superpowers/plans/2026-12-04-vapor-developer-setup-recovery.md` for the
updated dependency order and blockers.

Latest shared-lifecycle checkpoint (2026-12-04): application Developer
promotion now routes through Core's idempotent ensure operation, including the
progress-aware service route. Installer Developer repair invokes that same
operation. The role-readiness snapshot now includes managed Git and SteamCMD,
and prior snapshots default those fields to not-ready. Vapor-managed tests
passed for the Vapor and Installer workspaces; formatting passed. No clean
build or release was run.

Windows local-runner parity remains a workflow limitation rather than a runner
payload limitation. The existing dispatch workflow assumes Linux labels,
Bash, XDG storage, Linux binary paths and Linux-relative target names. Add a
host selector independent of target OS and move the shared task orchestration
behind Vapor-native commands or matching native wrappers before offering
Windows local dispatch. Do not treat cross-compilation as native runtime
validation. No live Windows filesystem is available here; source-tree
`vapor setup export` is not present in the published client, so request a
Windows export only after shipping it. Keep current Linux layout, source
checkouts, and incremental Cargo outputs intact.

Latest continuity checkpoint (2026-12-04): the owner reaffirmed the existing
Linux split (`~/Vapor/sources`, XDG-managed apps/tools/builds, separate small
`~/Vapor/user-data`) as the desired layout; do not flatten or move it. Windows
`%LOCALAPPDATA%` remains unapproved pending live inventory. A read-only source
list exposed two registered roots with identity `ghf-studios/loo-cast`
(`Loo-Cast` and `Vapor-Client`); source-name resolution now errors with both
paths and requires an explicit path instead of selecting the first silently.
The hosted local-build workflow's initial disk check was also fixed to use
existing paths. Remaining workflow blockers: local dispatch builds from a
separate `.github-actions` clone (Cargo cache reuse unproven), recursive
private submodule access via repo-scoped token is unverified, and local dispatch
is Linux-only. Vapor-managed CLI formatting and 28 focused tests pass. No clean
build, cache removal, source movement, runner registration, publish, or deploy
occurred.

Latest profile-accuracy checkpoint (2026-12-04): profile schema 3 calls the
active immutable release root `app_instance_root`, distinguishes it from the
Superworkspace, and names the derived-data flag `regenerable_locally` so it
cannot be mistaken for cross-machine Cargo-cache portability. The CLI help now
describes inspect/export as an inventory, and the profile module describes
observed local state rather than a recoverable snapshot. Vapor-managed
formatting and the full Vapor workspace tests passed. No clean build ran.
The source-built debug CLI's read-only status reports the Linux runner
`NotInstalled` and the bridge `not authorized`; the installed `.1.1` CLI has no
`actions` command. Vapor's Device Flow has been started for the already
installed/approved Actions Bridge, pending owner completion. No runner
registration, source movement, cache deletion, publish, or deploy occurred.

Latest installation lifecycle checkpoint (2026-12-04): the Installer's CLI and
GUI now share the same Core-backed status inventory and Installer lifecycle
facade for Player setup, ordinary installation repair, and ordinary app
uninstall. `vapor-installer repair` now matches the GUI's repair sequence;
`vapor-installer uninstall` now removes the selected Vapor app instance while
preserving User Data and authored source, matching the GUI's ordinary
uninstall. The old CLI uninstall path only removed legacy Player app-root
state, so it was materially different. Developer role demotion remains
non-destructive; explicit Developer-tool removal remains a separate CLI path
and is now exposed as a clearly labeled, confirmed GUI action. That action
stops the optional runner before removing managed Developer toolchains, then
refreshes role status; source checkouts and Cargo build outputs are kept. The
“erase all” flow remains separate and explicit. Installer formatting and tests
passed through Vapor's managed workspace command; 14 Installer tests and 7 UI
tests passed. No clean build, data deletion, publish, or deployment occurred.

## Continuation checkpoint — 2026-12-05

- RustRover is already in the Developer setup lifecycle. A live Linux
  `vapor-installer ide repair` against the canonical Superworkspace reported
  zero changed files; `.idea/workspace.xml`, `.idea/vcs.xml`, and generated
  `.run/Vapor` configs point at the Vapor-managed toolchain. The existing
  `docs/rustrover-setup.md` covers one-time global IDE preferences. Native
  Windows behavior remains unverified.
- A local `client deploy local` reused existing managed Cargo outputs and
  completed to the active `.1.1` App Instance. No clean build ran. A subsequent
  Developer setup attempt failed with `ReleaseHasNoGit`; current Installer
  status therefore reports Player, Git missing, and OpenSSH missing, while the
  pinned Rust toolchain, both target/linker pairs, SteamCMD, and Tracy are
  ready.
- The Player result is the implemented role policy, not an accidental write by
  Player prerequisite setup: Core marks Player during Developer reconciliation
  and only persists Developer after every required capability is ready. The
  missing signed Git record causes reconciliation to return before promotion.
  Core tests explicitly assert this. Do not patch this result without changing
  the role/readiness contract deliberately.
- Managed Git's consumer and schema are implemented; the stable release
  producer is not. Current workflow packaging supplies no Git assets, and the
  Platform receiver allowlist rejects Git assets. Linux candidate is still
  marked non-distributable pending attribution/review; Windows MinGit has only
  an archive inventory, not an activation-ready corresponding-source package.
  This remains the direct Developer setup blocker; do not use ambient Git.
- Runner source has Linux/Windows payload, CLI lifecycle, inventory, and
  teardown hooks, but no GUI lifecycle controls, no registered operational
  runner, no Windows local workflow adapter, and no native Windows proof.
  Full User Data erase currently bypasses runner stop/deregistration, risking a
  stale OS task/service and remote runner if that erase is invoked. This needs
  to be reconciled before calling runner removal a complete Vapor lifecycle.
- Existing authored parent and submodule changes remain untouched. No clean
  rebuild, user-data move/deletion, release, or deployment occurred in this
  checkpoint.

### Owner decision — Steam independence (2026-12-05)

Vapor must not depend on Steam as its distribution channel or require the
Steam desktop client for core installation, update, setup, source, build, or
local runtime workflows. SteamCMD remains a required, Vapor-managed tool in a
Developer setup, alongside Git and Rust/Cargo. Steam-backed capabilities such
as Workshop access and Steam publishing remain supported as provider-backed
operations; they must not make ordinary Vapor startup depend on Steamworks
runtime loading. Invoking a Steam-backed operation may require its relevant
Steam session or publishing authority.

The initial gap was that the standalone CLI and client-service binaries linked
the Steamworks redistributable (`libsteam_api.so` / `steam_api64.dll`). The
provider work below addresses that Linux baseline dependency; Windows parity is
still unverified. Keep SteamCMD required in Developer setup. SteamCMD is a
managed developer tool, separate from the Steam desktop client and from the
on-demand Steamworks provider.

- Steamworks isolation implementation checkpoint (2026-12-05): added a
  versioned/bounded JSON protocol and split the Steamworks code into the new
  `vapor-steam-provider` executable. The `vapor_steam` facade now invokes that
  sibling on demand and stages Workshop downloads under Vapor User Data before
  the helper exits. Root workspace manifests, release validation, Installer
  validation, Steam depot validation, and distribution docs now include the
  provider. The Client Service no longer has the Steamworks build script.
- A Vapor-managed `client deploy local` compiled and deployed this change using
  the existing incremental `dev` outputs. Linux ELF inspection confirms
  `vapor` and `vapor-client-service` no longer need `libsteam_api.so`; only
  `vapor-steam-provider` does. CLI, Client Service, and Installer startup
  smokes passed from an isolated directory without the Steam API sidecar.
- The protocol/provider unit tests have been added but are not yet executed:
  the installed role is Player, and Vapor correctly blocks SDK tests until the
  Developer environment is ready. `vapor sdk git build` has now produced a
  pinned Git 2.56.1 Linux candidate (25.4 MB payload, 68.7 MB source bundle),
  but it remains in the build cache and is marked `distribution eligible: false`
  pending source/license inventory. It was not activated or published. The
  normal Developer path still requires the signed Git release; Windows helper
  build/package/runtime parity and both native acceptance gates remain open.
- No clean build, data deletion/migration, or release publication occurred.
  At the latest check, the filesystem had about 39 GB free.

- The following historical runner/developer-readiness notes still apply, but
  the initial Steamworks runtime gap and provider-design next action below are
  superseded by the implementation and verification checkpoint later in this
  record.
- Vapor CLI commands that manage the runner require an installed Developer
  role. The current `.1.1` setup inventory is Player, with Rust/Cargo,
  Rust-Analyzer, both target/linker pairs, SteamCMD, and Tracy ready; managed
  Git and OpenSSH are missing. Thus `vapor actions status` cannot run until the
  Developer role is restored; its direct invocation is rejected outside the
  interactive Vapor shell, and the shell itself correctly blocks Player.
- A Vapor-managed `vapor client deploy local` attempt was run with the
  canonical standalone app and User Data roots. It reused managed dev outputs
  and compiled Vapor Core, CLI, Client Provider, SDK Core/CLI, and Client
  Application in 12.21 seconds (dev profile); it emitted existing dead-code
  and unused-variable warnings. The authority handoff reported the active
  `.1.1` installation. No raw Cargo command or clean rebuild was used.

### Owner clarification and Linux provider verification — 2026-12-05

- SteamCMD is mandatory for every Developer setup, like Vapor-managed Git and
  Rust/Cargo. Steam desktop installation is not a prerequisite for installing,
  updating, repairing, opening, or building Vapor. Steamworks operations remain
  available through the separately managed provider when invoked.
- The latest incremental `vapor client deploy local` first exposed a compile
  error in the provider child environment (`VaporInstallation.root` is a field,
  not a method). Corrected the field access and reran the same Vapor-managed
  deploy; it completed successfully in about 15 seconds using existing `dev`
  outputs. No clean build ran.
- On the installed Linux `.1.1` app instance, ELF dependency inspection shows
  `vapor`, `vapor-client-service`, and `vapor-installer` need no Steamworks
  library. Only `vapor-steam-provider` needs `libsteam_api.so` and has an
  `$ORIGIN` runpath. CLI, Client Service, and Installer help/startup smokes
  passed from an isolated directory without copying the Steam API sidecar.
- The shell had `VAPOR_HOME` explicitly set to the Loo Cast Steam depot. With
  that override removed, `vapor installation` resolves the standalone
  `~/.local/share/vapor/apps/vapor/releases/0.5.0-pre-alpha-0.1.1` installation.
  This observed environment override caused the earlier apparent Steam-root
  resolution; it is not evidence that default installation resolution needs
  Steam. Do not remove a user-set override without first determining who owns
  it.
- `vapor source status` correctly resolves the standalone installation but
  refuses source workflows because the current role is Player. Protocol and
  provider tests therefore remain unrun; do not bypass the Developer gate.
  Managed Git remains absent, and the Linux Git candidate remains
  non-distributable pending source/license inventory. Windows provider build,
  package, and native startup parity remain unverified.
- Current disk availability is about 38 GiB. No user data moved/deleted, no
  cache cleaned, and no release publication or production deployment occurred.

### Developer readiness and Git distribution gate — 2026-12-05

- Rechecked readiness through the standalone Installer with inherited Steam
  environment overrides removed. SteamCMD, pinned Rust/Cargo, both target
  toolchains, Tracy, and Tracy analysis are ready. Managed Git and managed
  OpenSSH are missing; role remains Player. Source inventory is incomplete
  because Git is unavailable, and registered source roots are missing from the
  discovered graph.
- Ran Vapor's full Developer setup reconciliation once. Player setup remained
  ready; reconciliation then stopped at its first required tool, reporting
  that the signed stable release has no distributable Git payload. It did not
  promote the role. No raw Git/Cargo command or role bypass was used.
- The existing Linux Git candidate is a pinned Git 2.56.1 static-musl build
  with exact source archives and license/notice texts in its source bundle.
  Its machine-readable inventory explicitly marks redistribution review
  incomplete: it does not map implicit compiler-sysroot inputs or selected
  archive members, and does not establish license scope or corresponding-source
  sufficiency. It remains `distribution_eligible = false`; do not activate or
  publish it until the technical and license inventory is completed and the
  Windows Git payload path is prepared.
- Smallest resume action: complete that Git release gate (including Windows
  MinGit source/notices), then run the same Developer reconciliation and
  restore the authored source inventory. The current Steamworks provider
  remains Linux-verified only; native Windows verification still follows.

### Managed Git source-provenance checkpoint — 2026-12-05

- The MinGit 2.56.1 archive's `etc/package-versions.txt` contains 67 rows,
  including 39 `mingw-w64-ucrt-x86_64-*` package rows. These are package inputs,
  not per-file ownership records.
- The official `get-sources.sh --mingit` route remains useful, but the current
  script does not normalize the UCRT package prefix: it strips only the older
  `mingw-w64-x86_64-` and `mingw-w64-i686-` prefixes. For example, it would seek
  `mingw-w64-ucrt-x86_64-git-2.56.1.1-1.src.tar.gz`, while the matching release
  source asset is named `mingw-w64-git-2.56.1.1-1.src.tar.gz`. The source route
  therefore needs a reviewed UCRT-to-source-package mapping or a release-pinned
  collector that already handles it, plus matching sources for all actual
  package inputs and the file-to-component map.
- This corrects the earlier checkpoint that described the current source
  collector as directly applicable. No source bundle was downloaded, no
  provider was activated, and no release eligibility changed. Windows Git
  remains an immediate Developer-setup blocker.
- There is also a source archive format mismatch for current MSYS2 dependencies:
  the collector constructs `.src.tar.gz` names and extracts gzip, while current
  MSYS2 package records reference `.src.tar.zst` source archives (verified for
  Brotli and GCC runtime). The matching Git source tarball is not the complete
  MinGit dependency source closure. A usable source collection path must map
  every shipped package to its actual owning source and support that source's
  archive format.
- References: [upstream source collector](https://github.com/git-for-windows/build-extra/blob/main/get-sources.sh),
  [MinGit release source assets](https://sourceforge.net/projects/git-for-windows.mirror/files/v2.56.1.windows.1/),
  [MSYS2 Brotli source record](https://packages.msys2.org/base/mingw-w64-brotli),
  [MSYS2 GCC runtime source record](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-gcc-libs).

### MinGit source availability follow-up — 2026-12-05

- The exact-version MSYS2 source archives for MinGit's Brotli 1.2.1-1,
  mingw-w64 GCC 16.2.0-6, and curl 8.23.0-1 are present in the official
  historical source indexes. These are `.src.tar.zst`; old source versions are
  retained, so zstd is a format/integration issue rather than a general
  availability dead end.
- The exact `mingw-w64-git` 2.56.1.1-1 package-source archive is available in
  an immutable Git for Windows package release (details below), separate from
  the upstream Git source archive. The earlier 391 MB size attributed to an
  MSYS2 MinGW source entry was a misidentification and is corrected below.
- There is at least one exception to test in the complete 65-package set:
  MinGit records MSYS Bash 5.3.015-2, while the current official MSYS source
  index exposes 5.3.015-1 and later versions, but not the exact `-2` archive.
  Git for Windows' collector routes `bash` sources through its Azure source
  mirror at `https://wingit.blob.core.windows.net/sources/bash-5.3.015-2.src.tar.gz`.
  A separate MinGit 2.56.0.2 source disclosure lists the same filename at
  11,373,772 bytes and links a SHA-256 list. That third-party source page and
  archive are not verified as official or checked against the pinned recipe;
  the web reader could not open the archive/hash file and local network
  resolution was unavailable. Treat these only as retrieval leads. The exact
  official mirror object still needs hash and archive-content verification
  against the pinned recipe. Do not silently substitute `-1`, or infer byte
  identity from equal upstream project versions.
- The official source indexes provide archive filenames, sizes, timestamps,
  and detached-signature sidecar availability, but not source-archive SHA-256
  values. A Vapor-generated source manifest must hash the exact retrieved
  bytes; source archives should be streamed directly into final staging rather
  than duplicated in a second download cache.
- A downstream MinGit source disclosure demonstrates a practical pattern of
  bundling source-only archives, hashes, and license files for the package
  closure, but it describes MinGit 2.56.0.2 and has different package versions.
  Treat it as a workflow example only, never as the source bundle for our
  pinned 2.56.1 payload.
- Spot-checking the official MinGW source index confirms exact-version source
  archive entries for GCC 16.2.0-6, CA certificates 20260816-3, curl 8.23.0-1, expat 2.9.0-1,
  gettext 1.0-1, libffi 3.8.0-1, libidn2 2.3.8-4, libpsl 0.21.5-3, libssh2
  1.11.1-2, nghttp2 1.70.0-1, PCRE2 10.49-1, zlib 1.3.2-3, zstd 1.5.7-2,
  libunistring 1.4.2-1, and libtasn1 4.21.0-1. Many entries have detached
  `.sig` sidecars; their signatures have not been verified. This is an
  availability spot-check, not the complete closure manifest.
- The official MSYS source index also lists exact-version archives and
  detached signature files for OpenSSH 10.6p1-1, MSYS2 runtime 3.6.10-4,
  gawk 5.4.1-1, coreutils 8.32-5, dash 0.5.13.5-1, filesystem
  2026.10.17-1, rebase 4.5.0-5, and MSYS zlib 1.3.2-1. Bash 5.3.015-2 is
  still absent from this index; its exact package release is resolved below.
- Bash retrieval follow-up: the official immutable Git for Windows package
  release tagged
  `2026-08-20T13-55-07.365148200Z` contains the exact
  `bash-5.3.015-2.src.tar.gz` (11,373,772 bytes), its detached `.sig`, and a
  GitHub release-asset SHA-256 digest `817a480aa08f0f112af9496a9335d3a48f4c479ef5e1b1740df6dcc76670d94a`.
  This resolves exact-version source availability without substituting `-1`.
  The archive has not been downloaded, locally rehashed, or signature-checked;
  pin the immutable release URL and verify those bytes/key before treating the
  source as validated. The earlier index-only “unresolved Bash” note is
  superseded for availability, not for verification.
- Git source clarification: the official MSYS source index lists upstream
  `git-2.56.1-1.src.tar.zst` at about 12 MB with a detached signature. The
  MinGit package-version list has no `git` row, so that archive is not evidence
  for the MinGit Git payload. The relevant direct artifact is the immutable
  Git for Windows package release containing
  `mingw-w64-git-2.56.1.1-1.src.tar.gz` (13,074,447 bytes) and its own
  signature; GitHub release metadata gives SHA-256
  `2a0769d21e3e3cec9216ddca920fe7d7efe274e7d1c14882003a2ce7d674c7b4`.
  Inspect that archive against the pinned Windows package recipe to confirm it
  carries the complete corresponding source set and no external source input
  was omitted. The earlier 391 MB figure was incorrect. Neither archive or
  signature has been downloaded or locally verified.
- GitHub release-asset metadata provides a promising immutable retrieval
  route for the rest of Git for Windows' exact-version source packages too:
  resolve the package/version to its release tag once, then record the
  immutable asset URL, reported size, and SHA-256 in Vapor's generated source
  manifest. The package-version-to-tag index is mutable, so the generated
  manifest must capture the resolved tag and digest rather than consult that
  index during later rebuilds.
- The older third-party MinGit 2.56.0.2 source list demonstrates useful split
  package-to-source aliases (GCC runtime families, Git subpackages, curl
  variants, winpthreads), but has multiple version mismatches against 2.56.1
  and cannot be reused as its source bundle or hash manifest.
- Next bounded step: generate a complete source-availability matrix from the
  pinned MinGit package-version list and a pinned Git-for-Windows collector
  revision. For each unique package, record source-package mapping, exact
  version, canonical source URL, archive format, SHA-256/signature, and whether
  the package source includes its build recipe and notices. Resolve missing
  exact versions through the Git-for-Windows source mirror. Only then retrieve
  the bundle, with explicit zstd support, and reconcile it against the actual
  MinGit file list. This does not change `distribution_eligible=false`.
- Evidence: [MSYS2 source index entries for GCC and curl](https://repo.msys2.org/mingw/sources/),
  [MSYS2 source index entries for Bash](https://repo.msys2.org/msys/sources/),
  [Git for Windows source mirror and format routing](https://github.com/git-for-windows/build-extra/blob/main/get-sources.sh),
  [version-mismatched downstream disclosure](https://apex.keibamusou.jp/opensource/).

### Managed Git portability and eligibility audit — 2026-12-05

- Confirmed in `Vapor/crates/vapor_core/src/git_native_build.rs` and
  `git_native_build/source_bundle.rs`: the source-bundle path distinguishes
  `.xz` from “everything else,” and the latter is passed to tar as gzip. It
  cannot currently inspect or extract `.zst` source archives. That is a real
  blocker for a MinGit source closure using current MSYS2 source artifacts;
  adding a format requires an explicit managed/declared decoder path and tests,
  not just changing the package filename.
- The Linux x86_64-musl Git candidate already has useful evidence: a pinned
  static payload, provider-mediated version/checkout/HTTPS smoke checks, source
  archives and notice files, and a hashed file inventory. Its
  `distribution_eligible=false` state is still correct. Before that gate can
  be reviewed, the inventory needs the exact managed Zig artifact and compiler
  hashes, target/sysroot identity and consumed sysroot inputs; complete link
  records including selected static archive members; a payload-to-component,
  source, and license/notice matrix; and runtime proof against the declared
  minimum Linux baseline. A cache-hit repeat does not replace an independent
  reproducibility build, which can wait until storage/time is available.
- This audit changed no provider or eligibility state. No Git payload was
  installed, published, or deployed; no clean build was run. Next concrete
  work: make the Windows source collector release-aware and format-aware, then
  produce the per-file ownership/source matrix; separately enrich Linux build
  provenance from the already cached candidate without rebuilding it.

- Linux provenance follow-up: the existing candidate records Zig 0.16.0 and the
  SHA-256 of `vapor-toolchain.toml`; that exact installed marker records the
  upstream Linux Zig archive SHA-256 `70e49664a74374b48b51e6f3fdfbf437f6395d42509050588bd49abe52ba3d00`.
  The current managed `zig` executable hashes to
  `2317bbb91798556d9d0f38aabdac23db83f0979b25f767259ae474546724087c`, but
  that executable digest is not in the candidate record. This narrows the gap:
  the pinned archive receipt exists, while candidate-bound compiler-byte and
  consumed sysroot-file evidence do not. Do not claim the current executable
  hash retrospectively proves the exact bytes used for the old build.

### MinGit source-closure path simplification — 2026-12-05

- Upstream MinGit already records the exact package-version set used for its
  package closure. `make-file-list.sh` writes `pacman -Q` for the same
  `package_list` it passes to `pacman -Ql`, then filters the resulting paths;
  the upstream source collector consumes that package-version file and maps
  known secondary package names back to their source package. This gives us a
  simpler conservative first route: collect one exact-version source archive
  for every unique package/source-package row, including extras, instead of
  first reconstructing a per-file owner map.
- Keep a final archive/file-list reconciliation as a useful verification and
  attribution aid, but do not make a full file-owner database a prerequisite
  for starting source retrieval. The source package set is intentionally
  overinclusive; any legal sufficiency conclusion still requires review.
- The current collector still needs UCRT package-name/source-package mapping
  and actual-format handling. Vapor's source-bundle parser lacks `.zst`
  support, while the exact MinGit package list includes Brotli 1.2.1-1, whose
  MSYS2 record exposes its corresponding source-only tarball as `.src.tar.zst`.
  The collector also depends on matching MSYS2/build-extra source recipes for
  secondary packages, so the exact release/source recipe mapping must be
  pinned before retrieval.

- Decoder refinement: `vapor_core` already depends on pure-Rust `ruzstd` 0.9.1
  and the `tar` crate. So the `.zst` path need not add a system zstd executable
  or a new native provider: the future source-bundle reader can decode and
  inspect the stream in-process with existing managed dependencies. It still
  needs bounded streaming/path validation tests. Keep the existing Linux
  candidate untouched while implementing this, because `source_bundle.rs` is
  part of the candidate recipe identity and changing it intentionally selects
  a new cache key.

### Linux Git candidate provenance detail — 2026-12-05

- The cached Linux candidate already contains pinned source archives and
  notices for Git 2.56.1, Make 4.4.1, curl 8.23.0, OpenSSL 3.5.9, and zlib 1.4.
  Its inventory records four explicit static archives, but not the selected
  archive members used by each executable. All `-ldl` requests remain
  unresolved, and the implicit Zig sysroot inputs are not tied to exact files.
- The build-local dependency archives are no longer present, so the existing
  candidate cannot be retroactively given archive-member link evidence. The
  installed Zig receipt records version and upstream archive SHA-256, but not
  candidate-bound compiler bytes or consumed sysroot files. The installed Zig
  tree can still be inventoried offline for license text; that alone does not
  prove which files the cached binaries consumed.
- The existing Linux source set is therefore available for review without a
  new build, but its redistribution gate remains closed. Exact archive-member
  attribution would require link-map/trace evidence from a future relink; that
  is distinct from, and does not justify, another clean workspace build.
- No payload was activated or published, eligibility was not changed, and no
  build was run. Evidence is in the existing candidate cache plus
  `Vapor/crates/vapor_core/src/git_native_build.rs`,
  `git_native_build/source_bundle.rs`, `git_native_build/link_evidence.rs`, and
  `cross_target_toolchain.rs`.

### Managed-tool execution check — 2026-12-05

- The installed Vapor CLI was invoked from the checked-out Vapor workspace for
  `sdk test`; it stopped before Cargo with `Vapor toolchain is not installed:
  missing_rustup`. The read-only `sdk toolchain status` likewise reports the
  pinned 1.97.0 toolchain as `missing_rustup`.
- The historical Rustup/toolchain files still exist under the older
  `~/.local/share/vapor/rustup-home` and `~/.local/share/vapor/rustup` roots,
  while the newer managed layout expects `tools/rustup/home`. The cached
  source-built CLI also rejects the current Steam-root `VAPOR_HOME` because it
  lacks the standalone `Vapor-Home.toml` marker. This confirms that the current
  installation cannot yet serve as a valid managed test harness; it is a
  setup/recovery integration gap, not a Rust test failure.
- No raw Cargo command was used. No root marker, toolchain, User Data, role, or
  installation state was changed. Do not repair this by creating a second
  layout or hand-running Cargo; restore the canonical Developer setup through
  Vapor after the managed Git bootstrap is available.
- At the time of this note, the planned `.tar.zst` regression test was not
  retained because the Steam-launched CLI could not reach the managed
  toolchain. This was superseded on 2026-12-05: the standalone release CLI and
  canonical User Data root successfully ran the Vapor-managed workspace test
  suite, and the `.tar.zst` reader plus regression tests were implemented and
  passed. See “Managed-Git continuation — source map and managed verification”.

### Managed-Git continuation — source map and managed verification — 2026-12-05

- Corrected the test-entrypoint diagnosis: the Steam-launched CLI used the
  Steam depot as `VAPOR_HOME` and reported `missing_rustup`; invoking the
  existing standalone release CLI with `VAPOR_HOME` set to its immutable
  release root and `VAPOR_USER_DATA_ROOT` set to `~/.local/share/vapor` finds
  Rust 1.97.0 as `present_unverified`. The Vapor-managed `sdk test` command
  then completed the workspace suite successfully. No raw Cargo command,
  install, toolchain repair, role change, or data move was performed. A Vapor
  CLI format command is not currently exposed, so the pinned Rustfmt binary
  from the existing managed toolchain formatted the touched source file.
- `provider git status` confirms the current Developer blocker remains exact:
  no managed Git is installed and no explicit provider is linked. The status
  command did not fall back to host PATH Git.
- Added `.tar.zst` source-notice reading to the existing Git source-bundle
  writer using already-declared `ruzstd` and `tar` dependencies. It streams the
  archive, checks every member path against the expected source root, reads
  only regular notice files, and enforces the existing per-file and aggregate
  notice-size limits. Two regression tests cover successful notice extraction
  and rejection of an unexpected archive root. The existing Linux Git
  candidate was not rebuilt; its recipe/cache identity will change only on a
  future candidate build.
- The local MinGit inventory contains 67 package records / 65 package names.
  Matching exact package versions against the public MSYS2 source indexes found
  44 distinct exact source archive filenames, each with a detached `.sig`
  sidecar; displayed index sizes sum to about 0.95 GB. This is availability
  metadata only: no source files were downloaded and none of those signatures
  were verified. The MSYS2 Git source archive alone is about 410 MB and is not
  interchangeable with Git for Windows' 13 MB immutable release source asset.
- Separate exact Git-for-Windows immutable release metadata identifies matching
  Bash and Git Credential Manager source archives with detached signatures;
  the Git packaging source asset was also confirmed. Their bytes and signatures
  remain unverified locally. A follow-up alias lookup maps both
  `libssh2-wincng` records to the exact official MSYS2
  `mingw-w64-libssh2-1.11.1-2.src.tar.zst` archive and its `.sig` sidecar.
  Three distinct source archives cover the remaining records: MSYS OpenSSL,
  UCRT OpenSSL, and Git for Windows `git-extra`. `git-for-windows-addons` is a
  subpackage of the `mingw-w64-git` base and shares its matching signed Git
  source archive, so it is not a separate source tree. Candidate archives for
  the three remaining bases were retrieved and their hashes matched the
  third-party publisher's checksum list; its page describes MinGit 2.56.0.2,
  not this 2.56.1.1 inventory. This does not independently authenticate the
  publisher or prove the archives built the newer payload. Keep both Git candidates
  `distribution_eligible=false`; no payload was activated, signed, published,
  or deployed.
- Next bounded work: do not download another full source set. Resolve the
  Git-extra recipe/source mismatch using the exact pinned Git-for-Windows
  commit and an authenticated source path, then verify signatures for the
  already identified Git/Bash/GCM archives and determine whether the complete
  MinGit closure can be redistributed without constructing a separate Windows
  Git build. Keep the existing Linux candidate unchanged.
- The immutable 2026-11-10 Git for Windows package release has an expanded
  asset listing. It contains the exact 12.5 MB `mingw-w64-git-2.56.1.1-1.src.tar.gz`
  plus detached signature (SHA-256 `2a0769d21e3e3cec9216ddca920fe7d7efe274e7d1c14882003a2ce7d674c7b4`),
  but no OpenSSL or `git-extra` source archive in that release. The package
  release therefore closes the Git package's own source, not the complete
  MinGit source closure.
- The Git-for-Windows `git-extra` recipe declares GPL and enumerates its source
  files with per-file SHA-256 values. The package version suffix `85f886165`
  identifies a `build-extra` commit, but that commit's current `pkgver()` view
  reports a different commit-count component; do not treat a matching short
  hash alone as authenticated provenance. A third-party source bundle now
  confirms the exact `git-extra` package version in its embedded `.SRCINFO`,
  and its SHA-256 matches the publisher's checksum list; independent
  authentication and payload linkage remain unresolved.
- Evidence: [immutable MinGit package release and source asset](https://github.com/git-for-windows/pacman-repo/releases/expanded_assets/2026-11-10T19-59-24.481979800Z),
  [Git for Windows `git-extra` recipe](https://raw.githubusercontent.com/git-for-windows/build-extra/main/git-extra/PKGBUILD),
  [commit `85f886165` and recipe diff](https://github.com/git-for-windows/build-extra/commit/85f886165bf9c422ffed7aebcded27c0b7a55630).
- Source-package relationship correction: `git-for-windows-addons` is a
  subpackage of the `mingw-w64-git` base package, so it shares that package's
  source recipe/archive; it is not an additional independent source tree. The
  pinned Git for Windows release provides a signed matching Git source
  archive. The two OpenSSL records likewise represent two source bases (MSYS
  `openssl` and MinGW `mingw-w64-openssl`), not three; their upstream source is
  the same OpenSSL release, but each package recipe/build patch set is distinct.
  Current MSYS2 package pages confirm those source bases and source-only
  archive naming, but show newer package revisions. The pinned inventory uses
  OpenSSL 3.5.9-1; third-party source archives for both recipes were streamed
  through SHA-256, matched against the publisher's checksum list, and inspected
  for embedded `.SRCINFO`, `PKGBUILD`, and patches. This does not authenticate
  the publisher or provide a detached signature.
- The APEX disclosure provides exact-version OpenSSL and `git-extra` source
  archives for MinGit 2.56.0.2, with versions matching those package records
  in the pinned MinGit 2.56.1.1 inventory. Streamed all three archives through
  SHA-256 and matched the disclosure's checksum list: MSYS OpenSSL
  `017077b0addd68b9d8aee34bd013e55746f822e7bd67833c07bc399c9e56e336`
  (53,252,605 bytes), UCRT OpenSSL
  `479e68e9cfaa11d5c0371c9bd92857bf29d2704bd4d57eac133f36466d9eba9b`
  (53,264,127 bytes), and Git-extra
  `a17b18ebe09ba357c798f8963497fd8086e4cc8a5f889e9a351a614d038cf331`
  (54,126 bytes). Inspected their archive members; the
  OpenSSL bundles contain `.SRCINFO`, `PKGBUILD`, and their patch sets, while
  Git-extra contains `.SRCINFO` and `PKGBUILD`. The embedded package metadata
  declares OpenSSL 3.5.9-1 and Git-extra 1.1.715.85f886165. This validates
  archive integrity against the publisher's list and package contents, but
  does not authenticate that publisher, prove a cryptographic signature, or
  establish that these source bundles were used to build the newer MinGit
  payload. A further recipe mismatch is visible in the prior local comparison:
  the archived Git-extra `PKGBUILD` byte-matched the earlier `build-extra`
  recipe at commit `34b4be3`, while commit `85f886165` changes the declared SHA-256 for
  `git-sdk.sh` from `43fe1b2d...` to `54e106b0...`. The archive's package
  metadata names `85f886165`, but its recipe predates that commit's source
  change. Treat this Git-extra archive as likely internally inconsistent until
  the archived `git-sdk.sh` member and its checksum are directly re-verified.
  Keep distribution eligibility unchanged.
- Evidence: [MSYS2 Git-for-Windows-addons package record](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-git-for-windows-addons),
  [MSYS2 UCRT OpenSSL package record](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-openssl),
  [MSYS2 OpenSSL package record](https://packages.msys2.org/packages/openssl),
  [third-party MinGit source disclosure and archive list](https://apex.keibamusou.jp/opensource/),
  [commit `85f886165` showing the changed `git-sdk.sh` checksum](https://github.com/git-for-windows/build-extra/commit/85f886165bf9c422ffed7aebcded27c0b7a55630),
  [official `PKGBUILD` at that commit](https://github.com/git-for-windows/build-extra/blob/85f886165bf9c422ffed7aebcded27c0b7a55630/git-extra/PKGBUILD).

### Windows managed-Git upstream acquisition — 2026-12-05

- `managed_git::ensure_installed` now takes the Windows path through the official
  pinned MinGit 2.56.1.windows.1 release, reusing the Vapor cache location and
  the pre-existing fixed SHA-256 check from `git_windows_archive`. It safely
  extracts regular files/directories into the shared `ManagedToolStage`, rejects
  path traversal, Windows device names, case-collisions, symlinks, oversized
  archives, and then reuses existing Git validation/transactional activation
  under `User Data/tools/git`.
- This is a direct upstream download, not a Vapor-hosted binary bundle. It
  preserves bundled notices and does not settle legal obligations of the setup
  flow; any Vapor-hosted redistribution still requires source/notice review.
  No live provider was activated; no role change, release, or publish occurred.
- TDD evidence: the Vapor-managed full workspace test first failed on the new
  missing extraction function as expected; after implementation it passed, and
  the follow-up run after path-hardening also passed. A later symlink test first
  failed because its ZIP fixture encoded a regular file, not a symlink; switching
  to the ZIP writer's explicit symlink API made the test exercise the intended
  case. A separate local-Git tar test now verifies executable mode survives the
  exact archive extraction path used by the Linux fallback. The full
  Vapor-managed workspace suite passed with the existing incremental test
  cache. The cached real MinGit archive has 378 entries and no symlink,
  special-file, or reserved-device-name paths. The test target ran on Linux, so
  Windows-native runtime/installation behavior is not yet verified.
- Next: validate end-to-end Linux Developer reconciliation and exercise Windows
  managed Git natively. Keep hosted Git redistribution blocked until the source
  and license review is complete.

### Linux local Git fallback — 2026-12-05

- Developer reconciliation now provisions the Vapor-managed build toolchain
  before Git. If the successfully verified stable release manifest includes a
  Git artifact, Linux still downloads and verifies that signed payload. If the
  manifest is valid but omits Git, Linux builds the already-pinned upstream
  sources through Vapor's existing Zig-backed local builder, then activates
  that candidate transactionally under `User Data/tools/git`. Network,
  signature, and manifest errors remain failures; they do not trigger a
  fallback.
- The fallback is local installation only. Its generated candidate remains
  `distribution_eligible=false`, in the disposable build cache, and is never
  added to the signed release or publication path. The current candidate was
  reused from cache key
  `7b7c34dcc2f7b7d9a186a10b01cd67f1d18a87837662c85b339c9c969fb792a4`; no Git
  rebuild occurred. Its archive is 25,409,663 bytes and its source bundle is
  68,682,713 bytes.
- The Vapor-managed full workspace test passed after the fallback wiring, using
  the warm incremental test cache. Targeted managed `rustfmt --check` and
  `git diff --check` passed. A focused tar extraction test confirms that the
  local candidate's executable mode is retained. No provider activation, role
  change, user-data mutation, release, or publish occurred. This makes the Linux
  path implementable but does not yet prove live Developer reconciliation; the
  Windows path has still not been compiled or run natively.

### Linux Developer setup and portable-profile checkpoint — 2026-12-05

- Installed/repaired the local Linux Developer environment through the current
  Vapor installer. Managed Git 2.56.1, Rust/Cargo 1.97.0, rust-analyzer,
  Linux/Windows GNU target toolchains, SteamCMD, and Tracy 0.14.0 now report
  ready. The setup repair exposed Tracy's PAX global tar header; the bounded
  extractor now accepts inert `comment` metadata, rejects path overrides, and
  reports unsupported member paths/types. The focused archive tests and the
  Vapor-managed full workspace test passed before the live retry.
- Cloned the missing `Vapor-Registry` source through Vapor-managed Git without
  overwriting existing checkouts. Built the current CLI incrementally through
  Vapor's SDK command and deployed it to the active local App Instance using
  Vapor's local deploy workflow. This was local-only; no release was published.
- Exported a secret-free Linux Developer desired-state profile to the canonical
  Vapor profiles directory. The profile correctly records Cargo targets,
  build cache, generated output, Cargo home, and Rustup home as present but
  non-transferable. It records source worktree changes as excluded rather than
  attempting to copy them.
- The exported profile is not yet a restorable snapshot: it sets
  `sources_complete=false`, and the restore validator rejects incomplete
  inventories. Live inspection found three clean but gitlink-divergent Platform
  submodules: Atlas expected `d2a9e72f…` vs checked out `51517ecf…`,
  Build Cache Server expected `a910cb6e…` vs `ca49f536…`, and Homepage Server
  expected `e74cc202…` vs `e2f0f9e…`. The other discovered nested pins and all
  registered source paths matched. Preserve these checkouts; do not move them
  or silently reset them. A follow-up should represent both the observed clean
  commit and the parent gitlink expectation so a restore can faithfully recreate
  the current setup while making the drift visible.
- OpenSSH remains absent as an on-demand Platform SSH feature dependency; it
  does not block the Developer environment. The Linux app itself is still on
  active release `0.5.0-pre-alpha-0.1.1`. Windows-native setup and clean restore
  remain unverified. Disk check after the local builds showed about 37 GiB free;
  no cache cleanup ran.
- No authored changes were discarded, no source checkout was reset, and no
  external release, publication, or deployment occurred.

### Portable profile source-drift restoration — 2026-12-05

- Corrected the portable profile contract: schema 2 records each repository's
  observed clean `HEAD` as the restore commit and separately records a nested
  repository's parent-declared gitlink. A clean checkout that differs from its
  parent pin is now restorable and carries an explicit diagnostic instead of
  making the entire profile unusable.
- Restore now fetches and checks out each observed divergent submodule commit,
  refreshes that commit's nested submodules, then verifies every recorded
  observed commit. Dirty worktree contents remain excluded. Unsupported or
  missing remote commits still fail restore rather than silently changing the
  requested state.
- Vapor-managed full Core workspace tests passed (234 tests); Vapor-managed
  CLI workspace tests passed (30 tests). The source-built CLI was incrementally
  rebuilt and deployed locally through `client deploy local`; the active
  executable timestamp advanced. No public release was produced.
- Re-exported the Linux profile: schema 2, `sources_complete=true`, with all
  three Platform gitlink divergences retained as diagnostics. A parser/restore
  preflight reached the symlink-root safety check, confirming the profile
  validates while making no checkout or user-data changes. A full restore into
  a separate machine/root remains untested. The exported profile contains no
  absolute filesystem paths or credential-like strings.

### Linux local Actions runner lifecycle checkpoint — 2026-12-05

- The already-approved `vapor-linux-x64-host` registration had succeeded, but
  its generated per-user systemd unit failed to load. Reproduced the exact
  cause with `systemd-analyze`: Vapor quoted the `WorkingDirectory=` value as
  if it were a command argument, and systemd treated the quote characters as
  part of the path.
- Split systemd path-setting escaping from command-argument quoting. The
  working-directory value is now unquoted, escapes spaces/control characters
  as `\xNN`, doubles `%` specifiers and backslashes, while `ExecStart` and
  `Environment` retain their quoted argument form.
- The regression assertion failed before the fix for the exact quoted-value
  mismatch. After the fix, the Vapor-managed full `vapor` workspace test passed.
  The Vapor CLI workspace test also passed. Local `client deploy local`
  promoted the source-built CLI; no release or remote deployment occurred.
- Re-enabled the existing runner registration through Vapor. The generated
  service now reports `LoadState=loaded`, `ActiveState=active`,
  `SubState=running`; `actions status` reports runner ID 21 online at GitHub.
  A live Vapor `disable-runner` → `enable-runner` cycle also succeeded and
  returned the same registration online. Disk remained at about 37 GiB free.
  No Actions job was dispatched; remove/re-register and Windows Task Scheduler
  behavior remain unverified.
- The runner is now operational on this Linux host. Windows runner lifecycle,
  Developer setup restore on Windows, and an end-to-end remote `local-build`
  workflow run are still unverified.

### Standalone Linux source-deploy checkpoint — 2026-12-05

- The first `client deploy local` attempt from the Superworkspace root failed
  source discovery because the Steam-launched CLI resolved an older relative
  repository name. Running from the actual `Vapor` workspace takes the direct
  workspace path instead.
- The Steam launch environment also exports `VAPOR_HOME` as the Loo Cast
  product directory. The source-built deployment authority expects the
  independent, marker-bearing Vapor launcher root, with the Steam product
  root supplied separately. With those roots identified for the deployment
  process, Vapor's incremental local build and promotion succeeded.
- Repeated the supported `client deploy local` operation through the promoted
  standalone Vapor launcher with both `VAPOR_HOME` and `VAPOR_PRODUCT_ROOT`
  unset. It completed successfully using the existing incremental targets
  (5.05 seconds for the final incremental pass). This verifies Linux local
  source deployment and managed Git lookup without Steam context; it does not
  verify a fresh install or a public release.
- The promoted standalone `vapor provider git status` reports Git 2.56.1 ready
  from Vapor User Data, and `vapor-installer dev-env status` reports Developer
  with Git, Rust/Cargo, Linux and Windows GNU targets/linkers, SteamCMD, and
  Tracy ready. OpenSSH remains missing as an on-demand feature.
- `vapor-installer source status` now reports all four registered sources and
  their actual Git worktree states through the managed provider when invoked
  from the standalone launcher with Steam environment removed. The earlier
  failure was inherited `VAPOR_HOME` pointing at the Steam product, not a Git
  readiness or checkout problem. Existing dirty trees remain untouched.
- The host still has about 36 GiB free. No clean build, data move/cleanup,
  remote publication, deployment, or Windows switch occurred. Windows-native
  restore, Git activation, and runner lifecycle remain unverified.

### Linux setup-recovery follow-up — 2026-12-05

- The live `setup inspect` reports Developer role and managed Git 2.56.1 ready;
  OpenSSH is still absent. A portable setup export succeeds and records the
  observed repository commits while excluding dirty file contents.
- The live source graph is incomplete because the checked-out Atlas,
  Build-Cache-Server, and Homepage-Server submodules differ from the committed
  Platform-Server gitlinks. Those submodules are clean, so this is a committed
  checkout divergence rather than uncommitted child edits. The exporter still
  reports a complete portable pin set; that means the current observed pins
  are exportable, not that the parent gitlinks match.
- `setup inspect` previously emitted no explanation for this mismatch. Added
  recursive parent-gitlink diagnostics in `vapor_core::setup_profile` and a
  unit test for the exact checkout-versus-parent-pin message. The initial test
  run failed on the missing diagnostic helper; the subsequent Vapor-managed
  full workspace test passed. Existing unrelated compiler warnings remain.
- A separate SSH identity exists by file metadata under
  `~/Vapor/user-data/platform/ssh-access`, while the active inspector and
  PlatformAccess resolver currently check `~/.local/share/vapor/platform/ssh-access`.
  The key contents were not read or used, and no files were moved. Assigning a
  single explicit owner/resolver to this preserved SSH/Studio state is still
  open; do not generate or use a duplicate key until resolved.
- A local `client deploy local` attempt compiled the updated dev application,
  then stalled during promotion and was interrupted. Promotion was not
  confirmed; no public release, remote deployment, source realignment, or
  cache cleanup occurred.

Follow-up later on 2026-12-05:

- The SSH-state mismatch is now resolved without moving or reading the key:
  PlatformAccess and setup inspection prefer an existing active-data SSH
  directory, otherwise reuse the already-existing
  `~/Vapor/user-data/platform/ssh-access`; managed OpenSSH acquisition stays
  under active Vapor User Data. New installs still default to active User Data.
  Setup inspection now prints the selected state root.
- The Vapor-managed full workspace test passed with the resolver and source
  diagnostics changes. The test profile had to compile dependencies on its
  first run; subsequent runs were incremental. Existing unrelated warnings
  remain.
- `client deploy local` completed after its release promotion step finished.
  Live standalone `setup inspect` now reports the preserved SSH private/public
  key as present under `~/Vapor/user-data/platform/ssh-access`, while correctly
  reporting no pinned known-hosts file. No request or SSH connection was made.
- Live inspection confirms managed Git is ready. The source graph remains
  incomplete only because of the three clean Platform Server submodule
  gitlink mismatches above; all three observed child commits were found in
  their respective GitHub repositories, so the portable profile's current
  observed pins are remotely available. The mismatch is not source loss, and
  the children were not realigned. Windows inspection and runtime behavior
  remain outstanding. No public release, server deployment, source movement,
  cache cleanup, or destructive operation occurred.

### Git ownership pivot — 2026-12-05

- The previous managed-Git exploration is closed. Vapor will not build Git
  from source, package upstream MinGit, download or activate a Git payload,
  keep Git build artifacts, or remove Git during Vapor teardown.
- Developer readiness now resolves a compatible host Git executable on `PATH`
  and requires Git 2.30.0 or newer. If absent or too old, setup stops before
  acquiring Developer tools and reports OS package-manager installation
  guidance. Installing/removing the system package remains the operator's
  decision; Vapor leaves host package state alone.
- The signed release verifier ignores the legacy `managed_git` manifest field
  for compatibility with older signed releases. New Vapor behavior does not
  consume that field or expose Git as a release payload.

### Portable restore origin and staging cleanup follow-up — 2026-12-06

- Portable source inventory now records each checkout's effective Git origin
  when available, including initialized submodules, rather than preferring a
  possibly relative `.gitmodules` declaration. If an origin is unavailable,
  the declared URL remains a fallback; supported relative child URLs are
  resolved against the parent origin in the exported profile.
- Restore now verifies origin as well as commit for every nested repository.
  Legacy `./` and `../` submodule URLs are resolved relative to their immediate
  parent remote using Git's documented path rules. A nested checkout at the
  expected commit but with a different origin is rejected without modifying
  it.
- Restore staging cleanup now reports leftover paths on clone, provisioning,
  and activation failures instead of claiming cleanup succeeded. It also warns
  if empty staging containers remain after successful activation.
- Added CLI tests for nested relative URL resolution, nested-origin mismatch,
  and cleanup failures. Vapor-managed CLI tests passed (66 CLI tests plus 2 SDK
  CLI tests); full Vapor workspace tests also passed. First iterations exposed
  compile/test issues in the new paths; these were corrected before the passing
  runs. Existing unrelated compiler warnings remain.
- No changes were committed or pushed. Existing dirty source trees were left
  intact; no deployment, publication, data movement, or cleanup was performed.
- Remaining restore limits: native Windows and fresh-machine end-to-end restore
  have not been verified. Source-state save and Superworkspace marker creation
  are separate filesystem operations, so an I/O failure between them can leave
  a marker without matching registered state; this low-frequency consistency
  window remains open for a focused transactional fix.
- The Linux host already has `/usr/bin/git` 2.56.0, so no download, build,
  install, or role change is needed here. The old Vapor-managed Git runtime
  and native-build cache were removed from their exact paths after the updated
  Developer setup path compiled. This reclaimed about 1.86 GB; Rust's Cargo
  registry and target caches were left intact.
- The resolver accepts Git for Windows' dotted vendor version format, such as
  `2.56.1.windows.1`, and preserves that version in status output. Its focused
  unit test covers that format. Windows runtime behavior remains unverified;
  no MinGit payload will be bundled.
- Release preparation, publication, and Artifact serving no longer accept or
  publish a Git payload. Legacy signed manifests may still contain the old
  field, which is ignored for compatibility. The old private Git directory
  remains only in teardown cleanup so a future repair/uninstall can remove an
  installation created by an earlier Vapor version; it does not target system
  Git.
- Local checks: the changed client/Core sources compiled incrementally; three
  focused release pipeline Python suites passed (6 tests total), shell syntax
  checks passed, and both Client and Platform `git diff --check` passed. Full
  Rust tests and a live Windows check remain unverified. Local promotion was
  blocked by the installed app directory lacking `Vapor-Home.toml`; the
  installed shell's saved role string is also stale, so it could not run the
  managed format/test commands. Neither saved state nor unrelated dirty work
  was modified.

Restore hardening follow-up on 2026-12-06:

- Portable profile export now resolves `./` and `../` submodule URLs against
  the immediate parent repository URL, so relative `.gitmodules` URLs no longer
  make otherwise complete profiles unrestorable. Nested URLs that traverse
  above the URL root remain incomplete.
- Restore now rejects symlinked/non-directory ancestors before validating an
  existing checkout. Errors while preparing a later checkout now clean earlier
  staging containers, while a path that failed reservation is never removed.
- Partial restore errors now state that Developer tools were configured before
  source activation/registration failed.
- Added tests for relative URL export and completeness (including nested
  relatives and URL-root traversal), symlinked ancestors, staged-container
  cleanup, and partial-state messaging. Vapor-managed `test --project
  vapor-cli` passed (69 CLI tests and 2 SDK CLI tests); `test --project vapor`
  completed successfully. Existing unrelated compiler warnings remain.
- No changes were committed or pushed; broad existing dirty changes were
  preserved. Native Windows and fresh-machine end-to-end restore are still
  unverified.

Portable restore path-policy follow-up on 2026-12-06:

- Portable paths now enforce both a 255-byte UTF-8 component bound (common
  Linux filesystem limit) and a 255-unit UTF-16 bound (Windows limit), so a
  profile cannot pass on one host while exceeding the other host's filename
  component capacity.
- Windows filename control rejection is limited to U+0000–U+001F; C1 controls
  are no longer rejected merely because Rust classifies them as controls.
- Added coverage for a C1 character and a multibyte component that passes the
  UTF-16 bound but exceeds the Linux byte bound. Test-first runs separately
  caught the old C1 over-rejection and missing byte cap; one byte-cap red run
  also hit an unrelated flaky temporary-Git `Text file busy` test. After the
  fix, Vapor formatting and the full Vapor workspace test passed (234
  `vapor_core` tests, with the workspace command completing successfully).
  Existing unrelated compiler warnings remain.
- Read-only sub-agent review found and confirmed the byte-length issue before
  the fix; an independent final review found the component rules coherent. The
  Unicode case folding/canonical spelling policy remains deliberately
  conservative and may reject rare names that a particular Windows volume
  could distinguish.
- Final read-only review found the component grammar coherent, while noting
  that absolute destination length depends on the selected Vapor home and
  Windows long-path/Git configuration; 8.3 short-name aliases depend on the
  destination volume; and repository-internal Git filenames are not covered by
  profile-path validation. These are not statically decidable from the portable
  profile. A second read-only review recommends any total-path check be a
  Windows restore-time preflight using the actual canonical root and generated
  staging path; Git for Windows also has its own `core.longpaths` behavior.
  Short-name alias collisions are likewise destination-volume-specific. Git
  tree-internal filenames remain outside profile validation and may still make
  a checkout fail; restore must surface that actual Git error and staging
  cleanup outcome clearly.
- No changes were committed or pushed. Native Windows and disposable
  fresh-machine restore remain unverified; broad pre-existing dirty changes
  were preserved.

Core-owned portable restore follow-up on 2026-12-06:

- Portable Developer restore orchestration now lives in `vapor_core`; the CLI
  reads and decodes the profile, calls Core, and renders its report/error.
  Core resolves system Git before side effects, verifies and stages missing
  repository trees before Developer provisioning, preserves matching existing
  trees (including local edits), then activates, registers sources, and
  reconciles RustRover. Results and errors carry partial-activation and
  staging-cleanup state.
- Activation now goes through a narrow `vapor_atomic_fs` platform adapter:
  Linux uses rustix `RENAME_NOREPLACE`; Windows uses `MoveFileW` without a
  replace-existing mode. A focused test confirms an existing destination and
  its contents survive, and a Windows-only test covers an empty raced-in
  directory (the case that standard Windows rename can replace).
- Vapor-managed `fmt --project vapor` and `fmt --project vapor-cli` passed;
  `resolve-lockfile --project vapor` refreshed the Linux-only rustix dependency;
  `test --project vapor` passed (Core workspace completed), and
  `test --project vapor-cli` passed (61 CLI tests plus SDK CLI tests).
- An independent review caught that standard Windows directory rename can
  replace an empty destination; the adapter above replaces that implementation.
  The Vapor Shell exposes no target override, so the Windows-specific test was
  added but could not be run or cross-compiled here. Native Windows execution
  and a disposable fresh-machine end-to-end restore remain unverified.
- No changes were committed or pushed; the surrounding dirty Core and CLI
  source trees were preserved.

## Explicit native dual-platform release gate — 2026-12-06

- The stable release workflow no longer publishes on a push to `main`. Manual
  dispatch now distinguishes candidate validation, workspace checks, and an
  explicit `publish` operation; only `main` can request publication.
- The Windows lane builds and stages only the Windows target. A reusable call
  to the Vapor-managed Linux workflow builds and stages Linux from the exact
  same Client commit. Package assembly verifies matching signed-bootstrap
  versions and both target trees, then combines those target outputs.
- Signing/publication requires both native build lanes and package assembly in
  the same run. Candidate and workspace-check runs cannot sign or publish. The
  native Linux and Windows sidecar-free setup checks remain in their respective
  platform lanes; publication retains detached Windows setup verification.
- Local checks passed: both YAML files parse, targeted workflow assertions
  pass, all 7 focused published-Windows-setup verifier tests pass, and shell
  syntax/whitespace checks pass. `actionlint` is unavailable; no hosted run was
  dispatched. Read-only sub-agent reviews found no blocker and recommended an
  independent `main`/`dev` ref guard in the reusable workflow; that guard is
  now present.
- Changes remain uncommitted and unpublished in the already-dirty Client
  checkout. The broader pre-existing local changes were preserved. Do not treat
  this as a verified release until the candidate workflow passes on GitHub.

## Restored-source registration failure-window follow-up — 2026-12-06

- Independent review found that an `AlreadyExists` race could treat a directory
  or dangling symlink at `Superworkspace.vapor.toml` as a valid marker. Marker
  adoption now uses `symlink_metadata` and accepts only a regular file, both
  before creation and after an exclusive-create collision.
- The review also found that a marker created immediately before a failed
  workspace scan was not reported as partial initialization. That path now
  reports the retained marker and leaves prior source-state bytes untouched.
- Regression coverage includes an invalid marker-path directory and a failed
  scan after marker creation, in addition to the prior injected source-state
  save failure. Vapor-managed formatting passed; `test --project vapor` passed
  the full workspace, including 249 `vapor_core` tests. The one earlier red run
  was the expected test-first failure before the marker-path fix.
- No clean build, live setup change, commit, push, publication, or deployment
  was performed.

## System-Git setup prompt follow-up — 2026-12-06

- The existing provider already rejects absent or old host Git before any
  Developer provisioning, and emits system-package guidance without bundling or
  removing Git. The Installer now surfaces that prerequisite while Developer
  is selected, explains that Git remains OS-owned, and offers a copy-only
  command for known Linux distribution families or Windows winget. Vapor never
  runs the package command.
- Unknown Linux distributions receive generic package-manager guidance. The
  mapping is covered for Debian/Ubuntu, Fedora, Arch, openSUSE, and Alpine.
- Vapor-managed `fmt --project vapor` and `test --project vapor` passed (Core
  workspace includes 249 tests). The Installer workspace initially required a
  lockfile refresh because its existing lock did not yet include
  `vapor_atomic_fs`; `resolve-lockfile --project vapor-installer` added that
  local dependency, then Installer formatting and tests passed (9 tests), and
  its UI compiled successfully.
- No system package was installed, no setup role changed, and no release,
  commit, push, or deployment occurred.

## Git prerequisite and restore failure-report follow-up — 2026-12-06

- Corrected the Git diagnosis path: a missing Git installation now receives
  install-only guidance; a detected Git below `2.30.0` receives update guidance
  for the host package manager; a detected executable with a failed or
  unrecognized version check receives repair guidance instead of being called
  missing. The Installer labels the copied Linux command
  as install-only and separately explains how to update an existing package.
  Windows keeps its explicit WinGet upgrade command and system-installer
  fallback. Vapor still never installs or removes OS packages.
- Added full Core restore lifecycle tests for two partial-state boundaries:
  a destination created after provisioning starts is preserved and left
  unregistered when activation refuses to overwrite it; a RustRover failure
  after source registration reports the completed setup and leaves the
  registered checkout discoverable.
- Vapor-managed `fmt --project vapor`, `fmt --project vapor-installer`,
  `test --project vapor`, and `test --project vapor-installer` passed. The
  Core suite includes missing-versus-outdated-versus-unusable Git checks and
  restore lifecycle cases; Installer's 16 Core and 9 UI tests passed. A first
  run caught a mismatch in the new repair-message wording; the message was
  aligned with the assertion and the full Core suite passed on rerun.
  `diff --check` passed for both nested repositories and the parent checkout.
  Existing unrelated compiler warnings remain.
- No live setup or system packages changed. No clean build, commit, push,
  publication, or deployment ran. The working tree remains broadly dirty from
  pre-existing umbrella work; preserve it. Native Windows restore/install
  validation remains a user-machine gate.

## Tracy ownership-path correction — 2026-12-06

- Root cause: `ManagedTracyToolset::discover` takes a User Data root, but
  Developer-environment discovery passed the versioned App Home. Setup
  provisioning and `tracy analyze` therefore could install/find Tracy in a
  different tree from the one setup inventory checks.
- Added `ManagedTracyToolset::discover_for_installation`, which resolves the
  installation's canonical User Data root. Developer setup/repair and saved
  trace analysis now use that entry point. A separate-temp-root regression
  test asserts that both profiler and analysis paths resolve under User Data,
  never App Home. The test first failed at compile time because the required
  installation-aware entry point did not yet exist; after implementation,
  `fmt --project vapor` and full `test --project vapor` passed.
- Read-only inspection found the old duplicated Tracy directories still
  present: the App Home release tree has the earlier profiler copy, while
  canonical User Data has the managed Tracy versions. Neither was deleted or
  moved; deciding whether and how to prune the stale copy is a separate
  cleanup operation. No tool was installed by the test.
- The prepared disposable CLI-restore fixture is not safe to run as-is:
  restore intentionally strips Git URL-rewrite environment variables, so a
  `file://` remote cannot work around the profile's HTTP(S)-only validation;
  its proposed tools symlink could also let reconciliation write into live
  User Data. A true isolated CLI run would need an isolated App Home, User
  Data, and tool payloads plus a loopback HTTP Git endpoint. The fixture has
  not been run and was removed after inspection (248 KB only); the live setup
  remains untouched. Core restore lifecycle tests remain the available
  evidence for this checkpoint.

## Live portable-profile export check — 2026-12-06

- Exported the current Developer setup to a temporary file with Vapor's
  portable export command, inspected its structure, then removed the file.
- The exported schema-3 profile reports complete source data, six registered
  relative source paths, three root repositories with 15 nested pins, the
  current Rust toolchain pin, and zero diagnostics. The active source path is
  relative. It marks the dirty Client source as having local changes excluded;
  the profile contains no absolute root paths or credential-bearing remote
  URLs. It declares 13 managed-tool entries and five derived-data entries.
  This validates export shape and completeness, not restoration on another
  machine or transfer of uncommitted changes, credentials, or build outputs.
- No role, source, tool, or live User Data changed. The temporary profile was
  deleted after inspection.

## Managed-tool backup cleanup — 2026-12-06

- Disk inspection found two old `llvm-mingw-previous-*` directories, each
  around 391 MB. Both held copies of the active Zig 0.16.0 tool bundle: one
  differed only in Vapor's marker file, and the other lacked that marker.
  The directory name came from the shared cross-toolchain promotion helper;
  the copies were not active LLVM MinGW installations.
- Removed those two obsolete rollback copies after verifying the active Zig
  executable and current LLVM MinGW installation remained present. This
  reclaimed about 782 MB without touching sources, build outputs, or the live
  setup.
- Fixed the shared replacement helper to name rollback copies for the actual
  tool and, after a successful promotion only, retain the immediate previous
  bundle while pruning older bundles for that same tool. Failed promotions
  still restore the prior active bundle and exit before pruning; other tools'
  backups are untouched. A regression test covers Zig naming, one-deep
  retention, and isolation from LLVM MinGW rollback directories. The full
  Vapor workspace tests pass with the new regression and restore-preflight
  tests included.

## Restore destination preflight — 2026-12-06

- A read-only restore audit found that destination safety was checked only
  when source state was registered, after source staging and Developer tool
  setup. Restore now validates the selected Superworkspace against active App
  Home and User Data before resolving Git or performing filesystem/tool/IDE
  side effects.
- Added a regression test with a fully isolated temporary User Data root. It
  asserts that an unsafe destination is not created and clone, tool setup, and
  IDE reconciliation callbacks are never invoked. The first run reproduced
  the late rejection. That first test fixture initially inherited the live
  XDG User Data path and created an empty test-only directory; I removed that
  exact empty directory, isolated the fixture fully, and verified the active
  setup has no test residue. After the preflight fix, Vapor formatting and the
  full Vapor workspace test suite passed.
- Restore profiles record their exported app release and managed-tool pins,
  but the current restore path reconciles tools for the running release and
  does not enforce those historical pins. The profile therefore describes
  state but is not yet a byte-for-byte toolchain lock for disaster recovery.
  Do not claim exact version reproduction until an explicit compatibility and
  pin policy exists.
- RustRover remains project-local and is reconciled after Vapor-managed source
  and setup operations. It does not continuously watch for new Cargo manifests;
  discovery intentionally follows registered Vapor workspace declarations.
  A visible, repeatable rescan/registration path is the next scoped IDE
  improvement. No automatic global IDE settings or unregistered crates were
  changed.
- Live Linux inspection reports a valid Developer role, complete six-root
  source registration, system Git 2.56.0, and the pinned Rust 1.97.0 toolchain.
  The current source root is dirty, so it remains preserved. The managed
  OpenSSH provider reports missing, and Platform SSH `known_hosts` is absent;
  private/public key files are present. `ide status` and `ide repair --dry-run`
  both report the established `~/Vapor` project files current, with no writes.

## Full-erasure ownership tightening — 2026-12-06

- A focused uninstall review found that full erasure treated any existing
  historical `Vapor` directory under the platform's standard data/config
  paths as Vapor-owned and recursively removed it. A folder name alone does
  not establish ownership.
- Legacy roots are now classified by a valid `Vapor-Home.toml` identity and
  schema. Verified homes remain explicit removal targets; unmarked, malformed,
  or differently identified roots are shown in the preview and preserved.
  The resulting plan/report keeps the deletion and preservation lists
  distinct, and the CLI/GUI labels now match behavior.
- Removed the dormant `C:\VaporTools` and legacy-root recursive deletion
  targets from Installer's unconnected full-erase helper; it now only targets
  the validated Vapor Home. The active Core erase still owns User Data and
  declared source cleanup.
- The regression fixture includes an unrelated file in an unmarked legacy
  directory and a valid marked Vapor home. It verifies only the marked home is
  eligible for erasure and the unmarked path is classified for preservation.
  The test was first run before implementation and failed because the new
  classifier did not exist. Vapor Core formatting and the full Vapor workspace
  test suite passed; Vapor Installer formatting and its full test suite passed
  as well. These were local tests, not native Windows execution.
- A separate static Windows restore review found that system Git is not given
  a per-process `core.longpaths=true` override and restore tests do not cover a
  deep Windows path. It also cautions that Git configuration alone cannot
  prove Vapor's own filesystem calls or executable manifest support. Vapor's
  Git provider now prepends `-c core.longpaths=true` to every Windows Git
  invocation, without modifying global config; Linux invocation arguments stay
  unchanged. A provider test covers the platform-specific argument ordering,
  and the full Vapor workspace suite passes. Native Windows restore through
  clone, submodule, activation, registration, and cleanup remains unverified.

## Restore version transparency and branch changes inspection — 2026-12-06

- Portable Developer restore now compares export-time version observations
  against the current setup after reconciliation. Its report surfaces changed
  Vapor release, Rust toolchain, and managed-tool versions, plus observed
  tools that are no longer installed. Unavailable comparisons are described as
  unavailable; they never fail restore. The CLI explicitly says export-time
  versions are observations and restore follows current Vapor policy, so the
  profile does not imply byte-for-byte historical tool replay.
- Added Vapor-native `branch changes [--repository NAME ...]` as a read-only
  inspection step before commit/stage workflows. It reports staged, unstaged,
  untracked, and conflicted paths across all or selected registered
  repositories; staged and unstaged sections include Git short diff summaries.
  NUL-delimited Git output is parsed so spaces/newlines and rename source paths
  are preserved safely, with control characters escaped for terminal display.
  One unavailable repository does not suppress the rest. It does not stage,
  commit, fetch, or contact remotes.
- Verification: `fmt --project vapor`, `fmt --project vapor-cli`,
  `test --project vapor` (full Vapor workspace tests), and
  `test --project vapor-cli` (full CLI workspace tests) passed. Regression
  tests first failed before their respective implementations for missing tool
  observations and branch preflight guards. Follow-up review found that the
  two-commit `merge-tree` form needs Git 2.38+, despite Vapor's Git 2.30
  minimum; divergent merge previews now explain that narrower requirement
  while fast-forward remains supported. Preflight also recognizes paused
  rebase and sequencer directories through worktree-aware `rev-parse --git-path`
  resolution. Documentation now clarifies that merge preview leaves refs,
  index, and worktree unchanged, while Git may write unreachable tree objects.
  No native Windows run, live restore, commit, push, publish, or deploy was
  performed.
- Added `branch stage --repository NAME --path PATH ...` and
  `branch unstage --repository NAME --path PATH ...` plus
  `branch commit --repository NAME --message MESSAGE --path PATH ...`. Stage
  and unstage affect only the selected index paths; unstage leaves working-tree
  contents intact, including new files. All three commands
  require one registered repository and explicit repository-relative paths;
  pathspecs are literal, absolute/traversal/duplicate paths are rejected, and
  Git operation-in-progress states block staging and committing. Commit also
  requires selected paths to be staged with no further unstaged edits, then
  uses Git's path-limited commit mode so unrelated staged changes stay staged.
  Configured identity, hooks, and signing remain in effect. Neither command
  contacts a remote.
- Verification: CLI formatting and the full CLI test workspace pass. Scratch
  repository tests verify path-scoped staging, preservation of an unrelated
  untracked file, unstage behavior for tracked and new files, and committing
  one selected path while an unrelated staged path remains staged. Path
  validation and command parsing are covered. Core
  formatting and the full Core workspace test pass after the restore-note fix.
- Added `branch push preview` and explicit-token `branch push confirm` for one
  selected repository and branch ref. Preview checks one fast-forward update;
  confirmation recomputes the plan, pins the reviewed commit object, and uses
  an expected-value lease for the observed remote tip. It refuses mirror
  remotes, multiple URLs, differing fetch/push endpoints, configured push
  options, and custom upload/receive-pack commands. It validates one endpoint
  through the configured remote alias so credential-bearing URLs do not enter
  process arguments; remote failures suppress raw stderr. Preview skips the
  pre-push hook, while explicit confirmation runs it once. Git remains the
  provider and Actions remains outside local work.
- Regression tests use scratch bare remotes, including a branch advance in the
  final confirmation race window and distinct fetch/push URL refusal. Vapor's
  managed formatter passed; the full CLI suite passed (93 CLI tests and 2 SDK
  CLI tests). No real remote was contacted and no commit/push/publication was
  performed. The new push commands are not present in the currently installed
  older shell build.
- Separate read-only review found no blocking issue. A follow-up review of the
  quoted and dotted subsection handling confirmed the added regression checks
  exercise Git's config syntax correctly. Preserve unrelated work and do not
  stage or push this combined checkout without explicit authorization.
- Remaining: inspect current diff ownership against the already-dirty worktree.
  ownership against the already-dirty worktree. Preserve unrelated work and
  do not stage or push this combined checkout without explicit authorization.
  Native Windows restore and cross-platform path behavior remain owner-machine
  verification gates.

- Added explicit `branch refresh --repository NAME --remote REMOTE`. It uses
  one configured remote alias and an explicit branch-only refspec, refusing
  missing or ambiguous fetch URLs and custom `upload-pack`. Tags, pruning,
  submodule recursion, `FETCH_HEAD` writes, and automatic maintenance are
  disabled; stale tracking refs and local branch/checkout/index/worktree state
  are preserved. Status and task operations still do not fetch implicitly.
  Scratch bare-remote tests cover these side effects and configuration errors.
- Vapor-managed CLI formatting and tests passed (98 CLI tests plus 2 SDK CLI
  tests). Independent read-only review found no implementation blocker; it
  caught stale workstream text, which is now reconciled. No real remote was
  contacted, and no commit, push, publish, or deploy occurred.

- Extended `branch task show ID` to report the linked branch's configured
  upstream and cached ahead/behind counts even when it is not checked out.
  It distinguishes no upstream from a configured upstream whose local tracking
  ref is missing, and labels cached divergence as potentially stale pending an
  explicit refresh. This is read-only/offline and does not define task
  completion or retirement.
- Scratch bare-remote tests cover off-checkout divergence and verify a later
  remote-only advance remains invisible until a separate fetch/refresh. The
  divergence test uses asymmetric counts (2 ahead, 1 behind) to verify their
  labels. The Vapor-managed formatter passed; the full CLI suite passed (100
  CLI tests and 2 SDK CLI tests). No real remote was contacted.

- Added read-only `branch diff --repository NAME [--staged | --unstaged]
  [--path PATH ...]` to show actual staged and unstaged tracked patches for
  one registered repo. It defaults to both, restricts optional paths literally,
  refuses unsafe paths, and disables external diff/textconv. Untracked contents
  remain discoverable through `branch changes`; no local state or remote is
  touched.
- Parser/host-entry tests and scratch Git tests cover staged vs unstaged patch
  separation, literal wildcard paths, unsafe traversal rejection, no state
  mutation, and escaped terminal control characters from repository content.
  The Vapor-managed formatter passed; all 104 CLI tests and 2 SDK CLI tests
  passed. Independent review caught the terminal-control issue, which is now
  fixed and covered. No live remote was contacted.

- Added read-only `branch log --repository NAME [--branch BRANCH] [--limit N]`
  for bounded local history. Branch selection resolves only exact local branch
  refs; arbitrary revisions and remote-tracking refs are refused, the result
  count is capped at 100, and commit-subject controls are escaped. A scratch
  repo test covers selected branch, newest-first limit, missing branch, and
  invalid limits. Vapor formatting and all 107 CLI tests plus 2 SDK CLI tests
  pass. No remote was contacted.
- Added the conflict workflow to the local Vapor branch lifecycle. A reviewed
  conflict-bearing integration preview remains read-only; only its matching
  confirmation can start a merge, and only for one selected repository. Vapor
  shows bounded base/ours/theirs content for one unresolved path, supports an
  explicit ours/theirs choice (including a side deletion), and allows manual
  edit plus staging only for unresolved paths while a merge is active. Task
  continue/abort first verifies the active merge's target and source against
  the saved task; continue requires a resolved index and verifies the resulting
  two-parent commit. Scratch Git tests cover preview, explicit resolution,
  deleted-side resolution, manual staging restrictions, mismatch refusal,
  abort restoration, and continuation. The Vapor-managed formatter passes;
  all 115 CLI tests and 2 SDK CLI tests pass; the native CLI build and one-shot
  help smoke checks pass. Independent read-only review found no blocker. No
  live repository merge, remote contact, commit, push, publication, or deploy
  occurred.
- Added `branch task checkout ID --repository NAME` so a saved task branch can
  be resumed through Vapor after switching away or integrating it. It resolves
  only an existing branch linked to that task and registered repository, and
  refuses dirty worktrees, active Git operations, or ignored-file overwrite
  collisions. It does not create refs or contact a remote. Scratch tests cover
  successful switch and no-op, dirty and in-progress refusal, and preservation
  of colliding ignored data. Parser and one-shot routing are covered; Vapor's
  managed CLI formatter and tests pass (120 CLI tests plus 2 SDK CLI tests), as
  does the native CLI build and one-shot command help smoke check. No live branch
  was switched; no remote was contacted.

- Fixed a blocker in selected-path commits: a staged submodule gitlink can now
  be committed when the child repository contains unrelated dirty files. The
  selected gitlink must still match the child's current HEAD; the fix only
  stops treating child dirt as an unstaged edit to the parent gitlink. A
  scratch-repository regression test covers successful commit plus preserved
  child dirt. The CLI suite passed (121 CLI tests plus 2 SDK CLI tests).
- Published the component change as `Vapor-CLI` commit `4515a48` on `dev`,
  deployed the updated `vapor_cli` binary into this Linux Vapor installation,
  then committed and pushed the tested SDK/component pointers to
  `Vapor-Client/dev` as `e377893`.
- Ran the current Vapor workspace through Vapor-managed `sdk test`; all 582
  tests passed across 39 test suites. The initial test-profile compile took
  1m35s and populated the managed incremental target; the confirming run reused
  it and finished in seconds. Compiler warnings remain for obsolete/dead
  helpers, including legacy Steam cleanup code; these did not fail tests.
- A read-only audit confirmed that Vapor has no authenticated local GitHub API
  provider for pull-request/check/review operations. The existing public
  release client and Platform SSH identity are not suitable substitutes. PR
  coordination remains the next remote-workflow gap; do not silently invoke
  `gh` as a hidden fallback. A dedicated GitHub authorization/provider design
  is needed before implementing authenticated PR creation.
- The Client release workflow change is committed and pushed on `dev` as
  `46a41c5`. The dispatchable candidate path was queued as Actions run #69
  (`47702385691`) on `dev`; this is not a publish request, and the result has
  not been observed. Stable publication remains explicitly gated on native
  Linux and Windows build/smoke stages.

## 2026-12-06 concrete lifecycle checkpoint

- Committed and pushed `Vapor/dev` `0bbe752` with the shared Developer profile
  restore lifecycle, system-Git resolution, atomic source activation, and
  removal of the local Actions runner APIs/dependency. The corresponding
  `Vapor-CLI/dev` commit `d190eac` routes `setup restore` through Core.
- Committed and pushed `Vapor-Installer/dev` `877d8da` with OS-owned Git
  guidance, runner-hook removal, and erase behavior limited to the verified
  Vapor Home; committed and pushed `Vapor-Studio/dev` `27e4280` removing its
  Actions runner panel.
- Validation: Core workspace 582 tests passed; CLI 121 + 2 SDK tests passed;
  Installer 16 + 9 UI tests passed; Studio 19 UI tests passed. Studio's lock
  refresh used Vapor's local-cache command. These are Linux test results;
  native Windows install/restore remains unverified.
- The root Client gitlinks and runner-teardown script/docs were committed and
  pushed in `cc9bfc3` and `b53bea7`. Unrelated tool/layout edits,
  CLI/Installer formatting-only changes, and broader planning docs remain
  separate and uncommitted.

## 2026-12-06 restore and setup follow-up

- Added a production-path restore regression test that starts a loopback Git
  daemon and restores an exported submodule commit that differs from the
  parent repository's recorded gitlink. The fixture uses network-backed local
  remotes, so it does not weaken Git's default local-file transport policy.
- `Vapor/dev` commits `30a6393`, `6cf9dd1`, `61e988d`, and `96d954c` now cover
  production restore, one retained cross-target rollback per tool, Tracy's
  installation-owned User Data path, and preservation of unverified legacy
  Vapor-named folders during full erase.
- `Vapor-Client/dev` commit `2e85f43` advances the Vapor submodule pin to
  `96d954c`. Vapor-managed `sdk test` passed across the workspace, including
  all 263 `vapor_core` tests. The build reported pre-existing dead-code and
  unused-variable warnings; no test failed.
- These are Linux test results. Windows-native install/restore and full erase
  remain unverified. Unrelated local changes remain unstaged and uncommitted.

## 2026-12-06 signed local install and release-gate checkpoint

- The standalone Installer now accepts a signed immutable release bundle for
  `app install`, `app update`, and `app repair`; default online stable installs
  remain unchanged. Before touching the installed app it verifies the pinned
  manifest signature, release identity, archive size/digest, and safe bundle
  files. Windows repair carries the selected bundle path through its detached
  maintenance worker. Duplicate or malformed source arguments are rejected.
- The explicit main-branch `publish` workflow now signs one candidate, runs
  install/repeat/repair/uninstall checks against that exact signed bundle on
  native Ubuntu and Windows, and only then publishes those same bytes. The
  Windows post-publication smoke now checks the current `%LOCALAPPDATA%` app
  path and does not rely on console output from the GUI-subsystem setup binary.
  A Linux verifier-path typo was corrected. Candidate-only dispatch still does
  not sign or publish.
- Local checks passed: Vapor-managed Installer/UI tests (23 + 9), signed
  candidate verifier tests (5), published Windows smoke tests (8), Python
  syntax compilation, formatting, and `git diff --check`. No Actions workflow
  was dispatched; no release was signed with live credentials, published, or
  deployed. Native Windows lifecycle behavior therefore remains to be proven by
  the gated workflow.
- These changes are still local and uncommitted. Existing unrelated dirty files
  and the pre-existing `app_release.rs` edit were preserved.

## 2026-12-06 Developer restore toolchain preflight

- Closed a concrete reproducibility gap: portable Developer restore now compares
  the profile's exported Rust channel/version/date with the toolchain pin in the
  active Vapor release before resolving Git, creating source paths, cloning, or
  provisioning tools. A mismatch fails with both identities and tells the user
  to install the matching Vapor release before retrying; restore no longer
  reports a successful setup that silently used a different Rust compiler.
- Added a regression test that proves mismatch rejection happens before source
  clone or Developer provisioning and leaves the destination absent. The
  portable-setup CLI docs now state the compatibility requirement; other
  managed provider versions continue using the running Vapor release's policy
  and remain reported as observations.
- Red/green evidence: the new test failed first because restore proceeded
  without checking the pin, then passed after the preflight was added. The
  Vapor-managed `sdk test` workspace run passed (including 264 `vapor_core`
  tests). Existing unrelated compiler warnings remain. Formatting check on the
  whole pre-existing `setup_restore.rs` reports several old formatting drifts;
  the new code was kept locally formatted, with no broad formatting rewrite.
- Committed and pushed as `Vapor/dev` `aa8b4a0` and `Vapor-CLI/dev` `a05b779`;
  `Vapor-Client/dev` now pins both in `a9821c1`. Other pre-existing worktree
  changes remain untouched. Windows-native restore remains unverified. The
  restore path deliberately does not mutate immutable release metadata to
  impersonate an older Vapor release.

## 2026-12-07 portable host-prerequisite classification

- Setup inspection and portable Developer profiles now identify compatible
  system Git as a host prerequisite, separate from Vapor-managed tools. This
  matches the agreed ownership rule: Vapor detects Git and gives OS guidance;
  it does not install or remove it.
- Inventory/profile schema is now 4. Restore accepts legacy portable schema 3
  profiles, including their historical Git entry under `managed_tools`, and
  compares that observation against current host Git readiness/version.
- Added Core regression coverage for new exports, schema-3 deserialization,
  and both old/new restore observation handling. Vapor-managed Core tests and
  CLI tests passed; the local Client was then built and deployed through
  `client deploy local`. A fresh Vapor process confirmed schema 4 output with
  `git` under `host prerequisites` and SteamCMD/Rust/Cargo under `managed tools`.
- No source roots or caches were moved or deleted. Windows-native behavior is
  still unverified.

## 2026-12-07 native release lifecycle gate

- Committed and pushed `Vapor-Client/dev` commit `12c4f9b`: explicit stable
  publication now signs one immutable candidate, validates install/repeat/
  repair/uninstall on native Linux and Windows, and requires both lifecycle
  jobs before publisher credentials can advance the stable feed.
- The release Python suite passes (17 tests). A read-only workflow review
  confirmed candidate-only and workspace-check modes cannot publish, and no
  native platform gate is skipped on the publish path.
- The workflow has not yet been dispatched, so real signed-candidate install
  behavior remains unverified. The server still receives the two already-
  validated bundles in separate calls; a failure between calls can leave a
  partial stable-feed update. No product build or local deploy was run for this
  workflow-only change.

## Ordinary local branch commands — 2026-12-07

- Added `branch list [--repository NAME]`, `branch create --repository NAME
  --name BRANCH [--from REF]`, and `branch checkout --repository NAME
  --branch BRANCH` to Vapor CLI. List is offline and shows cached remote refs
  as potentially stale. Create adds a single local ref without switching.
  Checkout requires a clean repository and no active Git operation and uses
  Git's ignored-file overwrite guard. Existing task checkout now shares the
  same safe switch helper.
- Vapor-managed `fmt --project vapor-cli` passed; `test --project vapor-cli`
  passed 135 CLI tests and 2 SDK CLI tests, including scratch-Git safety
  coverage. After the Client compile, `client deploy local` succeeded. The
  deployed binary's read-only branch listing was smoke-checked against the
  registered CLI repo and showed `dev`, `main`, and cached origin refs without
  contacting the remote.
- No real branch was created or switched; no public release, push, or server
  deployment occurred. Working trees remain intentionally dirty with existing
  unrelated edits; no cleanup or commit was performed.

## Shared Git branch inventory in CLI and Studio — 2026-12-07

- Moved branch-ref inspection into `Vapor` Core as a shared read-only API.
  The CLI list now consumes it, and the Client service includes current branch,
  local branches, cached remote-tracking branches, and per-repository errors in
  its Superworkspace snapshot. The protocol fields default when decoding older
  snapshots.
- Added a Studio "Git branches" panel under the existing workspace view. It
  consumes the Client service snapshot; it does not call Git directly, fetch,
  or mutate repositories. This establishes shared behavior and state across
  CLI and GUI before adding branch-changing controls.
- Fixed CLI presentation of symbolic `origin/HEAD` aliases and invisible
  directional/control characters. A fresh installed CLI process confirmed the
  alias is omitted. No branch was created, checked out, fetched, committed, or
  pushed.
- Vapor-managed `fmt --project vapor` and `fmt --project vapor-studio` passed.
  `test --project vapor` passed on retry after an unrelated fake-Git provider
  test transiently failed on the first run; `test --project vapor-studio`
  passed (19 tests). Existing unrelated warnings remain.
- `client deploy local` rebuilt and deployed locally to the existing
  `0.5.0-pre-alpha-0.1.1` install path. The deploy succeeded; GUI visual
  inspection was not available in this session. No public release or server
  deployment occurred. Existing unrelated dirty worktrees were preserved.

## Incremental Vapor Client updates and shared GUI workflows — 2026-12-07

- The user has reinforced two first-class requirements for this workstream:
  Vapor's GUI is the primary intended interface and must participate in the
  same shared actions/state as the CLI; and Vapor needs a coherent incremental
  update/version-transition mechanism, not only fresh install/repair paths.
- Update/distribution policy has two delivery paths: Steam for apps registered
  with Steam, and Vapor's own release/download distribution for standalone
  apps. Keep update/version semantics coherent while using the app's selected
  distribution provider; do not assume Vapor CDN is the only path.
- Preserve the agreed Pre-Alpha rolling-version convention when designing
  update selection. The user corrected the next rolling iteration to `0.1.6`;
  do not silently reset or reinterpret that sequence during updater work.
- Keep both requirements in the active goal. Build the shared service/Core
  behavior first, then connect GUI and CLI to it; do not make the GUI a separate
  implementation. Treat incremental update design as a queued work item in this
  workstream, including version discovery, compatibility, staged replacement,
  repair/rollback semantics, and how the installed Client receives updates
  through the appropriate Steam or Vapor distribution path.
- Current focused implementation remains shared local Git branch actions.
  Incremental updater work is recorded here for sequencing after this Git
  workflow tranche rather than expanding the current patch opportunistically.

### Distribution-provider clarification — 2026-12-07

- Updates are not a single Vapor-CDN-only mechanism. Each app follows its
  declared distribution route: Steam-registered apps can publish depots through
  SteamPipe and receive distribution/updates through Steam's CDN; standalone
  apps use Vapor's signed release feed and Vapor-hosted artifact delivery.
  Steam and Vapor are both first-class distribution options, not a primary path
  plus an implicit fallback. Keep shared update intent/status while keeping
  provider mechanics separate, and do not require Steam for standalone apps.
- Current implementation evidence: Steam publication stages manifest-declared
  depots and invokes SteamCMD; Steam handles later depot delivery. Standalone
  update verifies the signed latest manifest and activates a downloaded full
  archive. It is not yet a delta updater; repair forces replacement and
  installed-version activation is available. Remote signed-history selection
  and a distinct GUI update flow remain unfinished. These are queued behind
  the current shared Git workflow slice.
- The user now wants successful Vapor-Client default-branch commits published
  automatically. The existing stable-release workflow is still
  `workflow_dispatch` only. Keep automatic stable publication behind the same
  successful native Linux and Windows build, package, signed-candidate install,
  and lifecycle gates; candidate/workspace-check runs must remain non-publishing.
  The local install's `.1.1` label is stale; `.1.6` is not a published release
  yet and must only be claimed after the paired publication completes.

## Shared branch mutations across Core, Client service, CLI, and Studio — 2026-12-07

- Added Core operations to create a local branch without switching or setting
  an upstream, and to switch only to an existing local branch after checking
  for dirty worktree state, active Git operations, and ignored-file collisions.
  Both operations use Vapor's managed Git provider and exact local refs.
- Added typed Client service actions. They accept a registered repository name,
  resolve its root from the configured Vapor Superworkspace (never a frontend-
  supplied path), require Developer readiness, reject fixture sessions and
  active operations, and refresh the common snapshot after success.
- CLI create/checkout now delegate to those shared Core safety operations.
  Studio's existing branch panel now exposes create and checkout controls via
  the shared Client actions and snapshot; it does not call Git itself.
- Added tests for branch creation without checkout/upstream, invalid/duplicate
  names, missing start points, dirty/remote-only checkout rejection, successful
  and no-op checkout, Developer action identity, and fixture-mode refusal.
  Vapor Core/service tests passed, Vapor CLI tests passed (135 CLI + 2 SDK CLI),
  and Vapor Studio tests passed (19). Managed format operations passed for all
  three projects.
- Rebuilt and locally deployed the Client into the existing
  `0.5.0-pre-alpha-0.1.1` install path. The deployed bundle contains
  `vapor-studio`; no real source branch was created or switched, and no public
  release, commit, push, or remote deployment occurred. GUI visuals were not
  manually inspected in this session.

## Shared local change inventory in Studio — 2026-12-07

- Vapor Core now inspects porcelain-v2 Git status through the identity-safe
  host Git provider, exposing staged, unstaged, untracked, and conflicted paths
  without contacting a remote or mutating the repository. The common Client
  snapshot carries those categories with backward-compatible decoding.
- Studio displays those shared facts under each registered repository and has
  an explicit refresh action. The GUI is not invoking Git itself. Diff viewing,
  path-scoped stage/unstage, and selected-path commit are still CLI-only and
  remain the next part of the foreground Git workflow.
- TDD caught the absent Core API and a missing protocol re-export; both were
  corrected. Vapor-managed `fmt --project vapor` and `fmt --project
  vapor-studio` passed. `test --project vapor` passed the Core workspace suite;
  `test --project vapor-studio` passed all 19 UI tests. Existing unrelated
  dead-code and unused-variable warnings remain.
- `client deploy local` succeeded and rebuilt/deployed the Client bundle to
  the existing local install path labeled `0.5.0-pre-alpha-0.1.1`. That label
  is stale; this work did not publish `.1.6` or change the release version.
  No public build, push, commit, or deployment occurred. GUI visuals were not
  manually inspected.

### Automatic standalone release publication — implementation in local `dev`

- The workflow now treats each push to `main` as a publish request, but publish
  still requires both native Linux and Windows builds, package validation,
  signing, and both signed-candidate install/lifecycle gates. Manual candidate
  and workspace-check dispatches remain non-publishing. Steam-registered
  products continue to use Steam/SteamPipe; standalone Vapor uses the signed
  Vapor feed.
- Public downloads currently show Windows `0.5.0-pre-alpha-0.1.5` and Linux
  `0.5.0-pre-alpha-0.1.4`; this cross-platform bootstrap skew previously made
  the package job reject an otherwise paired build. The release version helper
  now selects the highest signed bootstrap SemVer and increments its patch, so
  these two inputs produce `0.5.0-pre-alpha-0.1.6` for both artifacts.
- `client deploy local` changes the installed code but preserves the existing
  local app-instance path/version (`0.5.0-pre-alpha-0.1.1`). It does not publish
  or bump the release identity. The local version will become `.1.6` only when
  the paired stable release is built and published, then installed/updated.
- These workflow and versioning changes remain uncommitted in local `dev` and
  therefore are not active on `main` yet. They have not been dispatched to
  Actions and no release was published. The existing secret-protected signing
  and restricted SSH publication jobs remain the only publication path.

### Release status reconciliation — 2026-12-07

- Correction: `origin/main` already has a push trigger for `main`; the
  automatic-publication policy is not wholly absent from the deployed
  workflow. Run #67 (commit `3218f858`) exercised that path: native staging and
  package validation succeeded, but publication failed in the restricted VPS
  publisher with a Python syntax error (`expected ':'`, stdin line 50).
- Platform commit `cca144a` was deployed after that run and includes the
  publisher validation fix for signed schema-3 bundles. Its focused publisher
  tests passed locally (4/4). A successful Client publication has not yet
  confirmed the end-to-end fix.
- Current live stable feeds are still asymmetric: Windows
  `0.5.0-pre-alpha-0.1.5`, Linux `0.5.0-pre-alpha-0.1.4`. The active local app
  instance remains `0.5.0-pre-alpha-0.1.1`; local deploy replaces code without
  changing the signed release identity. There is no published `.1.6` yet.
- The local `dev` release changes compute `.1.6` from those two feed versions,
  and gate publication on native Linux and Windows signed-candidate lifecycle
  checks. The version helper's four focused tests pass and it emits
  `0.5.0-pre-alpha-0.1.6` for the current feed pair. These improved parity
  gates/version-selection changes remain uncommitted and are not on `main`.
- Before calling this reliable enough for automatic publication, integrate the
  paired native lifecycle gates and version selection into `main`, then confirm
  one successful paired `.1.6` publication and activate it locally. The current
  constant Actions concurrency group also keeps at most one pending run, so a
  burst of main pushes can replace an older pending run; it does not guarantee
  an individual publication attempt for every commit in that case.

### Shared branch push preview and confirmation — 2026-12-07

- Added a Core-owned guarded push preview/confirm API, exposed through the
  shared Client service/protocol, with Studio controls. Preview shows source,
  destination, remote tip, commits to send, and working-tree dirt; confirmation
  is separate. Git URLs and credentials are omitted from the GUI snapshot.
  Core recomputes the plan, requires exact fetch/push endpoint stability,
  blocks non-fast-forward updates and custom transport/push-option policies,
  and pushes one ref with an expected-tip lease.
- The Steam/Vapor distribution split remains first-class: Steam-registered
  products can use SteamPipe/Steam CDN; standalone apps use Vapor's signed
  feed/artifact path. This pass did not change updater behavior or publication.
- Vapor-managed `fmt --project vapor` passed; `test --project vapor` passed
  after correcting two test-fixture assumptions. `test --project vapor-studio`
  passed (19 UI tests). `client deploy local` succeeded and deployed the new
  code into the existing local install path `0.5.0-pre-alpha-0.1.1`; it does
  not change that release identity. GUI visuals still need a user check.
- Changes remain uncommitted in the existing dirty `dev` checkout; no remote
  push, commit, public publication, or branch mutation occurred. The local
  install label remains `.1.1`; `.1.6` still requires the paired release path
  and activation/update step described above.

### Automatic stable publication and `.1.6` follow-up — 2026-12-07

- The live `main` workflow already automatically starts a stable publication
  run for each push to `main`. It publishes only after the same run's native
  Linux and Windows builds, package validation, signing, and signed candidate
  install/lifecycle gates all pass. Dev candidate/workspace checks do not
  publish. This is the intended automatic path; do not add a second publisher.
- Downloads still report Windows `0.5.0-pre-alpha-0.1.5` and Linux
  `0.5.0-pre-alpha-0.1.4`; the paired release helper will produce `.1.6`.
  The local active pointer is still `.1.1`, because local code deployment does
  not change the immutable App Instance release identity.
- Main run #75 failed on both OS builds because the root checkout pinned an
  outdated Vapor-GUI lockfile. GUI lock refresh `006de75` was pinned by PR #33
  and merged as `593e5f4`; run #76 then passed both OS build/stage lanes but
  failed packaging because the combined stage omitted the Linux
  `bin/vapor-launch.sh` launcher. PR #34 added that launcher to the combined
  candidate and merged as `5ffe4de`.
- The resulting automatic main run #77 (`47752476506`) is currently in
  progress. Its native Linux build/stage and sidecar-free Linux setup smoke
  have passed; the Windows build is still running. No `.1.6` publication or
  local activation is verified yet. Once the full gated run succeeds, install
  or update the local App Instance from the signed feed to move off `.1.1`.

### Release run #77 failure and launcher permission fix — 2026-12-07

- Correction: run #77 finished **failed**, not in progress. Both native builds
  and stage jobs completed, then packaging failed because `vapor-launch.sh`
  lost its executable bit across GitHub artifact download. The combined-stage
  gate correctly rejected the non-executable launcher.
- PR #35 (`Restore launcher permissions in release packaging`, commit
  `8e645f6`) restores execute permission immediately after copying the Linux
  launcher from the downloaded artifact. It was merged to protected `main`
  as `a3c85b06`; the merge automatically started stable-release run #78
  (`47759276279`). Its final paired gates and publication are not yet verified;
  the run is left for the user to inspect rather than continuously polled.
- Product delivery remains a two-route choice: Steam-registered apps can use
  SteamPipe/Steam CDN for updates and distribution; standalone apps use the
  signed Vapor feed/artifact route. This describes product delivery, not a
  Steam requirement for Vapor itself.
- No `.1.6` stable release or local version activation is confirmed yet. The
  local app instance still reports `.1.1` until a successful paired publish is
  installed or updated.

### Release trigger and current `.1.6` attempt — 2026-12-07

- The live downloads page still serves Windows `0.5.0-pre-alpha-0.1.5` and
  Linux `0.5.0-pre-alpha-0.1.4`; it has no `.1.6` yet. The paired version
  selector advances from the highest platform version, so this release attempt
  is expected to build `.1.6`. Local `client deploy local` does not change the
  signed app-instance version label; it will remain `.1.1` until `.1.6` is
  published and installed/updated.
- Automatic publication is already enabled on the live `main` workflow: every
  main push runs the paired release pipeline, and publication requires both
  native build/package checks plus signed Linux and Windows install gates.
  `concurrency: {group: vapor-stable-release, queue: max}` allows up to 100
  pending workflow runs (GitHub's documented limit), rather than replacing
  every pending run. Manual candidate/workspace-check dispatches remain
  non-publishing.
- Run #78 (`47759276279`, commit `a3c85b0`) is the automatic attempt for the
  launcher-permission fix. At the last browser inspection, its Linux and
  Windows build/stage jobs were still running; no `.1.6` publication is yet
  verified. Per Leslie's preference, leave this run for Leslie to report rather
  than repeatedly polling it.

### Shared merge-conflict inspection and resolution — 2026-12-07

- The branch-management pass now carries the CLI's conflict visibility into
  shared Core, Client protocol/service, and Studio: bounded base/ours/theirs
  previews are part of the local repository snapshot, and a Developer action
  explicitly selects ours or theirs for one exact conflicted path.
- Resolving only stages that chosen path. It does not commit, continue, or
  abort a merge. Saved-task continuation and abort are now separate typed
  Developer actions shared by Core, Client service/protocol, CLI, and Studio;
  they require the active merge to match the exact saved task, base commit, and
  task branch recorded by Git.
- File sides distinguish deleted, empty, binary, and oversized content;
  submodule conflicts expose gitlink commit IDs rather than attempting to read
  commits as file blobs. The regression test for submodule conflicts passed.
- Vapor-managed `fmt --project vapor`, `fmt --project vapor-studio`,
  `test --project vapor`, and `test --project vapor-studio` passed. The Client
  was rebuilt and locally deployed into the existing App Instance path, whose
  signed version remains `.1.1`; this local code deploy is separate from signed
  release publication and activation. No live merge was changed.
- The delivery distinction remains explicit: Steam-registered products can
  use SteamPipe/Steam CDN, while standalone Vapor products use the signed Vapor
  feed/artifact route. Client `main` auto-publication is the standalone feed
  lane and does not imply automatic Steam publishing.

### Saved task merge continuation in shared Client state — 2026-12-07

- Studio now identifies a matching saved task merge from the shared local Git
  snapshot, offers Continue only after unresolved paths are gone, and exposes
  Abort separately. Both dispatch through the Client service and the same Core
  safeguards used by the CLI; no remote is contacted.
- Discovery skips a stale task record if its local task branch was deleted,
  allowing a later valid matching task to be found. Malformed branch names and
  other Git inspection failures still fail closed.
- Fixed the CLI abort test fixture to include the saved base commit, and added
  a stale-deleted-branch regression. Vapor-managed CLI tests passed (136),
  Vapor workspace tests passed (301), Studio tests passed earlier in this
  pass (19), formatting and builds passed, and `client deploy local` completed.
- The active signed local App Instance remains `0.5.0-pre-alpha-0.1.1`:
  source deployment replaces code, not the signed release label. Automatic
  stable publication remains tied to pushes on `main` and requires both native
  Linux and Windows release gates; the current #78 attempt was left for Leslie
  to inspect. No remote push, commit, or public release occurred in this pass.

### Current publication checkpoint — 2026-12-07

- Confirmed why the machine still reports `.1.1`: its active signed App
  Instance pointer is `~/.local/share/vapor/apps/vapor/active.version`. Local
  source deployment does not rewrite that pointer. Once `.1.6` is published,
  `vapor-installer app update --channel stable` will fetch and activate it.
- Automatic stable publication is already configured for every push to
  Client `main`, but only after signed bundle creation and both native Linux
  and Windows install/repair/uninstall gates pass. This is stricter than
  “compile succeeded”; failed or cancelled lifecycle gates intentionally do
  not publish. `dev` commits are not published to the stable feed.
- Main run #78 (`47759276279`, commit `a3c85b0`) failed in both lifecycle gates
  because the verifier called the removed `vapor-setup app ...` command. The
  signed build itself progressed through packaging/signing. No `.1.6`
  publication occurred.
- The local verifier now invokes the current top-level commands and reads
  Windows maintenance result logs from Vapor User Data, since the Windows GUI
  executable does not provide stdout. Its 15 focused Python tests and
  `git diff --check` pass. This fix is still local and uncommitted.
- The candidate setup binary also needs the in-progress signed-bundle install
  support in Vapor-Installer and Vapor-GUI. Those source changes are still
  local; the required focused commits/gitlink update have not been integrated
  into the release branch. The local experimental switch to paired SSH
  publication is likewise not on `main` and must not be used until its
  Platform receiver is deployed. No release, local update, or publication was
  performed at this checkpoint.

### Windows lifecycle follow-up — 2026-12-11

- The post-publish Windows smoke had the same obsolete `vapor-setup app ...`
  grammar. It now uses the top-level `install`, `repair`, and `uninstall`
  commands and finds the newly created `vapor-maintenance-*.log` under the
  isolated Vapor data root, rather than expecting stdout from a GUI-subsystem
  executable.
- The detached PowerShell maintenance worker was also passing the obsolete
  `app` prefix to `vapor-setup.exe`; it now invokes the top-level command with
  `--handoff-worker`. Its Rust source assertions were updated with it.
- Both candidate and published release-verifier test suites pass locally
  (16 tests total), and `git diff --check` passes. These fixes and the local
  signed-bundle support remain uncommitted; no fresh release run or `.1.6`
  publish has been triggered. The Linux and Windows release gates remain
  required before any stable publication.

### Explicit movable-root continuation — 2026-12-11

- The selected root remains `/mnt/storage_alpha/Vapor`; no existing source,
  install, or User Data tree was moved. All focused Rust builds used the single
  Cargo target at `/mnt/storage_alpha/Vapor/targets/path-reform`, now about
  1.2 GiB. No target was copied or duplicated.
- New Vapor child processes set `TMPDIR`, `TEMP`, and `TMP` to `<root>/tmp`.
  Vapor creates that directory inside the selected root and rejects a symlink
  or non-directory at that path. The Linux and Windows activation scripts now
  use the same root-relative temp location.
- SteamCMD now runs with its installation directory as its working directory;
  relative app-build script paths are resolved before switching directories.
  This prevents SteamCMD from dropping incidental files into the caller's
  project checkout.
- Corrected stale source-state test expectations to the canonical `<root>/data/state`
  path and fixed full-uninstall ownership recognition for the unified root.
- Focused verification: `vapor_core` 308/308 tests, `vapor_sdk_core` 10/10,
  `vapor_client --lib` check, and product-layout suite 20/20 passed. `git diff
  --check` passes in Client and Vapor. No full rebuild, migration, commit,
  push, install, release, or deployment was performed.
- Remaining: run Installer CLI/UI explicit-root tests through the existing
  target; finish the Steam depot launcher handoff so a launcher outside the
  chosen drive can resolve or reselect the root; check install/repair against
  a selected path; and obtain native Windows runtime validation. Rooted
  external integrations (Steam, host Git/SSH config) remain explicit boundary
  questions, not grounds for silently adding another Vapor data root.

### Explicit root follow-up — 2026-12-11

- Steam depot launchers now discover the selected root through a minimal
  per-user `.vapor-root` locator when they are outside the chosen drive. The
  locator contains only the absolute root path; install, app data, logs, and
  build outputs remain inside that root. The installer writes/refreshes the
  locator after successful setup/repair. If it is absent or stale, the depot
  launcher opens the root chooser instead of inventing a default.
- Added validation for the locator and a setup registration test. Product
  layout tests pass (24), Installer tests pass (27), and Installer UI tests
  pass (9); Linux launcher syntax and all three checkout `diff --check` passes
  are clean. The Windows launcher preserves CRLF and has static coverage, but
  still needs a native Windows run.
- A Linux fixture smoke test launches the depot wrapper from a separate path
  and confirms it resolves a root containing spaces through `.vapor-root`; a
  second fixture confirms a stale pointer opens the chooser. Windows root
  locator creation now prefers `USERPROFILE` over a potentially unrelated
  `HOME`, matching the Windows launcher's lookup path.
- The Steam entrypoint also resolves the active standalone release below the
  selected root directly, so Steam launch options that bypass the shell
  wrapper do not fall back to the legacy home layout. Its 13 tests pass,
  including active-release lookup from a selected root. The remaining platform
  proof is still a native Windows run and a live installed Linux launcher run.
- The single focused target is now 4.1 GiB at
  `/mnt/storage_alpha/Vapor/targets/path-reform`; the HDD has about 926 GiB
  free and the system drive about 75 GiB free. No second target was created,
  copied, or absorbed. No old checkout or user data was moved.
- Updated the root design/implementation plan and installer/discovery docs to
  describe the locator and its relocation behavior. A manual move of the root
  still requires refreshing `.vapor-root`; no automatic move operation has
  been implemented.
- No fresh release, publish, deployment, commit, or push was performed. The
  remaining release gate is an installed Linux launcher test followed by
  native Windows install/repair/launcher validation and a review of the broad
  pre-existing dirty changes before any integration.

### Explicit-root closure plan — 2026-12-11

- Clarified the test build directory: `/mnt/storage_alpha/Vapor/targets/path-reform`
  is a temporary `CARGO_TARGET_DIR`, not a crate, Cargo profile, or canonical
  Vapor directory. Cargo's profiles are beneath it. Keep this one existing
  target; do not rename, copy, or seed another large target during the path
  reform.
- The updated implementation plan now closes the full root contract in five
  ordered phases: one shared path authority; audit/fix all production writers;
  unify setup/update/repair/role-change/uninstall/erase/relocation; finish
  Linux/Windows/Steam external-entrypoint handoffs; then validate both operating
  systems without another cold target.
- A read-only audit found the legacy Platform SSH path could silently read or
  write `~/Vapor/user-data/platform/ssh-access` when the selected root had no
  SSH state. The resolver now always selects `<root>/platform/ssh-access` and
  leaves the old files untouched. The product-layout suite passed 24/24 using
  the existing target on `/mnt/storage_alpha`.
- Remaining concrete closure items include documenting an explicit import or
  re-authentication path for old SSH files, ensuring erase-all removes a
  locator only when it points at the erased root, and eliminating non-root
  persistent fallback logging when the Steam entrypoint cannot locate a root.
  The `.vapor-root` locator, reversible shell/desktop registration,
  external user projects, Steam-owned payloads, and short-lived uninstall
  handoff files remain documented ownership exceptions.
- No user tree, install, or data was moved. No release, deploy, commit, or push
  occurred. Native Windows and live installed-root behavior remain unverified.

### Explicit-root implementation checkpoint — 2026-12-11

- `VaporRootLayout` is now the sole source of managed path formulas. The old
  `VaporUserDataLayout` remains only as a source-compatible adapter and
  delegates every path accessor to `VaporRootLayout`; no second root is
  represented by that type.
- Confirmed full erase now previews the external `.vapor-root` pointer when it
  targets the selected root, and removes it only if it still resolves to that
  exact root at execution time. A pointer to another Vapor root is preserved.
  The CLI and GUI erase previews display the external pointer explicitly.
- Steam entrypoint logging no longer creates a persistent fallback under the
  OS temp directory when root discovery fails. With no root, it has no log
  file and the game subprocess output is discarded; with a root, logs remain
  under `<root>/logs`.
- User-facing setup summaries and CLI help now say “Vapor root” where the old
  language misleadingly described one User Data monolith.
- Verification: product-layout tests 26/26; Vapor Core uninstall tests 11/11; Steam
  entrypoint tests 15/15; Installer and Installer UI all-target checks passed.
  Formatting and `git diff --check` passed in the affected repositories.
- The one HDD Cargo target grew from 4.1 GiB to 5.0 GiB while filling missing
  incremental check artifacts; the system drive stayed at about 75 GiB free.
  No second target, user data move, install, deploy, publish, commit, or push
  occurred.
- Still open: implement a reviewed move/reselection flow that verifies the
  destination before refreshing launch references; exercise a real Linux root
  on the non-system mount including spaces; run the installed launcher and
  erase preview end to end; and obtain native Windows install/repair/launcher
  validation. Do not treat static Windows path tests as native parity proof.

### Explicit-root safety follow-up — 2026-12-11

- Full-erasure planning now refuses any selected folder without the exact
  `Vapor-Root.toml` ownership marker. It does not initialize or adopt an
  unmarked folder; a regression test confirms unrelated contents remain.
- Steam entrypoint discovery now uses the explicit `VAPOR_HOME` override or
  the active release below the selected Vapor root. It no longer guesses
  another install through `~/Vapor` or `PATH` when the selected root lacks an
  active release.
- The Core suite passed 309/309, product-layout passed 26/26, and Steam
  entrypoint passed 16/16 using the one existing target. `cargo fmt --all
  --check` reports pre-existing formatting drift in unrelated files as well as
  two new-line formatting issues, which were corrected locally; it was not run
  to rewrite unrelated files. No live data, root, or install was changed.
- These safety fixes do not close the five-phase work: live Linux install and
  relocation validation, a real root path with spaces on the mounted HDD, and
  native Windows lifecycle validation remain outstanding.

### Resumed release integration attempt — 2026-12-11

- Re-ran the focused release verifier tests after resuming: all 16 passed.
  The Vapor-managed Installer and GUI workspace suites also passed (33 and
  176 tests), and the Linux Client was incrementally rebuilt and locally
  deployed.
- The GitHub connector could read repository permissions but lacked write
  access. The saved CLI token was separately invalid; completing the already
  authorized GitHub CLI login restored the write path. This was an integration
  authorization issue, not a branch-protection rejection.
- Merged Vapor-Installer PR #2 (`d6383f0`) and Vapor-GUI PR #3 (`3b42be1`)
  into their `dev` branches. Client PR #36 updates those two gitlinks and the
  candidate/published lifecycle verifiers; it merged to `main` as
  `9d90737c666c405d3cb0c9f68e141c6679fbb03e`.
- Automatic stable run #48692557465 started from that merge. It must pass the
  native Linux and Windows build/package/install/repair/uninstall gates before
  publishing. At this checkpoint it is in progress; `.1.6` is not yet verified
  as published, and the run is left for Leslie to inspect/report.

### Explicit-root move reselection — 2026-12-11

- Added `vapor-installer app select-root --root DIRECTORY` and a matching
  Installer GUI action. After the owner manually moves a Vapor root, both
  validate its exact marker, active release metadata, and entrypoint before
  updating only the per-user `.vapor-root` launcher pointer. Neither initializes,
  copies, downloads, moves, nor deletes root contents; the prior root remains
  available for rollback.
- Focused review found no actionable issue. `cargo test -p vapor_installer`
  passed 29/29 on the sole existing HDD target; the moved-root fixture also
  passed with temporary files under `/mnt/storage_alpha/Vapor Test/tmp`, proving
  the path-with-spaces case on the mounted Btrfs filesystem. Installer GUI
  all-target check passed. A mistakenly started default-target build
  was interrupted at 97 MiB and its generated ignored `Vapor-Installer/target`
  directory removed; system drive returned to the prior 75 GiB free state.
- This makes root reselection available, not proven in a live install. Linux
  installed-launcher move/reselect, mount-with-spaces proof, and native Windows
  lifecycle parity remain open. No live install or user data was moved and no
  release was published.

### Explicit-root audit closure — 2026-12-11

- A focused production-path audit found the last old-layout writes in Player /
  Developer setup receipts, the home anchor, and the CLI bootstrap-failure
  reader. Fresh state now goes through the shared `data/state` resolver, with
  the legacy `state` fallback retained only through that same resolver. Child
  setup environments now explicitly carry `VAPOR_ROOT`.
- Newly generated Superworkspace metadata now points to `../tools` and uses
  relative app/tool paths under `../apps/vapor/releases/<version>`, so it
  follows a moved `<root>/sources` tree without embedding the machine's mount
  path or naming the removed `user-data` layout.
- `vapor-setup install` now requires `--root`; repair and uninstall accept the
  selected root and pass it through the detached maintenance handoff. Signed
  candidate and published Windows smoke verifiers now exercise the same
  platform-neutral root layout and explicit root flags, including a root path
  containing spaces. These scripts are tested locally but are not native
  Windows runtime proof.
- Marker discovery now rejects symlinked root-marker files, matching strict
  selection/validation behavior.
- Windows full erase intentionally stages only its short-lived detached
  self-removal worker/handshake in OS temp because that worker must survive
  deleting the selected root. This is now documented as a narrow exception;
  managed data and build artifacts remain root-owned.
- Focused results: `vapor-setup` CLI tests 7/7, root layout tests 27/27,
  Installer tests 30/30, signed-candidate verifier tests 8/8, published
  Windows verifier tests 9/9. All Cargo builds used only
  `/mnt/storage_alpha/Vapor/targets/path-reform`; no clean/full build, live
  move, install, deployment, publish, commit, or push occurred.
- Still open: run a real Linux root and launcher flow from the mounted drive,
  verify move/reselection end to end, and obtain native Windows install,
  repair, uninstall, launcher, and path-with-spaces results before claiming
  cross-platform completion.

### State-path and source-home review follow-up — 2026-12-11

- Review caught that `state_root_for` also needed to reject a symlink at the
  selected root itself. It now checks the root before child paths, and
  `VaporInstallation::from_explicit_root` performs that check before
  canonicalization. Regression tests cover the resolver and public Core entry.
- The Installer's default Superworkspace root is now the selected
  `<VAPOR_ROOT>`; its `sources/` directory contains checkouts. Generated
  manifest references to `apps/` and `tools/` are relative to that same root.
  The Installer's root-selection helper, generated manifest path, and source
  checkout helper are covered together.
- Verification: Core 310/310, product-layout 29/29, and Installer 31/31 pass.
  All builds used the sole existing HDD target. No live root or user files
  were touched.

### Selected-root subprocess closure — 2026-12-11

- Follow-up audit found managed child processes inheriting the operating
  system's temp directory. Rustup, Git, OpenSSH, SteamCMD publishing and
  Workshop operations, Client service processes, and generic Vapor background
  commands now route temp files to `<VAPOR_ROOT>/tmp`; checked setup rejects a
  symlinked root or temp directory.
- Linux and Windows launchers pass that temp path to child processes. They
  reject symlink/reparse root, marker, and temp entries. Windows reads launcher
  pointers with UTF-8 codepage enabled for non-ASCII user-selected paths. The
  explicit `VAPOR_HOME` app-instance override remained supported at that
  checkpoint; the split-root follow-up below supersedes it.
- The maintenance-worker test now models the selected root (`D:\\Vapor`), not
  the former `user-data` directory.
- Verification used only `/mnt/storage_alpha/Vapor/targets/path-reform`:
  product layout 29/29, Core 313/313, Client provider 81/81, Client application
  25/25, Client process 23/23, Steam provider 6/6, and Installer 31/31. Linux
  launcher syntax and scoped Rust formatting checks passed.
- Linux launcher contract smoke passed with a disposable fake release under
  `/mnt/storage_alpha/Vapor Root Smoke`; the real launcher resolved the marked
  root-with-spaces on the mounted HDD and passed `VAPOR_ROOT` and all three temp
  variables to its child. The fixture removed itself. This is not a real Vapor
  install/repair/relocation test.
- Remaining gate: real Linux install, repair/update, role, erase, and relocation
  lifecycle proof, then native Windows install/repair/launcher validation. The
  only Cargo target is 12 GiB, with about 919 GiB free on the HDD and 75 GiB on
  the system drive. No live data or installation was moved; no publish or
  deployment was made.
- Native Windows runbook is recorded in
  `docs/superpowers/plans/2026-12-11-explicit-vapor-root.md`; it exercises a
  disposable Unicode/space path on a non-system drive, install, launch,
  repair/update, Developer role promotion/demotion, move/reselection,
  uninstall, and erase-all. It awaits a signed candidate and a Windows-host
  run.

### Final focused review — 2026-12-11

- Independent review found three remaining root-contract issues. Fixed them:
  OpenSSH health-check key generation now writes below the selected root's
  validated `tmp` and rejects symlinked temp bases; Windows requires an exact
  root-marker match; and rootless non-installer launches invoke the setup
  chooser while installer bootstrap remains available.
- A second review confirmed the Windows chooser returns its own exit status and
  the installer bypass remains intact.
- Final focused checks passed on the sole target:
  product layout 29/29, Core 314/314, Client provider 81/81, Client
  application 25/25, Client process 23/23, Steam provider 6/6, Installer
  31/31, formatting, Linux launcher syntax, and whitespace validation.
- Code review and Linux disposable launcher smoke are complete. Live Linux
  install/repair/role/move/erase and native Windows runtime validation remain
  open. No live install or user data was changed; no release was published.
- A minimal local Installer CLI build was then used for a real signed-stable
  install attempt at a disposable Unicode/space root with an isolated home.
  The installer rejected the currently published Linux archive because it
  lacks the required `vapor-steam-provider` executable. The partial empty
  root and test home were removed after confirming there were no user files;
  the live root locator and install were untouched. A new complete signed
  candidate is needed before continuing the lifecycle test.

### Split-root launcher audit — 2026-12-11

- Root pointer resolution rejects a symlink/junction target before
  canonicalization. Steam Entrypoint now takes its app home only from the
  selected root's active release; an inherited `VAPOR_HOME` cannot pair one
  release's code with another root's mutable data.
- Linux and Windows launchers use the selected root's active release. Both
  reject symlinked active-release directories and `Vapor-Home.toml`; Linux also
  validates the binary path and logs directory. Windows checks the path chain
  for app/release binaries and logs before launching or writing.
- Verification on the single existing target:
  product-layout 30/30, Core 315/315, SDK Core 10/10, Steam Entrypoint 18/18;
  product-layout and Entrypoint cross-check for the Windows GNU-LLVM target;
  Linux launcher syntax and disposable root-with-spaces/symlink smoke checks
  pass. The target is 12 GiB on `/mnt/storage_alpha`; no second target was
  created.
- Native Windows runtime, full Linux install/repair/role/move/erase lifecycle,
  and new signed candidate remain open. No live installation or user data was
  changed; no commit, push, publication, or deployment occurred.

### Stable candidate lifecycle gate — 2026-12-11

- Reconciled the two local release-verifier commits onto current `main` without
  merging the broader dirty `dev` work. PR #37 is merged as `2bd2698`.
- The release package allowlist already requires `vapor-steam-provider` for
  Linux and Windows, and a packaging regression test rejects a missing provider.
  PR #37 adds the installed-lifecycle assertions: provider and entrypoint must
  exist after install/repair; Windows maintenance uses the installed setup
  binary and verifies its result log.
- Automatic stable release run #80 (`48768447373`) is in progress on `main`.
  It publishes only after Linux and Windows signed-candidate install, repeat,
  repair, and uninstall gates pass. This run is the first live proof that the
  built and packaged provider works through both setup lifecycles.
- The independent Platform paired-publisher work remains local and unmerged.
  Its receiver currently accepts only `publish stable-pair`, while main's
  workflow still sends two per-platform commands. Do not deploy that receiver
  or activate the shared `active.version` API until a compatible Client
  workflow cutover is prepared. Four full-suite Platform failures were checked
  against a clean `origin/dev` archive and reproduce there: three require root
  ownership in this restricted test environment, and one rollback fixture omits
  two helper functions. They do not touch the release-pair code and remain a
  separate baseline/test-fixture follow-up.

### Local paired release candidate — 2026-12-12

- Resolved the Windows cross-link failure by changing Vapor's explicit
  `Kernel32` library name to lowercase `kernel32`; LLVM-MinGW provides
  `libkernel32.a`, and Linux linkers are case-sensitive.
- Completed Vapor release builds for both `x86_64-unknown-linux-gnu` and
  `x86_64-pc-windows-gnullvm`. Created local unsigned candidate
  `0.5.0-pre-alpha-0.1.8`, ID
  `2bd5f820b92a47795380ee4f3da7bf50e0905c065633264a6d4c4fff4b6dcdbc`.
- Both archives passed integrity checks and contain `vapor-steam-provider`.
  Linux CLI startup/help passed from an isolated HDD extraction; Windows CLI,
  Installer, and service are x64 PE files. Fifty focused release Python tests
  and Rust formatting check passed.
- Commits: Client `0b9d507`; nested Vapor `c1fa30b`. Both trees are clean and
  ahead of their upstream `dev` branches (11 and 3 commits respectively); no
  push was performed. Candidate output and smoke extraction remain on
  `/mnt/storage_alpha`; no existing target was cleaned and the active install
  was not changed.
- Still open: split hosted candidate validation/signing from explicit publish;
  confirm draft privacy and authenticated retrieval; run native Linux and
  Windows install/repair gates on the exact signed candidate; perform a local
  test-root install; separately build/smoke/deploy Platform Server. The current
  workflow mismatch means this local unsigned candidate was not submitted.

### Local candidate validation/publication split — 2026-12-12

- On branch `codex/split-candidate-validation-publish`, local candidate
  submission now dispatches validation/signing/native gates only. A separate
  Vapor CLI `publish-candidate` command dispatches publication for an exact
  candidate tag and validation run ID.
- The workflow retains one candidate-bound signed artifact for 30 days.
  Publication checks that the referenced run came from the expected workflow
  on `main`, and requires candidate verification, signing, native Linux, and
  native Windows lifecycle jobs to each be present exactly once and succeed.
  It then verifies the artifact's candidate manifest, both signatures, and
  archive hashes before invoking the existing publisher; it does not rebuild
  or resign.
- Checks: release Python suite 74/74; focused CLI candidate tests 17/17;
  pinned Rust formatting and `git diff --check` pass. No hosted Actions run,
  stable publication, or Platform Server deployment has been triggered.
- Next: review the complete local diff and workflow graph, then commit/push the
  isolated change for a hosted `validate-candidate` run. Public publication
  remains a separate explicit action after both native lifecycle gates pass.

### Shared native standalone packaging — 2026-12-13

- Added `vapor root package-standalone` backed by `vapor_core`. It packages
  either the Linux or Windows stage from either host, validates all required
  runtime files (including `vapor-steam-provider`), product identity, and Vapor
  home marker, rejects symlinks/special files and output overwrite, and emits
  deterministic archive bytes with size and SHA-256 provenance.
- Local candidate creation and the hosted package workflow now invoke this
  same Vapor task. Linux ABI verification remains an explicit workflow gate;
  Windows install verification and both native lifecycle gates remain distinct.
- The old Bash archive assembler and its Python provider-presence test are
  removed; provider rejection and archive contracts are covered by `vapor_core`
  tests. Candidate manifest generation/submission still has a Python helper,
  so full local candidate portability is not yet complete on Windows.
- Focused Core tests pass (8/8); CLI parser and candidate-preflight tests pass
  (1 each); the release workflow regression test passes (1), and the candidate
  publication suite passes (11). The built debug CLI successfully packaged
  temporary Linux and Windows stages; both archives contained the Steam
  provider. Formatting and `git diff --check` pass. An Actions YAML parser is
  unavailable on this machine, so the workflow received a focused wiring test
  and manual review instead.
- Independent review found and prompted fixes for Windows path separators,
  artifact-download executable mode, and two mismatches with the actual app
  and home manifests. The corresponding local tests and CLI smoke now pass.
- All builds/tests reused `/mnt/storage_alpha/Vapor/targets/path-reform`; no
  additional build profile or target tree was created. No prior candidate
  output was removed. No hosted run,
  commit, push, publication, or deployment has occurred in this checkpoint.

### Cargo profile/path clarification and local deployment — 2026-12-13

- Confirmed with Leslie: the intended terms are Cargo's `debug` and `release`
  profiles, not Git branches. A Cargo target directory is their parent; Cargo
  adds profile and target-triple directories beneath it.
- Updated the target map to distinguish Vapor-managed host/workspace roots from
  Cargo-managed profiles. `/mnt/storage_alpha/Vapor/targets/path-reform` is a
  manual `CARGO_TARGET_DIR` override, not a profile or the canonical root
  layout. Do not rename, copy, or remove it until its existing incremental
  artifacts and references are reconciled.
- A local `vapor client deploy local` completed successfully and handed off to
  the installed deployment authority. The installed signed release pointer
  remains `0.5.0-pre-alpha-0.1.7`; this was a local source deployment, not a
  release publication. The run used Vapor's host/workspace target roots.
- Current target inventory: `targets/path-reform` is about 30 GiB and
  `targets/linux` about 17 GiB, all beneath the selected HDD root. The HDD has
  about 881 GiB free; the system drive has about 68 GiB free. No target data
  was deleted or copied. Next, reconcile which roots are canonical and remove
  duplication only after proving which targets are still referenced.

### Metadata validation and target inventory follow-up — 2026-12-13

- The live `vapor metadata` check initially failed because the Loo-Cast
  `App-Source.vapor.toml` omitted its required Steam product kind. Added
  `product = "packagepack"`, matching the root app's declared default
  Packagepack product. Re-running metadata against `/mnt/storage_alpha/Vapor`
  now recognizes Steam app 2122620 and all three depots; development tools and
  the seven-workspace manifest also report ready.
- Recomputed the stable workspace IDs from the current `Workspace.vapor.toml`
  manifests. The existing managed Linux target roots match five current
  workspaces (Vapor, Vapor-CLI, Vapor-Installer, Vapor-GUI, and the Steam
  Entrypoint); Vapor-Studio and Vapor-Examples do not yet have a matching
  managed root. This is an inventory only, not a request to build them.
- `targets/path-reform` remains a separate 30 GiB manual target; the managed
  roots total about 17 GiB. Current code routes managed workspace builds to
  hashed per-workspace roots, while no current code reference uses the manual
  `path-reform` path. Its historical value as an incremental cache is not
  established by that fact, so both trees remain intact. No cache cleanup or
  rebuild was performed.
- The installed CLI's read-only `source status` and `source list` now confirm
  the active source and all 17 registered source paths are under the selected
  HDD root. The prior `/home/leslieghf/Vapor/sources` mirror still exists.
  Comparing both complete source trees found 15 matching Git roots with the
  same commits and work-in-progress state; there are no old-only files. The
  12 file differences are four canonical-copy edits and eight Git index files.
  No source was removed after the safety review rejected deletion of that
  specific checkout; it remains a duplicate pending explicit disposition.

### Application-root source repair and local deployment — 2026-12-13

- Reproduced `vapor source repair` failing on the active `App-Source.vapor.toml`
  root because it unconditionally dispatched workspace-content metadata repair.
  The service operation requires a normal `Workspace.vapor.toml` root.
- Source repair now dispatches that metadata operation only for the already
  classified `Workspace` source kind; application roots report the step as not
  applicable. Added a unit test for the source-kind decision.
- Verification: `fmt --project vapor-cli` passed; `test --project vapor-cli`
  passed (157 CLI tests). `client deploy local` promoted the changed CLI using
  the existing HDD targets. Running the newly deployed binary's
  `source repair` now completes, reports the root as portable, and skips the
  workspace-only repair. No release publication or source/cache movement.

### Selected-root launcher and legacy-layout findings — 2026-12-13

- Captured the key layout lesson: a selected root pointer alone is insufficient
  if shell profiles still prepend an absolute versioned executable path. The
  stable user command must resolve the root pointer on every launch; shell PATH
  should reference only the stable user launcher directory, never a release
  directory or a particular drive.
- The selected root is `/mnt/storage_alpha/Vapor`, marked by
  `Vapor-Root.toml`; `$HOME/.vapor-root` already points there. The legacy
  `~/.local/share/vapor` tree is about 23 GiB, including 11 GiB of development
  targets, 3.8 GiB of staged output, 3.8 GiB of tools, and 2.2 GiB of app
  releases. Its managed PATH blocks in `.profile` and `.bashrc` still select
  release `0.5.0-pre-alpha-0.1.1`, which explains why shell `vapor` ignored the
  newer HDD deployment. `~/.config/Vapor/home.path` also names that stale
  release. These are legacy application state and build products, not source
  checkouts; source inventory and canonical working trees remain under the
  selected root.
- Installer root registration now creates a stable per-user launcher under
  `.local/bin`, updates only Vapor-marked PATH blocks to use that directory,
  and writes the selected-root pointer last. Root selection uses the same
  registration path. Existing user-owned launchers are preserved and reported
  as conflicts. Windows uses the matching `.local/bin/vapor.cmd` shim and adds
  that directory to the user PATH; native Windows verification remains open.
- TDD evidence: the new external-launcher regression failed before the change
  because `.local/bin/vapor` was absent. After implementation,
  `fmt --project vapor-installer` and `test --project vapor-installer` pass
  against the existing HDD target. A local Client deploy succeeded; selecting
  `/mnt/storage_alpha/Vapor` registered the stable launcher and refreshed the
  user's marked PATH blocks. A clean login shell resolves `vapor` to
  `~/.local/bin/vapor` and reports active release `0.5.0-pre-alpha-0.1.7` on
  the HDD.
- After recording these structural findings and verifying the root marker,
  selected-root pointer, launcher, Rust toolchain, and HDD filesystem boundary,
  removed the obsolete `~/.local/share/vapor` install (23 GiB reported tree)
  and only the stale `~/.config/Vapor/home.path` file. No source checkout,
  target under the selected root, or project/global RustRover configuration was
  removed. The global RustRover history still contains the legacy toolchain
  path; the Vapor workspace `.idea/workspace.xml` points to the HDD toolchain.
- Post-removal verification: a clean login shell still resolves and launches
  the HDD release, and `vapor client deploy local` completes from that shell
  using the existing HDD target and toolchain. The system filesystem now has
  about 77 GiB free (about 9 GiB reclaimed physically); the HDD has about
  872 GiB free. No published release, Git commit/push, or remote deployment
  occurred. Windows launcher registration is implemented but native Windows
  execution remains unverified.

### Canonical-root source repair and legacy-layout record — 2026-12-13

- The old Linux layout's structural lessons are now summarized in the current
  workbench map: `~/Vapor/sources` held first-party checkouts; XDG-managed
  `~/.local/share/vapor` held app releases, tools, targets, and staged output;
  the smaller `~/Vapor/user-data` held separate SSH/Platform integration state;
  shell configuration and root locators were external launch pointers; Steam
  content remained Steam-owned. This was fragmented placement, but the distinct
  ownership boundaries mattered. The selected-root design consolidates Vapor-
  owned data without flattening it into one generic folder or absorbing host-
  and Steam-owned files.
- This supersedes older checkpoint wording that the duplicate
  `/home/leslieghf/Vapor/sources` mirror remained as a fallback: it is absent.
  The obsolete XDG Vapor runtime tree was removed only after its size, stale
  versioned PATH entries, launcher mismatch, and preserved source ownership had
  been recorded. Windows still has no live filesystem inventory, so no Windows
  parity claim is made.
- Live selected-root source state had a stale
  `superworkspace = "/home/leslieghf/Documents/ChatGPT/Spacetime Engine Work"`
  entry, while active/known source entries were already relative to the selected
  root. This was a registration mismatch, not a missing or moved checkout.
- Added Core preview/apply `repair_canonical_superworkspace`; apply repoints
  only the canonical Superworkspace and preserves active/known roots. Explicit
  install and GUI initialize use it; service startup calls preview only and
  presents an actionable mismatch; CLI `source repair` previews and
  `source repair --write` applies. A test proves preview is non-mutating and
  repeat apply is a no-op.
- Verification: focused Core regression passed, then Core 331/331, CLI 157/157,
  and Client Service 95/95 passed with the existing
  `/mnt/storage_alpha/Vapor/targets/path-reform` target. Changed Rust files were
  formatted and `git diff --check` passed. No clean target or second build
  profile was created.
- Live verification: the deployed CLI preview showed the stale path, then
  `source repair --write` changed only `superworkspace` to `.`. `source status`
  still reports the active Client source, 7 Cargo workspaces, and 17 discovered
  saved sources. `sources.toml` now contains `superworkspace = "."`,
  `active = "sources/Vapor-Client"`, and `known = ["sources/Vapor-Client"]`.
- `vapor client deploy local` succeeded using the existing selected-root tools
  and managed Linux target set. This was a local deployment only; no release,
  public publication, commit, or push occurred. No source checkout or Cargo
  target was deleted or moved during this checkpoint.
- Migrated `~/Vapor/user-data/platform/ssh-access/id_ed25519{,.pub}` to
  `<root>/platform/ssh-access` with modes `0600`/`0644`, verified both SHA-256
  digests and the private/public fingerprint match, and confirmed `setup inspect`
  reports both keys present. Studio state matched `<root>/data/state/studio`;
  all legacy User Data files had selected-root counterparts, and no active
  process held the old files. Removed only the exact old `~/Vapor/user-data`
  tree. No key contents were printed or otherwise exposed.
- This checkpoint supersedes the earlier key-location note: the six local
  infrastructure key files (release publisher, Storage Box, and release
  signing) were copied to `<root>/keys` without reading or printing their
  contents. A full file-tree comparison and per-file SHA-256 comparison matched;
  file modes and directory ownership also match, and `lsof` found no open
  handles in the old directory. The old `~/Vapor/keys` duplicate was removed
  after this verification. Consumers now use the selected-root key location;
  the Platform Storage Box design reference was updated accordingly.
- The separate `~/Vapor/.temporary-ssh` authorization bundle remains untouched:
  it belongs to an approved access grant and is not ordinary persistent
  infrastructure-key storage. `setup inspect` still reports managed OpenSSH
  missing; that is separate from the migrated Platform SSH identity.

### Reusable build dispatch branch failure — 2026-12-13

- The reusable Linux build job previously had a job-level branch condition for
  `main`/`dev`. A manual dispatch from another branch could therefore finish
  with the whole build job skipped instead of explaining why no build ran.
- Removed that skip condition and moved the branch check to the first step, so
  unsupported refs now fail visibly before bootstrap/download work starts.
- Added a workflow-boundary regression in
  `release/test_vapor_candidate_publication.py`.
- Verification: the new test failed on the old job-level condition, passed
  after the workflow change, and all 77 release-helper tests passed. `git diff
  --check` passed. No Actions run, publish, or deployment was started.

### Explicit OS names in reusable build workflow — 2026-12-13

- Replaced `current`/`other` target choices with `linux`/`windows`; `both`
  remains the paired cross-build choice. Updated native smoke conditions, the
  stable-release caller, and the Linux stage artifact name to match.
- The input now names the requested output OS directly, independent of the
  Ubuntu host running the cross-build. This avoids implying that “other” means
  a native build or that the runner OS decides the selected artifact.
- Verification: the new interface regression passed, all 78 release-helper
  tests passed, and `git diff --check` passed. No remote Actions run or release
  was started.

### First source-controlled Vapor workspace-check task — 2026-12-13

- Moved the five release Cargo workspace checks into
  `resources/vapor/vapor-scripts/release-workspace-check.vapor`; the reusable
  workflow now dispatches that named Vapor task instead of owning the workspace
  list in YAML.
- The first live invocation exposed a context mismatch: the launcher runs from
  the installed app directory, while the selected source directory is kept in
  Vapor shell state. SDK workspace discovery uses the process directory, so
  relative workspace paths incorrectly targeted the installed release.
- Vapor SDK dispatch now resolves explicit relative `--workspace` values from
  the selected source cursor and defaults to that cursor when the option is
  omitted. This keeps SDK task paths tied to Vapor's source context without
  changing the process working directory.
- Verification: regression tests cover relative workspace resolution in both
  `--workspace PATH` and `--workspace=PATH` forms, the default source context,
  and unchanged arguments when no source is open; all 161 Vapor-CLI library
  tests passed. Running the real versioned task through
  `cargo run` with the selected Client source completed checks for Vapor,
  Vapor-GUI, Vapor-CLI, Vapor-Installer, and Vapor-Steam-Entrypoint. All 79
  release-helper tests and `cargo fmt --all -- --check` passed; `git diff
  --check` passed for Client and Vapor-CLI. The checks reused the selected
  HDD's existing targets. No release, remote Actions run, publication, or data
  cleanup occurred.
- Also invoked the exact installed release CLI binary from the Client checkout,
  matching the workflow's direct-binary invocation rather than the shell
  launcher. All five workspace checks passed with the currently published
  CLI. This confirms the workflow's current source-directory context works
  before the new source-context fallback is released; the code change covers
  launching the same script through Vapor's root-independent shell shim, which
  starts from the installed app directory.

### Release build/stage semantics moved into Vapor tasks — 2026-12-13

- Added versioned `release-build-linux`, `release-build-windows`, and
  `release-build-both` Vapor scripts. Each owns the matching `root build`
  profile/target selection and the corresponding standalone staging operation.
- The reusable Actions workflow now validates the OS input, selects the task
  name, runs it under the hosted X11 environment, and inspects/uploads the
  resulting stage. Inline YAML no longer duplicates Vapor build/stage command
  arguments or ordering.
- Verification: all 80 release-helper tests passed, including exact task
  contents and a check that YAML dispatches the task rather than invoking root
  build/stage directly. The installed CLI dry-ran all three task definitions.
  No release compilation, deployment, remote Actions run, or publication was
  started. The preceding five debug workspace checks populated the existing
  selected-root target directories; no new target root or Cargo profile was
  created. The selected HDD currently has 868 GiB available.

### Root-aware launcher and cleanup checkpoint — 2026-12-13

- Installer now registers the same root-independent `vapor` command on Linux
  and Windows. It resolves the selected root through the existing root pointer;
  Linux uses a marked PATH block in shell profiles, and Windows uses a marked
  user-PATH entry. Re-running setup updates only Vapor-owned launcher files and
  preserves conflicting user files.
- Core uninstall now removes the stable launcher only when its root is still
  the registered selection, removes only the marked profile/PATH integration,
  and includes `.bash_profile` among the profiles setup can edit. Windows PATH
  ownership is recorded only when Vapor adds the entry; if writing that marker
  fails, setup rolls back the exact new PATH entry. User-owned launchers,
  profile blocks, and pre-existing PATH entries are preserved.
- Work is committed in the existing submodule `dev` branches: Core
  `173964f`, Installer `6970953`, and CLI `7ab8f6f`; Core also includes the
  preceding root/source foundation commit `133b0f3`. Parent gitlinks and the
  task/workflow/map changes are staged for the corresponding Client commit.
- Verification: Linux unit tests pass for Core (335), Installer (35),
  Installer UI (9), and CLI (161); all 80 release-helper tests pass. Rust
  formatting and diff checks pass. Windows GNU/LLVM `cargo check` passes for
  Core and Installer with the existing managed compiler and Cargo target.
  Existing dead-code and cfg-specific warnings remain. All checks reused the
  selected HDD target root; no target root or profile was added.
- No fresh Client binary was deployed, no stable release was published, and no
  new remote Actions run was dispatched. Windows runtime behavior remains
  unverified; the next paired candidate run is still needed to exercise the
  complete native Linux/Windows lifecycle.

### Local release builds separated from Steam publication — 2026-12-13

- Removed the hosted-job restriction from optimized application builds and
  `release` workspace runs. Local release compilation and local promotion are
  workbench operations; they do not grant publication authority.
- Kept the CI marker check on SteamPipe and Workshop uploads, and renamed the
  guard to `require_steam_publication_job` so its narrow scope is explicit.
  Build-only workflows no longer set the Steam publication marker.
- Updated CLI and Vapor distribution docs to distinguish artifact creation from
  Steam publication.
- Verification: the existing HDD target ran the provider/core/SDK-core suites
  successfully (336 core, 85 provider, 10 SDK-core tests; doctests passed).
  `git diff --check` passed for Client and both submodules. Existing dead-code
  and unused-variable warnings remain. No new target/profile, publication,
  deployment, or remote Actions run was created.
- Filesystem clarification: `/mnt/storage_alpha` is host-writable (`rw`); the
  sandbox's unprivileged mount view reported it read-only. Elevated host access
  successfully wrote and removed a temporary probe. Continue using the existing
  root and Cargo target; no data was moved.

### GUI release build and validation actions — 2026-12-13

- Added `Build release` and `Validate` to the IDE's Run menu using the same
  `WorkspaceToolOperation` contract already used by the CLI and service.
- Added player-readable history labels for release build, validation, and
  lockfile resolution so those operations do not appear as raw internal IDs.
- Verification: the new menu regression first failed because the shared action
  list did not exist; after implementation, all 119 `vapor_ide_ui` tests passed
  against the existing HDD debug target. Formatting and `git diff --check` pass.
  This was a GUI crate test build, not a full Vapor Client binary build or local
  deployment.

### GUI package and local deployment actions — 2026-12-14

- The IDE Run menu now offers `Package configured targets` and `Deploy built
  Vapor locally` when the selected root contains `Vapor-Standalone.toml`. These
  dispatch the shared `PackageApplication` and `DeployApplication` actions;
  they do not add a GUI-specific packaging or deployment implementation. Both
  controls wait for active operations and require saved editor contents.
- When package targets are omitted, the shared application service now uses
  the target matrix declared by `Workspace.vapor.toml`; an explicit target
  list still takes precedence. The shared Client Service now permits an empty
  target list through its request boundary, so this default actually runs;
  explicit malformed target triples remain rejected. GUI delivery commands
  also refuse to start while another workspace operation is pending.
- Verification: all Vapor workspace tests pass, all 121 IDE UI tests pass,
  and all 15 launcher UI tests pass. A pre-existing discovery fixture failed
  under Vapor because managed test temp directories live below the marked root;
  its helper now selects a sibling directory in that case, and the full Vapor
  workspace suite passes. Service tests cover both the omitted-target default
  and rejection of malformed explicit targets. Formatting and `git diff
  --check` pass. Final local Client deployment completed through the
  source-built authority; installed `vapor-gui`, `vapor-ide`, and
  `vapor-client-service` were refreshed, and the GUI binaries contain the new
  action labels. No hosted CI or publication was started.

### Root release-profile promotion — 2026-12-13

- `root deploy` now accepts `--release` and passes the profile selection through
  the shared client action and deployment service. Older serialized actions
  default to debug.
- The first release promotion exposed a layout mismatch between managed
  explicit-target staging and promotion's old implicit-host lookup. Promotion
  was corrected to prefer managed target artifacts, then read the old implicit
  host path only when needed. The later output-path cleanup below consolidates
  new staged outputs and retains only a read fallback for old staged files.
- Verification: the one existing Linux release profile was rebuilt
  incrementally, then `root deploy --release --host-only --skip-docs`
  successfully promoted 13 runtime artifacts. The deployed service and IDE
  host hashes match their staged release outputs; direct installed `vapor
  --help` works. The focused artifact-layout regression passes; previous full
  CLI, application, domain, and service tests passed before the provider
  fallback was added. Formatting and `git diff --check` pass. Existing target
  roots were reused; an accidental default `Vapor/target` created by a test
  command without the managed target environment was removed immediately.
- Current path-reform finding: the staged output layout repeated profile names
  (`dev/debug`, `release/release`). The producer and consumers are now unified
  on `output/<debug|release>/<project>/<runtime-target>`. The development
  action maps `dev` to Cargo's `debug` profile, so staging no longer repeats
  that component. Cargo target trees remain in `targets/`.
- Promotion can still read old explicit-target staged artifacts, and the
  cleanup UI recognizes both the new `output/debug` and old `output/dev` tree.
  New writes use only the canonical path. Content packaging and root release
  promotion now share the same path helper.
- Verification: all 87 `vapor_client_provider` tests pass; formatting and diff
  checks pass. The source-built debug CLI/service reused the existing HDD
  target. Root runtime release build completed and local deploy promoted 13
  artifacts. Installed service and IDE-host SHA-256 values match the canonical
  staged outputs, and installed `vapor --help` starts. The old Windows staged
  output remains readable until it is next rebuilt into the canonical layout.
- No Windows build, remote Actions run, publication, or server deployment was
  performed. The selected HDD has approximately 862 GiB available.


### Paired local candidate and publication — 2026-12-14

- Built candidate `0.5.0-pre-alpha-0.1.10` locally from Client commit
  `bb76e26fbc512f0781152d9c63f999e62d6ffc55` for Linux
  `x86_64-unknown-linux-gnu` and Windows
  `x86_64-pc-windows-gnullvm`. Both archives were created from the selected
  root's existing release targets; no second target root or Cargo profile was
  added. The candidate manifest records both archive digests and all seven
  pinned submodule commits.
- Submitted the retained local candidate without rebuilding. Hosted run
  [#116](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49187775542)
  verified its provenance, signed both immutable bundles, and passed both
  native Linux and Windows signed-install lifecycle gates.
- Hosted run
  [#117](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49188105842)
  verified the prior run and published the signed pair to the Vapor artifact
  service. The post-publication detached Windows setup smoke and temporary
  role-bootstrap retirement both passed. The downloads page lists
  `0.5.0-pre-alpha-0.1.10` for both platforms.
- The already-built Linux release outputs were locally deployed into the
  selected root: 13 runtime artifacts, 5 scripts, 22 tools, 3 SteamPipe
  templates, and 1 launch script were promoted. No source or user data was
  moved; the source checkout and recursive submodules remain clean.
- The first submission attempt created the draft but its immediate release
  inventory read missed the new draft. Resuming the exact saved candidate
  succeeded without rebuilding. This is a small eventual-consistency race in
  the submission handoff to address separately; it did not alter candidate
  bytes or allow publication before the native gates passed.

### Candidate handoff retry fix and paired release — 2026-12-14

- Fixed the candidate submission race in `Vapor-CLI`: draft-release discovery now retries a bounded number of times with backoff before reporting a missing draft. API errors still fail immediately. A regression models delayed draft visibility; it failed with the old one-shot check and passed after the fix.
- Pushed Vapor-CLI commit `f1b075576896cb660204deb8ed1d34268cdb6217` and Client gitlink commit `77df757bb4de6a6b014d1e51320f33fe284a467c` to `dev`. Both checkouts are clean and aligned with `origin/dev`.
- The full Vapor-CLI workspace test task passed, including the delayed-visibility regression. Scoped `rustfmt --check` and both commit whitespace checks passed. Local debug deploy completed using the existing target; the installed source-built CLI remains under the selected root's existing `0.5.0-pre-alpha-0.1.12` app directory. Existing dead-code and linker-option warnings remain non-fatal.
- Built and packaged paired candidate `0.5.0-pre-alpha-0.1.14` from Client commit `77df757bb4de6a6b014d1e51320f33fe284a467c` using the pinned stable `1.97.0` toolchain: Linux `x86_64-unknown-linux-gnu` and Windows `x86_64-pc-windows-gnullvm`. The two archives are 116,027,414 and 114,733,526 bytes; their SHA-256 values are recorded in the local `candidate.json`. The manifest pins all seven recursive submodule commits.
- Hosted run [#129](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49266589693) verified the exact draft and provenance, signed both bundles, and passed Linux and Windows signed-candidate install lifecycle gates. Hosted run [#130](https://github.com/GHF-Studios/Vapor-Client/actions/runs/49267186785) published the signed pair, passed detached Windows setup smoke, and retired the temporary role bootstrap. The Vapor downloads page now lists 0.1.14 for both platforms.
- Locally deployed the same Client revision after the paired release build; the managed CLI reused the existing debug target and completed in under a second for Cargo compilation. The selected HDD remains around 10% used with about 841 GiB free.
- Path-reform evidence: one candidate build populated multiple hash-named release target roots under `targets/linux` while building the product's separate Cargo workspaces and two target triples. No profile or target was deliberately added, and nothing was deleted. Keep this as a concrete target-identity/task-graph item for the reform; do not infer that the roots are redundant until their workspace and artifact mappings are traced.

### Shared task discovery for CLI and GUI — 2026-12-14

- Moved repository task discovery and recipe validation into the shared
  `vapor_client_application` catalog. Both CLI and GUI now list the same sorted
  top-level `tasks/*.vapor` recipes and use the same parser. Invalid recipes are
  visible with their validation error and cannot be run from the GUI; the CLI
  list reports them without executing anything. Missing `tasks/` is an empty
  catalog.
- Added `vapor task list [--workspace PATH]`. `task run` now resolves recipes
  from the shared catalog before dispatching the existing shared service
  operation. An explicit workspace path works without a saved source selection.
- Verification: the shared workspace-task integration suite passed (7 tests),
  all 121 `vapor_ide_ui` tests passed, and all 170 `vapor_cli` library tests
  passed. Formatting checks for Vapor, Vapor-GUI, and Vapor-CLI and all four
  scoped `git diff --check` checks passed. Existing unrelated compiler warnings
  remain.
- Local Developer deployment completed through `vapor client deploy local`
  using the existing HDD debug targets. The installed CLI's
  `task list --workspace <Client>` smoke test listed all four checked-in recipes
  with the expected validated summaries. No stable candidate, hosted CI run,
  or publication was started.
- Scope is limited to shared task discovery/validation and CLI/GUI listing;
  it does not change task execution semantics or implement repository delivery
  reform beyond making the two interfaces consume the same task catalog.

### Canonical state path without implicit migration — 2026-12-14

- `data/state` is now the sole selected-root state location. Removed the fallback
  to root-level `state/`, the first-access merge from a version-specific App
  Instance's `data/state`, and the uninstall hook that triggered that merge.
  The release-local tree is left untouched; no current legacy state was found
  under the selected root or active release.
- Removed the migration-only role/source merge helpers. CLI launch bootstrap
  diagnostics now read only the canonical state path; an unmanaged root-level
  `state/` record is ignored. This follows the map's explicit no-implicit-root
  migration rule. If a legacy state tree must be retained, migration needs an
  explicit user-selected operation rather than occurring during ordinary reads.
- Regression evidence: Core tests prove an unmanaged top-level state directory
  does not override `data/state`, and selected-root initialization does not
  import version-specific app state. Full Core (337), product-layout (32), and
  CLI (170) library suites pass on the existing HDD debug target; formatting and
  scoped whitespace checks pass. Existing Steam cleanup and provider warnings
  remain unrelated.
- Local Developer deployment completed from source into the existing
  `0.5.0-pre-alpha-0.1.12` installation. The installed CLI task-list smoke
  passed. The one-shot `setup inspect` form is not available; that command
  requires the interactive shell. No state was moved or deleted, no new target
  or profile was introduced, and no release/hosted run was started.

### Generated documentation joins the canonical root API — 2026-12-14

- The selected Linux root already contains the generated documentation site at
  `<root>/docs` (about 110 MiB). The documentation provider wrote that path by
  joining the root directly, and a fresh-root initializer did not provision it;
  the root map omitted it even though the site is persistent Vapor output.
- Added `VaporRootLayout::documentation()`, routed the provider through that
  API, and made root initialization create `docs/`. Updated the root map to
  include the generated local documentation site. Existing data was neither
  moved nor deleted. Empty root-level `downloads/` and `extract/` remain
  untouched; active installation caches are under `cache/`.
- Verification: the two focused product-layout regression tests pass, and all
  90 `vapor_client_provider` library tests pass using the existing HDD debug
  target. No new target/profile was created. Existing unrelated dead-code and
  unused-variable warnings remain.

### Root API owns active task and delivery destinations — 2026-12-14

- Extended `VaporRootLayout` with canonical diagnostics and Platform SSH-access
  paths. Routed CLI documentation lookup/build, diagnostics storage, selected
  output roots, OpenSSH and app-service temp paths, SSH handoff temp, and
  Windows installer handoff logs/staging through the root API. Fresh roots now
  include `diagnostics/`; the target map lists it beside generated `docs/`.
- These are path-construction changes only: destinations remain the existing
  `<root>/...` folders. No live root data was moved or deleted.
- Verification on the existing HDD debug target: `vapor_client` (23),
  `vapor_client_application` (28), `vapor_client_provider` (90), `vapor_core`
  (337), `vapor_product_layout` (32), `vapor_cli` (170), and
  `vapor_installer` (35) library tests all pass. Rust formatting and scoped
  diff checks pass. Existing Steam-cleanup and provider warnings remain.
- `vapor client deploy local` completed into the current
  `0.5.0-pre-alpha-0.1.12` install using existing target roots. The installed
  task catalogue lists all four Client recipes. One-shot `vapor docs path`
  requires the interactive shell, so the path command itself was not smoke
  tested from this invocation. No release publication or hosted CI run started.

### Remove remaining production joins for root-owned areas — 2026-12-14

- Continued the selected-root audit and converted active source validation,
  Cargo build-lock/cache paths, workspace target cleanup, cross-target tool roots,
  SteamCMD/OpenSSH roots, and SSH access construction to `VaporRootLayout` area
  accessors. Added the explicit `cache/build-locks` accessor and its path
  assertion. Remaining root joins from the audit are layout implementation,
  test fixtures, or intentional resolution of stored relative source paths.
- Verification on the existing HDD debug target: product layout (32), Core
  (337), provider (90), and client application (28) tests pass. Formatting and
  scoped diff checks pass. The local Client deploy completed into the existing
  `0.1.12` installation; task-list smoke passed. The managed Rust toolchain has
  the Windows target, but no Windows target cache exists in the established
  target layout, so this batch did not seed another target. No release or
  hosted CI run started.

### Select a runner-local Linux Vapor root — 2026-12-14

- The reusable Linux Actions workflow selected `$HOME/Vapor` and separately
  hardcoded that location for Superworkspace and source checkout, while the
  Windows hosted lane already selects its root under `RUNNER_TEMP`. Changed
  Linux to select `$RUNNER_TEMP/Vapor` once and derive setup, Superworkspace,
  source checkout, output, and cleanup paths from that root.
- Updated the delivery map: hosted jobs use an explicit ephemeral root under
  the runner temporary directory, not a home-directory default.
- Verification: `git diff --check` and focused workflow assertions pass. No
  Client binary was built or deployed; this is a workflow-only path change.
  Hosted Linux execution is the remaining integration check.

### Remove obsolete Windows release bootstrap compatibility path — 2026-12-14

- The Windows stable-release lane still carried a large one-off branch for the
  old 0.1.1 setup: implicit-root installation, a pinned temporary CLI archive,
  and a `LOCALAPPDATA` path workaround. The current signed release is 0.1.14
  and the published candidate passed native Windows setup lifecycle checks.
- Removed those version-specific branches. The workflow now requires the
  signed setup to install into the explicit runner-local `RUNNER_TEMP/Vapor`
  root and requires its managed installer to provide the current toolchain
  setup operation. System Git remains host-owned and is resolved through
  Vapor's provider.
- Verified the exact published `0.1.14` submodule pins used by the paired
  candidate: Installer commit `4accb0b` accepts `app install --root` and
  exposes `toolchain install`; CLI commit `f1b0755` contains the provider
  operations used by this workflow. The extracted Windows shell blocks pass
  `bash -n`, stale fallback references are absent from the active build lane,
  and `git diff --check` passes. No build target/profile was created.
- Removed the now-dead per-job temporary CLI cleanup step. The separate
  post-publication and expiry tasks remain as cleanup for already-created
  temporary bootstrap releases/tags. Hosted Windows execution remains the
  integration gate.


### Build-axis clarification — 2026-12-14

- Build selection has only the `debug`/`release` Cargo profile and Linux/Windows
  runtime target axes. `targets/path-reform` is a legacy manual target-directory
  cache name, not a build profile or target; current managed tasks do not select
  it. Its existing files remain untouched while the cache ownership decision is
  made. No extra profile, target, or cache was created.
- The `.1.16` paired candidate was packaged from existing staged outputs without
  a Cargo rebuild. Hosted validation and publication still require the exact
  candidate assets to be attached to its draft release; browser controls in this
  session do not expose local-file attachment selection.


### Root-local entrypoints and self-contained relocation — 2026-12-15

- Installer install/repair/root selection now writes the stable launcher inside
  the selected root at `bin/vapor` (Linux) or `bin/vapor.cmd` (Windows). Setup
  no longer edits shell profiles or user PATH and no longer writes a home root
  pointer. Process root discovery uses `VAPOR_ROOT` or executable ancestry.
- Root relocation now copies and verifies the whole root only. A launcher under
  the copied root discovers that root from its own location; it does not
  repoint a global locator. Historical `.vapor-root` handling remains only in
  confirmed erase cleanup for previously-created files.
- Renamed the obsolete `select-root` operation to `ensure-launcher` across the
  Installer CLI, UI, tests, and current documentation. It validates one
  explicit root and writes only `<root>/bin/vapor[.cmd]`; it no longer implies
  a machine-wide active-root setting. Updated the architecture map to prohibit
  global PATH/profile/registry/XDG and home-locator integration.
- Added a Windows launcher regression that rejects duplicate root-marker
  labels. It caught an accidentally duplicated batch label during removal of
  the old `.vapor-root` fallback; the duplicate was removed and CRLF preserved.
- Verification on the existing HDD debug target: product layout 31/31, Core
  root relocation 10/10, Installer 34/34. `cargo check -p vapor_installer_ui`
  passes. Scoped rustfmt, Linux `bash -n`, and whitespace checks pass. Existing
  dead-code warnings are in Steam uninstall cleanup. No release/profile/target
  directory was created, no data/root moved, and no deployment or publication
  occurred.
- A disposable `/tmp` root-local launcher smoke passed: copied `bin/vapor`
  found the marked root, launched its active app, and passed both `VAPOR_ROOT`
  and `TMPDIR` from the copied root to the child process. The fixture was
  removed afterward.
- Remaining: fresh-root and moved-root runtime checks, native Windows setup
  validation, and a Loo-Cast-owned Steam launch root handoff. Current depot
  scripts still read the old locator, but new setup does not create it; absent
  that file the existing bundled chooser is used. Do not restore global Vapor
  state to solve this integration.


## Update — 2026-12-15 paired candidate publication

- Candidate `05352636b265cc1495c79bf8ec1a3291008f45be6e7024b131d93ec23c703a39` from Client source commit `5600d53` passed signed verification and native Linux/Windows install lifecycle gates in run #142 (`49487290030`). Publish-only run #143 (`49497411896`) succeeded after retrying a transient GitHub API 502; the exact candidate was published, the detached Windows setup smoke passed, and the temporary role bootstrap was retired. The downloads page now lists setup `0.5.0-pre-alpha-0.1.16` on both platforms. No rebuild was performed during publication.
- This closes the hosted paired-candidate-to-publication checkpoint for that candidate. It does not prove a clean selected-root setup/restore on both operating systems or complete the broader root and task-workbench reform.

### Selected-root terminology and branch naming — 2026-12-15

- Confirmed the live Client local and remote branch set is exactly `main` and
  `dev`. Similar text elsewhere is an unrelated crate/application name, not a
  branch reference. Steamworks dashboard branch renaming remains Leslie's
  separate manual action.
- Updated current CLI/Installer/Steam-entrypoint guides and user-facing
  messages to describe one selected Vapor root instead of the obsolete “Vapor
  User Data” split. The discovery guide now accurately says `.vapor-root` is
  only stale-locator cleanup and not launch discovery; the separate Steam
  depot-to-selected-root handoff remains open.
- Installer product-root creation now obtains the selected root through
  `StandaloneProductLayout::vapor_root()` instead of reconstructing it by
  walking up two parents. This keeps path ownership attached to the shared
  layout contract.
- Validation on the existing HDD debug target: Installer 37/37 tests and CLI
  170/170 tests pass; scoped rustfmt and all three submodule diff checks pass.
  No new Cargo target or profile was created. Warnings are existing dead-code
  warnings in Steam cleanup and an unrelated provider parameter.

### Root-local command discovery and runtime identity correction — 2026-12-15

- This checkpoint supersedes earlier notes in this workstream that said setup
  writes shell-profile blocks, global/user PATH entries, or a home-root pointer.
  Current policy is root-local launch only: install/repair writes
  `<root>/bin/vapor[.cmd]`; Vapor does not edit shell profiles, global PATH,
  registry, or user environment variables. Root relocation is copy, verify,
  and invoke the copied root-local launcher.
- Runtime identity now has two separate environment values: `VAPOR_ROOT` is
  the explicitly selected, relocatable data/toolchain root; `VAPOR_INSTALL_ROOT`
  identifies the active app release. Core Cargo processes, SDK status, generated
  activation scripts, and Steam provider invocation use that distinction.
  Inherited `VAPOR_HOME` is removed from managed Rust and Steam child processes;
  it remains only in uninstall/migration cleanup for older installs.
- SteamCMD persistent/login state now resolves beneath `<VAPOR_ROOT>/steam`,
  independent of which versioned app release is active. The architecture map
  and SDK workspace help text were corrected to match root-local command
  discovery and the two-root contract.
- Verification: Core 361/361 and SDK Core 13/13 passed in the existing HDD
  debug target in the preceding work slice; the CLI workspace check passed
  after formatting; Steam provider tests pass 7/7, including a regression for
  distinct install/root environment values. No additional target/profile was
  created. Native Windows runtime behavior and live install/relocation remain
  unverified. No commit, push, publication, or deployment was performed.
