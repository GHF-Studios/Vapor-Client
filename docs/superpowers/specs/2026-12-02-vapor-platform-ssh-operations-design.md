# Vapor Platform SSH Operations Design

## Intent

Make temporary Platform-host access a normal Vapor-managed workflow on the
developer machine. A user can request access from Vapor CLI or Vapor Studio,
complete the existing Identity confirmation, wait for the separate Platform
operator approval, and then use the same local Vapor identity to connect or
run remote commands. This also gives an authorized automation agent a direct
Vapor command path instead of requiring a copied key, an SSH-agent socket, or
manually assembled HTTP requests.

## Current behavior

- `Vapor-CLI/crates/vapor_cli/src/command/platform_ssh.rs` already creates a
  dedicated Ed25519 key under Vapor User Data and implements the Identity
  start → browser confirmation → poll → Platform request sequence. It invokes
  ambient `ssh-keygen` directly.
- The Platform Admin page can submit the same kind of request using a public
  key. Identity confirms the request; a Platform root operator separately
  decides the actual grant.
- Platform provisions an account named from the request ID, stores host and
  active account metadata in its admin request summaries, and expires grants
  server-side. It exposes no requester-scoped grant-status endpoint.
- Vapor Studio has no Platform access UI. The CLI has `request` and
  `remove-key`, but no status, connect, or remote-command operation.
- Existing root approval, capability policy, expiration and revocation are the
  authority boundary and remain unchanged.

## Approaches

1. **Vapor-managed OpenSSH provider (selected):** Vapor installs and validates
   its pinned `ssh` and `ssh-keygen` tools under Vapor User Data. Shared Vapor
   application services own key, request, status, connection and execution
   behavior; CLI and Studio are thin front ends. This reuses OpenSSH's mature
   key and terminal behavior while making the executable version and location
   deterministic on Windows and Linux.
2. **SSH protocol library in Vapor:** avoids a helper executable but requires
   Vapor to own SSH interoperability, terminal/PTY handling, key integration,
   and platform-specific session behavior. It is a larger custom transport
   without a demonstrated need.
3. **Launch the operating system's SSH:** smallest initial change, but selects
   uncontrolled host installations, differs across systems, and does not give
   Vapor or automation a dependable captured-command interface.

## Goals

- Provide one shared Platform access service consumed by CLI and Vapor Studio;
  do not duplicate HTTP authorization, key handling, or SSH argument policy in
  either front end.
- Keep the dedicated private key in Vapor User Data with platform-appropriate
  private permissions. Never upload or log it; send only its public half.
- Manage a pinned OpenSSH tool payload through Vapor's existing managed-tool
  lifecycle. Resolve its executable from Vapor's provider state, never ambient
  `PATH`. Use the same provider contract on Windows and Linux, with each OS's
  native OpenSSH payload and required sidecars.
- Add CLI operations to request access, inspect this machine's requests,
  connect interactively, run a non-interactive remote command with captured
  output/exit status, and remove the local identity. The target is the
  configured Vapor Platform only.
- Add a Vapor Studio Platform Access view for requesting access and viewing
  request/grant status; expose connect/command actions through the same shared
  service. The Platform Admin web page remains the separate operator approval
  surface.
- Expose only requests owned by the authenticated requester. Add a
  request-scoped, read-only status credential or equivalent proof; it must not
  authorize grant, revocation, or any other Platform operation.
- Supply the Platform SSH host, port, and trusted server host key through
  authenticated Platform metadata. Require strict host-key checking; do not
  silently accept changed or unknown host keys.
- Bootstrap and rotate the host key through the Platform's existing HTTPS
  origin: the HTTPS-authenticated metadata response is the trust source, and
  the SSH client uses the returned key with strict checking. Do not introduce a
  second, separately distributed signing key for host identity.
- Bind each request and its read-only status credential to the local Vapor
  installation's dedicated key. Keep status private to that installation; do
  not make it follow an Identity profile onto another device.
- Keep the dedicated key usable by non-interactive Vapor commands without an
  SSH-agent unlock prompt. Protect it with the platform's user-only file/ACL
  permissions; the server-side account and authorization expire at the
  operator-approved deadline.
- Restrict command execution to active, unexpired grants and the request's
  dedicated key/account. Preserve the Platform capability policy; the client
  cannot amplify the granted scope.

## Invariants and ownership

- Platform and Identity own request identity, operator approval, granted
  capabilities, expiry, revocation and server-side account provisioning.
- Vapor owns its local OpenSSH tool, local request identity, host-key cache,
  status credential and SSH process arguments. OpenSSH is an implementation
  detail behind the shared Vapor Platform Access provider.
- `Vapor-CLI` and `Vapor-GUI` present the same shared operations and do not
  construct HTTP or shell/PowerShell commands themselves.
- The requester's Identity confirmation authorizes submission only. It never
  grants SSH access. The Platform operator's approval remains mandatory.
- OpenSSH runs with a Vapor-managed identity and pinned known-hosts data. Vapor
  does not read the user's general `ssh-agent`, `~/.ssh/config`, or ambient
  known-hosts file.
- Remote command arguments are passed through a tested remote-shell quoting
  boundary for the Linux Platform host; local shell interpolation is never
  used. Interactive connection inherits the caller's terminal streams.
- `host_admin` remains a separate capability that must be requested alone and
  explicitly approved. Vapor's client does not make root login direct or
  weaken server policy.

## Non-goals

- No SSH to arbitrary third-party hosts, tunnels, port forwarding, file sync,
  server-side deployment implementation, or replacement of Platform Admin.
- No direct grant creation, auto-approval, new privilege, or bypass around
  Identity or Platform audit/approval.
- No dependency on the user's pre-existing personal key or SSH agent, host
  `ssh` installation, `~/.ssh/config`, or ambient known-hosts file.
- No full interactive terminal emulator embedded in the eframe GUI. GUI
  command execution uses the shared non-interactive operation; interactive
  sessions may open through Vapor's managed SSH process in a native terminal.

## Implementation boundary

The implementation plan should place shared request/status/key/SSH behavior in
Vapor's reusable application/provider layer, keep CLI and GUI as adapters, and
extend Platform/Identity only for requester-owned status and trusted SSH
connection metadata. Confirm the exact crate and API ownership against current
source before coding. Run builds and tests only through Vapor's managed
toolchain. The existing untracked `.idea/` directory is unrelated user state
and must remain untouched.
