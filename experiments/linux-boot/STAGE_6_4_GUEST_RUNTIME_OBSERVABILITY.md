# MEILIS Stage 6.4 — Guest Runtime Observability

Дата: 2026-12-01  
Результат: **in-guest observability получена**; два полных измерительных запуска выполнены.

## Метод доступа и ограничения безопасности

Проверены Stage 6.2 inputs и runner. Runner запускает QEMU с `-serial stdio -monitor none`; QEMU monitor является интерфейсом управления эмулятором и сам по себе не предоставляет shell внутри Linux. Для гостевых команд использована существующая PL011 serial console `ttyAMA0`: QEMU запущен с теми же boot images и параметрами Stage 6.2, а host-side PTY передавал/сохранял serial data.

В сгенерированном `/etc/shadow` поле пароля root пустое (`root:`), `BR2_TARGET_GENERIC_ROOT_PASSWD=""`. На login prompt отправлялось только имя `root`; пароль не вводился, password prompt не появился. BusyBox собран с UTMP/WTMP. Возможная запись учёта сессии находилась только в RAM гостевого initramfs и была потеряна при остановке QEMU; дискового образа/постоянного пользовательского хранилища QEMU не подключал.

Не менялись runner, `.config`, kernel config/source, overlay, init scripts, Buildroot, Docker/macOS settings. Stage 6.2 inputs не менялись. Устанавливать инструменты не потребовалось.

## Сценарий и команды

Оба полных запуска использовали:

```sh
/opt/homebrew/bin/qemu-system-arm \
  -M vexpress-a9 -cpu cortex-a9 -smp 1 -m 512M \
  -display none -serial stdio -monitor none -no-reboot \
  -kernel experiments/linux-boot/stage-6-2/qemu-input/zImage \
  -dtb experiments/linux-boot/stage-6-2/qemu-input/vexpress-v2p-ca9.dtb \
  -initrd experiments/linux-boot/stage-6-2/qemu-input/rootfs.cpio.gz \
  -append 'console=ttyAMA0,115200 rdinit=/init'
```

Serial I/O перенаправлялся через host PTY в отдельный неизменяемый лог каждого прогона. Пароль не вводился. После успешного login выполнялись три read-only snapshot-группы:

**A — initial baseline, сразу после login и до полного диагностического набора:**

```sh
uptime
cat /proc/meminfo
free
```

**B — полный набор:**

```sh
uname -a
uptime
cat /proc/cpuinfo
cat /proc/meminfo
free
ps -o pid,ppid,vsz,rss,stat,args
n=0; for p in /proc/[0-9]*; do [ -d "$p" ] && n=$((n+1)); done; echo PROCESS_COUNT=$n
cat /proc/loadavg
head -n 5 /proc/stat
cat /proc/interrupts
cat /proc/mounts
cat /proc/partitions
df -h
top -b -n 1
```

**C — после 30 секунд host-time простоя на shell prompt, без guest `sleep` процесса:**

```sh
uptime
cat /proc/meminfo
free
cat /proc/loadavg
head -n 5 /proc/stat
```

Маркеры завершения snapshot-команд формировались в гостевом shell из двух частей, чтобы передаваемый текст команды не мог сам совпасть с маркером через serial echo.

## Измеренные результаты

### RAM: два полных запуска

Все величины памяти ниже — KiB, если не указано иное. `MemTotal` одинаков для двух запусков. Initial baseline сделан сразу после готовности root login shell, до полного diagnostic bundle. Абсолютно нулевого измерительного overhead получить нельзя: сам первый `cat /proc/meminfo`/`free` — уже команды и кратковременные процессы; поэтому baseline означает «после базовых служб и login, до полного набора», а не состояние без shell/измерителя. Diagnostic batch дополнительно запускал `ps` и `top`.

| Состояние | Run | MemTotal | MemFree | MemAvailable | Buffers | Cached | Slab | SReclaimable | SUnreclaim |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: после login, до полного набора | 3 | 505,016 | 484,492 | 480,420 | 0 | 3,696 | 6,212 | 352 | 5,860 |
| B: после полного набора | 3 | 505,016 | 484,492 | 480,420 | 0 | 3,696 | 6,212 | 352 | 5,860 |
| C: после 30 s простоя | 3 | 505,016 | 488,052 | 484,032 | 0 | 3,696 | 6,320 | 456 | 5,864 |
| A: после login, до полного набора | 4 | 505,016 | 485,360 | 481,288 | 0 | 3,696 | 6,256 | 352 | 5,904 |
| B: после полного набора | 4 | 505,016 | 485,360 | 481,288 | 0 | 3,696 | 6,256 | 352 | 5,904 |
| C: после 30 s простоя | 4 | 505,016 | 488,012 | 483,996 | 0 | 3,696 | 6,368 | 460 | 5,908 |

Другие поля `/proc/meminfo`:

| Поле | Run 3 baseline → idle | Run 4 baseline → idle |
|---|---:|---:|
| `CmaTotal` / `CmaFree` | 16,384 / 16,128 → 16,384 / 16,128 | 16,384 / 16,128 → 16,384 / 16,128 |
| `VmallocTotal` / `VmallocUsed` | 1,556,480 / 972 → 1,556,480 / 972 | 1,556,480 / 972 → 1,556,480 / 972 |
| `KernelStack` | 560 → 560 | 560 → 560 |
| `PageTables` | 592 → 592 | 576 → 584 |
| `AnonPages` | 512 → 540 | 512 → 540 |
| `Shmem` | 3,696 → 3,696 | 3,696 → 3,696 |
| `SwapTotal` / `SwapFree` | 0 / 0 | 0 / 0 |

BusyBox `free` baseline:

- Run 3: `Mem 505016 16476 484492 3696 4048 480420`; `Swap 0 0 0`.
- Run 4: `Mem 505016 15608 485360 3696 4048 481288`; `Swap 0 0 0`.

After 30 s idle:

- Run 3: `Mem 505016 12812 488052 3696 4152 484032`.
- Run 4: `Mem 505016 12848 488012 3696 4156 483996`.

Колонки BusyBox `free`: total / used / free / shared / buff-cache / available. `free` пересчитывает категории; его `used` не является суммой RSS процессов.

### RAM interpretation

- QEMU назначал **512 MiB** (524,288 KiB). Гость видит `MemTotal=505,016 KiB` (**493.18 MiB**), на 19,272 KiB ниже заданного размера. Kernel/platform reservations объясняют часть разницы, но доступные счётчики не дают точного единого разложения.
- После 30 секунд простоя гостевой `MemFree` был **476.57–476.61 MiB**, а `MemAvailable` — **472.65–472.69 MiB**. Средний idle `MemAvailable` — **484,014 KiB (472.67 MiB)**: это best estimate ядра для новых приложений без swap, а не гарантия, что приложение может целиком занять весь объём.
- `MemFree` — немедленно свободные страницы. `MemAvailable` — оценка ядра с учётом reclaimable memory и reserves; именно его полезнее использовать как ориентир для application budget. Не складывать `MemFree + MemAvailable`.
- `Slab` составил 6.07–6.22 MiB; это уже включает `SReclaimable` и `SUnreclaim` (поэтому эти поля нельзя ещё раз прибавлять к Slab). `SUnreclaim` — около 5.72–5.77 MiB; reclaimable часть выросла с 352 KiB до 456–460 KiB за idle window.
- `Buffers=0`, `Cached=3,696 KiB`, `Shmem=3,696 KiB`. Эти поля имеют связанные/пересекающиеся kernel accounting definitions; не складывать их как независимые расходы.
- `CmaTotal=16 MiB`, `CmaFree=15.75 MiB` (16,128 KiB). `CmaFree` — свободная часть CMA pool и не дополнительная память поверх `MemFree`/`MemAvailable`.
- `VmallocTotal=1,520 MiB` — виртуальный диапазон kernel mapping, **не RAM**; `VmallocUsed=972 KiB`.
- `KernelStack=560 KiB`, `PageTables=576–592 KiB` приведены отдельно. Они не описывают всю динамическую память ядра. Единого поля «вся RAM ядра» нет; категории нельзя суммировать без учёта overlap.
- Между baseline и завершением диагностического набора основные MemFree/MemAvailable/Slab значения в каждом прогоне не изменились; `AnonPages` вырос на 28 KiB. После idle MemAvailable вырос на 2,708–3,612 KiB, Slab — на 108–112 KiB. Это небольшие наблюдаемые колебания, а не доказанная оптимизация/утечка.

### Процессы и службы

BusyBox `ps` предоставил `PID PPID VSZ RSS STAT COMMAND`; VSZ/RSS — значения в KiB, в рамках ограничений procfs/BusyBox. Ниже persistent userspace строки из Run 3 / Run 4; `ps` сам был кратковременным процессом в снимке и исключён из списка служб.

| PID (Run 3/4) | PPID | VSZ KiB | RSS KiB (Run 3 / 4) | STAT | COMMAND / назначение |
|---|---:|---:|---:|---|---|
| 1 / 1 | 0 | 2,936 | 1,696 / 1,764 | S | `init` (BusyBox PID 1) |
| 88 / 88 | 1 | 2,936 | 1,724 / 1,812 | S | `/sbin/syslogd -n` |
| 92 / 92 | 1 | 2,936 | 1,660 / 1,660 | S | `/sbin/klogd -n` |
| 134 / 134 | 1 | 2,936 | 828 / 768 | S | `udhcpc` (DHCP client) |
| 139 / 139 | 1 | 2,936 | 1,768 / 1,836 | S | `/usr/sbin/crond -f` |
| 142 / 142 | 1 | 2,936 | 1,788 / 1,712 | S | `-sh` root serial shell |
| 152 / 152 | 142 | 2,936 | 1,760 / 1,816 | R | `ps ...` diagnostic process; transient |

В process counter было **66 process directories** во время shell command. `ps` snapshot дополнительно показывает сам временный `ps`, а `top -b -n 1` выводил loadavg process/task denominator `1/67` во время собственного исполнения. Значит полный `ps` snapshot содержит 67 строк, включая измерительную команду; это не 67 постоянно работающих userspace служб.

Большинство остальных строк — kernel threads, включая `kthreadd`, `kworker`, RCU, memory-management и IRQ workers. В таблице полного serial log видны также `cpuhp/1..3`, `migration/1..3` и `ksoftirqd/1..3`, хотя `/proc/cpuinfo` показывает один online processor (`processor: 0`) и QEMU был запущен с `-smp 1`; это kernel hotplug/possible-CPU threads, а не дополнительные QEMU vCPU.

Фактически работающие userspace службы в этом session: PID 1 init, syslogd, klogd, udhcpc/network client, crond и root shell. Serial getty после успешного login уступил место shell. `mdev`/`udev` процесса нет. `seedrng`, sysctl, modules loader и MEILIS test — startup/one-shot actions, а не persistent processes; MEILIS test завершился после success marker. Фоновые DHCP и cron процессы присутствуют; регулярных cron задач по этому аудиту не выполнялось. RSS разных процессов нельзя суммировать как уникально занятую RAM из-за shared pages.

### Состояние CPU, uptime, mounts и устройств

- `uname -a`: `Linux buildroot 6.18.7 #1 SMP Tue Dec 1 14:05:19 UTC 2026 armv7l GNU/Linux`.
- `/proc/cpuinfo`: один processor, `ARMv7 Processor rev 0 (v7l)`, VExpress hardware, NEON/VFP. BogoMIPS в обоих полных повторах — `2967.14`; это калибровочный kernel показатель, не частота и не производительность Cortex-A9.
- `uptime`: при baseline около `0 min`, после idle `16:01:23` / `16:01:57`, тоже `0 min` (меньше минуты). Время между снимками составило 30.01 s host wait, и uptime отображает соответствующие +30 s.
- `loadavg`: `0.00 0.00 0.00`. Одноразовый `top` во время diagnostic batch показал 90%/83% idle в двух запусках, но это короткий sample под нагрузкой самих команд.
- По дельте `/proc/stat` от чтения в конце diagnostic batch до снимка после 30 s простоя: Run 3 — 15 busy ticks из 3,003 (**0.50% busy, 99.50% idle**); Run 4 — 14 из 3,002 (**0.47% busy, 99.53% idle**). Первое чтение сделано до последних diagnostic-команд, поэтому interval включает их небольшой overhead, idle wait и snapshot-команды; это короткая оценка низкой guest CPU activity, не чистый idle benchmark и не benchmark физического Cortex-A9.
- `/proc/interrupts` показал единственную колонку CPU0; среди активных линий — timers, Ethernet IRQ 26, PL050 keyboard/mouse и PL011 UART IRQ 38. `Err: 0`.
- `/proc/mounts`: initramfs `rootfs /`, devtmpfs `/dev`, proc `/proc`, devpts `/dev/pts`, tmpfs `/dev/shm`, `/tmp`, `/run`, sysfs `/sys`. Persistent block rootfs не монтировался.
- `/proc/partitions`: `mtdblock0` 131,072 blocks и `mtdblock1` 32,768 blocks; они не показаны как mounted filesystems.
- `df -h`: devtmpfs size 237.3M, использовано 0; `/dev/shm` tmpfs 246.6M, использовано 0; `/tmp` 246.6M / 24 KiB used; `/run` 246.6M / 28 KiB used. `df` не показал отдельную строку для rootfs ramfs. Размер tmpfs в `df` — лимит filesystem, не фактически занятая RAM.

## Повторяемость и первый pilot

Два полных измерительных прогона — Run 3 и Run 4 — прошли последовательно: MEILIS boot marker и login prompt были, root shell открыт без password prompt, все A/B/C snapshots завершились, QEMU остановлен намеренно с exit code 0. Между B и C в каждом прогоне выдержано 30.01 s host time.

Run 1 и Run 2 также сохранили baseline и полный диагностический вывод, но их host-side sentinel detector ошибочно мог принять введённый serial command echo за завершение 30-секундного idle snapshot. Их idle state **не используется** в измеренных результатах. Raw logs сохранены; для Run 3/4 sentinel был разделён в передаваемом тексте, и idle output подтверждён в гостевом serial log. Всего было четыре QEMU session; **два корректных полных repeatability runs** используются как итог.

## Команды и доступность BusyBox

Подтверждённая конфигурация BusyBox содержит `free`, `ps`, `top`, `uptime`, `uname`, `df`, `cat`, `head`, `grep`, `awk` и shell `ash`; `CONFIG_DESKTOP=y` даёт `ps -o ...`, а `free` читает `MemAvailable` и `SReclaimable`. `top -b -n 1` отработал. Ключевые requested поля присутствовали в `/proc/meminfo`. Нужды в отдельном `procps`, пакетах или дополнительных утилитах не было.

QEMU monitor специально не использовался для гостевых команд: это host control channel; рабочий in-guest интерфейс — существующая serial console. Никаких изменений runner для доступа не потребовалось.

## MEILIS Lite — реальные доступные ресурсы после загрузки

На данной конфигурации после служб и root serial shell гость видит **493.18 MiB MemTotal** из 512 MiB QEMU RAM. После 30 s бездействия средний `MemAvailable` по двум полным runs — **472.67 MiB**, средний `MemFree` — **476.59 MiB**. Это наиболее полезная текущая фактическая исходная точка для будущего application memory budget; безопасный budget должен оставлять резерв и учитывать рабочий набор приложений, CMA/kernel allocations и нагрузочные пики.

В idle состоянии измерены Slab 6.17–6.22 MiB (из них reclaimable 0.45 MiB), CMA free 15.75 MiB, Cached 3.61 MiB, swap отсутствует. Эти величины не складываются с `MemAvailable`: часть учёта пересекается или зарезервирована для kernel allocation. Это baseline лёгкой системы на QEMU, а не stress test и не гарантия приложениям выделить все 472.67 MiB.

## Таблица показателей

| Показатель | Значение | Источник | Достоверность |
|---|---|---|---|
| Guest RAM assigned | 512 MiB | QEMU command line `-m 512M` | Высокая |
| Guest `MemTotal` | 505,016 KiB / 493.18 MiB | `/proc/meminfo`, два прогона | Высокая |
| Baseline `MemFree` | 484,492–485,360 KiB | `/proc/meminfo` до полного набора | Высокая |
| Baseline `MemAvailable` | 480,420–481,288 KiB | `/proc/meminfo` до полного набора | Высокая |
| 30s idle `MemFree` | 488,012–488,052 KiB / 476.57–476.61 MiB | `/proc/meminfo` after idle | Высокая |
| 30s idle `MemAvailable` | 483,996–484,032 KiB / 472.65–472.69 MiB | `/proc/meminfo` after idle | Высокая |
| `Buffers` / `Cached` idle | 0 / 3,696 KiB | `/proc/meminfo` | Высокая |
| `Slab` / reclaimable / unreclaimable idle | 6,320–6,368 / 456–460 / 5,864–5,908 KiB | `/proc/meminfo` | Высокая |
| CMA total/free | 16,384 / 16,128 KiB | `/proc/meminfo` | Высокая |
| Vmalloc total/used | 1,556,480 / 972 KiB | `/proc/meminfo`; virtual address stats | Высокая |
| Process directories | 66; ps snapshot 67 incl. transient `ps` | `/proc/[0-9]*`, BusyBox `ps` | Высокая в измерительном shell state |
| Persistent userspace RSS sample | init ~1.65–1.72 MiB; daemons/shell ~0.75–1.80 MiB each | BusyBox `ps` columns in KiB | Высокая per snapshot; RSS overlap not additive |
| CPU during ~30s idle interval | 0.47–0.50% busy | delta of guest `/proc/stat` counters | Средняя; interval includes diagnostic tail/snapshot overhead |
| Load average | 0.00, 0.00, 0.00 | `/proc/loadavg` and `uptime` | Высокая for sample |
| Uptime change between samples | 30 s | `uptime` before/after idle | Высокая |
| Full runs / password prompts | 2 complete; 0 passwords entered | QEMU run records and serial logs | Высокая |

## Логи и изменения

Полные serial logs и run records (включают полный `ps`, `/proc` и output команд):

| Run | Serial | Run record | QEMU stderr |
|---|---|---|---|
| Pilot 1 (idle marker invalid) | [`run-1 serial`](logs/stage-6-4-run-1-serial.log) | [`run-1 record`](logs/stage-6-4-run-1-run.log) | [`run-1 stderr`](logs/stage-6-4-run-1-stderr.log) |
| Pilot 2 (idle marker invalid) | [`run-2 serial`](logs/stage-6-4-run-2-serial.log) | [`run-2 record`](logs/stage-6-4-run-2-run.log) | [`run-2 stderr`](logs/stage-6-4-run-2-stderr.log) |
| Complete 3 | [`run-3 serial`](logs/stage-6-4-run-3-serial.log) | [`run-3 record`](logs/stage-6-4-run-3-run.log) | [`run-3 stderr`](logs/stage-6-4-run-3-stderr.log) |
| Complete 4 | [`run-4 serial`](logs/stage-6-4-run-4-serial.log) | [`run-4 record`](logs/stage-6-4-run-4-run.log) | [`run-4 stderr`](logs/stage-6-4-run-4-stderr.log) |

Созданы только диагностические logs и этот отчёт; в `WORKLOG.md` добавлена append-only запись. `.config`, Buildroot config, kernel, init, overlay, runner и QEMU input files не изменены; сборка не запускалась. QEMU сейчас остановлен. Реальные устройства и Real Dreams не затрагивались.
