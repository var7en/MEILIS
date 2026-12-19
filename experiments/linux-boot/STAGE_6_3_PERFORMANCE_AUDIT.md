# MEILIS Stage 6.3 — Performance & Resource Audit

Дата: 2026-12-01  
Статус: **read-only аудит завершён**. Оптимизации и изменения конфигурации не выполнялись.

## Метод и конфигурация

Использованы неизменённые Stage 6.2 inputs: Buildroot 2026.08.2, Linux 6.18.7 ARMv7 EABIhf, `vexpress-a9`, Cortex-A9, один vCPU, 512 MiB, DTB VExpress A9, gzip CPIO, BusyBox init, Stage 6.2 `/init`, `console=ttyAMA0,115200 rdinit=/init`; host QEMU 11.1.3. `.config` SHA-256: `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505`.

Проведены только чтение артефактов и логов, анализ CPIO, диагностическое наблюдение serial output и три последовательных запуска QEMU. Гостевой shell не открывался, пароль не вводился. Ни Buildroot, ни ядро/rootfs не пересобирались. Все временные показатели загрузки ниже — наблюдения хоста за QEMU serial output, не измерения реального Cortex-A9 и не kernel printk timestamps.

## 1. Измеренные значения

### Размеры

| Артефакт/показатель | Размер |
|---|---:|
| `zImage` | 6,202,776 B (5.915 MiB) |
| `vexpress-v2p-ca9.dtb` | 14,329 B (0.014 MiB) |
| `rootfs.cpio` | 3,606,016 B (3.439 MiB) |
| `rootfs.cpio.gz` | 1,751,654 B (1.670 MiB) |
| Загрузочный набор, zImage + DTB + gzip initramfs | 7,968,759 B (7.600 MiB; 7.969 MB decimal) |

Gzip compression ratio: **2.0586:1**. Сжатый архив составляет 48.58% размера CPIO; расчётная экономия размера — 51.42%.

Распределение regular-file payload внутри CPIO (без каталогов, inode/dentry и CPIO headers):

| Верхний каталог | Regular files | Bytes | Доля payload |
|---|---:|---:|---:|
| `/lib` | 28 | 2,592,766 | 73.03% |
| `/bin` | 1 | 919,184 | 25.89% |
| `/etc` | 27 | 28,560 | 0.80% |
| `/usr` | 3 | 8,650 | 0.24% |
| корень (`/init`) | 1 | 1,316 | 0.04% |
| **Всего regular-file payload** | **60** | **3,550,476** | **100%** |

Крупнейшие файлы (uncompressed payload):

| Файл | Bytes |
|---|---:|
| `/lib/libc.so.6` | 1,499,196 |
| `/bin/busybox` | 919,184 |
| `/lib/libm.so.6` | 451,936 |
| `/lib/ld-linux-armhf.so.3` | 203,208 |
| `/lib/libgcc_s.so.1` | 120,296 |
| `/lib/modules/6.18.7/modules.builtin.modinfo` | 116,316 |
| `/lib/modules/6.18.7/modules.builtin.alias.bin` | 69,164 |
| `/lib/libresolv.so.2` | 46,452 |
| `/lib/libatomic.so.1.2.0` | 30,004 |

### Память и initramfs

В serial log ядро напечатало:

```text
Memory: 483632K/524288K available
  (10240K kernel code, 757K rwdata, 2232K rodata, 1024K init,
   153K bss, 22008K reserved, 16384K cma-reserved)
cma: Reserved 16 MiB at 0x7f000000
```

Это kernel boot-time summary до запуска userspace, **не** значения `MemFree` и `MemAvailable` из `/proc/meminfo` после запуска служб. Kernel отдельно вывел `Freeing initrd memory: 1712K` после распаковки архива и позднее `Freeing unused kernel image (initmem) memory: 1024K`.

В DTB/boot log также указан 8 MiB DMA pool по адресу `0x4c000000`, `nomap`/non-reusable. Он отображён отдельно от 512 MiB RAM range ядра (`0x60000000–0x7fffffff`) и здесь не вычитается из RAM. Не складывать все поля kernel summary: секции кода, reserved и CMA — разные kernel accounting categories, и эта строка не является полной картой занятости.

`/proc/meminfo`, slab/cache, реальная свободная/доступная память после служб и RSS пользователей из serial-файлов не доступны. Архив содержит 3,550,476 B regular-file data (3.386 MiB) плюс CPIO metadata, links, directories и device entries; это **не точный runtime RSS** initramfs. После распаковки исходный compressed initrd buffer освобождён (kernel сообщил 1712K); данные файлов и metadata в ramfs продолжают занимать часть памяти.

### Службы, процессы и CPU

Из target init scripts и serial output подтверждены запуск seedrng, syslogd, klogd, sysctl, network/`udhcpc`, crond, MEILIS one-shot test и getty. DHCP-клиент получил `10.0.2.15` от QEMU user-mode network `10.0.2.2`; это загрузочный сетевой обмен, не throughput benchmark. `S11modules` присутствует, но log не подтверждает, что он загрузил какие-либо модули. В `/etc/cron/crontabs` regular schedule files не обнаружены; сам crond, тем не менее, стартует.

Точный guest PID list, количество процессов, per-process RSS/VSZ и итоговое число работающих служб **не измерены**: в guest не входили и команды `ps`/`top`/`free` не запускали. Конфигурационные init scripts и сообщения старта позволяют подтвердить службы, но не их PID или residency. PID в run logs — host-side процессы QEMU, не PID гостя.

Для наблюдения host-side QEMU процесса `ps` снимал короткие выборки во время каждого запуска. По трём запускам:

- host QEMU RSS sample: **161,344–161,664 KiB** (157.56–157.88 MiB);
- host QEMU VSZ sample: около **490,739,000 KiB** (около 468 GiB virtual address space macOS);
- `ps %CPU` sample: **1.8–5.6%**.

Это ресурсы процесса эмулятора на macOS, а не гостевые RAM/CPU. VSZ особенно не следует интерпретировать как физическую память. Короткие `%CPU` выборки не являются стабильным CPU benchmark.

## 2. Расчётные значения

- Kernel boot summary: `483632 / 524288 KiB` = **92.25%** показанной ядром ранней доступной памяти. Разница — 40,656 KiB; она не равна универсальному «потреблению userspace» и не заменяет `/proc/meminfo`.
- Сумма kernel sections `code + rwdata + rodata + init + bss` в boot line — 14,406 KiB; после сообщения об освобождении 1,024 KiB init section сумма перечисленных оставшихся sections — 13,382 KiB. Это расчёт по kernel summary, **не полное runtime потребление ядра** (динамические allocations/slab сюда не входят).
- Regular-file payload CPIO — 3,550,476 B, или **3.386 MiB**; полный uncompressed archive — 3.439 MiB. Размер включает данные файлов/архива, но не эквивалентен измеренной RAM после запуска.
- Сумма загрузочных файлов, используемая QEMU (zImage + DTB + gzip CPIO), — **7.600 MiB**.

## 3. Host-observed boot timing

В kernel config `CONFIG_PRINTK_TIME` не включён, а Stage 6.2 serial log не содержит kernel monotonic timestamps. Поэтому «от kernel start» точно измерить нельзя. Для трёх новых прогонов serial-файл наблюдался хостом с интервалом polling около 20 ms; ниже — host `monotonic` elapsed times. QEMU process launch включает запуск самого эмулятора; отсчёт от первой строки `Booting Linux...` — приближение, а не отметка начала исполнения ядра.

| Milestone | От QEMU process launch, диапазон 3 runs | От первой serial строки, диапазон 3 runs |
|---|---:|---:|
| Первая строка `Booting Linux...` | 0.998–1.048 s | 0 |
| `Unpacking initramfs...` | 1.024–1.069 s | 0–0.026 s |
| `Run /init as init process` | 1.169–1.189 s | 0.141–0.171 s |
| devtmpfs/device verification markers | 1.194–1.213 s | 0.165–0.196 s |
| Первый `Starting syslogd: OK` | 1.307–1.328 s | 0.259–0.313 s |
| Старт network script | 1.403–1.428 s | 0.373–0.405 s |
| `Starting crond` / `MEILIS_LINUX_BOOT_OK` | 1.723–1.752 s | 0.698–0.725 s |
| `login:` prompt | 1.849–1.870 s | 0.819–0.851 s |

Монтирование произошло непосредственно до `MEILIS_DEVTMPFS_MOUNT_OK`; точный syscall duration отдельно не замерялся. Начало BusyBox init не имеет отдельной timestamp-строки; первый syslog startup — observable proxy после запуска init. Эти очень короткие QEMU времена — только исходная host/emulator reference для сравнения на том же Mac, не скорость Cortex-A9.

## 4. Дополнительная проверка стабильности

Выполнены **три последовательные загрузки** с теми же Stage 6.2 images и аргументами; runner/config не менялись. Каждая остановлена SIGINT после login prompt и 2-секундного окна наблюдения; QEMU exit code `0` после намеренной остановки.

| Run | Mount marker | Device marker | MEILIS marker | `login:` | Ошибки `/dev/null`, `/dev/ttyAMA0` | Failure marker / hang |
|---|---:|---:|---:|---:|---:|---|
| 1 | 1 | 1 | 1 | Да | 0, 0 | Нет |
| 2 | 1 | 1 | 1 | Да | 0, 0 | Нет |
| 3 | 1 | 1 | 1 | Да | 0, 0 | Нет |

Пароль не вводился; QEMU stdin не подключался к интерактивной сессии. Это smoke/stability check, не stress test и не длительный soak test.

Во всех прогонах загрузка продолжилась несмотря на известные сообщения QEMU/kernel log: GIC CPU-mask warning, device-link/deferred-probe failures, USB scratch-test failure и CLCD failure для одного эмулируемого узла. Они не сопровождались зависанием или пропуском проверяемых маркеров.

## 5. Неизвестные параметры и ограничения

- `MemFree`, `MemAvailable` после загрузки служб, `Cached`, `Slab`, guest process RSS/VSZ и per-service RAM неизвестны.
- Точные guest process count/PID и guest CPU idle/load неизвестны.
- Не измерены steady-state CPU, I/O latency, network throughput, power draw/энергоэффективность, thermal behavior или реальная Cortex-A9 performance.
- Kernel-stage timing от настоящего момента старта ядра не доступно: `CONFIG_PRINTK_TIME` выключен; host-observed milestones имеют polling/host scheduling uncertainty.
- Три коротких старта не подтверждают длительную стабильность, memory pressure или работу целевого физического устройства.

Для точных memory/process данных будущему тесту потребуется контролируемый in-guest диагностический интерфейс и сбор `cat /proc/meminfo`, `/proc/slabinfo`, `/proc/[pid]/status`, process list и CPU counters после заранее заданных пауз. Это потребует отдельного согласования метода доступа; в Stage 6.3 login/auth/config не менялись.

## 6. MEILIS Lite — предварительные критерии производительности

Это **предлагаемые целевые критерии**, а не достигнутые результаты. Сравнения времени — только на одном и том же host/QEMU/software setup.

| Метрика для будущей Lite | Предварительная цель | Как измерять и оговорки |
|---|---|---|
| Сжатый rootfs CPIO | ≤ 1.4 MiB (сейчас 1.670 MiB) | Один и тот же gzip/Buildroot output; проверять, что нужные userspace функции сохранены. |
| Полный QEMU boot bundle | ≤ 7.0 MiB (сейчас 7.600 MiB) | Суммировать zImage + DTB + compressed rootfs; не путать с установленным размером на диске. |
| MEILIS marker | ≤ 0.60 s от первой serial строки в QEMU на том же Mac (сейчас 0.698–0.725 s host-observed) | Не интерпретировать как Cortex-A9 real-time benchmark. |
| Serial login prompt | ≤ 0.75 s от первой serial строки на том же стенде (сейчас 0.819–0.851 s) | Одинаковые console, backend, kernel args и критерий polling. |
| Idle `MemAvailable` | предварительно ≥ 400 MiB из 512 MiB после старта всех согласованных служб | Сначала получить реальный `/proc/meminfo`; отдельно публиковать `MemFree`, CMA, slab/cache и QEMU-assigned RAM. |
| Idle guest CPU | предварительно ≤ 2% одного vCPU в течение 60 s после стабилизации | Нужны guest CPU counters; не подменять host QEMU `%CPU`. |
| Boot reliability | 3/3 в коротком smoke test и отдельный длительный soak без kernel panic/device errors | Текущие 3/3 — базовый результат, не soak certification. |
| Process count/RSS targets | определить после первой фактической guest inventory | Текущего PID/RSS baseline нет, поэтому количественную цель сейчас задавать преждевременно. |

## 7. Направления оптимизации (не выполнялись)

| Направление | Ожидаемая польза | Риск | Сложность |
|---|---|---|---|
| Сокращение rootfs/package set; аудит glibc и модулей | Наибольший потенциал уменьшить rootfs: `/lib` — 73.03% regular payload | Потеря ABI/runtime tools, драйверных данных или нужных NSS/network функций | Средняя–высокая |
| Минимизация BusyBox applets | Уменьшение единственного `/bin/busybox` (919,184 B) и поверхности функций | Можно удалить команды из init scripts, rescue shell или диагностики | Средняя |
| Оценка необязательных служб (`crond`, network/udhcpc, syslogd/klogd, seedrng) | Возможное уменьшение idle RAM/CPU и небольшой boot latency | Потеря сети, планировщика, журналов или качества entropy; назначения продукта ещё не зафиксированы | Низкая–средняя |
| Замер и сокращение runtime RAM | Позволит найти самые дорогие процессы/caches по фактическим RSS/slab | Сейчас нет in-guest baseline; удаление наугад ухудшит функциональность | Средняя |
| Уменьшение зависимостей/libc | Потенциально меньше образ и меньше runtime services | Совместимость с динамическими бинарниками, getty, DNS/NSS и тестами | Высокая |
| Упрощение init/service ordering | Может убрать лишние процессы и ранние операции | Нарушение порядка монтирования устройств/логирования или появления консоли | Средняя |
| Пересмотр CMA (сейчас 16 MiB) и kernel drivers | Возможная экономия зарезервированной RAM и размера ядра | Display/DMA/target hardware могут перестать работать; требуется hardware scope | Высокая |
| Energy efficiency | Только реальное целевое устройство даст полезную оценку | QEMU/macOS не моделирует энергопотребление платы | Высокая; нужен отдельный power test |

## 8. Сводная таблица показателей

| Показатель | Результат | Метод измерения | Достоверность |
|---|---|---|---|
| zImage / DTB / rootfs.cpio / rootfs.cpio.gz | 6,202,776 / 14,329 / 3,606,016 / 1,751,654 B | `stat` сохранённых Stage 6.2 inputs/artifacts | Высокая |
| Полный compressed boot bundle | 7,968,759 B / 7.600 MiB | Сумма трёх QEMU input files | Высокая |
| Rootfs compression | 2.0586:1; 51.42% bytes saved | Сравнение CPIO и gzip sizes | Высокая |
| Payload `/lib` / `/bin` | 2,592,766 B / 919,184 B regular files | Парсинг CPIO newc headers; без metadata | Высокая для file payload |
| Guest RAM configured | 512 MiB / 524,288 KiB | QEMU args `-m 512M` и kernel log | Высокая |
| Kernel early available report | 483,632K/524,288K до userspace | Kernel serial boot summary | Высокая для этой строки; не `MemAvailable` |
| CMA | 16 MiB reserved | Kernel boot log и kernel `.config` | Высокая |
| Runtime guest free/available/slab/cache | Неизвестно | В Stage 6.3 `/proc` не читали | Не измерено |
| Initramfs input buffer | 1,712K освобождены после unpack | Kernel serial boot log | Высокая |
| Initramfs resident payload | 3.386 MiB file data + metadata; runtime occupancy не замерен | Сумма regular CPIO file sizes и анализ ramfs | Оценка lower-level payload, не RSS |
| Guest PID/RSS/VSZ/count | Неизвестно | Нет guest shell/process snapshot | Не измерено |
| QEMU host RSS sample | 157.56–157.88 MiB | macOS `ps` во время каждого короткого запуска | Средняя; host-only snapshot |
| QEMU host CPU sample | 1.8–5.6% | macOS `ps`; короткий процессный sample | Низкая; не guest CPU |
| Первая serial строка → MEILIS marker | 0.698–0.725 s | Host monotonic polling, 3 прогона | Средняя для сравнения на том же host |
| Первая serial строка → login prompt | 0.819–0.851 s | Host monotonic polling, 3 прогона | Средняя для сравнения на том же host |
| Стабильность | 3/3 успешны; все маркеры, prompt; device errors 0 | Три последовательных QEMU smoke runs | Высокая для краткого smoke test; не soak test |

## 9. Артефакты и изменения

Stage 6.2 kernel, DTB и initramfs не изменялись. Новые stability logs:

- [`run 1 serial`](logs/stage-6-3-stability-run-1-serial.log), [`run 1 record`](logs/stage-6-3-stability-run-1-run.log), [`run 1 stderr`](logs/stage-6-3-stability-run-1-stderr.log)
- [`run 2 serial`](logs/stage-6-3-stability-run-2-serial.log), [`run 2 record`](logs/stage-6-3-stability-run-2-run.log), [`run 2 stderr`](logs/stage-6-3-stability-run-2-stderr.log)
- [`run 3 serial`](logs/stage-6-3-stability-run-3-serial.log), [`run 3 record`](logs/stage-6-3-stability-run-3-run.log), [`run 3 stderr`](logs/stage-6-3-stability-run-3-stderr.log)

Создан этот отчёт и append-only запись в `WORKLOG.md`. Другие файлы проекта, включая `.config`, scripts, init, overlay и images, не менялись. QEMU остановлен во всех трёх запусках после появления prompt; сейчас не запущен. Свободное место на host при финальной проверке — около 37.33 GiB. Real Dreams и физические устройства не затрагивались.
