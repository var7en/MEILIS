# Stage 07 — copied ARMv7/QEMU bounded supervisor lifecycle adapter

**Date:** 2026-12-10  
**Status:** authorized local research plan; not a process implementation  
**Authority:** D-13 C-01A…C-04A, C-06A; D-15 autonomous local execution boundary; D-16 Stage 07 authorization

## Purpose

Stage 04 proved a bounded control route; Stage 06 carried Storage outcome vocabulary on that route. Existing host-only supervisor evidence exercises lifecycle policy but has no User-mode/QEMU execution. This stage tests only whether the same copied ARMv7 User/MMU/SVC mechanism can reject stale lifecycle reports and preserve bounded restart accounting in one test adapter.

## Scope

A fresh output copies the virtual ARMv7 source tree and patches only that copy. One test-only in-Kernel adapter receives exactly one bounded 16-byte request (`version`, `opcode`, generation-bearing test service token, reserved value) and may model exactly one service record:

1. unready/stale/malformed controls are refused;
2. bootstrap issues a current generation-bearing service token;
3. current-token ready report becomes active;
4. current-token fault consumes one bounded restart attempt and invalidates the former token;
5. an early retry is refused; one deterministic logical-time advance produces a different current token;
6. old ready/fault reports are rejected; current ready succeeds;
7. exhausted attempt budget refuses a further restart; and
8. existing unsupported-SVC, guard-page, RX-write, and kernel-read protection checks remain unchanged.

The runner must inspect the copied ELF and compare exact output of two independent cold QEMU processes. It uses only installed local C/A32/Python/QEMU/LLD tooling and fresh disposable outputs; any failed output is retained.

## Non-claims

This is not an independent Core supervisor, scheduler, process creation/teardown, IPC system, Security service, general capability ABI, application lifecycle, timeout source, resource accounting, filesystem, Storage service, durable recovery, hardware qualification, or independent review. It makes no selection of kernel family or production quotas. The canonical ELF, installed Builder/launcher, MEILFS01, N-01, user/production data, frozen evidence, and physical/RF/boot state are excluded.

## Reproduction

```sh
python3 system/virt-armv7/experiments/supervisor_service/test_slice.py \
  --out /absolute/new/stage07-output
```
