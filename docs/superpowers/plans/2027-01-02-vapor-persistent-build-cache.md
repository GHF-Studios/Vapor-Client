# Vapor Persistent Build Cache Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reuse a signed, identity-matched Cargo snapshot from Vapor Build Cache in local Vapor builds and GitHub Actions, publish it through a protected one-shot producer flow, and fall back to a normal managed build when unavailable.

**Architecture:** Keep Build Cache as the durable archive owner backed by the existing Storage Box mount. A protected GitHub Actions environment signs an exact Linux snapshot only after checking its source and recipe identity, then publishes through a one-use Build Cache ticket. The matching public trust key is pinned by the Vapor client provider and shipped inside the signed Vapor client release. Ordinary Vapor-managed workspace builds use the existing restore-before-build seam, where unavailable or incompatible snapshots remain a cold-build path.

**Tech Stack:** Rust, Vapor Core/provider/CLI, GitHub Actions, Vapor Platform and Build Cache Server, existing signed release metadata and deploy tooling.

**Spec:** `Vapor/docs/superpowers/specs/2026-11-29-vapor-standalone-and-shared-snapshots.md` (updated where it conflicts with the user's explicit direction).

## Global Constraints

- Use the exact Linux baseline `x86_64-unknown-linux-gnu` on Ubuntu 22.04/glibc 2.35 for Linux snapshots.
- Keep private signing material out of builders, normal Actions jobs, clients, source control, and logs.
- Require ticket-pinned identity, signature verification, archive size/digest checks, and Core compatibility validation before activation.
- Treat a missing, stale, unavailable, or rejected snapshot as a normal cold-build fallback.
- Keep the Build Cache archive root on the existing Storage Box mount; do not put Cargo caches into app release artifacts.
- Windows reuse remains opt-in until a native Windows producer establishes portability and runtime smoke evidence.

## Review Focus

- A ticket, manifest, archive, target, toolchain, source, recipe, or environment mismatch rejects reuse and cold-builds.
- Service timeout, malformed response, 404, or Storage Box outage does not block managed compilation.
- Cancellation during restore stops bounded work and does not activate partial output.
- A stale/expired/replayed ticket cannot publish or replace the current snapshot.
- Concurrent producer/promoter runs cannot expose a partially written current pointer or archive.

---

### Task 1: Establish trust and operation contract

**Files:** Vapor Core release metadata, Build Cache Server, Platform producer/orchestrator, deployment configuration/tests.

- [x] Pin the dedicated Build Cache signer key ID/public key in the Vapor client provider; existing provider tests verify manifest signatures and rejection behavior.
- [x] Add the protected producer workflow with the service's configured identity and a one-use ticket; keep the private key in the main-only `vapor-build-cache` environment.
- [x] Add bounded upload and signing flow; the server enforces ticket, identity, replay, and size constraints. Hosted execution remains pending.
- [x] Configure the current Storage Box-backed service with the public key and Linux target identity; public status reports Linux configured, with no candidate published yet.

### Task 2: Enable local managed restore with cold fallback

**Files:** `Vapor/crates/vapor_client_provider/src/snapshot_transport.rs`, managed build callers, tests, and CLI output.

- [x] Route ordinary Vapor-managed workspace build operations through the existing restore-before-managed-build composition; existing snapshot tests cover ordering and cold fallback.
- [x] Pin the Linux trust key and measured bounds in the production wrapper, and route workspace build calls through the restore seam.
- [x] Preserve cancellation, progress reporting, and managed-build fallback for unavailable, incompatible, rejected, or skipped targets.
- [x] Run fresh provider/application library tests (103 + 30 passed) and managed rustfmt check after reconciling with Vapor main.

### Task 3: Add persistent GitHub Actions restore and producer workflow

**Files:** `.github/workflows/vapor-local-build.yml`, dedicated snapshot workflow, workflow validation tests/docs.

- [x] Add the exact-commit Linux snapshot producer on Ubuntu 22.04; only the publish job receives the main-only environment secrets.
- [x] Normal candidate workflow builds use the Vapor-managed workspace build path, so the same restore-before-build behavior applies.
- [x] Add serialized workflow concurrency, read-only job permissions, bounded timeouts, secret masking, and cold-build fallback.
- [ ] Dispatch producer and consumer runs; verify a hit on a fresh runner and a cold fallback with cache unavailable.

### Task 4: Verify durable behavior and checkpoint

**Files:** `.agents/workstreams/README.md`, `.agents/workstreams/open/shared-vapor-build-snapshots.md`, docs.

- [ ] Record first published identity and exact run/operation IDs without storing secrets.
- [ ] Verify a second runner restores from the durable service and avoids redundant Cargo compilation.
- [ ] Verify service restart preserves current snapshot metadata/archive and Storage Box probe.
- [ ] Keep Windows producer/restore a separate measured extension unless all Windows gates pass.
