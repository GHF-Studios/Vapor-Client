# Retire GitHub Self-Hosted Runner Integration

## Decision

Owner direction on 2026-12-06: remove the GitHub self-hosted runner listener,
registration and remote-to-local dispatch path completely. Keep local Vapor
build/test operations, hosted GitHub Actions, GitHub-hosted CI, and any future
machine trust for explicit publishing as separate concerns.

## Scope

- Remove runner service, provisioning, registration, authorization, status,
  and UI surfaces from Vapor source and setup lifecycle.
- Remove `local-build` self-hosted selection from the Actions workflow while
  retaining useful GitHub-hosted CI entrypoints and native smoke checks.
- Remove the dedicated runner installation and local authorization state after
  remote registration is removed. Preserve Cargo targets, source checkouts,
  other Vapor data, and unrelated credentials.
- Uninstall the repository-scoped Vapor Actions Bridge installation if it has
  no purpose after runner retirement. Do not remove publishing keys or machine
  trust state.
- Mark superseded design/planning statements as historical; do not erase the
  decision history.

## Implementation sequence

1. Record this ruling in the local-first platform design and active workstream.
2. Unregister the observed GitHub runner (`vapor-linux-x64-host`, ID 21) and
   verify GitHub no longer lists it.
3. Stop and remove only the Vapor runner's local service/task, listener files,
   runner config/credentials, and runner-only authorization state.
4. Remove runner-only APIs, CLI commands, profile fields, Studio UI, installer
   hooks, docs and tests. Preserve shared dependencies and direct local build
   capability.
5. Keep `vapor-local-build` only as a GitHub-hosted adapter: remove the
   self-hosted choice, labels, and hosted-vs-local setup branches. Preserve
   hosted jobs and clearly describe that they are hosted.
6. Remove or mark obsolete the runner-only GitHub App installation. Verify no
   remaining code/docs/workflow references claim local Actions registration.
7. Run formatting and focused core/CLI/Studio/installer/workflow checks that
   reuse the existing Cargo target cache. Do not run a clean rebuild or long
   release workflow for this removal.

## Preservation rules

- Do not delete Cargo build caches, workspace source, `_work` outside the
  runner-owned root, general Vapor configuration, or Platform SSH credentials.
- `reqwest`, `ring`, `zip`, and platform APIs are shared; remove dependencies
  only if a fresh usage search proves they are runner-exclusive.
- Do not commit, push, publish, or deploy as part of this cleanup; the checkout
  already contains other uncommitted authored work that must remain reviewable.

## Acceptance checks

- No production CLI, UI, setup-profile, installer, or workflow entrypoint can
  install, authorize, register, start, stop, or remove a local Actions runner.
- GitHub Actions has no self-hosted `runs-on` mode; retained workflow jobs are
  hosted.
- Direct local Vapor build/test command paths still exist and are unaffected.
- Runner ID 21 is absent remotely, its dedicated local listener/service and
  credentials are gone, and the runner-only GitHub App installation is removed.
- Relevant existing tests pass using the current incremental target directory.
- Existing uncommitted branch-management and platform-design work is preserved.
