# Stage 19 — recovery acceptance plan

**Status:** `PLANNED/IMPLEMENTED ONLY AS PRIVATE HOST-ONLY SEMANTIC FIXTURE`  
**Contract:** [Stage 19](../../FOUNDATION/MEILIS_STAGE_19_RECOVERY_CONTRACT.md)

| ID | Required observation |
|---|---|
| R-01 | empty recovery discloses no record |
| R-02 | one unique highest valid published candidate is selected |
| R-03 | a validated known-non-published higher generation permits the prior published generation |
| R-04 | integrity-invalid highest evidence blocks lower-generation fallback |
| R-05 | foreign or malformed evidence blocks disclosure |
| R-06 | distinct complete candidates at the same highest generation fail read-only |
| R-07 | recovery selection makes no candidate-state mutation and does not rewrite an originating result |
| R-08 | diagnostics contain only bounded component/reason/correlation data |
| R-09 | 128 generated highest-generation conflicts refuse |
| R-10 | selection-validation bypass mutation fails |

Acceptance requires two copied cold runs, equal normalized transcripts, source hashes and retained mutation failure. It is not evidence of a crash/restart implementation, medium scan, journal, repair, filesystem, Storage API/service, user-facing UX, Kernel enforcement, QEMU integration, power-loss behavior or durable recovery.
