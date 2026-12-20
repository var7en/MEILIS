# Stage 07 — copied ARMv7/QEMU supervisor lifecycle adapter evidence

**Date:** 2026-12-10  
**Status:** PASS — bounded disposable research only  
**Authority:** [Stage 07 plan](../../FOUNDATION/MEILIS_STAGE_07_SUPERVISOR_SERVICE_SLICE.md)

## Accepted output

[`accepted/`](accepted/) is the authoritative fresh result. Its harness copied the ARMv7 virtual source tree, patched only that copy, structurally inspected its ELF, and ran two independent cold QEMU processes.

- copied ELF SHA-256: `908be9190462c4e57f040beb8a7e742c755cc25349fab0d6403d0b160ecc821e`
- identical cold-QEMU transcript SHA-256: `8f6c0a927e09c10a4d62fe848363d4e6f29badc4cce463aef958e11646af8877`
- both runs: `MEILIS STAGE07 SUPERVISOR SLICE PASS`
- canonical `system/virt-armv7/build/meilis.elf` SHA-256 remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`

The adapter verifies bounded malformed version/opcode/length/User-pointer refusal; pre-bootstrap stale-token refusal; bootstrap and copied generation-bearing token one; current-token ready/fault; early restart refusal; deterministic logical-time restart with copied token two; stale ready/fault refusal; exhausted retry refusal; and the pre-existing unsupported-SVC, guard-page, RX-write and kernel-read User protection checks.

`attempt-v1` and `attempt-v2` are retained failed outputs. `attempt-v3` was an earlier PASS before the additional copied-token reply checks; `attempt-v4` is a matching fresh pre-acceptance PASS. Neither failed output is reported as accepted evidence.

## Reproduction

```sh
python3 system/virt-armv7/experiments/supervisor_service/test_slice.py \
  --out /absolute/new/stage07-output
```

## Limits

This proves only one copied, one-domain in-Kernel test adapter. It is **not** a process supervisor, process lifecycle, scheduler, IPC implementation, independent Core or Security service, public capability/syscall ABI, real clock/timeout implementation, resource/quota policy, storage/recovery proof, hardware qualification, or independent review. No canonical ELF, installed Builder/launcher, MEILFS01, N-01, user/production data, frozen evidence, or physical device state was changed.
