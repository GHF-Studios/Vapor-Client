# Root-local launcher implementation plan

## Goal

Make the selected Vapor root self-addressing: install a stable command launcher beneath `<root>/bin`, resolve its root from that location, and stop setup or root relocation from registering a home-directory root pointer or editing global shell/PATH state. This is part of the selected-root reform, not a compatibility layer.

## Design

The installed Vapor root is the durable entrypoint. Linux uses `<root>/bin/vapor`; Windows uses `<root>/bin/vapor.cmd`. Each wrapper locates the nearest valid root marker and invokes the active app release. Moving a verified root copy preserves the launcher and all state without external repointing. `VAPOR_ROOT` remains available for explicitly launched child processes and bootstrap calls. Vapor does not add itself to shell profiles, user PATH, registry, XDG, or home-directory locator files.

The Steam depot remains a separate product mount. Any root selection needed by its product launcher must be represented by that product's own integration, not by Vapor setup modifying global user state.

## Work

1. Add a failing installer regression asserting root selection creates `<root>/bin/vapor` and does not create or alter user-home launcher/profile files.
2. Implement root-local launch wrapper creation and call it from successful install/repair/root selection.
3. Remove implicit per-user root-pointer discovery from Vapor process root resolution; keep root discovery by explicit environment or executable ancestry.
4. Make root relocation a verified copy that needs no home path or external locator update. Update CLI/GUI result wording and tests.
5. Reconcile the target map and runtime workstream record with actual behavior and known remaining Steam-product integration work.
6. Run focused existing-target tests, formatting and diff checks; reuse the current HDD target and do not create Cargo profiles/targets.
