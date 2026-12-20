# MEILIS Lite — предварительная системная архитектура

**Дата:** 2026-12-01  
**Статус:** архитектурное предложение для review; не ADR и не утверждённая спецификация.  
**Основа:** Stage 5.9–6.4, [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md) и внешняя документация из списка источников ниже.

> Документ описывает направление исследования, а не готовую MEILIS OS. Он не разрешает менять существующий Buildroot `.config`, kernel, init, overlay, runner или образы.

## 1. Резюме предложения

Для первого MEILIS Lite целесообразно **продолжить проверять Linux kernel + минимальную Buildroot userland-среду**, а MEILIS-функции строить как отдельные пользовательские службы. Это уменьшает объём ранней работы по загрузке, памяти, драйверам и файловым системам. Это не окончательный выбор ядра: microkernel, гибридная модель и другие варианты остаются открытыми до отдельного ADR и измеримого обоснования.

Lite — профиль одной MEILIS-экосистемы, а не отдельная ОС. Приоритеты: ARMv7/низкая память, локальная работа, небольшой постоянный набор служб, software-rendering fallback и ясные ограничения совместимости. Магнитное полотно и пользовательские данные `.meilis` сохраняются как продуктовые требования. MEILIS Mind не является условием загрузки или работы среды; в Lite он выключен/не установлен по умолчанию.

Предлагаемые границы:

```text
Boot firmware / board-specific handoff
                 │
        Linux kernel + drivers
                 │
      minimal init / base userland
                 │
 MEILIS Core services and permission policy
       ┌─────────┼──────────┐
 Experience   Apps       optional services
 magnetic     sandbox    Mind / Connect
 canvas                    off by default
```

Это логическая схема: точное число процессов, IPC, compositor и драйверная модель ещё не утверждены.

## 2. RAM: факты, цели и неизвестные

Целевые корзины установленных/назначенных RAM — **512 MiB, 768 MiB и 1 GiB**. Это тестовые классы, а не доказанная минимальная спецификация телефона.

| Класс | Статус данных | Известная точка / предложенный критерий |
|---|---|---|
| 512 MiB | **Измерено в QEMU**, но не на физическом телефоне; без графики и без MEILIS Experience | QEMU `-m 512M`; `MemTotal=505,016 KiB` (493.18 MiB); после 30 s idle `MemAvailable=483,996–484,032 KiB` (472.65–472.69 MiB), среднее 472.67 MiB. Stage 6.3 ранее предложил будущую цель idle `MemAvailable ≥400 MiB`; это цель, не достигнутый результат. |
| 768 MiB | **Целевая тестовая корзина; не измерено** | Нужен отдельный Linux/QEMU замер с тем же образом и диагностикой. Не экстраполировать линейно из 512 MiB. |
| 1 GiB | **Целевая тестовая корзина; не измерено** | Нужен отдельный Linux/QEMU замер. GT-I9300 имеет 1 GiB по документации, но физический Lite-тест и доступная ему Linux-память не выполнены. |

Stage 6.4 измерял минимальный Stage 6.2 guest с init, `syslogd`, `klogd`, `udhcpc`, `crond` и root serial shell. Он не содержал графического стека, полотна, app workload, полноценного security broker или пользовательских данных. Поэтому idle `MemAvailable` нельзя называть запасом памяти будущей графической MEILIS OS.

В отчётах различать:

- **Измерения:** конкретные `/proc`/QEMU значения с конфигурацией и методом.
- **Расчёты:** преобразования KiB↔MiB и суммы артефактов; не новые runtime-наблюдения.
- **Цели:** будущие проверяемые критерии, например `MemAvailable ≥400 MiB` для минимальной 512-MiB конфигурации.
- **Оценки:** непроверенные предположения о compositor, приложениях и peak RSS. В этом документе численный бюджет Experience пока не назначается.

Linux accounting не является простым сложением: `MemAvailable` — оценка ядра и не складывается с `MemFree`; `Slab` уже включает `SReclaimable` и `SUnreclaim`; `CmaFree` — часть CMA и не дополнительная память поверх `MemAvailable`; `Cached`, `Shmem` и `Buffers` могут пересекаться. RSS процессов также нельзя суммировать как уникальную RAM из-за shared pages. `Vmalloc` — виртуальный диапазон, не физическая RAM. Все будущие сравнения должны повторять Stage 6.4 методологию и явно описывать перекрытия.

## 3. Что доказано Stage 5.9–6.4

- **Stage 5.9:** Buildroot 2026.08.2 собран успешно для ARMv7 Cortex-A9/EABIhf. Linux kernel 6.18.7, `zImage` 6,202,776 B; Buildroot images и test userspace созданы. Сам Stage 5.9 не доказывал boot.
- **Stage 6.2:** Linux/initramfs загружались в QEMU VExpress A9; `devtmpfs`, device checks, BusyBox init, MEILIS test marker и serial login prompt прошли. Исправление `/init` и runner — часть имеющегося эксперимента, не предлагаемое изменение.
- **Stage 6.3:** три коротких последовательных boot smoke runs прошли. Gzip initramfs 1.670 MiB; bundle `zImage + DTB + gzip initramfs` 7.600 MiB. В kernel boot line было `483632K/524288K available` до userspace; это не `/proc/meminfo` после старта. Host-observed QEMU timing не является скоростью Cortex-A9.
- **Stage 6.4:** два корректных полных in-guest measurement runs подтвердили RAM/process/CPU snapshots. Idle 30-second guest CPU interval дал 0.47–0.50% busy с оговоркой об overhead диагностических команд.
- **Не доказано:** GUI/display/touch, физический телефон, 512-MiB реальная память, stress/OOM recovery, длительный soak, энергопотребление, полноценные права приложений и Android APK compatibility.

Особенно важно: в QEMU logs Stage 6.2/6.3 зафиксирован CLCD initialization failure для одного эмулируемого узла. Текущий `vexpress-a9` boot поэтому не является проверкой рабочей графики.

## 4. Профили и ожидаемая деградация функций

| Профиль | Целевой класс | Предлагаемое поведение |
|---|---|---|
| **Lite** | ARMv7, 512 MiB; физическое подтверждение обязательно | Минимум фоновых служб; магнитное полотно сохраняется, но эффекты/буферы ограничены; software 2D обязателен; одна активная Experience-сессия как первый этап; Mind и фоновое Connect выключены; при нехватке графики — упрощённый режим/console recovery. |
| **Standard** | 768 MiB–1 GiB test classes | Более широкий базовый workload и несколько основных служб. GPU ускорение — только после проверки полного SoC display/GPU пути; иначе software fallback. |
| **Advanced** | предварительно 2 GiB+; преимущественно ARM64/более сильное железо | Может включать дополнительные эффекты и опциональные тяжёлые службы, но использует те же пользовательские данные и базовые contracts. |

Эти профили — проектная схема. Конкретный UI frame rate, разрешение, число буферов и допустимая многозадачность должны появиться из тестов, а не из названий профиля.

## 5. Границы и этапы проверки

1. Сохранить неизменным текущий Stage 6 boot baseline; дальнейшее исследование вести отдельным документированным этапом.
2. Сравнить 512/768/1024 MiB на том же QEMU/guest setup, собирая `/proc/meminfo`, процессы, peak RSS, CPU counters и memory-pressure/OOM recovery.
3. До выбора UI framework сравнить software renderer и стек с compositor по memory footprint, input, accessibility, canvas responsiveness и размерам буферов.
4. Ввести магнитное полотно и `.meilis` как независимые от конкретного kernel/UI toolkit данные и контракты.
5. Проверять физический ARMv7 аппарат только после отдельного решения пользователя, точной идентификации SKU и документированного recovery пути. 1-GiB bring-up-кандидат не заменяет 512-MiB validation.
6. После пилотных данных оформить ADR для kernel/system base, compositor, app packaging и update/recovery. До этого документы ниже остаются предложениями.

## 6. Источники

- [Linux kernel — DRM/KMS](https://docs.kernel.org/gpu/drm-kms.html)
- [Weston — Running Weston](https://wayland.pages.freedesktop.org/weston/toc/running-weston.html)
- [Mesa — Lima](https://docs.mesa3d.org/drivers/lima.html)
- [Linux kernel — Landlock](https://docs.kernel.org/userspace-api/landlock.html)
- [Linux kernel — cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [AOSP — Android Runtime (ART)](https://source.android.com/docs/core/runtime)
- [RAUC — Basics](https://rauc.readthedocs.io/en/latest/basic.html)
- Локальные доказательства: [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_2_DEVTMPFS_FIX.md`](../experiments/linux-boot/STAGE_6_2_DEVTMPFS_FIX.md), [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md).
