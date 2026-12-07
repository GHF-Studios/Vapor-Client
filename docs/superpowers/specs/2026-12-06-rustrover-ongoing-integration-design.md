# RustRover Ongoing Integration

## Intent

Make RustRover's use of Vapor-managed Rust and registered Cargo workspaces a
visible, continuously maintained part of Developer setup instead of an obscure
one-time patch action.

## Goals

- Show whether RustRover integration is current in Vapor Installer's Developer
  setup status and provide an obvious sync/repair action in the CLI and GUI.
- Reconcile settings after Vapor-owned setup, repair, restore, source, and
  workspace changes that affect the registered Cargo project set.
- While the Installer GUI is open for a Developer setup, re-check integration
  periodically (15 seconds) and reconcile owned settings when they drift. Show
  whether RustRover must reload the project after a change.
- Preserve existing IDE settings not owned by Vapor, and keep global IDE
  preferences untouched.
- Keep `modules.xml` as the generic root IntelliJ module registration. Keep
  project Cargo roots in RustRover's Cargo project model in ignored,
  machine-specific `workspace.xml`.

## Non-goals

- Do not add a permanent background daemon or a recursive scan that attaches
  every Cargo manifest found on disk.
- Do not create an IntelliJ `.iml` module for each Rust crate.
- Do not commit `workspace.xml`, modify RustRover global settings, or change the
  established source/workspace manifest ownership model.
- Do not claim Windows runtime verification from this Linux host.

## Approaches

1. **One-shot setup patch only:** already exists and is too hidden/manual for
   the requested ongoing experience.
2. **Permanent filesystem watcher/service:** would watch while Vapor's visible
   app is closed, but adds a second always-running lifecycle and OS-specific
   service state. Cargo members in an attached workspace are already reloaded
   by RustRover, so that machinery is disproportionate.
3. **Vapor lifecycle reconciliation plus visible status and in-app refresh:**
   retain existing hooks after Developer setup, repair, restore, and source
   acquisition; refresh from registered Vapor workspace topology; show health
   and sync in the Installer; periodically reconcile while that UI is open.
   New independent workspaces remain explicit Vapor-registered sources. This
   reuses the existing ownership boundary and is the selected approach.

## Behavior

Vapor's `Superworkspace.vapor.toml`, repository metadata, and each registered
`Workspace.vapor.toml` remain authoritative for which Cargo workspaces belong in
the RustRover project. A package added to an already attached Cargo workspace
is discovered by RustRover's Cargo refresh and does not need another `.idea`
entry. A new independent Cargo workspace must first be added through Vapor's
source/workspace workflow; the existing reconciliation hooks then update the
Cargo roots. The Installer's periodic check catches configuration drift while
it is open and repairs only the IDE-owned settings.

`workspace.xml` remains local and ignored. `modules.xml` remains the single
root project registration and is not expanded into one entry per Cargo crate.
After Vapor changes the project model, the status tells the user whether
RustRover needs a project reload; Vapor does not silently rewrite global IDE
configuration.

## Constraints and open verification

- Use the existing RustRover reconciliation in `vapor_core::ide`; do not create
  a second XML writer.
- The status path is read-only. Reconciliation is idempotent and only writes
  when the desired project/toolchain configuration differs.
- Keep periodic checks off Player setup and avoid overlapping background
  operations in the Installer GUI.
- Verify Linux behavior against installed RustRover when available. Windows
  remains an explicit follow-up.
