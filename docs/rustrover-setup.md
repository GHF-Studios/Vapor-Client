# RustRover and the selected Vapor root

Vapor owns the Rust toolchain for registered Developer workspaces. RustRover
uses the toolchain inside the explicitly selected `<VAPOR_ROOT>`; Vapor does
not set a global RustRover toolchain or depend on home-directory, XDG, or
AppData locations.

## First setup

1. Install and launch RustRover normally. Do not install a separate Rust
   toolchain for Vapor workspaces.
2. Install or promote Vapor to Developer setup and select the Vapor root.
3. Open the registered Vapor Superworkspace that Vapor reports. Do not assume
   it is in `~/Vapor` or open each nested checkout as an unrelated project.

RustRover's global preferences and plugins remain yours. Vapor only maintains
project-local configuration in the registered Superworkspace.

## What Vapor maintains

Vapor currently reconciles these files from its registered workspace graph:

- `.idea/workspace.xml`: Cargo manifest attachments and the selected root's
  Rust toolchain, Rust standard-library source when installed, and managed
  `CARGO_HOME` / `RUSTUP_HOME` values.
- `.idea/vcs.xml`: Git roots for repositories in that Superworkspace.
- `.run/Vapor/`: Vapor task configurations.

The toolchain and Cargo homes resolve beneath the selected root:

```text
<VAPOR_ROOT>/tools/rustup/home/toolchains/<pinned-toolchain>/bin
<VAPOR_ROOT>/tools/rustup/home
<VAPOR_ROOT>/tools/cargo/home
```

The generated RustRover toolchain path reflects that machine's selected root.
These workspace files are local generated state and should not be treated as
portable project configuration or committed as a substitute for Vapor setup.
Vapor preserves unrelated RustRover workspace settings while reconciling its
own entries.

Vapor records Cargo project manifests in the `CargoProjects` component of
`workspace.xml`; it does not generate `modules.xml` or create a separate Vapor
module for every crate. Cargo package changes inside a registered workspace
remain part of that Cargo workspace. Register a separate Cargo workspace with
Vapor when it should appear independently in the Superworkspace model.

## Ongoing reconciliation

- Developer setup and repair reconcile the registered Superworkspace after
  the managed toolchain is ready.
- Vapor source registration, cloning, or opening refreshes the RustRover
  project model when the graph changes.
- While the Installer's Developer panel is open, it checks for drift every 15
  seconds and reconciles Vapor-owned files.
- `vapor-installer ide status` inspects the current configuration;
  `vapor-installer ide sync` reconciles it immediately. `ide repair` can target
  a specific Superworkspace with `--super-workspace PATH`.

Sync does not install tools or change global IDE preferences. If RustRover was
open during a change, reload the project; the Installer reports when a reload
is needed.
