# Stage 12 — private recovered-record binding acceptance plan

**Date:** 2026-12-10  
**Status:** `ACCEPTED — PRIVATE HOST-ONLY MODEL; NO PRODUCTION OR RUNTIME ACCEPTANCE`  
**Contract:** [Stage 12 recovered-record binding model](../../FOUNDATION/MEILIS_STAGE_12_RECOVERED_RECORD_BINDING_MODEL.md)

## Candidate boundary

A future candidate may be only a new private host-only deterministic source set. It must independently model a bounded two-slot recovery medium and private v1/v2 record validation; it must not edit, import at runtime, or relabel the accepted Stage 10/11 fixtures and evidence. All inputs must be copied before each execution. No QEMU, disk image, MEILFS01, Builder, Organizer runtime or canonical ELF is permitted.

## Required checks

| ID | Check | Required observation |
|---|---|---|
| B-01 | injected uncertainty | every bounded write phase is `UNCERTAIN`, origin has no saved-success or retry |
| B-02 | recovered candidate | fresh-session exact candidate is `RESOLVED_COMMITTED` only after full envelope validation |
| B-03 | recovered prior | valid noncandidate prior is `RESOLVED_NOT_COMMITTED`; no candidate disclosure/saved UI |
| B-04 | invalid recovery | corruption, ambiguity, malformed/checksum/future/wrong-kind/wrong-ID/wrong-revision/v1-candidate become unavailable-read-only |
| B-05 | ticket/authority | same-session, stale/revoked/foreign, used or metadata-mutated ticket refuses before result/record disclosure |
| B-06 | no side effect | query is single-use and medium bytes/descriptors do not change |
| B-07 | prior migration | valid v1 prior remains private in-memory canonical v2 and does not publish |
| B-08 | generated corpus | deterministic recovery-byte corpus repeats exactly |
| B-09 | mutation | a bypass of recovered-record validation causes the copied test suite to fail |

## Acceptance and non-authorization

The runner must create a fresh path, perform compile/self-checks and directed tests in two isolated copied host processes, normalize only documented nondeterministic transcript fragments and record equal digest/source SHA-256 results. Failed paths are retained without overwrite.

A pass is not evidence of durable records, a shared Storage service/API, filesystem/mount, MEILFS01 write, application persistence, migration release, backup, Kernel enforcement, process/IPC/QEMU integration, OS restart or physical behavior. No blocked task changes state.
