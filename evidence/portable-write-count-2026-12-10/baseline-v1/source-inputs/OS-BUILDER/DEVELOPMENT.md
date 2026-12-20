# Руководство разработки

## Локальные source-only проверки

- [ELF staging write-count](docs/PROJECT_ELF_STAGING_CLEANUP.md), 2026-12-10:8 reproduced fixture-stream assertion failures/on-disk truncated publications; equal-length count required before replace/portable, OSError/existing pending cleanup otherwise.9 new opt-in tests/120 Python×3/fresh actual crate98 passed1 ignored+offline lib/8 unique Python syntax-compiled assertion-detected mutants PASS. Baseline runner double-counted traceback text; retained raw evidence classified without replay. No field-frequency/ZIP/dishonest-count/source-TOCTOU/crash/hostile-FS/rollback claim or new guest/native/GUI run. [Evidence](../evidence/elf-staging-write-count-2026-12-10/README.md); frozen runners never replayed.

- [Resume database child ownership](docs/RESUME_DATABASE_CHILD.md): five reproduced child-liveness assertions; post-save callback holds direct child through existing AppState/open/lock/UPDATE, best-effort cleanup/original error on failure.10 new Unix exact-body tests, actual crate98 passed1 ignored×3/offline lib/8 unique compiled test-detected mutants PASS; partial mutations-v1 retained, v2 authoritative. Not receipt/SQL/files rollback, crash/descendant/kill-failure or actual start/GUI/device qualification; previous guest32/57 not rerun. [Evidence](../evidence/resume-database-child-2026-12-09/README.md); frozen runners never replayed.

- [Consolidated local regression](../evidence/local-regression-closeout-2026-12-09/README.md): fresh copied111 Python tests×3/native67 strict compile synthetic, full guest32/32 QEMU/private persistence/reproducibility/embedded57 compile-ELF-console boot PASS. Test-only, no runtime/helper/index/schema changes. Previous actual Builder88/1/offline library referenced, not rerun; no physical/AppKit/mouse/GUI/package/device/storage/security or independent-review qualification. [Remaining prerequisites](../evidence/local-regression-closeout-2026-12-09/REMAINING.md). Frozen one-shot runners never replayed.

- [Project ELF staging cleanup](docs/PROJECT_ELF_STAGING_CLEANUP.md): six reproduced baseline assertions; prepare-owned unpublished ELF best-effort cleanup/original error preserved, success releases ownership. Opt-in `tests/test_project_elf_staging.py`14 new +14 previous ZIP tests×3/8 syntax-valid assertion mutants/actual crate88 passed1 ignored + offline lib/embedded57 compile-ELF-boot PASS. Partial mutations-v1 retained, v2 authoritative. No crash recovery/hostile-FS/multi-artifact rollback/installed/GUI/device qualification. [Evidence](../evidence/project-elf-staging-cleanup-2026-12-09/README.md); frozen runners never replayed.

- [Portable archive cleanup](docs/PORTABLE_ARCHIVE_CLEANUP.md): reproduced8 baseline assertions; helper-owned unpublished temporary ZIP cleanup only, original error/old bundle preserved, success releases ownership. Opt-in `tests/test_portable_archive.py`14 tests×3/8 unique assertion mutants; actual copied crate88 passed1 ignored + offline lib/embedded57 compile-ELF-boot PASS. Failed baseline-v1/partial mutation-v1 retained; no installed/production/GUI/package/device qualification, crash recovery or hostile-FS guarantee. [Evidence](../evidence/portable-archive-cleanup-2026-12-09/README.md); never replay frozen runners.

- [Binary packer conformance](docs/BINARY_PACKER_TESTS.md): opt-in `test_binary_packers.py`,24 tests×3/512 MINI+256 MEILFS01 generated fixtures/run/8 unique source assertion mutants. Independent bytes/offset/padding/CRC checks and real private CLI exclusive-output preservation. No defect/production patch/guest/index/runtime wiring; not new QEMU/Builder/package/physical/storage/security acceptance. [Evidence](../evidence/binary-packer-conformance-2026-12-09/README.md); fresh copies, frozen runners never replayed.

- [ELF bounds](docs/ELF_INSPECTION_BOUNDS.md): opt-in `system/virt-armv7/test_image_inspect.py`,16 tests×3/4096 independent ranges/run/8 syntax-valid assertion mutants;22 baseline failures. Header/table/segment file bounds before existing memory checks; not loader/trust/ABI verifier. Fresh copied OS32/32+persistence/reproducibility/Builder57 compile/boot and actual crate88/1/offline check. V1 wrong canonical-equality harness failure retained, v2 before/after guest bytes comparison; canonical unchanged. [Evidence](../evidence/elf-inspection-bounds-2026-12-09/README.md); do not replay frozen runners.

- [Preview child handoff](docs/PREVIEW_CHILD_HANDOFF.md): five baseline child-liveness assertion failures; retain owned direct child until receipt saved, best-effort kill/wait on error. Eight new Unix exact-body adapter tests/private cat backend; actual crate88 passed1 ignored×3 PASS. Not actual start/resume/QEMU/GUI/process-tree supervisor/atomic storage/kill-failure guarantee. [Evidence](../evidence/preview-receipt-child-2026-12-09/README.md); fresh copied inputs/outputs only, no frozen reruns.

- [Project update ordering](docs/PROJECT_UPDATES.md): reject early SQLite transaction/metadata/count/log errors before project files; seven baseline failures,12 new tests/actual crate80 passed1 ignored×3. Static file guards roll back staged SQL, full tree/logical database/other-project preservation. Not atomic SQLite+files/partial-write or COMMIT recovery/hostile-FS/GUI. [Evidence](../evidence/project-update-order-2026-12-09/README.md); fresh copied inputs/outputs only, no frozen reruns.

- [Game lifecycle](../system/virt-armv7/ui/GAME_LIFECYCLE.md): Close/remove target board/history/control zero, Home retention, logical shared-search ownership. Five baseline failures, ASan/UBSan×3/5712 cleanup checks, previous suites/12 mutants/directed ARM×2/fresh actual OS32+Builder57 PASS; four real QMP routes/read-only ELF-address RAM snapshots validate dedicated/shared state and repeat frames. Compiler-eliminated seed_state not individually QMP-observed; initial observer failure retained. Copied fixture/tag only, not physical/package/device/process teardown/all-copy erasure/independent review. Private disk identity through Home/Close only; configuration actions save. [Evidence](../evidence/game-close-cleanup-2026-12-09/README.md). Future checks use fresh copied inputs and explicit new outputs; never replay frozen runners.

- [Real ramfb material-draw follow-up](../evidence/dead-material-render-2026-12-09/README.md) — evidence-only copied synthetic setup/volume tag, no live runtime change; two identical builds/four cold QMP runs, separately implemented status pixel oracle sharing font data, lifecycle/repeated frames/final private disk-byte identity, one compiled wrong-text mutant. Qualifies one light 480x800 QEMU fixture, not full replay/all themes/physical/AppKit/package/device/security/independent review. Never rerun frozen scripts; use fresh copies and outputs.

- [Limited chess material draws](../system/virt-armv7/ui/DEAD_MATERIAL.md) — private sufficient material predicate/draw3, actual bot/controller host tests with platform/drawing stubs and directed ARM; unchanged board/save/build index. Not complete tournament rules, persisted games or physical/package acceptance. Use fresh copied inputs/outputs, never rerun frozen one-shot scripts. [Versioned evidence](../evidence/dead-material-draws-2026-12-09/README.md).

- [Startup logs](docs/STARTUP_LOGS.md) — <=2000000-byte per-file acceptance/<=2000001 observation for polling/exit diagnostics, errors through existing kill/wait; helpers/structural tests, not actual start/GUI/QEMU/runtime cleanup or hostile-FS/disk-quota qualification. [Versioned evidence](../evidence/startup-log-guards-2026-12-09/README.md).

- [Resume receipts](docs/RESUME_RECEIPTS.md) — unversioned last-screen.json bounded reader/required consumed fields before unpack/launch/SQLite; structural ordering and synthetic no-write tests, not actual resume/hostile-FS race/GUI qualification. [Versioned evidence](../evidence/resume-receipt-guards-2026-12-09/README.md).

- [Managed project manifests](docs/PROJECT_MANIFESTS.md) — existing v1/64 KiB bounds before open/update/delete, bounded reader/no-write synthetic tests; not hostile-filesystem races or a new storage schema. [Versioned evidence](../evidence/project-manifest-guards-2026-12-09/README.md).

- [Offline source-input inventory](docs/OFFLINE_INPUT_INVENTORY.md) — opt-in byte inventory существующего списка build.rs, не repository/compatibility verifier.
- [Reduced guest panel effects](../system/virt-armv7/ui/REDUCED_EFFECTS.md) — RAM-only reversible shared rendering override, source-only host/QEMU tests; no format/build-index change or measured resource/physical/package qualification. [Versioned evidence](../evidence/reduced-panel-effects-2026-12-09/README.md).
- [Preview layout import](docs/PREVIEW_LAYOUT_IMPORT.md) — HOME2/3/4, строгие флаги, latest-record/error и bounded log read; host-тесты с in-memory SQLite/private logs, не GUI/package acceptance.

Не запускайте one-shot evidence scripts повторно в зафиксированные каталоги; для новых проверок выбирайте отдельную рабочую копию и output, не production/installed или frozen evidence.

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

## Проверенная среда

На Mac mini: Node 18.15.0/npm 9.5.0, Rust/Cargo 1.99.1, SQLite 3.54.0 и Xcode Command Line Tools. `~/.cargo/bin` не входит в текущий PATH; обёртка `scripts/tauri-cli.mjs` добавляет его только дочернему процессу Tauri, не меняя настройки оболочки.

Зависимости объявлены в `package.json` и `src-tauri/Cargo.toml`. Глобальный Tauri CLI не требуется.

## Команды

```bash
npm install
npm run check
npm run build
npm run tauri:dev
```

Rust-тесты и проверка:

```bash
cd src-tauri
"$HOME/.cargo/bin/cargo" test --locked --offline
"$HOME/.cargo/bin/cargo" check --locked --offline
```

Сборка desktop-пакета:

```bash
cd ..
npm run tauri:build
```

На macOS создаётся `.app`. На других платформах Tauri выбирает доступный формат сборки; Windows/Linux нужно проверить на соответствующих системах. Первый `npm install` и первый запуск Cargo требуют доступа к реестрам для получения зависимостей. Последующие проверки `--offline` работают по lock-файлу и локальному кэшу.

## Добавление backend-команды

1. Добавить типизированную команду в `src-tauri/src/desktop/commands.rs`.
2. Проверять входные данные в Rust; frontend-валидации недостаточно.
3. Бизнес-логику держать в соответствующем модуле, а не в React callback.
4. Зарегистрировать команду в `src-tauri/src/lib.rs`.
5. Добавить типизированную обёртку в `src/api.ts`.
6. Покрыть валидацию, SQLite и границы файловой системы тестами.

## Добавление локализации

1. Создать `locales/<код>.json`, сохранив ключи `locales/ru.json`.
2. Зарегистрировать пакет в `src/i18n.tsx`; использовать собственное имя языка в `language.self`.
3. Запустить `npm run check:locales` — проверка обнаружит отсутствующие, лишние и пустые ключи.
4. При необходимости добавить перевод нативного меню через ключи `nativeMenu.*`.

Русский остаётся fallback-языком. Язык приложения не читается из системной локали и не определяет формат даты.

## Безопасность данных

- Использовать параметры SQLite, не формировать SQL из пользовательских строк.
- Хранить проектные папки внутри управляемого app-data каталога.
- Проверять symlink и принадлежность managed-каталогу до файловых операций.
- Подтверждать удаление и в интерфейсе, и в backend-команде.
- Не добавлять операции с дисками, разделами, загрузчиком или прошивкой в Phase 1.
- Не исполнять содержимое project manifest.

## Диагностика

- Если оболочка не находит Cargo, Tauri wrapper уже добавляет `~/.cargo/bin` для своего процесса. Для ручной проверки используйте полный путь.
- Если Vite сообщает, что порт занят, остановите только свой dev-сервер; порт 1420 намеренно strict.
- Если Tauri не проходит системную подготовку на macOS, проверьте `xcode-select -p`.
- Компонент `rustfmt` в установленном Rust toolchain отсутствует; он необязателен для сборки и не устанавливался.
