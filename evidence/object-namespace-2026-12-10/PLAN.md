# Stage 15 — object-namespace acceptance plan

**Status:** `PLANNED — PRIVATE HOST-ONLY MODEL ONLY`  
**Contract:** [Stage 15](../../FOUNDATION/MEILIS_STAGE_15_OBJECT_NAMESPACE_CONTRACT.md)

A future candidate may use only a new disposable in-memory fixture. It must not select a path format, filesystem, Storage API/ABI, disk medium, QEMU route or protected write target.

| ID | Required observation |
|---|---|
| N-01 | malformed/reconstructed reference refuses before lookup |
| N-02 | authority validation/revocation happens before namespace lookup |
| N-03 | foreign workspace or class returns non-disclosing refusal |
| N-04 | duplicate live identity/collision refuses without mutation |
| N-05 | delete/recreate never aliases an old reference to a new object |
| N-06 | stale workspace/object generation cannot disclose replacement |
| N-07 | tombstone/ambiguous state fails closed |
| N-08 | copied reference mutation cannot retarget lookup |
| N-09 | diagnostics contain bounded non-secret metadata only |
| N-10 | generation/workspace validation bypass mutations fail tests |

Acceptance requires two copied cold runs, source/transcript hashes and retained mutation failures. A pass remains private trusted host semantics only.
