# GUI Task Launch Implementation Plan

**Goal:** Let the IDE discover and run or preview repository `.vapor` tasks using the same installed Vapor CLI task engine.

**Architecture:** The IDE lists task file stems from the open workspace and launches the `vapor` executable beside its own executable with `task run NAME --workspace ROOT`. A background worker streams output into the existing Console; the GUI does not parse task files or implement their commands.

**Constraints:** Keep task parsing/execution in the CLI; do not add a parallel task grammar or service protocol; run outside the UI thread; use the existing selected Vapor installation and workspace; do not add a build profile or target.

## Steps

1. [x] Add tests for sorted task discovery, missing task folders, workspace paths containing spaces, and platform-specific sibling CLI path resolution.
2. [x] Add the Tasks pane listing with Run/Preview buttons and safely invoke the sibling CLI in a worker thread.
3. [x] Stream output and final status into the existing Console, support stopping the child process, and keep task files out of the GUI parser.
4. [x] Run IDE tests (125 passed), CLI tests (170 passed), build the Linux IDE, preview `release-build-both` through the installed CLI, and deploy locally.
5. [x] Commit and push the nested GUI and CLI changes; update the Client parent pointer and PR #67.

## Result

- Vapor-GUI `dev`: `7c223fa` exposes repository task discovery and run/preview/stop controls.
- Vapor-CLI `dev`: `d8233bc` flushes each task step before execution so the GUI Console can show progress while work runs.
- The Client parent will pin both revisions. The local deployment updated the existing installation at `/mnt/storage_alpha/Vapor/apps/vapor/releases/0.5.0-pre-alpha-0.1.12`; no stable release or server deployment was made.

## Review focus

- Missing tasks folder: show no tasks without failing the IDE.
- Non-task files and nested directories: never expose them as tasks.
- Paths containing spaces: preserve them as single CLI arguments.
- Missing sibling CLI: report an actionable Console error without blocking the IDE.
- Invalid task failure: stream output and report nonzero exit cleanly.
