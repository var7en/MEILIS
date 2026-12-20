# Stage 06 — copied ARMv7/QEMU Storage outcome adapter evidence

**Date:** 2026-12-10  
**Authority:** [D-15](../../FOUNDATION/MEILIS_USER_DECISIONS.md) and the [Stage 06 plan](../../FOUNDATION/MEILIS_STAGE_06_STORAGE_SERVICE_SLICE.md)  
**Result:** `PASS` — disposable copied adapter only  
**Authoritative result:** [`result.json`](result.json)

## Reproduction

```sh
python3 system/virt-armv7/experiments/storage_service/test_slice.py \
  --out /absolute/new/stage06-output
```

The harness refuses an existing output directory, copies the entire virtual ARMv7 source tree, patches only that copied tree, adds its test adapter, compiles with the existing local build process, structurally inspects its ELF, then runs two independent cold QEMU processes.

The copied ELF SHA-256 is `7d1ef072c4072f19cf8ccd318850d75a8aaf10712c2aa86f68701464c231f2a1`. Both exact PL011 transcripts match and have SHA-256 `cb0aecccfd87f53128c24abd264d640b72a74717811c9dd59342db816e18c8c7`. Input hashes are recorded in `result.json`.

## Accepted observations

Over the existing bounded User-mode/MMU/SVC route, the test-only adapter observed:

- denial before its local bootstrap gate and rejection of malformed version, opcode, length, and pointer;
- a bootstrap-issued write token and a `COMMITTED` copied write value;
- `NOT_COMMITTED` from the attenuated read-only test token;
- a deterministic injected `UNCERTAIN`, followed by `NOT_COMMITTED` for a retry on the same adapter instance;
- a simulated fresh in-memory adapter instance bootstrapping and reading the earlier committed value;
- rejection of a revoked old test token; and
- existing unsupported-SVC, unmapped User read, User RX write, and kernel-image read denials.

No intentionally failing run was needed. The separate successful exploratory copied run is at the approved temporary path and has not replaced retained evidence.

## Limits

This is not a public syscall/capability ABI, independent Core/Security/Storage service, process model, filesystem, writable MEILFS01, disk or raw-sector protocol, FLUSH/power-loss proof, OS reboot recovery, migration/export/backup format, encryption/key scheme, hardware qualification, or independent review. “Restart” means resetting only this copied adapter's test state while retaining an in-memory test value.

The canonical `system/virt-armv7/build/meilis.elf` remains SHA-256 `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`. No installed Builder/launcher, MEILFS01, N-01, user/production data, frozen evidence, physical device, RF, or boot state was changed. U-11/U-15 and U-12 through U-18 remain blocked.
