# Stage 14 — principal/object-authority acceptance plan

**Date:** 2026-12-10  
**Status:** `PLANNED — WRITTEN CONTRACT ONLY; NO CANDIDATE EXISTS`  
**Contract:** [Stage 14 principal/object-authority contract](../../FOUNDATION/MEILIS_STAGE_14_PRINCIPAL_OBJECT_AUTHORITY_CONTRACT.md)

## Candidate boundary

Any future candidate is restricted to a new disposable private host-only semantic model. It must not reuse test handles as proof of Kernel authority, modify canonical ELF/MEILFS01, implement IPC or storage, access a physical device, or connect an external account/network.

## Required matrix

| ID | Required observation |
|---|---|
| A-01 | malformed authority/bounds refuse before object lookup or output |
| A-02 | stale generation precedes revoked/absent handling as specified |
| A-03 | live ancestor/child revocation refuses all descendants; child revocation leaves parent scope unchanged |
| A-04 | every scope/right/quota/lifetime/subject/policy widening is refused |
| A-05 | expiry and quotas refuse before dispatch; chained delegation cannot replenish or bypass them |
| A-06 | sensitive request fails closed without Security; named bootstrap recovery operation is separately bounded |
| A-07 | cross-principal/foreign-object/profile-axis substitution exposes neither object existence nor content |
| A-08 | copied route/reply/ticket data cannot substitute for issued authority |
| A-09 | diagnostics are bounded metadata and contain no authority bytes, content, keys or paths |
| A-10 | mutations bypassing validation, attenuation or ancestor revocation are detected by tests |

Acceptance would require two isolated copied cold runs, exact source/transcript hashes, retained failures and an independent review plan. A pass would prove only trusted host semantics and would not authorize runtime implementation or change blocked tasks.
