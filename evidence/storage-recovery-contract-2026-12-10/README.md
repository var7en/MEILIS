# Stage 05 — private Storage recovery-contract evidence

**Date:** 2026-12-10  
**Result:** `PASS` — deterministic host-only contract model, two independent copied host processes.  
**Authoritative result:** [`result.json`](result.json).

## Reproduction

From the project root, choose a path that does not exist:

```sh
python3 system/virt-armv7/experiments/common_contract/run_storage_recovery.py \
  --out /absolute/new/stage05-output
```

The runner copies only `storage_recovery.py` and `test_storage_recovery.py` into each fresh run, performs `py_compile`, then runs the five targeted tests. Both retained transcripts have SHA-256 `ab8347ebd452c96236f9e0ee8c9e3d801dfe23d0878344a4bda3ae0c57be9fc2`; input hashes are recorded in the result.

## Accepted observations

- `COMMITTED` data is available after a new service instance over the same private model medium and through separately authorized export.
- Oversized/unauthorized preflight is `NOT_COMMITTED` and does not change the medium.
- Attenuated rights cannot write/commit; revoked rights return `REVOKED`.
- Injected failure after each model I/O phase (`bank`, `flush_bank`, `descriptor`, `flush_descriptor`, `readback`) returns `UNCERTAIN`, never `COMMITTED`, and latches the current service against retry. A fresh service recovers either the prior valid value or fully published candidate.
- Checksum damage or an equal-generation ambiguity reports `CORRUPT_OR_READ_ONLY` and refuses writes.

No intentionally failing run was needed to construct this harness; should a later reproduction fail, its fresh output is not overwritten and must be retained as an attempt.

## Limits

This is the [Stage 05 plan](../../FOUNDATION/MEILIS_STAGE_05_STORAGE_RECOVERY_SLICE.md), not an on-disk MEILIS filesystem or implementation of the Storage service. The medium is in-memory and test-controlled; a host Python restart is not QEMU or OS recovery. It provides no power-loss, FLUSH, raw-sector, MEILFS01 write, migration/backup format, encryption, identity, public ABI, IPC, process isolation, Security, hardware or independent-review evidence.

The canonical `system/virt-armv7/build/meilis.elf`, installed Builder/launcher, user/production data, N-01, frozen evidence and physical devices were not read or modified. U-11/U-15 and U-12 through U-18 remain blocked.
