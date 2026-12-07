# RustRover setup with Vapor

Vapor owns the Rust toolchain used by Vapor development workspaces. RustRover
must use that toolchain instead of installing or selecting an independent
Rustup/Cargo copy.

## One-time RustRover setup

1. Install and launch RustRover normally. RustRover's built-in Rust support is
   sufficient; do not install a second Rust toolchain from its setup prompts.
2. In **Settings → System Settings → Project**, set **Default project
   directory** to the Vapor Superworkspace root if you want RustRover's Open
   dialog to start there. This is a convenience; Vapor does not depend on it.
3. Open the Superworkspace root (for example `~/Vapor` on the current Linux
   layout), rather than opening one checkout below `sources/` as a separate
   project. The Superworkspace is the unit whose IDE settings include all
   registered Cargo projects and Git roots.

RustRover keeps global preferences in its own version-specific configuration
directory. Vapor intentionally leaves that directory alone because it contains
personal IDE preferences and plugins. Vapor records its managed toolchain in
the Superworkspace's project-level IDE settings instead of asking you to keep a
second global Rust-toolchain path synchronized.

## What Vapor manages per Superworkspace

After Developer setup succeeds, Vapor reconciles these project files:

- `.idea/workspace.xml`: attached Cargo projects, the Vapor-managed Rust
  toolchain, Rust standard-library source when installed, and the managed
  `RUSTUP_HOME` / `CARGO_HOME` environment variables.
- `.idea/vcs.xml`: Git roots for repositories tracked by the Superworkspace.
- `.run/Vapor/`: Vapor workflow configurations where supported by the host.

The Rust toolchain is installed under Vapor User Data, at
`<Vapor User Data>/tools/rustup/home/toolchains/<pinned-version>/bin`. Cargo's
managed home is `<Vapor User Data>/tools/cargo/home`; the matching Rustup home
is `<Vapor User Data>/tools/rustup/home`. The actual User Data root follows the
host's configured Vapor/XDG locations, so use `vapor setup inspect` or
`vapor-installer status` rather than copying a path from another machine.

Vapor updates only the IDE-owned settings in the project files and preserves
unrelated RustRover workspace settings. It does not rewrite global IDE
preferences.

## Ongoing setup and repair

- Installing or repairing the Developer setup configures the registered
  Superworkspace after the managed toolchain is ready.
- Cloning a source into an existing Developer setup refreshes the same
  Superworkspace settings.
- Adding a crate to an already attached Cargo workspace is handled by
  RustRover's Cargo project reload; Vapor does not add a separate IDE module
  for every crate.
- A new independent Cargo workspace must first be registered with Vapor's
  Superworkspace/source workflow. Vapor then refreshes the project model at
  that lifecycle boundary.
- While the Vapor Installer's Developer panel is open, it checks the
  registered project/toolchain configuration every 15 seconds and reconciles
  Vapor-owned IDE files if they drift.
- Run `vapor-installer ide status` for a read-only summary or
  `vapor-installer ide sync` to reconcile now. `vapor-installer ide repair`
  remains available and can take `--super-workspace PATH` for a specific
  Superworkspace.
- The general `vapor-installer status` summary also includes RustRover state.

Sync is safe to repeat. If RustRover was open while Vapor changed project
settings, close and reopen the project or ask RustRover to reload it. The
Installer reports when it has changed generated files.
