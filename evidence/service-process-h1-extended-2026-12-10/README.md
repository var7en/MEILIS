# Stage 09 — extended SPIC-H1 host-only evidence

**Date:** 2026-12-10  
**Result:** `PASS — PARTIAL PRIVATE HOST-ONLY SEMANTIC SUBSET`  
**Profile/matrix:** [Stage 09 H1 matrix](../../FOUNDATION/MEILIS_STAGE_09_SPIC_H1_HOST_MODEL.md)

`accepted/` is a fresh output of:

```sh
python3 system/virt-armv7/experiments/service_process/test_h1.py \
  --out evidence/service-process-h1-extended-2026-12-10/accepted
```

Before compiling, the harness copied every used source to `accepted/source-inputs/`; the authoritative hashes and build results are in `accepted/result.json` and `accepted/hashes.json`.

## Observations

- strict C11 (`-Wall -Wextra -Werror -pedantic`) with ASan/UBSan passed;
- five directed groups cover admission/copy, authority attenuation and recursive revocation, stop/exit/reap, request/payload/reply pressure, all three cancellation timings, expiry, fault/restart/reap, bounded metadata diagnostics, and Storage UI eligibility vocabulary;
- two separately seeded 4096-event Python lifecycle corpora were byte-identical on repeat;
- a selected mutation changing fail-closed sensitive start to success caused the directed binary to fail as required.

## Scope limits

This is a trusted serialized host fixture. It is not a process, Kernel enforcement proof, IPC transport, scheduler/timer, independent Security/Core/Storage service, public ABI, ARMv7/QEMU result, filesystem/durability/recovery proof, or independent review. In particular, `UNCERTAIN` is only checked as a non-saved-success UI outcome: no Storage `reopen/query` path, disk bytes, or durability claim exists. It does not unblock U-11/U-15 or U-12/U-13/U-14/U-18.

The prior `evidence/service-process-h1-2026-12-10/` output is retained unchanged; its copied source hashes identify its earlier candidate and it does not substitute for this extended run.
