# Stage 17 — Storage operation acceptance plan

**Status:** `PLANNED/IMPLEMENTED ONLY AS PRIVATE HOST-ONLY SEMANTIC FIXTURE`  
**Contract:** [Stage 17](../../FOUNDATION/MEILIS_STAGE_17_STORAGE_OPERATION_CONTRACT.md)

| ID | Required observation |
|---|---|
| O-01 | malformed or oversize request refuses before dispatch |
| O-02 | revoked or foreign-scope authority refuses before dispatch |
| O-03 | cancellation observed before dispatch has no publication side effect |
| O-04 | expired logical deadline observed before dispatch has no publication side effect |
| O-05 | exact terminal retry returns cached result without re-dispatch |
| O-06 | same request ID cannot retarget object or payload |
| O-07 | older revision is `NOT_COMMITTED` without replacing current value |
| O-08 | query performs no publication |
| O-09 | audit is bounded and omits payload/object detail |
| O-10 | generated malformed IDs refuse; deadline-check bypass mutation fails |

Acceptance requires two isolated copied cold runs, equal normalized transcripts, source hashes and retained mutation failure. It demonstrates only fixture semantics and cannot establish a Storage API, transaction, filesystem, durable medium, cancellation of in-flight I/O, concurrency policy, Kernel enforcement or runtime integration.
