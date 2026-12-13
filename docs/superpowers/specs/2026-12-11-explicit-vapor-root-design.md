# Explicit Vapor Root Design

## Intent

Vapor's complete Vapor-owned working environment lives below one folder chosen
by the user, on any mounted drive. This includes the installed app and its
updates, managed tools and their state, Cargo/Rustup homes and targets, caches,
staging and temporary work, configuration, logs, setup state, and Vapor's
canonical first-party source home. Linux and Windows use the same relative
layout. This makes setup reproducible and movable without silently depending on
`HOME`, XDG, LocalAppData, or a dedicated Vapor partition.

## Goals

- Require a user-selected absolute root for first install; do not infer a new
  installation location from OS conventions.
- Put every Vapor-owned persistent or operational file below that root:
  runtime releases, managed tools and tool state, sources, caches, downloads,
  staging/temp files, configuration, logs, setup state, and outputs. Keep the
  relative layout shared across Linux and Windows.
- Let an installed Vapor executable rediscover its selected root after a move.
- Keep setup, repair, update, uninstall, CLI, GUI, and child processes on the
  same root contract.
- Treat the existing Linux and Windows layouts as evidence about ownership,
  relationships, and failure modes, not as directory structures that must be
  preserved. Capture those structural insights, then implement the canonical
  layout directly; do not carry old paths forward just for compatibility.

## Non-goals and boundary

- Do not format, mount, partition, or otherwise prepare a disk.
- Do not move or delete the current Linux Vapor tree during this code change.
- The root is for Vapor-owned storage. Host OS dependencies remain host-owned;
  small OS integration records (PATH/profile/registry/desktop shortcuts) are
  external pointers, not alternate Vapor data roots. Steam libraries and
  product/content installs are product-owned locations, not Vapor's runtime
  home. A bootstrap executable downloaded from the website also necessarily
  starts outside the selected root, then installs into it.
- The canonical Vapor Superworkspace and Vapor-cloned first-party checkouts
  belong at `<root>/sources`. A user may explicitly open an authored project
  elsewhere; such an external project remains user-owned and is not included
  in the root's move/restore guarantee. Do not silently relocate it.
- Do not add a silent home-directory fallback.

## Selected layout

The chosen root uses one canonical Vapor hierarchy. It is designed from the
ownership boundaries and workflows required by Vapor, not produced by nesting
the previous installation under another directory. Key paths include
`apps/vapor/releases`, `bin`, `cache/build`,
`config`, `content`, `data/state`, `keys`, `logs`, `output`, `platform`,
`sources`, `targets`, `tmp`, and `tools`. Cargo and Rustup homes, downloaded archives, extraction
staging, transaction files, and managed compiler/tool state remain under
`tools`, `cache`, or `tmp` beneath the root; production code must not spill
those into OS temp/cache/data directories. Test fixtures may use normal test
temporary directories. These names are platform-neutral; only executable
suffixes and host-native binaries differ.

Private Vapor infrastructure keys live under `keys/` with restrictive file
permissions, are never checked into source, and are excluded from portable
setup exports. Platform SSH authorization keys have the separate owned path
`platform/ssh-access/`. Neither location is an alternate root or OS-managed
credential store.

One narrow lifecycle exception is required for Windows full erase: the
detached self-removal worker, its roots list, and its commit/cancel handshake
are staged in the OS temporary directory. They must survive deletion of the
selected root and are removed by the worker afterward. No managed payload,
cache, or persistent Vapor state is stored there.

Pre-alpha may use a clean install/reinstall into the explicitly selected root.
No legacy data is migrated implicitly. A concrete existing artifact, such as
the current Cargo target, may be reused when ownership is known and reuse
avoids significant rebuild cost, but that is a tactical optimization rather
than an architectural requirement. Capture the old layout's structural
insights before retiring it; do not preserve old directory trees merely to
avoid a clean setup.

The root is selected explicitly by the installer and recorded by a small
Vapor-owned root marker. Running binaries locate that marker by walking their
own path; an explicit `VAPOR_ROOT` process setting is also supported for
bootstrap and isolated operations. A launcher outside the root (such as a
Steam depot on another drive) reads a one-line `.vapor-root` locator in the
user's home, validates that the referenced folder has the exact Vapor root
marker, and passes `VAPOR_ROOT` to the app. This locator contains no managed
data and does not choose a default: setup writes it only after the owner has
selected a root. If the root is manually moved, its internal marker still
supports direct launch; the external locator is refreshed by setup/repair or
when the owner selects the moved root again. No XDG/LocalAppData/home-derived
data root is used.

Both depot shell launchers and the native Steam entrypoint consume this
selection. The shell launchers pass `VAPOR_ROOT` explicitly; the native
entrypoint resolves the selected root's active standalone release before
launching Vapor GUI or CLI components. If no valid root is available, the
Steam-owned chooser remains the recovery path.

## Approaches considered

1. Keep XDG/LocalAppData and add a data-root override. Rejected because files
   remain fragmented and relocation is still special-case work.
2. Derive a root under the user home. Rejected because it silently chooses the
   system drive and prevents intentional multi-disk placement.
3. Ask once for an absolute root, store a marker there, and resolve all managed
   paths relative to it. Selected because it matches the owner's intent and
   works the same on Linux and Windows.

## Migration and safety

Changing the resolver must not move or remove existing files. A pre-existing
setup is discoverable only through its current executable or an explicit root
setting. Install/update/repair must refuse to initialize an unrelated folder
without an explicit user choice. Migration between roots is a separate,
reviewable copy/verify/activate operation; until then the old installation
continues to work where its old root is configured.

Canonical Superworkspace state is part of the selected root contract. Setup or
repair must preview and explicitly repoint stale Superworkspace registration to
the selected root; it must not move or remove registered source trees. Known and
active external projects remain registered and user-owned. Ordinary service
startup may report a stale registration but must not silently migrate it.

## Current storage/build constraint — 2026-12-11

The new volume is `/dev/sdb1`, Btrfs, mounted at `/mnt/storage_alpha`. The user
corrected the fstab filesystem type and confirmed a successful read-write mount
and 930 GiB available. The selected root is `/mnt/storage_alpha/Vapor`, with a
root marker and the focused path-test target present (about 3.9 GiB after the
Core, SDK, Installer, and Installer UI tests). This is the only target used for
the work; no other target was copied. Unprivileged `findmnt` in the restricted
session reports `ro`; elevated checks before and after the tests report `rw`.
Use the elevated mount status for decisions about writes, and do not write if
that check reports `ro`.

Do not absorb, copy, or create another large Cargo target. Keep the existing
focused target on the selected volume. One minimal bootstrap build is allowed
to establish the selected-root install; avoid a separate full rebuild merely
to seed another target. The user will validate the resulting install. Do not
repeat clean builds for source edits, move existing data, or remove existing
targets as part of this source-only path change.

## Builder choices

- Use a unique `Vapor-Root.toml` marker at the selected parent so immutable
  release markers cannot be mistaken for the movable root.
- Keep the downloadable setup binary outside the root only as a bootstrap;
  all installed Vapor payload and mutable managed data go beneath the chosen
  root.
- Treat desktop shortcuts and PATH registration as optional OS integration,
  never as authoritative root state.
- Persist the explicitly selected root as one path-only external launcher
  pointer, never as an alternate data root. A manual move requires refreshing
  that pointer through setup/repair or selecting the moved root again.
