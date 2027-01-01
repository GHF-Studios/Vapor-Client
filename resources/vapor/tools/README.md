# Vapor tool operations

Vapor requires one explicitly selected root. The root owns the app releases,
tools, sources, caches, temporary files, logs, state, and outputs:

```text
<VAPOR_ROOT>/
├── apps/vapor/releases/<version>/
├── bin/
├── sources/
├── targets/
├── tmp/
└── tools/
```

`VAPOR_ROOT` identifies that selected directory. `VAPOR_INSTALL_ROOT` identifies
the active app release below `<VAPOR_ROOT>/apps/vapor/releases/`. The root-local
launcher supplies both values. Vapor tools do not discover a default under the
user's home directory or write a machine-wide locator.

## Source workspace

The selected root is also the SuperWorkspace; first-party checkouts belong in
its `sources/` directory. From the root-local launcher environment:

```text
vapor workspace create --path "$VAPOR_ROOT"
vapor source clone Vapor-Client --super-workspace "$VAPOR_ROOT"
vapor source clone Vapor-Platform-Server --super-workspace "$VAPOR_ROOT" --revision <full-commit-sha>
```

Clone only the sources needed for the current task. `--revision` selects the
requested full commit before initializing that revision's submodules. These
commands call the bundled workspace/source lifecycle in the active Vapor release.
Developer setup maintains RustRover metadata for the SuperWorkspace and refreshes
it after managed source clones.

## Setup and status

```text
vapor setup status
vapor setup player
vapor setup developer install
```

Use `vapor app ...` for standalone app install, update, repair, and uninstall;
use `vapor setup ...` for Player/Developer setup, role, toolchain, and portable
profile lifecycle. Both commands run the bundled lifecycle implementation beside
the active Vapor CLI. The selected `VAPOR_ROOT` owns managed Rust/Cargo, SteamCMD, caches, and
setup state. Git is host-owned: Developer setup uses compatible system Git or reports
the OS installation path. SteamCMD remains a required managed Developer tool;
the Steam desktop client is not required by Vapor.

`clone.rs` delegates Git transport to Vapor's managed provider operation. The
Git command itself is never exposed as a second source-management workflow.

## RustRover

RustRover project and module configuration is maintained inside the selected
SuperWorkspace. Its runner, binaries, Rust toolchain, and cross-linkers resolve
from the selected root; Vapor does not modify global IDE settings.
