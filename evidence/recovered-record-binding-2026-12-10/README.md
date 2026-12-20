# Stage 12 — private recovered-record binding evidence

**Date:** 2026-12-10  
**Status:** `ACCEPTED BOUNDED HOST-ONLY SEMANTIC MODEL — NOT RUNTIME OR DURABLE STORAGE EVIDENCE`  
**Contract:** [Stage 12 recovered-record binding model](../../FOUNDATION/MEILIS_STAGE_12_RECOVERED_RECORD_BINDING_MODEL.md)

## Acceptance output

`accepted/` contains two isolated copied-input cold runs, their canonicalized transcripts and `result.json`. The runner copies only the Stage 12 model and directed test source into fresh directories, performs compilation and seven directed test methods, then changes the copied recovered-record checksum validation condition. The mutated suite must fail. It does not modify accepted Stage 10/11 evidence.

The accepted result covers the nine planned check groups: all bounded injected phases produce non-success `UNCERTAIN`; exact valid v2 candidate recovery requires a new session and becomes `RESOLVED_COMMITTED`; valid prior recovery is `RESOLVED_NOT_COMMITTED`; invalid/ambiguous recovery is unavailable read-only; issued ticket/session/authority/single-use boundaries refuse before disclosure; query preserves bank/descriptor state; v1 prior interpretation is canonical v2 in memory; and a deterministic 512-case invalid corpus repeats.

## Strict limitations

This is a trusted, serialized, deterministic Python fixture. It is **not** a filesystem, MEILFS01 path, on-disk representation choice, common Storage API, Storage service, disk/FLUSH/power-loss recovery proof, actual restart, Organizer persistence, migration delivery, backup/export implementation, Kernel enforcement, process/IPC transport, QEMU runtime, physical-device test or independent review.

`UNCERTAIN` remains non-success in its origin session. A later fixture `RESOLVED_COMMITTED` is only a fresh-session observation of an exact fully validated private v2 candidate and never retroactively rewrites origin UI state. No blocker is lifted.
