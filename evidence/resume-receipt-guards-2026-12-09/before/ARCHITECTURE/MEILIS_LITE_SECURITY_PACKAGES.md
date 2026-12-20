# MEILIS Lite — безопасность, приложения и пакеты

**Дата:** 2026-12-01  
**Статус:** предварительная модель; threat model, формат пакетов, ключи и update/recovery схема не утверждены.

## 1. Безопасность как требование

MEILIS должен уменьшать последствия ошибок и недоверенного кода, но не обещать абсолютную неуязвимость. Требования ниже — design goals, не доказательство наличия механизмов в текущем Stage 6 guest.

Основные активы и угрозы:

- пользовательские файлы/настройки, включая рабочие пространства `.meilis`;
- подмена/повреждение системного образа или пакета;
- вредоносное или скомпрометированное приложение и сервис;
- злоупотребление полномочиями Mind/Connect или чрезмерно доступным устройством;
- исчерпание памяти/CPU/storage, приводящее к потере отзывчивости;
- bootloader, firmware, kernel driver и закрытые vendor components вне контроля MEILIS.

### Предлагаемые принципы

1. **Least privilege:** отдельная identity/process boundary для приложений и сервисов, без root по умолчанию.
2. **Permission mediation:** приложения запрашивают узкие capabilities — файлы, input, сеть, camera/mic, clipboard; выдачи видимы, ограничиваемы по scope и отзывны.
3. **Защита системной базы:** системные файлы по возможности read-only; пользовательское состояние хранится отдельно и не стирается обычным system update.
4. **Defense in depth:** UID/DAC, namespaces, capabilities, seccomp, Landlock/LSM и cgroup resource control могут сочетаться, если конкретное ядро это поддерживает и тесты подтверждают семантику.
5. **Проверяемые поставки:** подпись доверенным ключом, manifest/версии/хеши, проверка совместимости и отказ при недействительной подписи; HTTPS сам по себе не заменяет подпись.
6. **Fail safe, not fail open:** если необязательная изоляция недоступна на целевом kernel, сообщить о снижении защиты; нельзя незаметно представлять приложение как sandboxed.
7. **Mind — не root:** Mind может формировать объяснение или intent; разрешение и выполнение принадлежат Core policy path, чувствительные действия требуют подтверждения и audit event.

Landlock — только один самосдерживающийся слой filesystem/network (в зависимости от ABI), не замена MAC/UID/seccomp, и его доступность нужно проверить на kernel build. cgroup v2 позволяет организовывать процессы/ресурсы и устанавливать лимиты, но не является security sandbox. Stage 6.4 не подтверждал Landlock, cgroup v2 или политику прав приложений в собранном guest.

## 2. Модель приложений и различие package formats

Слово «APK» неоднозначно:

- **Android `.apk`** — установочный Android app package; его код обычно запускается Android Runtime (ART), который исполняет DEX bytecode, и опирается на Android framework/system services. Это не обычный нативный Linux package и не исполняется напрямую в Buildroot/Linux userland.
- **Linux package manager с названием `apk`** — отдельная система управления пакетами Linux дистрибутива Alpine; наличие похожего имени не делает Android APK совместимым с Linux.
- **MEILIS `.meilis`** — проектное пользовательское рабочее пространство/документ магнитного полотна, а не исполняемый пакет, system image или формат обновления.

В первой версии архитектуры сохранять `.meilis` для пользовательских canvas/workspace документов. Предложение: версионируемый сериализованный документ с безопасными defaults, миграцией схемы и возможностью открывать/сохранять локально. Текущий Experience prototype не сохраняет canvas layout между запусками; реализация формата ещё не подтверждена. Расширение нельзя переиспользовать для native app packages.

Формат системного или native app package оставить **открытым решением** до определения ABI, install/update lifecycle, signing authority и recovery. Не надо утверждать, что `.deb`, Alpine APK, Android `.apk`, Flatpak или container уже выбраны.

### Сравнение направлений

| Направление | Польза | Ограничения/решение для Lite |
|---|---|---|
| **Buildroot image-first base** | Малый контролируемый набор; подходит текущему успешному ARMv7 build/boot baseline; конфигурация задаёт содержимое целого rootfs. | Обновление меняет системный image; нужен отдельно спроектированный installer/update/recovery механизм. Buildroot сейчас подтверждён как build path, не как установленная package service. |
| **Native Linux packages/repository** | Отдельная доставка и удаление компонентов; можно обновлять части userland. | Нужны versioned ABI, signed repository metadata, dependency resolution, rollback, disk-space policy и lifecycle; runtime/footprint на 512 MiB не измерены. Пакетный формат/менеджер не выбран. |
| **Android `.apk` + Android runtime** | Возможный путь к Android app compatibility, если реально нужен. | Требует ART/Android framework, Bionic/native libraries, Binder/system services, permissions и device integration; дорого для Lite и не подтверждено здесь. Не часть базовой поставки. |
| **Android container/compatibility layer (напр. Waydroid)** | Может повторно использовать Android userspace на подходящем Linux host. | Это дополнительный Android stack, а не бесплатная обработка APK; потребуются необходимые kernel/device interfaces, ресурсы и графические интеграции. Не включать в Lite baseline без отдельного feasibility/memory study. |
| **`.meilis` workspace** | Сохраняет переносимые данные магнитного полотна. | Документ пользователя, не программный пакет; versioning/compatibility нужно отдельно спроектировать. |

Без Android runtime тестирования корректная формулировка — «Android APK не поддерживается». Любая будущая совместимость должна быть названа по точному runtime/API level, ABI, permissions и матрице приложений, а не по наличию `.apk` файла.

## 3. Предлагаемая поставка и обновление

Для первичного Lite bring-up предпочтителен **image-first system base**, собранный из контролируемой Buildroot-конфигурации; нативная on-device package manager не требуется для самого boot milestone. Это минимизирует неизвестные runtime services. Позже можно отдельно оценить native packages для приложений.

Будущие обязательные свойства обновления:

- каждый release manifest связывает версии kernel/DTB/rootfs/apps и hardware compatibility;
- подписанный update bundle, подпись проверяется до записи; ключи сборки/подписания отделены от runtime устройства;
- обновление не перезаписывает пользовательские `.meilis` и другие user data;
- установка имеет проверку целостности, atomic/transactional outcome, явный статус и recovery route;
- rollback/boot confirmation проектируются вместе с точным bootloader/storage layout, а не объявляются общей возможностью;
- резервное копирование и ключевое восстановление описываются до production claim.

RAUC может служить **reference implementation для исследования**: он документирует подписанные bundles, manifest, slots, inactive-slot selection и boot-success/fallback interfaces. Он требует конкретной slot/bootloader integration и не подтверждён на существующем VExpress image или legacy телефоне. RAUC не выбран и в эксперимент не добавляется этим документом.

Signed package/update design должен также учитывать ключевую ротацию/отзыв, offline restore, anti-rollback policy, сбой питания, мало места, неверную модель устройства и compromised signing pipeline. Ни Stage 5.9–6.4, ни Buildroot artifact hashes сами по себе не образуют verified boot/update chain для MEILIS.

## 4. Ресурсы и безопасность в Lite

RAM targets — 512 MiB, 768 MiB и 1 GiB — тестовые корзины. Из них только 512-MiB QEMU имеет Stage 6.4 измерения: guest `MemTotal=505,016 KiB`, idle `MemAvailable≈472.67 MiB`; это базовый Stage 6.2 Linux guest после system services и root shell, без графики и app sandbox tests.

Не вычитать и не складывать одновременно `MemFree`, `MemAvailable`, `Cached`, `Shmem`, `Slab`, `SReclaimable`, `CMA` и process RSS как независимые расходы. Для будущего security/resource comparison собирать system `MemAvailable`, cgroup memory counters (если доступны), process RSS/status, peak workload и OOM/recovery event. `MemAvailable` важнее простого `MemFree` как rough admission signal, но не гарантирует, что один новый процесс сможет безопасно занять весь объём.

Лимит приложения полезен только с определённой degradation policy: прекратить необязательную задачу, дать пользователю объяснение, сохранить пользовательские данные и не убить PID 1/permission broker. Memory limits — target поведения, а не уже включённая защита.

## 5. Что должно предшествовать ADR или implementation

1. Задокументировать MEILIS threat model и trust boundaries: boot chain, kernel/driver, base image, repository, signing keys, app, Mind и Connect.
2. Утвердить user permission vocabulary и Linux mapping с негативными тестами (нет чтения чужих данных, device access, сети или действий без разрешения).
3. Проверить Landlock/seccomp/namespaces/cgroup availability на ARMv7 и выбранных kernel configs; измерить RAM, CPU и startup costs.
4. Выбрать native package vs image-only delivery; описать ABI/versions, signature format, dependencies, uninstall, update atomicity, rollback и recovery.
5. Отдельно решить, нужен ли Android compatibility layer и приемлем ли его runtime/firmware cost; не включать Mind и Android runtime в минимальный boot path.
6. Спроектировать `.meilis` versioning, migration, import/export и data ownership без присвоения этой extension пакетам.

## 6. Источники

- [AOSP — Android Runtime (ART)](https://source.android.com/docs/core/runtime)
- [AOSP — Android application sandbox](https://source.android.com/docs/security/app-sandbox)
- [Alpine User Handbook — Alpine Package Keeper (`apk`)](https://docs.alpinelinux.org/user-handbook/0.1a/Working/apk.html)
- [Linux kernel — Landlock](https://docs.kernel.org/userspace-api/landlock.html)
- [Linux kernel — cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [RAUC — Basics](https://rauc.readthedocs.io/en/latest/basic.html)
- [Buildroot — User Manual](https://buildroot.org/downloads/manual/manual.html)
- Stage 6.4 measurements: [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md)
- Project requirements/status: [`WORKLOG.md`](../WORKLOG.md), [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md)
