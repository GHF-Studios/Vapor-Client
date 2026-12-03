# Vapor Platform SSH Operations Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Let a user request, inspect, and use their temporary Platform SSH grant from Vapor CLI or Vapor Studio with one locally managed identity and a strict, Platform-authenticated SSH host identity.

**Architecture:** Platform keeps authority over request ownership, approval, capabilities, expiration, and revocation. Vapor Core manages the pinned OpenSSH payload and process boundary; Vapor Client application owns the shared local identity and HTTPS workflows; CLI and Studio adapt that service without implementing transport or authorization themselves.

**Tech Stack:** Rust workspaces; existing `ManagedToolStage` and verified-download facilities; reqwest HTTPS; OpenSSH client; Axum/SQLx Platform API; Clap CLI; eframe-based Vapor Studio.

**Spec:** `docs/superpowers/specs/2026-12-02-vapor-platform-ssh-operations-design.md`

## Global Constraints

- Private SSH keys never leave Vapor User Data; only the public key is submitted.
- Identity confirmation authorizes request submission only; Platform operator approval remains required for an actual grant.
- Status access is request-scoped and read-only; it cannot approve, revoke, or expand capabilities.
- Only the configured Vapor Platform host is a permitted destination; no user-controlled host, tunnel, port forwarding, file transfer, or ambient SSH configuration.
- SSH host keys come from HTTPS-authenticated Platform metadata and are checked strictly; unknown or changed keys fail closed.
- OpenSSH is version-pinned and provisioned under Vapor User Data; never use ambient `PATH`, system SSH, the user's SSH agent, config, or known-hosts file.
- All Cargo checks/builds/tests run through Vapor-managed commands; preserve `.idea/` and all unrelated worktree state.
- Do not commit, push, publish, or deploy unless separately requested.

## Review Focus

- Wrong, expired, revoked, or request-mismatched status proof must reveal no request details and must never enable a connection.
- A changed/unknown Platform SSH host key must stop before credentials or commands are sent; accepting a new HTTPS-published key requires an explicit fingerprint confirmation.
- Windows OpenSSH sidecars and Linux ABI/runtime dependencies must be included in the managed payload and launch successfully from a clean Vapor home.
- Remote command arguments with spaces, quotes, shell metacharacters, and Unicode must cross the SSH remote-shell boundary without local shell interpolation or argument loss.
- Missing, partial, or permission-weakened local key/tool state must produce a repairable error without deleting a valid private key or another request's state.

---

## File Map

**Vapor Platform Server**
- Modify `src/ssh_access.rs`: public SSH connection metadata, request-scoped status proof validation, requester-only status response, and route tests.
- Modify the existing SSH request schema/migration in `src/ssh_access.rs` or its focused schema module: store only a hash of the request-scoped status proof.
- Modify `docs/human-approved-operations-api.md`: document the public metadata/status contract and authority boundary.
- Modify `Vapor-Artifact-Server/src/lib.rs`, `deploy/scripts/prepare-vapor-release-bundle.sh`, `deploy/scripts/publish-vapor-release-bundle.sh`, and `docs/vapor-app-release-api.md`: validate and serve the signed OpenSSH archive as a new immutable managed-tool release field.

**Vapor Core**
- Create `crates/vapor_core/src/openssh.rs`: version-pinned acquisition, managed installation/readiness, executable paths, and host-platform payload validation using `ManagedToolStage`.
- Modify `crates/vapor_core/src/lib.rs` and `crates/vapor_core/src/release.rs`: expose the provider and verify its release record from the signed app manifest.
- Modify the standalone release preparation inputs/outputs that own third-party payloads: declare the chosen OpenSSH release/source, exact version and hashes, target payload files, license notices, and required runtime sidecars.

**Vapor Installer**
- Modify `crates/vapor_installer/src/app_release.rs`: independently verify the new managed OpenSSH release field and its archive identity when validating signed app manifests.

**Standalone release pipeline**
- Modify `release/package-managed-openssh.py` (new) and `.github/workflows/vapor-stable-release.yml`: acquire/verify the pinned upstream payloads through the release packaging path and carry them as candidate artifacts; the workflow still uses Vapor for Rust builds and packaging.
- Extend `../Vapor-Platform-Server/deploy/scripts/prepare-vapor-release-bundle.sh` arguments and manifest generation so each signed per-platform release binds its OpenSSH archive and notices.

**Vapor Client application/provider**
- Create `crates/vapor_client_provider/src/platform_ssh.rs`: OpenSSH process construction, strict known-hosts handling, argument policy, and captured/interactive process results.
- Modify `crates/vapor_client_provider/src/lib.rs`: expose the host-facing SSH provider.
- Create `crates/vapor_client_application/src/platform_access.rs`: shared key/request/status/connection operations and typed results consumed by both frontends.
- Modify `crates/vapor_client_application/Cargo.toml` and `src/lib.rs`: add only needed HTTPS/randomness dependencies and export the shared service API.

**Vapor CLI**
- Modify `Vapor-CLI/crates/vapor_cli/src/command/model.rs`: add `request`, `status`, `connect`, `exec`, and existing `remove-key` command forms.
- Replace CLI-owned HTTP/key/OpenSSH implementation in `Vapor-CLI/crates/vapor_cli/src/command/platform_ssh.rs` with a thin shared-service adapter; update command dispatch and CLI reference docs.

**Vapor Studio**
- Create `Vapor-Studio/crates/vapor_studio_ui/src/platform_access.rs`: Platform Access screen state and presentation, calling the shared application service.
- Modify `Vapor-Studio/crates/vapor_studio_ui/src/app.rs` and `src/lib.rs`: add navigation and background operation handling without blocking the UI thread.
- Modify `Vapor-Studio/crates/vapor_studio_ui/Cargo.toml` only if a direct dependency is needed for the adapter.

**Client integration**
- Update the relevant submodule pins in the Vapor-Client parent only after each source workspace is complete and verified; update `.agents/workstreams/open/standalone-vapor-runtime.md` with evidence and unresolved runtime checks.

## Task 1: Add a requester-scoped Platform SSH contract

**Files:** Platform `src/ssh_access.rs`, its schema/migration, `docs/human-approved-operations-api.md`.

**Interfaces:**
- `GET /api/ssh-access/connection` returns `{ "host": string, "port": u16, "host_key": string }` over the existing HTTPS origin. It contains only public connection metadata.
- `POST /api/ssh-access/requests` adds `status_token: string` to the request body. Platform stores only `SHA-256(status_token)` associated with that newly created request.
- `GET /api/ssh-access/requests/{id}` requires `Authorization: Bearer <status_token>` and returns only that request's requester-facing fields: `id`, `fingerprint`, requested/granted capabilities, `status`, `detail`, `username`, `host`, `port`, `expires_at_unix`, and `version`.

- [ ] Add route/service tests first: valid status proof returns the owning request; wrong proof and another request's proof return the same not-found response; status reads cannot mutate state; metadata rejects an invalid/missing configured host key.
- [ ] Run the focused Platform-managed test target and confirm those tests fail before implementation.
- [ ] Extend the SQLite schema compatibly with `status_token_sha256`; hash the proof before persistence and compare hashes without returning or logging the proof.
- [ ] Implement the public metadata and requester-only status routes. Keep the existing root/admin routes and `require_root` policy unchanged.
- [ ] Document host-key configuration, HTTPS trust, response fields, no-store behavior, status proof handling, and operator-approval separation.
- [ ] Run the focused Platform tests and the Platform workspace test command through Vapor's managed runner.

## Task 2: Add OpenSSH to the signed managed-tool release contract

**Files:** Vapor Core `release.rs`; Vapor Installer `app_release.rs`; Platform Artifact `src/lib.rs`; Client `release/package-managed-openssh.py` and `.github/workflows/vapor-stable-release.yml`; Platform `prepare-vapor-release-bundle.sh` and `publish-vapor-release-bundle.sh`; release API docs; `openssh.rs`, `lib.rs`, and license notices.

**Interfaces:**
- Add manifest schema 3 with a required `managed_openssh` record: opaque upstream `version`, `platform`, `artifact`, `source`, and `notices`. OpenSSH release identifiers such as `10.6p2` are not SemVer and must remain exact upstream strings; the `artifact` record carries the immutable archive path, exact byte length, and SHA-256; `source` identifies the upstream project/release; `notices` identifies included license texts.
- Platform Artifact serves the immutable archive at `/api/updates/v1/releases/{version}/{platform}/openssh.tar.gz` only when its release manifest record matches the uploaded bytes.
- `OpenSshProvider::discover() -> Result<OpenSshProvider, OpenSshError>` resolves the active installation's User Data root.
- `OpenSshProvider::ensure_installed() -> Result<OpenSshTools, OpenSshError>` stages and activates the declared platform payload through `ManagedToolStage`.
- `OpenSshTools` exposes explicit paths for `ssh` and `ssh-keygen`; callers never search `PATH`.
- `OpenSshTools::validate() -> Result<(), OpenSshError>` verifies both executables and their required sidecars/runtime dependencies.

- [ ] Resolve redistributable upstream OpenSSH payloads for the supported Linux and Windows targets. Record source URL, exact version, upstream signature/hash verification, redistribution license text, and runtime sidecars; do not assume Windows system OpenSSH or Linux system packages.
- [ ] Add failing package-helper tests for accepted exact upstream checksums, rejected checksum/version drift, required license notices, and complete target payloads; invoke the helper from the candidate workflow and retain the generated archives as short-lived candidate inputs.
- [ ] Add failing parser/verification tests for schema 3, malformed OpenSSH release records, unsupported platform IDs, and archive digest/length mismatches in Core, Installer, and Artifact.
- [ ] Extend the release bundle preparation and publication scripts to add `managed_openssh`, include each target archive and its notices, and reject a bundle whose source/version/hash does not match the manifest.
- [ ] Add the immutable Artifact download route and verify that a missing/mismatched asset is not served as a valid managed tool.
- [ ] Implement schema-3 verification in Core and Installer while preserving valid schema-1/schema-2 compatibility for already published releases.
- [ ] Add provider tests using temporary roots for missing install, valid install, incomplete payload, wrong digest, and replace/rollback behavior.
- [ ] Implement target-specific acquisition and staged validation using existing verified-download and `ManagedToolStage` facilities. Keep acquisition specifics in this provider; do not generalize a new universal tool framework.
- [ ] Verify `ssh` and `ssh-keygen` report the pinned version and run without relying on ambient libraries beyond Vapor's declared target ABI/runtime contract.
- [ ] Run Core and Installer focused tests through their Vapor-managed workspaces, and Platform Artifact tests through the Platform Server managed workspace.

## Task 3: Move Platform access operations into shared Vapor application/provider APIs

**Files:** Client provider `platform_ssh.rs`; application `platform_access.rs`, manifests and exports.

**Interfaces:**
- `AuthorizationFlow` keeps the device code, request body, local key path, and timeout internally; only `verification_uri`, `user_code`, and expiry are exposed to the frontends.
- `AuthorizationProgress` is `Waiting { poll_after: Duration }`, `Submitted(SshRequestReceipt)`, `Denied`, or `Expired`.
- `SshRequestReceipt` contains only request ID, fingerprint, and initial status.
- `PlatformAccess::begin_request(request: SshAccessRequest) -> Result<AuthorizationFlow, PlatformAccessError>` starts the Identity browser authorization and returns only the verification URL/code plus an opaque in-memory polling handle.
- `PlatformAccess::advance_request(flow: &mut AuthorizationFlow) -> Result<AuthorizationProgress, PlatformAccessError>` polls once and, only after Identity approval, submits the bound request and persists its status proof.
- `PlatformAccess::list_status() -> Result<Vec<SshRequestStatus>, PlatformAccessError>` reads statuses only for request IDs and proofs stored on this machine.
- `PlatformAccess::status(request_id: &str) -> Result<SshRequestStatus, PlatformAccessError>` reads one local request through the request-scoped status endpoint.
- `PlatformAccess::execute(request_id: &str, command: &[OsString]) -> Result<SshCommandResult, PlatformAccessError>` requires an active, unexpired status response, validates HTTPS metadata/known-hosts, and captures output/status.
- `PlatformAccess::connect(request_id: &str) -> Result<Child, PlatformAccessError>` applies the same checks and launches an interactive SSH child with inherited terminal streams.
- `PlatformAccess::trust_host(expected_fingerprint: &str) -> Result<(), PlatformAccessError>` fetches current host metadata over HTTPS and pins its public key only when the user explicitly confirms the displayed fingerprint.
- `PlatformAccess::remove_key() -> Result<(), PlatformAccessError>` removes this installation's key and request-proof records only; it does not claim to revoke a server grant.

- [ ] Add application/provider tests for key reuse and partial-pair repair, mode/ACL checks, proof persistence without plaintext logs, pending/denied/expired/revoked status, strict unknown/changed host key rejection, and command argument boundaries.
- [ ] Move the existing Identity start → browser confirmation → poll → Platform create flow out of CLI code into the shared application service as `begin_request` plus one-poll `advance_request`; preserve the existing deadlines, request defaults, and capability restrictions.
- [ ] Generate a random per-request status proof; persist it only under Vapor User Data with user-only permissions and send it only during request creation/status authentication.
- [ ] Implement requester status parsing and require `status == active`, valid expiry in the future, and non-empty assigned host/username before offering SSH operations.
- [ ] Implement provider-managed `ssh-keygen` fingerprint/key operations and `ssh` invocation. Use explicit identity and known-hosts file paths, `IdentitiesOnly=yes`, strict host checking, no SSH config, no agent forwarding, and no port forwarding. Unknown or changed host keys abort; an explicit fingerprint-confirming operation pins the current HTTPS-authenticated key.
- [ ] Encode remote command arguments with a single tested POSIX-shell quoting function before passing them as the remote command; never interpolate through a local shell.
- [ ] Run focused application/provider tests and their Vapor-managed workspace checks.

## Task 4: Make the CLI a thin adapter

**Files:** CLI `command/model.rs`, `command/platform_ssh.rs`, command dispatch, CLI docs/tests.

**Interfaces:**
- `vapor platform ssh request [--purpose ...] [--duration-hours ...] [--capability ...]`
- `vapor platform ssh status [REQUEST_ID]` (no ID means show this machine's known requests).
- `vapor platform ssh connect <REQUEST_ID>` (interactive terminal session).
- `vapor platform ssh exec <REQUEST_ID> -- <COMMAND> [ARG ...]` (captured command result; exit with the remote exit status).
- `vapor platform ssh trust-host --fingerprint <SHA256_FINGERPRINT>` (explicitly pin the SSH host key currently published by Platform over HTTPS).
- `vapor platform ssh remove-key` (local key/proof removal only).

- [ ] Add parser/dispatch tests for every command, defaults, capability restrictions, optional request ID, and command arguments after `--`.
- [ ] Replace direct `ssh-keygen`, direct HTTP calls, and local storage logic in `command/platform_ssh.rs` with calls to `PlatformAccess`; keep the CLI's existing polling loop as presentation around `begin_request`/`advance_request`.
- [ ] Render pending/active/expired/revoked states and request ID/expiry clearly without printing key material or status proof.
- [ ] Add host-key fingerprint display and explicit `trust-host` confirmation; connecting with an unknown or changed key must stop and show the fingerprint without sending SSH credentials.
- [ ] Run CLI unit tests and Vapor-managed CLI workspace checks; confirm `exec` propagates remote exit code and `connect` inherits terminal streams.

## Task 5: Add the same operations to Vapor Studio

**Files:** Studio `platform_access.rs`, `app.rs`, module exports, UI tests.

**Interfaces:** UI state stores selected local request, purpose/duration/capabilities, and operation status only; all key/network/SSH policy calls use `PlatformAccess` from Task 3.

- [ ] Add UI-state tests for request pending, Identity approval waiting, Platform operator approval pending, active grant, expired/revoked grant, and recoverable network/tool errors.
- [ ] Add a Platform Access screen showing local requests and status; request submission shows the Identity URL/code and continues polling on a worker without blocking the eframe event loop.
- [ ] Require explicit confirmation before pinning the first or changed host-key fingerprint fetched from the HTTPS-authenticated Platform metadata endpoint.
- [ ] Add a non-interactive remote-command form/action using the shared service and captured output; expose interactive connect through the managed SSH process in a native terminal, not an embedded terminal emulator.
- [ ] Ensure key removal is labeled local-only and does not imply server revocation.
- [ ] Run Studio tests and Vapor-managed GUI workspace checks for Linux and Windows targets.

## Task 6: Integrate, validate and report the cross-repository result

**Files:** Client submodule pins, source workspace lockfiles as required, workstream record, CLI/Studio user docs.

- [ ] Update Platform, Vapor Core, Vapor-CLI, and Vapor-Studio submodule pins in dependency order only after their source workspaces pass their focused checks.
- [ ] Run the complete supported Vapor-managed Client checks for Linux and Windows target triples; keep failures attributable to their owning workspace.
- [ ] Verify package manifests include every OpenSSH executable and sidecar, with no system OpenSSH prerequisite, and inspect Linux ABI/runtime imports against the documented baseline.
- [ ] Update the CLI/GUI docs and foreground workstream note with exact behavior, verification evidence, and remaining live-server/clean-install checks.
- [ ] Stop before release publication, server deployment, or a live SSH grant; those require a separate release/deployment decision and a user-approved test grant.

## Execution Order

Tasks 1 and 2 establish independently testable Platform and managed-tool contracts. Task 3 consumes both; Tasks 4 and 5 are adapters that can be implemented after the shared API stabilizes. Task 6 integrates the pinned revisions and validates the whole path. Current GitHub issue search found no matching open Platform SSH client-operations issue; Client #3 remains about standalone release delivery and is not the owner for this behavior. The work is tracked in the foreground standalone-runtime workstream until a more accurate issue owner is selected or created.
