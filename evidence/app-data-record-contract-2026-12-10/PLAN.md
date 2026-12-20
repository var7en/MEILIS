# Stage 11 — private app-data record acceptance plan

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED HOST-ONLY ONLY; NO RUNTIME OR PRODUCTION STORAGE INTEGRATION`  
**Contract:** [Stage 11 private app-data record / authority / migration contract](../../FOUNDATION/MEILIS_STAGE_11_APP_DATA_RECORD_CONTRACT.md)  
**Evidence:** [fresh copied acceptance output](README.md)

## Candidate boundary

A later candidate may exist only as a new private host-only source directory. It must use no existing Organizer/N-01/MEILFS01 code, no disk image, no QEMU, no canonical ELF and no Builder or production/user data. Its sole input is bounded copied bytes; its sole output is an in-memory semantic record or explicit refusal.

Before code, the candidate must declare:

- exact source list and SHA-256 copied-input process;
- v1/v2 payload grammar, all byte/count/revision bounds and checksum canonicalization;
- deterministic corpus seeds/counts and mutation target;
- exact status precedence; and
- why no fixture type or result is promoted to public ABI, storage format, or durable-state claim.

## Required checks

| ID | Check | Required observation |
|---|---|---|
| R-01 | v1 decode/migrate | valid copied v1 decodes and migrates only in memory to canonical v2 `state=open` |
| R-02 | v2 round trip | valid v2 decode/export yields canonical copied bytes without changing revision |
| R-03 | envelope refusal | malformed magic/version/kind/ID/revision/checksum/UTF-8/field count/size refuses before migration/export/state mutation |
| R-04 | authority | attenuated and recursively revoked test handles cannot stage/read/export outside granted rights or record ID |
| R-05 | revision/identity | accepted staged v2 retains ID and requires strictly higher revision; rejected stage leaves prior state byte-identical |
| R-06 | outcome UI | only `COMMITTED` or later `RESOLVED_COMMITTED` permits saved-success; all other outcomes remain distinct/non-success |
| R-07 | copying | caller mutation after stage/read/export cannot alter model-held or returned observations |
| R-08 | generated corpus | deterministic malformed/version/revision corpus repeats byte-identically |
| R-09 | mutation | selected validation bypass mutation must be detected by an assertion |

## Acceptance rule

The runner creates an output path that does not yet exist, copies every actual input before execution, and runs two isolated cold host processes. Both `py_compile`/build checks, directed tests, deterministic corpus and mutation check must pass. Exact source hashes and equal canonicalized transcripts are required in `result.json`.

## Non-authorization

A passing Stage 11 fixture is still not linked to the Stage 10 medium/ticket model. It is not authority enforcement, durable storage, a migration release, Organizer persistence, export/backup delivery, QEMU/ARMv7 integration, filesystem work, or public API work. No blocked task changes state.
