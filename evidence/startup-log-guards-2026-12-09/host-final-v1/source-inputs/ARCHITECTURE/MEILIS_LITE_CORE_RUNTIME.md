# MEILIS Lite — Core и runtime

**Дата:** 2026-12-01  
**Статус:** предварительная схема user space; kernel architecture и service contracts не утверждены.

## 1. Основание и рекомендация

Для ближайшего Linux Lite исследования рекомендуется переиспользовать kernel primitives и держать MEILIS Core как небольшой набор пользовательских служб, а не начинать с собственного ядра. Stage 5.9 собрал ARMv7 Buildroot system; Stage 6.2 загрузил Linux 6.18.7 + initramfs в QEMU VExpress A9; Stage 6.4 получил повторяемые in-guest observations. Это полезный Linux/QEMU baseline, но не end-to-end MEILIS и не аргумент за окончательный выбор ядра.

MEILIS Core не должен дублировать Linux process scheduler, VM, filesystem или driver framework. Предлагаемые обязанности Core — запуск и контроль MEILIS services/apps, versioned user-space contracts, policy/permission mediation, session/runtime status, crash recovery и понятная инвентаризация ресурсов. Это proposal, не существующая реализация.

## 2. Предлагаемые runtime-слои

| Слой | Предлагаемая ответственность | Ограничение |
|---|---|---|
| **Boot/platform** | Firmware/bootloader handoff, DTB/platform discovery, kernel command line | Платформозависимо; физическая handset boot path ещё не выбрана. Не писать bootloader без отдельного обоснования. |
| **Linux kernel** | Scheduling, virtual memory, filesystems, networking, device drivers, process isolation primitives | Kernel + driver TCB остаётся привилегированным; Rust не делает весь Linux kernel memory-safe. |
| **Base init / service lifecycle** | PID 1, ранняя инициализация устройств/filesystems, запуск минимальных системных служб, bounded restart/recovery | Stage 6.4 использовал BusyBox init; это не решение о финальном init/supervisor. Нужен малый, наблюдаемый service graph, а не автозапуск всего набора. |
| **MEILIS Core services** | Service catalog/lifecycle, app metadata/capability requests, permission broker contract, health/status reporting | Разделить policy broker и привилегированные host adapters; не предоставлять Mind или UI произвольный root shell. |
| **Experience** | Полотно, сессия пользователя, canvas state, input/output | Запускается независимо от Mind и сети; UI failure не должен ломать boot/recovery shell. |
| **Apps and optional components** | Пользовательские приложения; Mind и Connect — отдельные, отключаемые службы | По умолчанию — minimum workload; их отказ не должен останавливать базовую Experience. |

### IPC

Для первого исследования подходят локальные Unix-domain IPC endpoints с версионируемыми сообщениями и явной передачей разрешений. Внутрипроцессная библиотека допустима для pure UI/core logic, но не должна скрывать границы безопасности при переходе к отдельному процессу. Конкретный wire format и daemon topology остаются открытыми: JSON — не автоматически лучший выбор для ограниченных ресурсов, а D-Bus не назначается без измерения footprint и совместимости.

## 3. Службы и запуск в Lite

Фактические Stage 6.4 persistent userspace процессы в измерительном shell state: BusyBox init, syslogd, klogd, udhcpc, crond и root shell. `seedrng`, sysctl, module loader и MEILIS boot-test были one-shot actions; постоянного mdev/udev процесса не наблюдалось. Это перечень экспериментального Buildroot, **не рекомендация держать все эти службы в будущем Lite**.

Предлагаемые правила старта:

- PID 1 и минимальный device/filesystem setup остаются необходимыми для ОС; журналирование — с ограниченными объёмом и retention.
- Network, scheduler/cron, Mind, Connect discovery, тяжелые analytics/model processes запускаются только если нужный пользовательский сценарий это запросил.
- Services получают health-check, ограниченные restart attempts и recovery action. Бесконечный crash/restart loop считается ошибкой.
- При нехватке RAM первым деградирует необязательный workload; Core должен сообщить причину и сохранить отзывчивость input/recovery path.
- Не запускать одновременно привилегированный backend и user-facing shell в одном безграничном процессе только ради экономии IPC. Изоляция — архитектурная цель, её стоимость измеряется.

## 4. RAM baseline и измерительная дисциплина

| Метрика | Stage 6.4 факт | Применимость |
|---|---:|---|
| QEMU-assigned RAM | 512 MiB | VExpress A9, Cortex-A9, 1 vCPU |
| Guest `MemTotal` | 505,016 KiB / 493.18 MiB | После kernel/platform accounting |
| 30 s idle `MemAvailable` | 483,996–484,032 KiB / 472.65–472.69 MiB | Среднее 472.67 MiB; минимальная BusyBox userland + shell, без графики |
| 30 s idle `MemFree` | 488,012–488,052 KiB / 476.57–476.61 MiB | Не складывать с `MemAvailable` |
| `Slab` idle | 6,320–6,368 KiB | Уже включает reclaimable и unreclaimable subfields |
| CMA | 16 MiB total, 15.75 MiB free | CMA pool не добавлять повторно к `MemAvailable` |
| Process directories | 66; `ps` snapshot 67 строк с transient diagnostic `ps` | Большинство — kernel threads; это не 66 userspace daemons |
| Persistent userspace | init, syslogd, klogd, udhcpc, crond, root shell | RSS порядка 0.75–1.80 MiB на строку в этих snapshot; shared pages неаддитивны |

**Измерено:** это два корректных 512-MiB QEMU runs, после Stage 6.2 boot и login.  
**Расчёт:** `MemTotal` в MiB и средние/диапазоны арифметически производны из `/proc` данных.  
**Цель:** Stage 6.3 предложил будущий 512-MiB idle `MemAvailable ≥400 MiB`; опыт Experience/compositor отсутствует.  
**Предположение:** нет надёжных RSS или peak-memory оценок для будущих MEILIS services. 768 MiB и 1 GiB пока не измерены.

Не строить «потребление ядра» сложением `Slab`, `KernelStack`, `PageTables`, CMA и RSS: это accounting категории с разными смыслами и возможными пересечениями. Публиковать `/proc/meminfo`, cgroup counters (если включены), process status и total `MemAvailable` вместе; не суммировать RSS как уникальные страницы.

## 5. Песочницы и ресурсы — conditional design

Если будет выбран Linux kernel, исследовать per-app UID, capability dropping, mount/user namespaces, seccomp и Landlock как слои ограничения. Их availability на конкретном ARMv7 kernel зависит от config/ABI и требует runtime probing; ни один механизм сам по себе не образует полную песочницу.

`cgroup v2` может задавать resource hierarchy/limits и наблюдаемость, но Stage 6.4 не подтверждал его наличие в guest. На 512 MiB controller overhead и полезность лимитов надо измерить; cgroup limits не заменяют safe OOM policy и per-app permission model.

Опциональные функции:

- **Mind:** отдельный unprivileged process, выключен по умолчанию в Lite, может возвращать suggestions/intents, но не выполнять произвольные команды. Core policy проверяет intent; чувствительное действие требует явного пользовательского разрешения.
- **Connect:** отдельная network-facing service, выключаемая целиком; per-feature consent, ограниченное хранение доверенных пар и отзыв доступа.
- **Adaptive Core:** read-only hardware inventory и status reports; установка driver/firmware не входит в автоматический ранний runtime.
- **Apps:** постоянные стабильные capabilities/interfaces, не private kernel ABI.

## 6. Проверки перед фиксацией Core design

1. Зафиксировать базовую process/service inventory без интерактивного root shell и повторить 512/768/1024-MiB измерения.
2. Добавить idle и peak workload: UI canvas, один типичный app, storage/network service по отдельности; измерить RSS, `MemAvailable`, slab, CPU и recovery после memory pressure.
3. Испытать service crash, restart limits, systemd/init failure behavior и восстановление локальных данных.
4. Проверить реальные доступные kernel mechanisms (namespaces, seccomp, Landlock, cgroup v2) на выбранных kernel configurations; feature detection и graceful-but-safe behavior описать отдельно.
5. Утвердить versioned IPC, privilege model, service lifecycle и update boundary через отдельные ADR, с тестами на least privilege.

## 7. Источники

- [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md)
- [`STAGE_6_2_DEVTMPFS_FIX.md`](../experiments/linux-boot/STAGE_6_2_DEVTMPFS_FIX.md)
- [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md)
- [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md)
- [Linux kernel — Rust general information](https://docs.kernel.org/rust/general-information.html)
- [Linux kernel — Landlock](https://docs.kernel.org/userspace-api/landlock.html)
- [Linux kernel — cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [`FOUNDATION_RESEARCH.md` §3, §5](../FOUNDATION_RESEARCH.md)
