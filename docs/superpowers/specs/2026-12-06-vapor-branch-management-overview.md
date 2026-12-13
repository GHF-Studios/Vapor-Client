# Vapor Branch Management Overview

## Intent

Vapor is the user-facing workspace and Git workflow layer across the Vapor
ecosystem. Git remains the provider that stores and transports commits, while
Vapor explains what the branches mean, how repositories relate, and which
workflow is appropriate for the work in progress.

## Durable direction

- Permanent and temporary branches are both first-class. `main` and `dev` may
  be useful shared channels, but Vapor must not impose a two-branch ceiling.
- Vapor should help create, name, connect, integrate, retain, and retire
  branches through understandable concepts and guided actions.
- Branch relationships may span a Vapor Superworkspace: one task can touch the
  Client, Core, Platform Server, or other registered repositories. Vapor should
  make that relationship visible instead of assuming each Git repository is
  an isolated project.
- Vapor should recommend an appropriate path while keeping the user in
  control of meaningful choices and showing the Git effects before mutations.
- GitHub Actions and other remote automation should orchestrate Vapor-owned
  workflows rather than duplicate repository-specific logic in every repo.
- Vapor's declared workspace and repository graph is authoritative for the
  repositories it manages. It must not discover arbitrary `.git` directories
  across the machine and silently enroll them.

Current limitation: Superworkspace discovery omits declared submodules that
are not checked out. The status command therefore reports every repository in
the discovered local graph; making absent declared repos visible belongs in a
later workspace-graph change.

## First implementation slice

Provide a read-only `branch status` command for the current Vapor
Superworkspace. For every repository Vapor already recognizes, report its
current branch, worktree state, upstream, and ahead/behind counts when known.
Report inspection failures without hiding the rest of the
workspace. The command must use Vapor's system-Git provider and must not mutate
refs, the index, worktree files, or remotes.

## First guided branch workflow

`branch task start ID --repository NAME ...` starts one Vapor task across an
explicit set of repositories already present in the registered Superworkspace.
It preflights every selected repository before changing any branch: each must
be clean, have a commit, and lack the requested local branch. It then creates
the same branch in each selected checkout and records the task under Vapor
User Data, using Superworkspace-relative repository names and recording each
base branch/commit. If a later create or record write fails, Vapor attempts to
switch back and remove only the branches it created; it reports any rollback
that could not safely complete. It never stashes or discards existing work.

`branch task list` shows the saved task-to-repository links. `temporary` and
`persistent` express intent only; neither automatically deletes branches or
restricts Git operations. The task record is currently local to one Vapor
User Data installation. Shared task metadata and remote branch/PR actions are
future work.

`branch task show ID` reconciles one saved task against the current local
Superworkspace. It reports missing repositories or refs, whether each task
branch is checked out, the current worktree's dirty state, and commit counts
ahead of or behind the recorded base. It also reports the linked branch's
configured upstream and cached ahead/behind divergence when a local tracking
ref is available, even when the task branch is not checked out. These counts
may be stale until an explicit `branch refresh`; task inspection is read-only
and never fetches. The base divergence comparison remains specifically against
the saved base commit.

`branch task attach ID --repository NAME --branch BRANCH --base BASE` records
an existing local branch under a task without creating, deleting, or switching
Git refs. Repeating the command with the same task ID attaches another
repository branch while preserving the original task title and retention
intent. This brings existing manual work into Vapor's task workflow.

`branch changes`, `diff`, `log`, `stage`, `unstage`, and `commit` form a local
review path across registered repositories. `diff` shows staged and unstaged
tracked patches, with literal optional path filters and no configured external
diff helpers; terminal control characters are escaped. `log` reads bounded
history for the current commit or an exact local branch. Stage and unstage take
explicit literal paths; commit requires staged changes for every selected path,
rejects untracked files inside selected paths and additional unstaged tracked
edits, and retains unrelated staged entries. These local operations do not
contact remotes.

Ordinary local branch operations are a separate one-repository slice: list
local and cached remote-tracking refs, create a branch at `HEAD` or an explicit
commit-ish without switching, and checkout an existing local branch only from
a clean worktree. Listing stays offline; checkout preserves ignored files.
These operations do not alter task records, fetch, push, or delete refs.

## Later capabilities

1. Define and reconcile task lifecycle states across persistent channels,
   release branches, temporary experiments, and general-purpose branches.
2. Expand task detail into full lifecycle reconciliation, including remote
   state and clear lifecycle states. Local task detail and base-commit
   divergence are implemented. An explicit one-remote branch refresh updates
   tracking refs without changing local checkout state, and task detail reads
   the linked branch's cached upstream divergence even off-checkout. Using
   these facts to classify lifecycle remains future work; cached tracking
   state may be stale until an explicit refresh.
3. Add guided synchronization, recovery, retention, and cleanup operations.
   Local task attachment, checkout/resume, preview, and integration are now
   implemented for recorded task links. Integration requires the confirmation
   token emitted by a successful preview, and switching to a task or target
   branch refuses to overwrite ignored local files. Conflict-bearing integration is limited to
   one explicitly confirmed repository; Vapor exposes conflict-side
   inspection, explicit side choice or manual staging, and task-bound
   continue/abort. PR coordination, branch retirement, and shared task state
   remain future work.
4. Share CI orchestration and reusable workflows across nested repositories,
   using repository metadata rather than copying slightly different workflow
   files everywhere.
5. Add remote-provider integration only where Vapor needs hosting-specific
   operations; local Git workflows should remain useful without GitHub. A
   one-repository push preview and explicit confirmation are now implemented:
   they show the exact ref update, reject stale/non-fast-forward state, use the
   configured push endpoint consistently, and require a token to update only
   the reviewed branch ref. Remote refresh is an explicit standalone operation;
   pull-request coordination remains future work.

## Boundaries

- This is not a request to delete existing branches or force every repo into
  `main` and `dev`.
- Task start creates and switches to local branches only after explicit
  repository selection and whole-selection preflight. Task integration only
  uses links from a saved task, preflights the full selection, and merges into
  recorded local base branches. Conflict resolution may start only after an
  explicit one-repository confirmation; multi-repository integrations stay
  conflict-free-only. Task integration does not rebase, push, delete branches,
  prune, or contact a remote. The separate `branch refresh` operation is the
  only task-workflow path that fetches, and it requires an explicitly selected
  repository and remote while updating only that remote's branch-tracking refs.
- It does not recursively scan the filesystem or redefine the Superworkspace
  registration model.
- It does not move Git or GitHub Actions policy into Vapor Core unless a later
  capability has a concrete need for that ownership.

## Acceptance for the first slice

- The command works from Vapor's normal command surface without requiring an
  arbitrary working directory inside a Git checkout.
- Its repository list comes only from the registered/discovered Vapor
  Superworkspace graph.
- It shows detached HEAD, missing upstream, ahead/behind, dirty, and clean
  states distinctly.
- Git inspection is read-only and uses identity-safe invocation.
- Tests cover porcelain parsing and command vocabulary.
