# Vapor-Root Workstream Registry

This registry is the durable navigation surface for concurrent conversational
work. The governing behavior lives in [`AGENTS.md`](../../AGENTS.md).

## Ordered work

1. `standalone-vapor-runtime` — foreground integrated program: explicit movable Vapor root shared by Linux/Windows, Client release/bootstrap and incremental update lifecycle, Vapor-managed tools, system-Git prerequisite, Developer source setup, and Vapor-native multi-repository Git workflows with shared CLI/GUI actions and state. Player lifecycle does not wait on Developer tools or Build Cache.
2. `shared-vapor-build-snapshots` — queued component of the same program: one signed target-snapshot path for Developer setup and ephemeral CI, with production and portability proved empirically. Resume after the current Vapor Git-workflow checkpoint.
3. `standalone-app-updater` — suspended as an implementation component of the runtime workstream.
4. `alpha-v05-quest-journeys` — suspended; prior journey work and remaining validation are preserved.
5. `madmax-vapor-ecosystem` — suspended; standalone Mad Max scope is preserved.
6. `workshop-content-superpass` — suspended; its content-authoring scope remains intact.
7. `source-atomization-raw-info-dump` — suspended.
8. corpus atomization under the unchanged global gate.
9. `vapor-shell-exploration` — suspended.

## Open workstreams

- [`standalone-vapor-runtime`](open/standalone-vapor-runtime.md) — foreground integrated program; includes Client release/bootstrap, incremental update/version transitions, shared CLI/GUI Git workflows, and Developer source setup. Git is a system prerequisite, not a Vapor payload or build workstream.
- [`shared-vapor-build-snapshots`](open/shared-vapor-build-snapshots.md) — queued behind the current Git-workflow checkpoint; shared by Developer setup and ephemeral CI, independent of the Player lifecycle gate.
- [`standalone-app-updater`](open/standalone-app-updater.md) — suspended component; its existing work is preserved and owned by the runtime workstream.
- [`alpha-v05-quest-journeys`](open/alpha-v05-quest-journeys.md) — suspended.
- [`madmax-vapor-ecosystem`](open/madmax-vapor-ecosystem.md) — suspended.
- [`workshop-content-superpass`](open/workshop-content-superpass.md) — suspended.
- [`source-atomization-raw-info-dump`](open/source-atomization-raw-info-dump.md) — suspended.
- [`planning-assertion-representation`](open/planning-assertion-representation.md) — complete, awaiting later commit/closure.
- [`source-atomization-portable-multi-repo-development`](open/source-atomization-portable-multi-repo-development.md) — complete, awaiting later commit/closure.
- [`vapor-shell-exploration`](open/vapor-shell-exploration.md) — suspended.

## Closed workstreams

- [`planning-taxonomy`](closed/planning-taxonomy.md) — included in the shared Agent-upgrade commit.
- [`agent-workstreams`](closed/agent-workstreams.md) — included in the shared Agent-upgrade commit.
