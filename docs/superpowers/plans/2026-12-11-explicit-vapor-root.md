
## Workspace and Windows-target verification — 2026-12-11

The complete Vapor Rust workspace test suite passes on Linux, and
`cargo fmt --all -- --check` passes. A Windows GNU target check of
`vapor_product_layout` and `vapor_core` also passes when given the already
managed Vapor LLVM-MinGW compiler. The first attempt exposed that the ad hoc
shell lacked that managed compiler; no system package was installed or
modified. The second attempt used the Vapor-managed compiler and completed
successfully.

All generated Cargo output remained on the existing HDD target. It is about
17 GiB; the HDD has about 913 GiB free and the main filesystem about 75 GiB
free. No clean target was created or old build output deleted.

The full Vapor workspace also passes `cargo check --workspace` for
`x86_64-pc-windows-gnullvm` using the managed LLVM-MinGW compiler and the same
HDD target. This checks Windows compilation but is not a native Windows runtime
or Installer lifecycle test.

The neighboring Rust workspaces pass too, using the same existing HDD target:
Vapor-CLI (138 library tests plus 2 additional tests), Vapor-GUI (7, 38, 118,
and 15 across its test targets), Vapor-Steam-Entrypoint (18), and Vapor-Installer
(34 plus 9 UI tests). No client was installed or deployed from these tests.

## Root implementation and release-gate follow-up — 2026-12-11

The reviewed Vapor root foundation is now a local commit in the Vapor `dev`
checkout (`32cace3 feat: establish explicit Vapor root layout`). It contains
the shared root marker/pointer contract, validation and root-relative layout,
state-root safety, and the Core setup/source/toolchain/uninstall integration.
Related Git and Steam changes in the same dirty checkout were excluded from
that commit.

The Installer root lifecycle is merged to Installer `dev` as `ede2d87`
(`Merge pull request #3`), from feature commit `72dd81d`. The GUI root chooser
and selected-root install/update/repair/uninstall paths are merged to GUI `dev`
as `d8dbca0` (`Merge pull request #4`), from feature commit `606a733`. Their
focused suites passed locally before merge: Installer/UI 43 tests, Setup GUI 7
tests. The Installer change adds root-aware lifecycle APIs; the GUI uses those
APIs and retains the bootstrap outside the selected root.

Run #80 failed after both native builds, packaging, and signing succeeded.
Linux setup smoke succeeded; both signed-candidate install lifecycle jobs
failed when the pinned Vapor-GUI setup executable rejected `--root`, so
publication and post-publication smoke were skipped. Client's three staged
submodule pins now point to Core `32cace3`, Installer merge `ede2d87`, and GUI
merge `d8dbca0`. The release packager requires and includes
`vapor-steam-provider` for both Linux and Windows; 24 release-verifier tests
passed locally. No new signed candidate lifecycle has run yet, and no live
installation or root was changed.

## Paired stable release integration — 2026-12-11

Artifact Server now serves Linux and Windows from one validated active-version
pointer, and refuses to expose an incomplete pair. The server-side implementation
is committed and pushed: Artifact Server `0335a69` (13 tests passed) and
Platform Server `279a4e9` (8 publisher/receiver tests passed). The restricted
publisher accepts one paired upload, verifies both signed bundles, installs
both immutable release directories, then advances the shared pointer. The
Platform deployment has not yet been run; the current VPS receiver must be
updated before the Client workflow can publish using `publish stable-pair`.

Client's release workflow is locally changed to send a single paired payload
after matching native Linux/Windows gates succeed. It is not yet committed or
dispatched. Next: finish the focused Client root/pin integration, run the
incremental local verification on `/mnt/storage_alpha/Vapor/targets/path-reform`,
then deploy Platform and dispatch one paired candidate run. Do not start a clean
Cargo build or move existing root/data during this step.
