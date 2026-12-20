# Stage 09 — SPIC-H1 accepted host-only evidence

**Дата:** 2026-12-10  
**Статус:** `PARTIAL ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC SUBSET`  
**План:** [Stage 09 H1 host model](../../FOUNDATION/MEILIS_STAGE_09_SPIC_H1_HOST_MODEL.md)  
**Профиль:** [SPIC-H1](../../FOUNDATION/MEILIS_STAGE_09_SPIC_H1_IMPLEMENTATION_PROFILE.md)

## Fresh accepted run

`accepted/` создан свежим запуском:

```sh
python3 system/virt-armv7/experiments/service_process/test_h1.py \
  --out evidence/service-process-h1-2026-12-10/accepted
```

`accepted/result.json` — первичный машиночитаемый результат частичного H1-подмножества. Он записывает copied-source hashes, strict C11 ASan/UBSan build, 4 directed groups, два по 4096 events deterministic Python-oracle corpus с byte-identical repeat и selected mutation check. Полный профиль/план ещё не принят; точные gap перечислены в [Stage 09 matrix](../../FOUNDATION/MEILIS_STAGE_09_SPIC_H1_HOST_MODEL.md).

| Артефакт | SHA-256 |
|---|---|
| `spic_h1.h` copied source | `cdf3f237eb781ab5a1e0670d4de3e6602b826a2f4172541cc842387bf9f66887` |
| `test_spic_h1.c` copied source | `31f53502f39f8fec9486b323a0d32d7b355cfa0cf916399aac01d54894b2e829` |
| `test_h1.py` copied source | `3afd5222719b643b7feb1592babb74e3564c6abd731fdd51f3a8f55d28f1df64` |
| corpus `0x53504943` | `58fe5f88723756772b8a1e4f2b89774f98908601a3bcff08255f5e13f6a120c7` |
| corpus `0x48314f52` | `8e2a2f3dbecbe89bda5f4a5de82a2b1d709011ebb0ca979fc38b133d57f53705` |

`attempt-v1/` — retained pre-acceptance PASS output; это не заменяет fresh `accepted/`.

## Observations

- Sensitive fixture refuses start while the explicit Security boolean is unavailable; safe-recovery can run its restricted fixture route.
- Directed checks cover malformed admission, copied request bytes, sender/route quota, cancel/deadline terminal outcomes, fault route closure, stale report refusal, one logical-tick replacement and exhausted failure.
- The fault-closed mutation (`H1_DENIED → H1_OK`) causes a directed assertion, as required.
- Storage labels are distinct vocabulary only. In particular, `UNCERTAIN` is not a retry/durability proof and no bytes are written to disk.

## Integrity and boundaries

Canonical `system/virt-armv7/build/meilis.elf` remains:

```text
944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb
```

This is not a process model, kernel enforcement, hostile isolation, public ABI, independent service, IPC transport, scheduler/timer, filesystem/durability/recovery result, ARMv7/QEMU runtime or independent review. U-11/U-15 and U-12/U-13/U-14/U-18 remain blocked.
