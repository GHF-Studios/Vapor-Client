# Selected Vapor Root Relocation

## Intent

Implement the approved explicit-root design's missing whole-root relocation:
copy the selected root to a newly chosen absolute path, verify the copy, then
repoint Vapor's OS launch locator. Keep the original root intact. GUI and CLI
must call the same Core operation.

## Invariants

- Preview is read-only. Apply never removes or mutates the source root.
- Source and destination must be disjoint, absolute, real paths. Reject
  symlinks/special files and a conflicting nonempty destination.
- Preview reports file count and total bytes using metadata only; it must not
  read/hash a potentially huge Cargo target merely to estimate copy size. Users
  must ensure the destination has at least the reported space plus filesystem
  overhead. Exact free-space accounting is not claimed because no portable
  cross-platform query exists in the current dependency set.
- Vapor and managed child processes must be stopped before apply. The copy also
  snapshots source identity before and after the transfer and refuses to
  activate if the source changed while it was being copied.
- Copy to a temporary sibling of the destination; preserve file bytes,
  file permissions, and file modification times. Verify paths, entry types, and
  bytes before making it the destination root. Use a pre-copy content digest and
  pre/post metadata snapshots to detect normal source changes without hashing
  the large source tree repeatedly. Directory timestamps and full
  OS ACL/ownership fidelity are not promised; on Windows portable permission
  bits are not a substitute for NTFS ACLs. Cargo may rebuild artifacts whose
  fingerprints embed the old absolute path.
- Update the external root locator only after the destination has the valid
  root marker and passes verification. If repointing fails, retain both roots;
  retry must recognize an identical completed copy and retry the repoint.
- Never copy into or create another Cargo target for testing. Do not delete the
  original root automatically. Report that the user should relaunch from the
  new root; cleanup remains a separate explicit operation.

## Implementation sequence

1. Add a Core preview/apply relocation operation and tests for validation,
   copy fidelity, retry after a verified copy, repoint ordering, and preserving
   the original. Use existing root-marker, pointer, hashing, and time APIs.
2. Expose the operation through Vapor Installer's shared library API. Add the
   same operation to CLI setup commands; default to preview and require an
   explicit write flag to copy/repoint.
3. Add a relocation panel to Installer GUI that calls the shared API, presents
   the source/destination and preview result, requires explicit confirmation,
   and reports the new root and relaunch instruction.
4. Run focused Core, Installer, CLI parser, and GUI tests on the existing HDD
   Cargo target. Cross-check Windows compilation with the already managed
   toolchain; cancellation must be polled during metadata traversal, content
   hashing, copy, and staged verification. Native Windows runtime remains a
   release-gate check.
5. Commit each owned repository change, update this workstream, then integrate
   through the existing review/release flow. No live root migration is part of
   this code change.

## Review focus

- Interrupted copy must leave the source active and remove only its own
  temporary staging tree.
- A crash after destination promotion but before pointer update must be
  recoverable by rerunning against the identical destination.
- A source mutation during copying must prevent activation of an inconsistent
  destination.
- Long-running copy work must report progress and observe cancellation without
  deleting the source or activating a partial copy.
- Root discovery gives `VAPOR_ROOT` and the launched executable's marked root
  precedence over the external `.vapor-root` locator. Repointing affects future
  external launches; the current process must clearly direct the user to
  relaunch from the new root.
