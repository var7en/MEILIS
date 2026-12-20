# Stage 18 — medium and transaction acceptance plan

**Status:** `PLANNED/IMPLEMENTED ONLY AS PRIVATE HOST-ONLY SEMANTIC FIXTURE`  
**Contract:** [Stage 18](../../FOUNDATION/MEILIS_STAGE_18_MEDIUM_TRANSACTION_CONTRACT.md)

| ID | Required observation |
|---|---|
| M-01 | normal publication is observable in a fresh model context only as the exact validated frame |
| M-02 | preflight refusal leaves medium state unchanged |
| M-03 | every modeled post-dispatch payload/descriptor/barrier/verify fault returns `UNCERTAIN`, never `COMMITTED` |
| M-04 | uncertainty latches the originating instance and prevents retry dispatch |
| M-05 | fresh recovery sees only the prior complete frame or complete candidate, never a third value |
| M-06 | corrupt descriptor or descriptor/frame generation mismatch fails read-only |
| M-07 | recovery query has no write side effect |
| M-08 | audit is bounded and omits payload/object details |
| M-09 | generated corrupt descriptor corpus refuses; descriptor-pair validation bypass mutation fails |

Acceptance requires two copied cold runs, matching normalized transcripts, source hashes and retained mutation failure. This is not evidence of a selected storage medium, flush/barrier implementation, power-loss behavior, transaction durability, filesystem, API/service, Kernel enforcement or runtime integration.
