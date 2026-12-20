# Stage 10 — private Storage `UNCERTAIN → reopen/query` evidence

**Date:** 2026-12-10  
**Result:** `PASS` — bounded deterministic host-only model; two independent copied host processes.  
**Plan:** [Stage 10 contract/model](../../FOUNDATION/MEILIS_STAGE_10_STORAGE_REOPEN_QUERY_MODEL.md)  
**Authoritative machine result:** [`accepted/result.json`](accepted/result.json)

## Reproduction

From the project root, use a path that does not exist:

```sh
python3 system/virt-armv7/experiments/run_storage_reopen_query.py \
  --out /absolute/new/stage10-output
```

The runner copies only `storage_reopen_query.py` and `test_storage_reopen_query.py` before each cold process. Both runs passed `py_compile` and five directed checks. The runtime-duration line is canonicalized as `<elapsed>` before transcript hashing; the retained copied transcripts otherwise match exactly. The authoritative result records input digests and equal transcript SHA-256 `8e50e7f4232f62ac3eefe0253c817262dc049f9a0ed277a345996e0afec64c02`.

## Accepted observations

- An injected failure at each private phase (`bank`, `flush_bank`, `descriptor`, `flush_descriptor`, `readback`) returns `UNCERTAIN`, latches the originating instance read-only and does not auto-retry.
- An uncertainty ticket cannot be queried by that originating session. A fresh service session recovers the in-memory medium and reports only `RESOLVED_COMMITTED` with the candidate or `RESOLVED_NOT_COMMITTED` with the prior recovered value.
- Stale/revoked grants and malformed, same-session, reused or out-of-bound tickets refuse before a resolution is disclosed.
- A successful query does not change the private banks or descriptors and is single-use.
- Corrupt or equal-generation-ambiguous recovery remains read-only and produces only `UNAVAILABLE_READ_ONLY`.
- UI fixture mapping permits saved-success only for `COMMITTED` or a later `RESOLVED_COMMITTED`; it does not convert raw `UNCERTAIN`, resolved-not-committed or unavailable recovery into success.

## Limits

This supplements, but does not replace, the retained [Stage 05 evidence](../storage-recovery-contract-2026-12-10/README.md) or the Stage 09 H1 fixture. It is an in-memory, test-controlled Python model—not a filesystem, on-disk protocol, MEILFS01 write, common app-data API, public ABI, IPC transport, process/security implementation, QEMU runtime route, OS restart, FLUSH/power-loss/durability proof, hardware result or independent review.

The ticket, handles, session counter and medium are private forgeable test objects. A `RESOLVED_COMMITTED` observation concerns only the bounded reopened fixture, does not retroactively make the original `UNCERTAIN` call saved-success, and does not remove U-11/U-15 or U-12…U-18 blockers.

Canonical ELF, Builder/launcher, N-01, MEILFS01, production/user data, frozen evidence and physical state were not modified. Canonical ELF SHA-256 remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`.
