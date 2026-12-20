# Stage 10 — private Storage `UNCERTAIN → reopen/query` evidence v2

**Date:** 2026-12-10  
**Result:** `PASS` — bounded deterministic host-only model; two independent copied host processes.  
**Plan:** [Stage 10 contract/model](../../FOUNDATION/MEILIS_STAGE_10_STORAGE_REOPEN_QUERY_MODEL.md)  
**Authoritative result:** [`accepted/result.json`](accepted/result.json)

## Why v2 is authoritative

The preceding retained output at `../storage-reopen-query-2026-12-10/` remains unchanged. This v2 run adds exact matching of each private ticket against the model's issued-ticket metadata before resolution: a nonzero forged serial or a metadata mutation now refuses, rather than being treated as a generic candidate comparison. No runtime or protected artifact changed.

## Reproduction

From the project root, choose a path that does not exist:

```sh
python3 system/virt-armv7/experiments/run_storage_reopen_query.py \
  --out /absolute/new/stage10-output
```

The runner copies only `storage_reopen_query.py` and `test_storage_reopen_query.py` before each cold process. Both runs pass `py_compile` and five directed checks. It canonicalizes only unittest's transient duration as `<elapsed>` before transcript hashing; all retained copied transcripts match exactly. Exact source digests and equal transcript digest are in [`accepted/result.json`](accepted/result.json).

## Accepted observations

- Every injected private phase (`bank`, `flush_bank`, `descriptor`, `flush_descriptor`, `readback`) yields `UNCERTAIN`, never `COMMITTED`; the originating instance latches read-only and does not retry.
- That originating session cannot query its ticket. A fresh service session returns only `RESOLVED_COMMITTED` with the candidate or `RESOLVED_NOT_COMMITTED` with the recovered prior value.
- Stale/revoked grants, same-session/reused tickets, zero or forged serials, and mutated hash/length/prior-generation ticket metadata reject before disclosure.
- A query is single-use and leaves private banks/descriptors untouched.
- Corrupt or equal-generation-ambiguous recovery stays read-only and returns only `UNAVAILABLE_READ_ONLY`.
- Only `COMMITTED` or later `RESOLVED_COMMITTED` permits the fixture's saved-success UI mapping; raw `UNCERTAIN` never does.

## Limits

This supplements but does not replace retained Stage 05 or Stage 09 evidence. It is a test-controlled in-memory Python model—not a filesystem, on-disk protocol, MEILFS01 write, common app-data API, public ABI, IPC/process/security implementation, QEMU route, OS restart, FLUSH/power-loss/durability proof, hardware result or independent review.

Ticket, handles, session counter, issued-ticket table and medium are private forgeable test objects. The reopened observation does not retroactively make an `UNCERTAIN` commit a saved success. U-11/U-15 and U-12…U-18 remain blocked.

Canonical ELF, Builder/launcher, N-01, MEILFS01, production/user data, older frozen evidence and physical state were not modified. Canonical ELF SHA-256 remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`.
