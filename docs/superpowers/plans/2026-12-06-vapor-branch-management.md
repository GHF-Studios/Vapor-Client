# Vapor Branch Management Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Establish Vapor as the user-facing guide and manager for branch workflows across its registered multi-repository workspace.

**Architecture:** Keep Git as the provider. Use Vapor's existing Superworkspace graph to determine scope and add Vapor-native branch concepts above it. Start with read-only inventory, then offer explicit task-level local branch creation with full preflight and rollback.

**Tech Stack:** Rust, Clap, Vapor CLI, Vapor Core's system-Git provider and Superworkspace discovery.

**Overview:** `docs/superpowers/specs/2026-12-06-vapor-branch-management-overview.md`

## Constraints

- Permanent and temporary branches are both valid.
- Task start may create/switch to local branches only in explicitly selected repositories after all selected repos pass preflight.
- Task integration is now explicitly in scope: it may merge only branches linked by a saved Vapor task into their recorded base branches, after a read-only preview and whole-selection preflight.
- No branch deletion, prune, or rebase is in scope. Remote contact is limited
  to explicit one-remote branch refresh and the one-ref push preview plus its
  separate confirmation; local status and task integration do not fetch or
  contact remotes. Existing branches are never selected by guessing.
- Do not enroll arbitrary filesystem repositories; honor Vapor's declared graph.
- Use Vapor's identity-safe Git provider for all branch reads and writes.
- No public publish or Platform deployment in this pass. Follow every Vapor
  Client build/test compile with `client deploy local`, as requested; native
  Linux and Windows release validation must remain paired.

## Task 1: Add a read-only branch workspace status command

**Files:**
- Modify `Vapor-CLI/crates/vapor_cli/src/command/model.rs`
- Add `Vapor-CLI/crates/vapor_cli/src/command/branch_commands.rs`
- Modify `Vapor-CLI/crates/vapor_cli/src/command.rs` and `app.rs` for shell/host command routing
- Tests alongside the parser and command model

**Behavior:**
- `vapor branch status` works through both the supported direct command and shell.
- Discover the current registered Superworkspace through Vapor installation state.
- Inspect each repository in Vapor's discovered repository graph using identity-safe, read-only Git commands.
- Display branch, clean/dirty, upstream, and ahead/behind facts; distinguish detached HEAD and repositories that cannot be inspected.
- Continue listing other repos if one inspection fails, and make the failure visible.

**Acceptance:**
- Parser tests cover branch status records with clean/dirty worktrees, detached HEAD, missing upstream, and ahead/behind counts.
- Command grammar tests cover direct and shell invocations.
- Focused Vapor CLI tests and formatting pass.

**Progress:**
- [x] Add the `branch status` shell and one-shot command surfaces.
- [x] Add Superworkspace-scoped, read-only Git inspection and porcelain-v2 parsing.
- [x] Add focused parser and command-vocabulary tests.
- [x] Build the focused CLI workspace through Vapor's managed incremental
  build; it completed for the native Linux target.
- [x] Execute the new one-shot command through that Vapor-built CLI against
  the registered Superworkspace. It reported all 17 repositories currently
  recognized by Vapor, including clean/dirty, detached, upstream, and
  ahead/behind states.
- [x] Run Vapor-managed Git whitespace checks in the parent and CLI worktrees.
- [x] Run Vapor-managed CLI formatting and tests after the local Developer
  setup reported ready; all 44 CLI tests passed.

## Task 2: Persist the workstream checkpoint

- Keep this as a component of the foreground integrated Vapor runtime program.
- Record the status command, test evidence, scope boundaries, and next branch-model work in `standalone-vapor-runtime.md`.
- Link this overview and plan from the workstream record.

- [x] Save the durable overview and implementation plan and register the
  branch-management component in the foreground runtime workstream.
- [x] Run `vapor branch status` against the real Superworkspace using the
  freshly built Vapor CLI.
- [x] Add branch-task records and a guided local task-start operation in Task 3.

## Task 3: Start linked branch tasks

**Behavior:**
- `branch task list` reads task records from Vapor User Data without creating
  files as a side effect.
- `branch task start ID --repository NAME ...` accepts only exact labels from
  `branch status`; task IDs are safe short local identifiers and Git validates
  the requested branch name.
- Preflight all requested checkouts before mutation. Reject dirty or unborn
  repositories, duplicate/unknown selections, duplicate task IDs, and branch
  refs already present in any selected repository.
- Create the new branch in each selected repository through the identity-safe
  Git provider, then persist relative repo names plus base branch/commit.
- On a later Git or state-write failure, roll back only branches that this
  invocation successfully created and that remain unchanged and clean.
- `persistent` and `temporary` describe intent; no automatic deletion or
  remote operation is performed.

**Progress:**
- [x] Add Vapor command grammar, help text, and operator documentation.
- [x] Add local task records under the canonical Vapor User Data state
  directory, with staged writes and a reversible backup swap.
- [x] Add explicit multi-repository branch start with all-selection preflight
  and conservative rollback.
- [x] Add parser, task-state, dirty-preflight, persistence, and scratch-Git
  rollback tests.
- [x] Add read-only `branch task show ID` to compare saved task refs with the
  live registered workspace and their recorded base commit.
- [x] Run Vapor-managed CLI formatting and tests; 49 CLI tests passed.
- [x] Smoke-test command help/list and verify the live dirty CLI checkout is
  refused before any branch ref is created.
- [x] Add guided local task preview and integration in Task 4 below.
- [x] Add explicit attachment for existing local branches in Task 5 below.
- [x] Add explicit remote refresh in Task 8; task lifecycle interpretation
  stays queued.

## Task 4: Preview and integrate a recorded task

**Behavior:**
- `branch task preview ID` reports each saved task branch, its recorded base,
  whether it is already integrated, can fast-forward, requires a merge commit,
  or is blocked. Repository selection is explicit when narrowed; omitted
  selection means all repositories linked to that task.
- `branch task integrate ID --confirm-plan TOKEN` uses the same preflight as preview, refuses dirty
  checkouts, missing/stale task refs, active Git operations, conflicts, and
  non-fast-forward input in fast-forward-only mode. On an explicit integrate
  action, Vapor switches a clean checkout to the recorded target branch and
  leaves it there after successful integration.
- The default merge mode preserves standard Git behavior (fast-forward when
  possible, merge commit when divergent). `--ff-only` is available for
  callers who want to forbid merge commits.
- Preflight the full selected set before changing any repository. Execute only
  saved task links, never arbitrary branch names. Integrate local refs only;
  preview prints a confirmation token bound to the task, selected repositories,
  strategy, branch tips, and checkout state. Integration requires that token
  and refuses stale plans if it no longer matches. Branch switching must use
  Git's no-overwrite-ignored-files guard so ignored local files are preserved.
  Do not fetch, push, delete task branches, or
  contact a remote.
- Multi-repository commits are not transactionally atomic. If an unexpected
  Git or filesystem failure occurs midway, report exactly which repos were
  integrated; rerunning is safe because already-integrated repos are skipped.

**Acceptance:**
- [x] Scratch-Git tests cover fast-forward, already-integrated, clean divergent
  merge, conflicting merge, ff-only refusal, dirty checkout refusal,
  stale-preview refusal, ignored-file protection during switching, and
  multi-repo preflight before mutation.
- [x] CLI/parser/help and command documentation show preview and integrate
  usage.
- [x] Vapor-managed formatter, 63 focused CLI tests plus 2 SDK CLI tests, and native CLI build pass.
- [x] Read-only smoke test confirms no current saved task is available; no live
  branch was guessed or merged. Restore the previously active `vapor` source.

## Task 5: Attach existing branches to a Vapor task

**Behavior:**
- `branch task attach ID --repository NAME --branch BRANCH --base BASE`
  registers an existing local branch under a new task, or appends a different
  repository branch to an existing task.
- Require exact repository identity from the registered Superworkspace and
  existing local task/base refs. Capture the selected base branch's current
  commit as the task's base identity.
- Do not create, delete, switch, merge, or push Git refs. Permit the existing
  worktree to be dirty; later preview/integration will require it clean.
- Allow at most one saved branch link per repository in a given task. Preserve
  original task title, lifetime, and creation time when attaching later repos.

**Progress:**
- [x] Add shell and one-shot parser vocabulary.
- [x] Add explicit ref and repository checks and durable task-link persistence.
- [x] Test creation, extension across repos, duplicate rejection, and grammar.
- [x] Run Vapor-managed formatter, 63 focused CLI tests plus 2 SDK CLI tests, and native CLI build.

## Task 6: Review and select local changes for stage/commit

**Behavior:**
- `branch changes` inspects staged, unstaged, untracked, and conflicted paths across the declared Superworkspace without contacting remotes.
- `branch stage` and `branch unstage` require one registered repository and explicit literal repository-relative paths. Neither command changes other paths in the index or worktree; unstage leaves file contents in place.
- `branch commit` requires explicit repository-relative paths, a non-empty message, staged changes in every selected path, no untracked files within selected paths, and no additional unstaged edits in the selected paths. Use Git's path-limited commit behavior so unrelated staged changes remain staged.
- Reject absolute, traversal, duplicate, or empty path selections. Refuse mutations during an in-progress Git merge, rebase, cherry-pick, revert, bisect, or sequencer operation.
- Keep local commit distinct from remote push. Preserve the configured Git identity, hooks, and signing behavior.

**Progress:**
- [x] Add `branch changes` with NUL-safe path reporting and per-repository errors.
- [x] Add explicit path-scoped `branch stage`, `branch unstage`, and `branch commit` commands.
- [x] Move local-change inspection into Vapor Core and expose staged,
  unstaged, untracked, and conflicted paths through the shared Client snapshot;
  Studio reads that same state and offers an explicit local refresh.
- [x] Cover parser behavior, path validation, selected-path staging, staged-change preservation, selected unstaging for tracked and new files, and commit refusal when selected content changed after staging.
- [x] Cover shared Core parsing and real scratch-repository inspection, plus
  backward-compatible protocol decoding and serialization of change categories.
- [x] Commit preflight rejects a selected untracked file, an unstaged tracked selection, and untracked descendants under a selected directory.
- [x] Review Git version compatibility for divergent merge previews; require Git 2.38+ only on that path while retaining the general Git 2.30 minimum.
- [x] Detect paused rebase/sequencer state using worktree-aware Git administrative paths.
- [x] Run Vapor-managed Core and CLI formatting/tests; no local changes were committed or pushed.
- [x] Run Vapor-managed Core and Studio formatting/tests and deploy the Client
  locally after the build. Studio passed all 19 UI tests.
- [x] Finish bringing diff review, path-scoped stage/unstage, and selected-path
  commit into the shared Client action surface and Studio UI. Studio now uses
  the shared service actions and Core mutation rules.
- [x] Keep Git path identities separate from escaped display labels; model
  rename paths as both endpoints, copy paths as destination-only, and make
  non-UTF-8 paths visible but non-selectable in the string-based protocol.
- [x] Bind diff previews to their selected paths and mark/hide stale patches
  after selection changes; older preview snapshots still decode.
- [x] Run Vapor-managed Core/Client and Studio formatting and test suites, then
  locally deploy the updated Client.
- [x] Add a separate remote-push preview and confirmation workflow in a later task.

## Task 7: Preview and confirm one remote branch push

**Behavior:**
- Add `branch push preview --repository NAME --remote REMOTE --branch DESTINATION` and `branch push confirm --repository NAME --remote REMOTE --branch DESTINATION --confirm-plan TOKEN`.
- Preview starts from the checked-out local branch and requires all destination inputs explicitly.
- Preview is an explicit remote operation: resolve exactly one fetch URL and exactly one push URL, require them to match, observe and dry-run through the selected remote alias (never put a potentially credential-bearing URL in process arguments), and reject mirror/multi-push, configured push-option, and custom upload/receive-pack policies. The dry-run skips local pre-push hooks; a confirmed real push runs the hook once.
- Show source branch and commit, remote name and destination ref, observed remote tip or absence, commits to send, and current local changes. Refuse non-fast-forward updates. Equal tips are a no-op.
- Print a recomputable confirmation token bound to the repository identity, current branch and HEAD, remote name and resolved URL, destination ref, observed remote tip, and policy. Confirmation recomputes all inputs and refuses stale plans.
- Actual push uses the immutable commit object shown in preview, a single explicit refspec, and an expected-value lease for the observed remote tip (including nonexistence), with no force, deletion, prune, mirror, all-branches, tags, or configured server push options. Normal Git authentication, hooks, and server policy remain active.
- Keep the operation one repository at a time; it does not create PRs, merge, or run remote work.

**Acceptance:**
- Scratch local bare-remote tests cover fast-forward/new-branch, no-op, divergence, remote advancement or creation after preview, local HEAD change, ambiguous push URLs, mirror configuration, and explicit-refspec behavior.
- Tests also cover custom push transports, configured server push options,
  pre-push hook behavior, and dotted or quoted remote names when inspecting
  transport configuration.
- Preview output and failures never reveal credential-bearing remote URLs.
- CLI help/docs explain that preview contacts the selected remote and only the confirmation command pushes.
- Implementation and local verification completed: the command model, dispatcher,
  preview/confirmation flow, docs, and scratch bare-remote regression tests are
  present. Tests cover new ref, no-op, non-fast-forward, stale preview and
  remote-ref creation, local branch movement in the final race window, separate
  fetch/push URL refusal, multiple push URLs, mirror configuration, configured
  push options, custom transport commands, and that dry-run skips the local
  hook while confirmed push runs it once. Vapor-managed formatter and tests
  passed (`fmt --project vapor-cli`, 93 CLI tests, and 2 SDK CLI tests).
  No real remote was contacted, and no commit or push was performed.

## Task 8: Explicitly refresh one remote's branch tracking refs

**Behavior:**
- Add `branch refresh --repository NAME --remote REMOTE`. Both values are
  required and must identify one repository in the registered Superworkspace
  and one configured remote in that repository.
- Use one configured fetch URL through the remote alias; refuse missing or
  multiple URLs and custom `upload-pack` commands. Never put the resolved URL
  in process arguments or user-visible errors.
- Run an atomic fetch with the explicit refspec
  `+refs/heads/*:refs/remotes/<remote>/*`, with tags, prune, submodule
  recursion, `FETCH_HEAD` writes, and automatic maintenance disabled. This
  intentionally refreshes every branch under that one remote-tracking
  namespace, leaves deleted remote branches' old tracking refs in place, and
  does not alter local branches, HEAD, index, or worktree.
- Refresh is always user-invoked; status and task commands remain offline and
  never fetch implicitly.

**Acceptance:**
- Scratch bare-remote tests prove one remote's branches are refreshed while
  local branches, HEAD, index, working-tree contents, tags, stale tracking
  refs, and `FETCH_HEAD` remain unchanged.
- Tests reject unknown repositories/remotes, multiple fetch URLs, custom
  upload-pack, and malformed remote-tracking ref destinations.
- Shell/one-shot parsing, help, and command documentation explain the explicit
  network operation and its exact local effects.
- Run Vapor-managed CLI formatting and the full CLI test workspace.

**Progress:**
- [x] `branch refresh` is available in shell and
  one-shot modes, with an explicit one-remote branch-only fetch, safe remote
  alias handling, quiet credential-safe failures, and regression tests for
  tracking-only effects, stale refs, tags, `FETCH_HEAD`, local checkout state,
  missing/ambiguous URLs, and custom upload-pack. Vapor-managed formatting and
  the full CLI workspace tests passed (`98` CLI tests plus `2` SDK CLI tests).
  No live remote was contacted.

## Task 9: Show cached upstream state for saved task branches

**Behavior:**
- Extend `branch task show ID` to report the linked task branch's configured
  upstream and ahead/behind counts against its local tracking ref, whether or
  not that task branch is currently checked out.
- Distinguish no configured upstream from a configured upstream whose local
  tracking ref is missing. Label counts as cached and potentially stale; only
  the explicit Task 8 refresh updates remote-tracking refs.
- Keep task inspection read-only and offline. Do not fetch, change refs, alter
  checkout state, or infer task completion/retirement semantics.

**Acceptance:**
- Scratch bare-remote tests cover an unchecked-out branch with a configured
  upstream, ahead/behind divergence, missing cached tracking ref, and a remote
  advance that remains invisible until a separate explicit refresh.
- Existing base-commit, checkout, dirty state, and no-upstream behavior stay
  unchanged.
- Vapor-managed CLI formatting and the full CLI test workspace pass.

**Progress:**
- [x] Add cached upstream inspection for saved branches, including branches
  that are not checked out and configured upstreams with missing local tracking
  refs.
- [x] Verify divergence against the local tracking ref without network access;
  label it as potentially stale until explicit refresh.
- [x] Run Vapor-managed CLI formatting and tests (100 CLI tests plus 2 SDK CLI
  tests). No live remote was contacted.

## Task 10: Review staged and unstaged patch content in Vapor

**Behavior:**
- Add `branch diff --repository NAME [--staged | --unstaged] [--path PATH ...]`.
  With neither selector, show both staged and unstaged tracked patches; either
  selector narrows output to one patch type.
- Optional repeated paths are explicit literal repository-relative paths.
  Refuse absolute paths, parent traversal, and duplicate paths using the shared
  path validator.
- Disable external diff drivers and text conversion. Do not fetch, mutate
  refs/index/worktree, or include untracked file contents. Escape terminal
  control characters in patch contents. `branch changes` remains the place to
  discover untracked paths.

**Acceptance:**
- Scratch-repository tests show staged and unstaged content separately,
  preserve status across inspection, reject unsafe paths, and prove wildcard
  characters are literal.
- Command parser and one-shot host command expose the read-only operation.
- Vapor-managed CLI formatting and test workspace pass.

**Progress:**
- [x] Add command parsing and scratch-repository regression tests; confirm the
  parser test failed before implementing the command.
- [x] Implement staged/unstaged tracked patch output through the managed Git
  provider with external diff/textconv disabled and literal path filters.
- [x] Update CLI command reference, branch workflow spec/plan, and workstream.
- [x] Run Vapor-managed formatting and CLI tests (104 CLI tests plus 2 SDK CLI
  tests). No live remote was contacted.

## Task 11: Inspect bounded local commit history

**Behavior:**
- Add `branch log --repository NAME [--branch BRANCH] [--limit COUNT]` for the
  current commit or one exact local branch. Default to 20 results and cap at
  100.
- Resolve only `refs/heads/BRANCH`; reject missing or malformed names and do
  not accept arbitrary revision expressions or remote-tracking refs.
- Escape terminal control characters in commit subjects. Never fetch or contact
  a remote.

**Acceptance:**
- Scratch-repository tests verify branch scoping, newest-first bounded output,
  missing-branch handling, and limit validation.
- Command parser and one-shot host command expose the operation.
- Vapor-managed CLI formatting and full test workspace pass.

**Progress:**
- [x] Confirm parser regression fails before adding the command.
- [x] Implement exact local-branch history with a 1–100 result bound.
- [x] Update CLI reference, branch workflow overview, and workstream.
- [x] Run Vapor-managed formatting and CLI tests (107 CLI tests plus 2 SDK CLI
  tests). No live remote was contacted.

## Task 12: Resolve a reviewed task merge conflict in Vapor

**Behavior:**
- Preserve the read-only preview and explicit confirmation-token gate. A
  conflicting integration preview reports that a conflict is expected; a
  confirmed integration may start that merge only when exactly one repository
  is selected. Multi-repository integrations remain conflict-free-only.
- When the confirmed merge stops on conflicts, leave the ordinary Git merge
  state in place and tell the user how to inspect, resolve, continue, or abort
  through Vapor.
- Add `branch conflict show --repository NAME --path PATH` to display the
  unmerged index's base/ours/theirs content for one exact conflicted path.
  Escape terminal controls and summarize binary or oversized sides without
  dumping them.
- Add `branch conflict resolve --repository NAME --path PATH --choice ours|theirs`
  to explicitly select and stage one side. Preserve manual-edit resolution via
  `branch stage`; allow that operation only for resolved conflict paths during
  an active merge, while continuing to refuse unrelated in-progress Git
  operations.
- Add `branch task continue ID --repository NAME` and `branch task abort ID
  --repository NAME`. Both verify the active merge matches the saved task's
  recorded base and linked task branch. Continue requires no unmerged paths
  and completes the two-parent merge using Git's prepared message; abort
  delegates restoration to `git merge --abort`.

**Acceptance:**
- Scratch Git tests cover conflict preview/token, single-repo confirmed merge
  start, side inspection, explicit side resolution (including a delete-side
  choice), manual stage resolution, merge continuation with the expected two
  parents, abort restoration, stale/mismatched task refusal, and multi-repo
  conflict refusal before mutation.
- Parser, one-shot/shell routing, help, user docs, branch overview, and
  workstream records are updated.
- Vapor-managed formatting, CLI tests, and native CLI build pass. No live
  repository merge or release operation is performed.

**Progress/result:** Implementation and regression tests are complete. Scratch
Git tests include a deleted-side choice and refusal when the active merge
source differs from the saved task. Vapor-managed formatting passes; the CLI
suite passes (115 CLI tests plus 2 SDK CLI tests); the native CLI build and
one-shot help smoke checks pass. Independent read-only review found no blocker.
No live repository merge, remote contact, commit, push, publication, or deploy
occurred.

## Task 13: Resume a saved task branch through Vapor

**Behavior:**
- Add `branch task checkout ID --repository NAME`, resolving the repository
  only through the saved task link and registered Superworkspace.
- Require a clean worktree and no active Git operation. Switch only to the
  linked existing local branch; if already checked out, succeed as a no-op.
- Use Git's no-overwrite-ignored-files behavior. Do not create refs, fetch, or
  push.

**Acceptance:**
- Scratch-repository tests cover clean switch, already-current no-op, dirty
  worktree and in-progress-operation refusal, and preservation of an ignored
  file that would collide with the target branch.
- Parser, one-shot host command, and CLI reference are updated.
- Vapor-managed CLI formatting, tests, and build pass.

**Progress/result:** Parser and behavior tests were added first; the parser
test failed because the task command did not exist. Implementation now passes
the Vapor-managed formatter and all 120 CLI tests plus 2 SDK CLI tests. The
native CLI build and one-shot help check pass. No live branch was switched and
no remote was contacted.

## Task 14: Manage ordinary local branches in Vapor

**Behavior:**
- Add `branch list [--repository NAME]` for local branches in the registered
  Superworkspace; when a repository is omitted, list each registered repo.
  Clearly mark the current branch and show cached remote-tracking refs only as
  stale-capable observations. Do not fetch.
- Add `branch create --repository NAME --name BRANCH [--from REF]`. Validate
  the name with Git and create one local ref without switching the worktree;
  default the start point to the current commit. Refuse an existing local ref.
- Add `branch checkout --repository NAME --branch BRANCH`. Switch only to an
  existing local branch after confirming the worktree is clean and no Git
  operation is active. Preserve ignored files with Git's no-overwrite guard.
- These operations do not create or alter task records, delete branches, fetch,
  or push. Task-linked flows remain the way to coordinate one branch across
  multiple repositories.

**Files:** shared branch operations in `Vapor/crates/vapor_core`, typed actions
and snapshots in `Vapor/crates/vapor_client_domain` and
`Vapor/crates/vapor_client_service`, CLI adapters in
`Vapor-CLI/crates/vapor_cli`, and controls in
`Vapor-Studio/crates/vapor_studio_ui`, plus user/workstream docs.

**Acceptance:**
- Parser tests cover all three commands and optional repo selection for list.
- Scratch-Git tests cover local/remote ref listing without remote contact,
  create from HEAD and explicit ref, duplicate/invalid names, safe clean
  checkout, and dirty/active-operation/ignored-collision refusal.
- CLI and GUI use the same Core create/checkout rules; GUI actions go through
  the shared Client service and receive the shared repository snapshot.
- The service resolves repository names only through the configured Vapor
  Superworkspace, requires Developer readiness, refuses fixture sessions and
  active operations, and exposes action readiness to the GUI.
- Vapor-managed Core/service, CLI, and Studio formatting/tests pass; locally
  deploy the Vapor Client after building it.

**Progress/result — 2026-12-07:** Implemented `branch list`, `branch create`,
and `branch checkout` in the Vapor CLI, and moved create/checkout safeguards
into shared Vapor Core operations. The Client service now exposes typed
Developer actions that resolve registered repository names and update the
shared branch snapshot. Studio's Git panel now supports local branch creation
and checkout through those service actions; it has no direct Git calls. Create
validates names and commit starts, adds one local ref without switching, and
does not set an upstream. Checkout requires a clean worktree, no active Git
operation, an existing local ref, and Git's ignored-file overwrite guard.
Scratch Git tests cover those safety paths, and fixture sessions are rejected.
Vapor-managed formatting passed; Core/service tests passed, all 135 CLI tests
and 2 SDK CLI tests passed, and Studio's 19 tests passed. The Client was
re-built and locally deployed through `client deploy local`; the existing local
instance label remains `0.5.0-pre-alpha-0.1.1`. No real branch was created or
switched, and no public publish, push, or remote deployment occurred. GUI
visuals were not manually inspected in this session.

## Task 15: Inspect and resolve merge conflicts through shared Client state

**Behavior:**
- The shared service snapshot exposes bounded base/ours/theirs data for
  unresolved paths in ordinary Git merges, distinguishing deleted, empty,
  binary, oversized, and submodule-commit sides.
- The shared Client action lets a Developer explicitly select `ours` or
  `theirs` for one exact path. It stages only that path and never commits,
  continues, or aborts the merge.
- Studio consumes the same snapshot/action contract as CLI-facing workflows;
  saved-task provenance checks remain required for task-specific
  continue/abort, so those operations are not generalized into the GUI yet.

**Progress/result — 2026-12-07:** Core conflict inspection/resolution now
handles exact paths, bounds blob previews, and safely represents gitlink
conflicts as submodule commit IDs. Domain/protocol actions and snapshots carry
the shared contract; the Client service enforces Developer readiness, rejects
fixtures and concurrent operations, and only stages the selected side. Studio
shows collapsed side previews and explicit ours/theirs buttons. Vapor-managed
`fmt --project vapor`, `fmt --project vapor-studio`, and `test --project
vapor-studio` passed; the full `test --project vapor` suite also passed,
including the new submodule conflict regression. `client deploy local`
rebuilt and deployed the Client into the existing `.1.1` app-instance path;
that signed release label is unchanged. No live merge was modified. Pushes,
publishing, and remote deployment were not performed; Studio visuals still
need a user check.

## Task 16: Continue and abort saved task merges through shared Client state

**Behavior:**
- Continue and abort apply only to an ordinary active merge that still matches
  one exact saved task, registered repository, base branch and recorded base
  commit, plus the task branch commit recorded in `MERGE_HEAD`.
- Core owns the validation and Git operation. CLI and Studio use the same
  operation; neither accepts arbitrary merge state or contacts a remote.
- Discovery skips stale task records whose local source branch was deleted,
  without allowing malformed ledger data or Git inspection errors through.
- Studio exposes Continue only after conflicts are resolved and provides an
  explicit Abort action while the matching task merge remains active.

**Progress/result — 2026-12-07:** Added shared Core continue/abort operations,
typed Client actions and snapshot provenance, service dispatch, CLI integration,
and Studio controls. Fixed the CLI abort fixture to record the actual base
commit, and added a regression where a stale deleted task branch precedes a
valid task in the ledger. Vapor-managed CLI tests passed (136), Vapor workspace
tests passed (301), Studio tests passed earlier in this pass (19), formatting
and builds passed, and `client deploy local` completed successfully. The local
instance still reports `0.5.0-pre-alpha-0.1.1`: local source deployment does
not publish or advance the signed stable-release version. No remote push or
release was performed, and Studio visuals have not been manually inspected.
