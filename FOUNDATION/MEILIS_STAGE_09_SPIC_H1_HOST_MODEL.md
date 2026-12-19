# Stage 09 — SPIC-H1 host-only semantic candidate

**Дата:** 2026-12-10  
**Статус:** `PARTIAL ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC SUBSET`  
**Профиль:** [SPIC-H1](MEILIS_STAGE_09_SPIC_H1_IMPLEMENTATION_PROFILE.md)  
**Нормативный контракт:** [SPIC-1.0](MEILIS_STAGE_08_SERVICE_PROCESS_INTEGRATION_CONTRACT.md)

## Scope

Этот этап может принять только private serialized host-only model в `system/virt-armv7/experiments/service_process/`. Каждая приёмка создаёт новый output, копирует фактически использованные источники до build и не изменяет canonical ELF, QEMU tree, installed Builder, MEILFS01, N-01, user/production data, frozen evidence либо физическое устройство.

## Exact matrix

| ID | Проверка | Required observation |
|---|---|---|
| H1-01 | malformed admission + precedence | version/opcode/size/deadline refusal preserves model; malformed envelope wins before target/grant lookup |
| H1-02 | Security gate | sensitive start fail-closed; safe-recovery route starts |
| H1-03 | copied bytes | caller mutation after submit не меняет delivered request |
| H1-04 | delegated authority | attenuation only; oversized/new-right delegation refuses; parent revoke closes child grant |
| H1-05 | lifecycle cleanup | explicit `STOPPING → EXITED → REAPED`; route and grants close before reap |
| H1-06 | quotas | per-sender/per-target/global request and payload/reply byte pressure; refusal before enqueue; terminal take освобождает slot |
| H1-07 | cancel/deadline | queued, in-flight and replied cancellation; queued/in-flight/replied deadline gives immutable terminal status |
| H1-08 | fault/restart | route/grant revoke; stale old report refusal; only one delayed replacement; second fault `FAILED` |
| H1-09 | diagnostics | fixed metadata-only event shape, bounded to 32 bytes and without request/reply/capability fields |
| H1-10 | Storage UI vocabulary | only `COMMITTED` permits saved-success UI; other three outcomes remain distinct and non-durable |
| H1-11 | invariants | fixture bounds/internal lifecycle consistency |
| H1-12 | deterministic oracle | two 4096-event seeded Python lifecycle corpora byte-identical on repeat |
| H1-13 | mutation | fail-closed sensitive-start mutation must trigger directed assertion |

## Deliberate partial result

The current candidate exercises the matrix above except for the explicitly unavailable Storage `reopen/query` operation after `UNCERTAIN`: it checks UI eligibility and refuses to convert the outcome to saved success, but deliberately has no persistence or recovery model. A separate [Stage 10](MEILIS_STAGE_10_STORAGE_REOPEN_QUERY_MODEL.md) bounded Python model now tests that prerequisite without integrating it into H1; its result does not make this fixture full H1/SPIC-1.0 conformance. The Python oracle independently covers generated lifecycle events only; directed C checks cover the other bounded fixture semantics. Therefore its evidence remains `PARTIAL ACCEPTED`, not full H1/SPIC-1.0 acceptance. This retained extension reduces the prior authority/lifecycle/quota/diagnostic gaps without relabelling the trusted host fixture as runtime proof.

## Required command

```sh
python3 system/virt-armv7/experiments/service_process/test_h1.py \
  --out /absolute/fresh/service-process-h1-output
```

## Acceptance rule

Acceptance requires a fresh output where strict C11 build with ASan/UBSan, all directed checks, both repeated deterministic corpora and the selected mutation check pass. `result.json` must record exact copied-source SHA-256 values and limitations. A retained pre-acceptance output cannot substitute for the fresh `accepted/` run.

## Non-claims

A PASS proves only this trusted, serialized fixture. It does not prove kernel capability enforcement, user-pointer safety, processes/address spaces, scheduler/timers, IPC transport, independent Core/Security/Storage, public ABI, filesystem/durability/recovery, ARMv7/QEMU integration, hardware behavior or independent review. It does not unblock U-11/U-15 or U-12/U-13/U-14/U-18.
