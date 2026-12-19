# Stage 06 — copied ARMv7/QEMU Storage outcome adapter

**Date:** 2026-12-10  
**Status:** authorized by D-15; planned disposable research slice  
**Authority:** D-13 C-05/C-06 and D-15

## Purpose

Stage 05 established a host-only, in-memory transaction/recovery contract. Stage 06 may test only whether the existing ARMv7 User-mode/MMU/SVC path can carry a similarly bounded, copied Storage-owned outcome surface without changing the canonical image.

## Exact scope

Every run copies the virtual ARMv7 source tree into a fresh output directory, adds one test-only Kernel adapter to that copy, and builds/runs that copy only. The adapter accepts one 16-byte User-stack control record:

`version`, `opcode`, `generation-bearing test token`, `value`.

The directed program must observe:

1. fail-closed write refusal before a bootstrap gate;
2. malformed version/opcode/length/pointer refusal;
3. bootstrap and one scoped writable token;
4. explicit `COMMITTED` with a copied value;
5. explicit `NOT_COMMITTED` for an attenuated read-only test token;
6. explicit `UNCERTAIN` at a deterministic injected test phase, followed by no automatic retry on that instance;
7. a fresh in-memory adapter instance can bootstrap and read the earlier `COMMITTED` snapshot;
8. a revoked old token is refused; and
9. the pre-existing User protection checks still pass.

The acceptance must structurally inspect the copied ELF and compare exact logs from two independent cold QEMU processes. Outputs are disposable; failed fresh attempts are retained rather than overwritten.

## Non-claims

This does not implement a public syscall or capability ABI, an independent Storage/Core/Security service, process model, filesystem, MEILFS01 write path, disk or raw-sector protocol, FLUSH behavior, power-loss recovery, migration/backup, encryption/keys, hardware qualification, or an independent review. The simulated restart is in the copied adapter's in-memory state and is not OS or device recovery.

The canonical ELF, installed Builder/launcher, MEILFS01, N-01, user/production data, frozen evidence, network/RF state, and physical devices are out of scope.

## Reproduction

```sh
python3 system/virt-armv7/experiments/storage_service/test_slice.py \
  --out /absolute/new/stage06-output
```
