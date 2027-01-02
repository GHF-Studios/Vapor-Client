# Vapor Build Snapshot Measurement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Measure whether the complete Vapor Linux Cargo snapshot recipe fits a clean Ubuntu 22.04 Actions runner and record its actual duration, disk use, and archive size.

**Architecture:** Add an explicit, opt-in measurement mode to the existing Vapor-managed build workflow. It reuses the signed app bootstrap and exact Vapor-managed source checkout, registers that source through Vapor, runs the existing `vapor snapshot prepare-local` command with explicit diagnostic-only limits, and uploads the unsigned archive for one day. Normal release builds and workspace checks keep their existing paths.

**Tech Stack:** GitHub Actions, Bash, Vapor CLI, Python workflow validation.

**Spec:** `Vapor/docs/superpowers/specs/2026-11-29-vapor-standalone-and-shared-snapshots.md`; Vapor-Client issue #12; Platform issue #3.

## Global Constraints

- Snapshot capture uses the complete registered seven-workspace, debug-and-release recipe.
- The initial Linux baseline is Ubuntu 22.04/glibc 2.35; unrelated preinstalled compiler tools do not define compatibility.
- All source acquisition and Cargo operations go through Vapor's controlled providers.
- The measured archive remains unsigned, diagnostic-only, and unpromoted; these initial limits do not establish publication or restore eligibility.
- Snapshot miss, failure, or unavailable service remains a cold-build case; this slice does not enable a production cache consumer.

## Review Focus

- `target_os=windows` or `both` with snapshot measurement is rejected before source setup because this slice measures only the Linux-native baseline.
- The source is registered directly under the Vapor Superworkspace's `sources` directory, as required by the snapshot resolver.
- Capture failure leaves no artifact advertised as usable.
- Normal `candidate` and `workspace-check` behavior remains unchanged.
- Upload failure or Actions artifact service unavailability does not silently imply that a snapshot was published.

---

### Task 1: Add the opt-in Linux snapshot measurement path

**Files:**
- Modify: `.github/workflows/vapor-local-build.yml`
- Test: GitHub Actions workflow syntax and the dispatched workflow run

**Interfaces:**
- Consumes: the existing signed bootstrap, Developer setup, exact source revision checkout, and `vapor snapshot prepare-local` command.
- Produces: a `snapshot-measurement` validation mode that accepts only the Linux target and uploads the local candidate archive and source manifest as a one-day Actions artifact.

- [ ] Add the measurement mode and its target guard.
- [ ] Register/open the exact source through Vapor before capture.
- [ ] Run capture with explicit diagnostic-only bounds and record host/disk/time/archive facts.
- [ ] Upload only local measurement output; keep candidate staging and native setup smoke gated to release candidate mode.
- [ ] Validate workflow syntax and dispatch one Linux measurement run on the clean branch revision.

### Task 2: Record the measured result and the next gate

**Files:**
- Modify: `.agents/workstreams/README.md`
- Modify: `.agents/workstreams/open/shared-vapor-build-snapshots.md`

**Interfaces:**
- Consumes: the completed Actions run, its artifact size, disk samples, and elapsed capture time.
- Produces: an active snapshot workstream checkpoint with exact evidence and the next smallest action; no claim of signing, restore, or portability.

- [ ] Record run ID, source revision, target baseline, elapsed time, and archive facts.
- [ ] Keep production signing, Build Cache publication, and cross-machine restore as explicit remaining gates.
