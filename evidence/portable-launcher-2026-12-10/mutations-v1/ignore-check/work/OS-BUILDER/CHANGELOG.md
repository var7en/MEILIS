# История изменений

## 2026-12-09 · ELF inspection rejects missing segment bytes

22 baseline assertion failures; minimal helper-only ELF32 header/table/segment file-size-memory-size/range checks before existing guest memory checks.16 tests×3/4096 independent range cases/run/8 unique source assertion mutants PASS; fresh copied OS32/32+persistence/reproducibility/Builder57 compile/boot, actual crate88 passed1 ignored/locked offline check. Regression-v1 retained harness-only wrong equality with older canonical; v2 compares before/after helper builds. No guest/index/schema/installed/production/canonical replacement, not loader/trust/ABI/security qualification; U-36 IN_PROGRESS/gates/Mind-last. [Contract](docs/ELF_INSPECTION_BOUNDS.md), [evidence](../evidence/elf-inspection-bounds-2026-12-09/README.md).

## 2026-12-09 · Preview receipt error retains child ownership for cleanup

Five reproduced baseline assertions, eight new Unix tests; copied actual crate88 passed1 ignored×3 PASS. open_saved hands owned direct child to waiter only after receipt save; error calls existing best-effort kill/wait and returns original receipt error. Exact-body adapter/private cat backend, not actual start/QEMU/GUI. Success JSON/PID/metadata/live child and pre-start behavior unchanged. No receipt schema/storage protocol/guest/index/installed/profile/canonical replacement; not process-tree or kill-failure/durability/late resume SQLite guarantee. U-36 IN_PROGRESS/all gates/Mind-last retained. [Contract](docs/PREVIEW_CHILD_HANDOFF.md), [evidence](../evidence/preview-receipt-child-2026-12-09/README.md).

## 2026-12-09 · Project update rejects early SQL errors before writing files

Existing file writer moved after staged SQLite transaction/metadata changed-count/operation log, before commit. Seven original assertion failures;12 new tests, actual crate80 passed1 ignored×3 PASS. Temporary two-project trees/in-memory SQLite/full bytes/logical schema+rows/trigger rollback/static file guards/success encoding checked. No file schema/SQLite version/guest/index change. Does not roll back partial file writes/COMMIT failures or establish crash atomicity/concurrent hostile-FS protection. Installed/as-built/production/canonical untouched, U-36 IN_PROGRESS/all gates/Mind-last retained. [Contract](docs/PROJECT_UPDATES.md), [evidence](../evidence/project-update-order-2026-12-09/README.md).

## 2026-12-09 · Bounded built-in game Close/remove RAM cleanup

Source-only end_game clears target board/history/controls and idle/owned shared search; preserves other game/settings/active search and Home RAM. Five baseline failures; sanitizer×3/5712 cleanup checks plus previous suites/12 assertion mutants/two identical directed ARM runs/fresh32+scratch persistence/reproducibility/Builder57 compile boot PASS. Real pointer four cold runs from two identical copied-fixture builds: full RAM snapshots confirm target zero/Home retention/other ownership/catalogue confirmation+remove, repeat frames. seed_state compiler-eliminated in actual ELF, no separate QMP memory claim; observer-v1 failure retained. Disk no-write limited to Home/Close, config actions save. Not package/device/process enforcement/all-copy secrecy/independent review; U-40 IN_PROGRESS, all gates/Mind-last/installed-canonical-production-as-built intact. [Evidence](../evidence/game-close-cleanup-2026-12-09/README.md), [contract](../system/virt-armv7/ui/GAME_LIFECYCLE.md).

## 2026-12-09 · U-40 real renderer evidence, без runtime/package изменений

Two identical ARM fixture builds/four QMP cold runs without rendering/platform stubs: status-band exact atlas pixels, terminal blocking/Home retention/Undo/redraw/Close-menu and repeat frames PASS. Private disk final bytes unchanged (not transient-write monitoring); separately compiled wrong-text mutant fails pixel assertion after move1. Copied-only synthetic K+B/K setup plus MEILUI01 layout tag, not production/full replay. Initial missing-tag build failure retained. One light 480x800 fixture, not physical/AppKit/package/device/general themes/independent review. Prior full regression not rerun; U-40 IN_PROGRESS/gates/Mind-last unchanged, installed/ярлык/canonical/production/as-built preserved. [Evidence/audit](../evidence/dead-material-render-2026-12-09/README.md).

## 2026-12-09 · Limited guest material draws, без нового пакета

Source-only chess draw3 for K/K, single minor/K and bishops-only on one square color; bot scores zero, UI distinguishes draw from white win/stalemate. Board/save/build index/wins/draughts retained; no persisted games or complete tournament rules. Four baseline assertions; strict host ASan/UBSan ×3/10 assertion mutants, directed exact-header ARM ×2 with platform/drawing stubs PASS. Actual OS32/32+scratch persistence/reproducibility and 57-file Builder closure/compile/boot executions PASS; wrapper wording check failed after execution, separate source/output/ELF readback PASS without replay. No rendered draw-screen/physical/package qualification/independent review. Installed/ярлык/canonical/production/as-built untouched, U-40 IN_PROGRESS/Mind last. [Контракт](../system/virt-armv7/ui/DEAD_MATERIAL.md), [evidence](../evidence/dead-material-draws-2026-12-09/README.md).

## 2026-12-09 · Startup log guards

Source-only private startup log reader caps per-file consumption at 2000001 bytes/acceptance at 2000000, checks regular path/descriptor, replaces all three unbounded start reads. Missing remains empty; errors use existing kill/wait cleanup. Original readiness/UTF8/diagnostics/deadline/cadence retained; no format/SQLite/guest changes. Baseline six assertions fail; final actual crate 68 passed/1 ignored ×3, 10 new tests/12 compiled assertion mutants and offline lib check PASS. Helper/structural tests, no actual start/GUI/QEMU/process runtime proof, independent review or hostile-FS/disk-quota claim. Installed/canonical/production untouched. [Контракт](docs/STARTUP_LOGS.md), [evidence](../evidence/startup-log-guards-2026-12-09/README.md).

## 2026-12-09 · Resume receipt guards

Source-only last-screen.json reader: regular file/65536-byte accepted limit/65537-byte observation bound, sha256/session/bank/tag validation before source unpack/launch/SQLite. Unversioned shape/unknown metadata/bank ≠ session preserved. Extracted baseline six assertion failures; final actual crate 58 passed/1 ignored ×3, 15 tests/12 compiled assertion mutants/offline lib check PASS. Structural ordering and AST-only writer compatibility, not actual resume/QEMU/GUI/package qualification. No race-free FS/trust/atomic storage/independent-review claim; guest/installed/canonical/production untouched. [Контракт](docs/RESUME_RECEIPTS.md), [evidence](../evidence/resume-receipt-guards-2026-12-09/README.md).

## 2026-12-09 · Managed project manifest guards

Existing project.json loader now rejects unsupported schemaVersion and >65536 bytes before managed open log/update writes/delete staging; bounded read observes at most 65537 bytes, open reuses parsed manifest. Format v1/SQLite v2/config.toml unchanged. Baseline six assertion failures; actual-crate final 43 passed/1 ignored ×3, 16 new tests/12 compiled assertion mutants and offline production-lib check PASS. Trusted quiescent local-storage scope, not hostile-FS races/atomicity/backup/package acceptance; independent review unavailable. Installed/guest/canonical/production untouched. [Контракт](docs/PROJECT_MANIFESTS.md), [evidence](../evidence/project-manifest-guards-2026-12-09/README.md).

## 2026-12-09 · RAM-only guest reduced panel effects

Source-only `glass()` opaque override и две reversible UI routes заменили destructive reset effects/material; settings retained/no toggle save/HOME4, default-off/cold-boot reset. Format/57-file build index неизменны. Acceptance-v4 3 × 100000 sanitizer transitions/7 assertion mutants/32 actual QEMU+persistence+reproducibility/две volume modes/по девять enabled style-nav combinations плюс прежние host/input/controls PASS. Earlier oracle failure/timeout evidence retained. Не installed/package/physical/Lite/energy qualification, независимого review нет. [Контракт](../system/virt-armv7/ui/REDUCED_EFFECTS.md), [evidence](../evidence/reduced-panel-effects-2026-12-09/README.md).

## 2026-12-09 · Preview layout importer validation

В source-only Rust host importer HOME2/3/4 исправлены coercive bools, fallback при последней numeric unknown/incomplete записи и metadata-only read limit. Private parser/bounded reader/transaction body выделены для тестов без новой Tauri команды, формата или schema. Baseline 3 assertion failures; final actual-crate 27 passed/1 ignored ×3, 13 import tests/50 000 corpus/run/8 compiled assertion mutants PASS. Installed/package/guest/native/canonical ELF/production неизменны, independent review/GUI/package acceptance отсутствуют. [Контракт](docs/PREVIEW_LAYOUT_IMPORT.md), [evidence](../evidence/preview-import-validation-2026-12-09/README.md).

## 2026-12-09 · Offline source-input inventory

Добавлены developer-only `scripts/offline_input_inventory.py`, 43 isolated tests и [контракт](docs/OFFLINE_INPUT_INVENTORY.md). Существующий literal 57-file build.rs index читается без исполнения; strict path/schema/size/local-pin comparison, unknown generator shape rejected. Final host-v3 repeat/deterministic CLI/8 assertion mutants PASS. Не repository/hardware discovery/signature/licence/compatibility check; Cargo/GUI/runtime/package/installed/production не менялись. Ранние host-v1/v2 test-development failures сохранены, независимого review нет. [Evidence](../evidence/offline-input-inventory-2026-12-09/README.md).

## 2026-12-09 · Existing private task cleanup acceptance

В runtime-source task_launch_step добавлен inactive guard до MMU/timer/User entry. Exact-source host ASan/UBSan/repeat/9 assertion mutants и original-header ARM directed PASS; directed MMU/timer/User entry — mocks. Actual OS 32/32 regression плюс прежний scratch persistence/reproducibility и два source-snapshot cold boot PASS. Не новая процессная модель/независимый audit; Builder/native/package/installed/ярлык/canonical ELF/production не менялись. Mind последний NOT_STARTED. [Evidence](../evidence/task-cleanup-2026-12-09/README.md).

## 2026-12-09 · Existing early-page release wipe, без пакета

Существующий pages_release volatile-обнуляет всю страницу после validation и перед owner=0; boot self-check проверяет нули до reuse. Host-v3 exact pages.c/adapted header ASan/UBSan/corpus/repeat PASS, 7 assertion mutants + 1 SIGBUS/UB mutant; failed v1/v2 сохранены. Original-header ARM/QEMU две identical builds/boots, no-wipe mutation detection и regression 32/32 плюс прежний scratch persistence PASS. Не новый allocator/изоляция/physical erasure/security audit. Builder/package/native sources не менялись; installed/ярлык/canonical ELF/production не заменены. [Evidence](../evidence/early-page-hygiene-2026-12-09/README.md).

## 2026-12-09 · Private supervisor/restart experiment

Host-only trusted serialized policy model: bounded attempts/backoff, startup/health TTL, fresh domains/endpoints, stop/crash/watchdog/remove cleanup и явная recovery без replay. Final run-v2 ASan/UBSan/oracle/repeat/8 targeted mutants и ARMv7 compile-only PASS. Не запускает службы, не встроен в Builder/runtime; пакет/installed/ярлык/canonical ELF/production неизменны. Не security review/public ABI/полная процессная модель. [Evidence](../evidence/supervisor-lifecycle-2026-12-09/README.md).

## 2026-12-09 · Private IPC lifecycle experiment

Отдельная bounded copy request/reply модель: host ASan/UBSan/oracle/repeat, 8/8 mutations и два холодных запуска directed suite в отдельном ARMv7/QEMU ELF PASS. Не kernel IPC, public ABI или security enforcement; в Builder/runtime не интегрирована, пакет не пересобран. First guest link failure сохранена. Installed/ярлык/canonical ELF/production не заменены; Mind последний NOT_STARTED. [Evidence](../evidence/ipc-lifecycle-2026-12-09/README.md).

## 2026-12-09 · Host-only authority experiment и уточнение Mind

Отдельная модель поколений/полномочий/квот/закрытия прошла host ASan/UBSan/oracle/repeat, targeted mutations и ARMv7 compile-only; в Builder и ОС не интегрирована, пакет не пересобран. Production/installed/ярлык/canonical ELF не заменены. По просьбе пользователя Mind — последняя очередь, имя/фраза вызова меняются пользователем; NOT_STARTED. [Evidence](../evidence/authority-model-2026-12-09/README.md).

## 2026-12-09 · Private profile restore rehearsal

Offline full-profile copy backup→restore: 56 hashes и SQLite schema/7 tables/33 rows/integrity_check PASS на analysis clones. Production/frozen SQLite не открывались, installed package/ярлык не заменены. Старый GUI не запущен: постоянная sandboxed GUI isolation не доказана; не full rollback/live backup. Own тестовые Preview/QEMU закрыты. [Evidence](../evidence/profile-restore-2026-12-09/README.md).

## 2026-12-09 · Native Preview keyboard, исходники без установки

- Общий bridge физических macOS позиций → QEMU: 67 mappings, down/up, separate Shift/Ctrl/Option, Caps и guest EN/RU. Command остаётся host-local; held keys освобождаются при focus/modal/close/cleanup. Autorepeat подавлен, не синтезируется повторным down/up.
- Warnings-as-errors/native handler tests и actual QEMU runtime/organizer/groups с диском и organizer/groups без диска 5/5 PASS. Synthetic NSEvents — не физический ввод/AppKit routing qualification.
- Disposable guest Home/часы визуально наблюдались; diagnostic программный A достигает AppKit/QMP, mouse delivery не установлена. Реальные оконные text/EN-RU/organizer/groups/Command/focus и прежний packaged Preview NOT VERIFIED. Installed/as-built/production/canonical ELF не заменены. [Evidence/границы](../evidence/preview-keyboard-2026-12-09/README.md).

Ниже — предыдущие этапы.

## 2026-12-09 · Отдельный Preview 20261209, без установки

- Новый app ID/profile включает 57 input/organizer/groups sources; product version остаётся 0.3.2, предыдущий Preview/installed Builder не заменены.
- SQLite отвергает неизвестные schema versions до WAL/DDL; schema и user_version обновляются транзакционно. Frontend/Rust 14 + real_projects, synthetic migrations, private v2 row-preservation/previous-storage reopen, embedded/portable/packaged CLI PASS.
- Builder GUI и guest serial/frame-ready подтверждены; настоящий guest window visual/input NOT VERIFIED (`cgWindowNotFound`). Общий physical text/modifier bridge macOS Preview ещё не реализован/не квалифицирован; RAM-only возможности не означают сохранение или доставку сигналов.
- As-built сохранён с signature verification failure; ad-hoc подписана только отдельная локальная тестовая копия. Не release/notarization/security audit. [Полные ограничения и восстановление](../evidence/builder-preview-2026-12-09/README.md).

## 2026-12-08 · Исходники controls/navigation, без нового установленного пакета

- Bundled собственная ОС: основной вход системных функций шторки, отдельные прежние app shortcuts, явный выбор жестов/кнопок, подпись «Домой». HOME4/MEILUI01 совместимы, группы переключателей ещё не реализованы.
- `image.py` обновляет оба pixel oracle Builder для нового кнопочного низа, сохраняя жестовой oracle. Итоговый real_projects 1/1; предыдущие ошибки сохранены как диагностика, не PASS.
- PASS: Rust 9 passed/1 ignored плюс отдельный real_projects, frontend, embedded compile/boot, portable workflow; базовый ELF прошёл 17 gates, 32/32 QEMU плюс persistence и post-publication recheck. [Evidence](../evidence/controls-navigation-2026-12-08/README.md).
- Установленный Builder 0.3.2, ярлык, пользовательские проекты/SQLite/диски не заменены; отдельный пакет ещё требуется. Это не новый installed release и не квалификация Android/Windows/Linux/физических устройств.

## 2026-12-05 · MEILIS OS 0.3.2

В судоку 88 разных задач с единственным решением и тремя уровнями заполнения. Раскладки первых 12 сохранены. Список разделён на страницы по 12 задач. Выбор 88-го уровня и восстановление последней страницы после перезапуска проверены в QEMU. Сокобан сохранил 12 уровней. Ярлык открывает новый демонстрационный проект «MEILIS · Судоку 88». Предыдущие проекты и диски сохранены. Android-вариант не проверялся в этом выпуске.


## 2026-12-05 · MEILIS OS и конструктор 0.3.1

Установлен конструктор 0.3.1 и добавлен проект «MEILIS · Игры». В собственном ядре ARMv7 появились соперники из классических шахмат и русских шашек RealDreamV2, а также сокобан и судоку. Для запуска нужен только ярлык «Запустить MEILIS OS». Доступны лёгкий и сильный бот, игра вдвоём, выбор стороны, подсказки, отмена хода и поддавки. Все четыре игры можно убрать и вернуть в Магазине. Для старого проекта надо повторить сборку, чтобы включить новые версии программ.

Проверены 6 338 позиций по рабочему движку RealDreamV2, обе сложности в QEMU, первый ход компьютера за белых и отмена. Проверены 12 решений сокобана и единственность решения каждой из 12 задач судоку. Перезапуск с тем же файлом настроек восстановил выбор бота, стороны и текущие головоломки. Состояние самой партии в шахматы или шашки сохраняется только в памяти до её закрытия. Сетевой режим, 3D, магические шахматы и игровые награды Real Dreams не перенесены.

Повторно пройдены 32/32 QEMU, проверка сохранения, 13/13 сценариев MEILFS01 на временном томе, 9/9 Rust, тесты редактора, MEILUI01 и архива. Основной результат — собственная ОС в виртуальном телефоне. Прошивка физического смартфона, аппаратные звонки, полноценная защита, сторонние APK и iOS в ней пока недоступны. Ограничения версии 0.3.0 сохранены, кроме отдельно проверенных изменений игр.


[Протоколы и снимки](../evidence/phone-builder-0.3.1).

Ниже сохранены сведения предыдущих этапов.

## 2026-12-05 · MEILIS OS и конструктор 0.3.0

MEILIS OS остаётся самостоятельной системой. Главная кнопка конструктора собирает ядро, встроенные программы и экран проекта, проверяет их и открывает в QEMU без Android или Linux. На Mac установлена версия 0.3.0 с проектом «MEILIS · Линии». Ярлыки «Запустить MEILIS OS» и «Открыть конструктор» есть в корне MEILIS и родительской папке. Первый продолжает последнюю успешную сборку и её виртуальный диск. Конструктор начинает новую сборку из редактора. Значок взят из оригинала владельца OeDVE1bywXs.jpg. Чёрный вариант основной, белый включается в боковой панели.

Добавлены контурные значки, смена темы по времени, обои, группировка перетаскиванием, настраиваемые сетка, навигация, шторка и уведомления. Собственная ОС сохраняет настройки при перезапуске. Раздел защиты проверяет встроенные файлы и блокирует запуск выбранных тестовых программ. Рабочий MEILFS01 доступен только для чтения. Запись настроек ведётся на отдельном диске MEILUI01. Есть часы, одно напоминание, будильник, секундомер, калькулятор, набор номера и черновик СМС. В 0.3.0 шахматы и шашки пока только для двух игроков.

Прошли 32/32 QEMU с отдельной проверкой сохранения, 13/13 гостевых транзакций, 9/9 Rust, проверки интерфейса и восстановления настроек. Ярлык вернул открытое окно и повторно загрузил ОС с того же диска. Внешний архив загрузился на Mac. Размер окна 420 × 732 пункта.

Подтверждённых моделей смартфонов для собственной ОС нет. Сборка Android — отдельная необязательная демонстрация интерфейса. Приложения Android и iOS в MEILIS пока не запускаются. Локальная модель Apple на этом Mac сообщила modelNotReady. Архитектурные решения A-03, A-04, A-05 и статус V4 сохранены. Квалификация Lite не проводилась.


[Протоколы и снимки](../evidence/phone-builder-0.3).

Ниже сохранены сведения предыдущих этапов.

## 2026-12-05 · MEILIS OS Builder 0.2.0 и виртуальный телефон

Конструктор открывает экран выбранного проекта. Проверены русская чёрно-белая база, перемещение значков по сетке с нижней панелью, свои цвета и PNG/JPEG, генерация значка из букв, две папки, локальный магазин, ползунки прозрачности и размытия. Настройки и Магазин обязательны. Экран хранится по ID проекта в SQLite и входит в ARMv7 ELF. Установлена версия для Apple Silicon с оконным предпросмотром 420 × 732 пункта macOS. Добавлен проект «MEILIS · Простой».

Проверки дали 32/32 QEMU с отдельным тестом сохранения данных, 13/13 сценариев гостевой записи на временном томе, 9/9 тестов Rust, 12/12 запусков под нагрузкой. Через WebKit в тестовой копии проверены два проекта, перемещение мышью, папки, ползунки, цветовой круг, замена PNG, сборка и возврат правок. Установленный пакет отдельно собрал базу и запустил пример.

Рабочий том по-прежнему доступен только для чтения. Удаление приложения отключает его в мобильной оболочке, копия для восстановления остаётся во встроенном каталоге. Правки в эмуляторе требуют явного переноса и повторной сборки. Сетевого магазина, звонков, автономного сохранения на телефоне и установщика для физического устройства нет. Прежние архитектурные решения, открытые пункты V4 и требования квалификации Lite сохранены.

[Протоколы и снимки](../evidence/phone-builder-0.2).

Ниже сохранены сведения предыдущих этапов.

## 0.1.1 — настольный и портретный режимы

- Оба режима запускают один проверенный ARMv7-образ. В госте работают сглаженная оболочка, Apps, Files и System, клавиатура и абсолютный указатель.
- Сборка включает 32 проверки QEMU. Настольный и портретный запуск ведут отдельные журналы.

## ARMv7/QEMU — локальная установка

- Добавлены проверка окружения, сборка и проверка образа ARMv7, установка в данных приложения и запуск из «Сборочного центра» и «Установщика».
- Активный ELF защищён проверкой SHA-256. Ошибки новой сборки сохраняют прежний активный образ.

## 0.1.0 — Phase 1

- Добавлена Tauri 2 desktop-оболочка на React и TypeScript.
- Добавлены локальная SQLite-база, настройки и журнал операций.
- Добавлены управляемые локальные проекты со стартовыми `project.json` и `config.toml`.
- Реализованы создание, просмотр/открытие, редактирование и удаление с подтверждением.
- Добавлен выбор категории Desktop OS / Mobile OS / Custom OS.
- Добавлены русский язык по умолчанию, переключение локали и fallback на русский.
- Интерфейс и нативное меню используют JSON-пакеты локализации; неизвестный/неполный пакет переключается на русский.
- Не реализованные модули явно помечены; сборка ОС, поиск устройств, плагины, репозитории и installer отключены.

### 2026-12-05 · Закрытие и повторное открытие окна

При выходе из короткой команды запуска окно закрывалось и оставляло QEMU в фоне. Предпросмотр теперь получает отдельную сессию и обрабатывает SIGTERM. После выхода команды измерено видимое окно 420 × 732. В отдельном тесте закрытие окна завершило его QEMU. Образ гостя не изменился. Окончательный пакет собран и установлен после 9/9 тестов Rust, проверки нативного окна, подписи и повторной загрузки базы. В evidence/phone-builder-0.2 сохранены demo-bounds.log, native-final.log, bundle-final.log и installed.sha256.
