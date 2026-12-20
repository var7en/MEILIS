# U-01 · Builder Preview 20261209

## Результат и границы

**Частичный U-01; направление IN_PROGRESS.** Отдельный `MEILIS OS Builder Preview 20261209`, app ID `org.meilis.osbuilder.preview20261209`, version 0.3.2 включает 57 embedded inputs общего ввода, RAM-only органайзера и групп. Installed Builder/ярлык, Preview 20261208, production и canonical ELF/layout не заменялись. Это локальная тестовая сборка, не новый установленный release.

- Frontend PASS; Rust **14 passed / 0 failed / 1 ignored**, отдельно real_projects 1/1 PASS.
- SQLite отклоняет `user_version` вне 0…2 до WAL/DDL. Схема и `user_version=2` обновляются одной транзакцией. Synthetic v0/v1/v2 preservation/idempotence, rollback и future-v3 byte/no-sidecar tests PASS. Fixtures синтетические; не универсальная проверка повреждённых/чужих схем, concurrency или power-cut durability. WAL mode на поддержанной версии настраивается до schema transaction; rollback schema не означает побайтовый откат journal mode.
- Embedded 57-input closure/compile/ELF/console boot PASS; ELF SHA-256 `6b03548e7715e443e226805f8ad4b89ec43e98b7ddb3abd6e8ef678135385970`. Это boot без screen config, не guest visual qualification.
- Portable workflow PASS на frozen U-04 fixture: corruption/symlink/malformed marker rejection, archive/permissions/headless boot, spaces+comma path, digest/disk fail-closed.
- Actual packaged `--prepare-virtual`/`--check-virtual`, namespace и serial boot PASS в private HOME.

## Пакет и подпись

- As-built: `builder-target/release/bundle/macos/MEILIS OS Builder Preview 20261209.app`. Сохранён неизменным; codesign verify exit 1 (`code has no resources but signature indicates they must be present`) — [исходный лог](as-built-signature.log).
- Отдельная ad-hoc тестовая копия: `MEILIS OS Builder Preview 20261209.app`. Локальная signature integrity PASS; не notarization, не подтверждение издателя/происхождения и не рекомендация обходить защиту macOS.
- Binary SHA-256 тестовой копии `54eb6197237c14389e273f702f49555d67cef7f596bfb8a4143c0d6736c629c3`; [package result](package-result.json) содержит 57 source hashes и inventory.

## Миграция и сохранность

`copy_for_migration.py` изготовил private byte copies 56 observed production files (4055414 bytes), без открытия оригинальной SQLite. При изготовлении WAL/symlinks не наблюдались; это не live-backup contract и не атомарный полный user-data audit.

- Current AppState открывает/переоткрывает private observed v2, сохраняет 7 таблиц/33 строки, `integrity_check=ok`.
- Previous storage code открывает возвращённую private **базу** с теми же строками. Старый GUI-пакет, полный возврат профиля/проектов/дисков и installer rollback **не проверены**.
- После harness: production — те же 56 regular paths/hashes; `original` — все 56 baseline hashes intact, **плюс** `metadata.sqlite3-shm` 32768 bytes и пустой `-wal`, появившиеся при SQLite read-only open private reference. Read-only connection не является гарантией отсутствия sidecars в writable directory.
- `new-version` — те же 56 paths, все 55 non-database files проектов/дисков intact. Байты SQLite изменились; semantic rows/integrity проверены harness. Sidecars/failed attempt не удалялись. [Post-check](post-migration-copy-result.json), [первый FAIL и диагноз](post-migration-first-attempt.log).

## GUI: не засчитывать guest visual

Отдельный Builder 0.3.2 наблюдался через AX/screenshot; в draft добавлен Calendar пятым, выбран Lines. Кнопка запуска сообщила об отдельном окне; actual QEMU process, `MEILIS VIRTUAL BOOT OK` и native `MEILIS FRAME 420x732` наблюдались. Копии launch/build/serial/process logs — [gui-observation](gui-observation/result.json).

**Настоящее guest window visual и проверка input/organizer/groups в packaged window NOT VERIFIED.** `get_app_state(MEILIS-preview)` вернул `cgWindowNotFound`; PID/path попытки не разрешили приложение. Builder mockup, serial boot и frame-ready не заменяют visual acceptance. Builder screenshots были просмотрены в tool responses, но не архивированы; гостевого снимка нет.

Source inspection обнаружил отдельный остаток: `preview.m` keyDown передаёт лишь qcodes 1…4/Return/arrows; общий physical text/modifier/release/focus bridge macOS ещё не реализован/не квалифицирован. Предыдущий raw-QEMU input PASS не доказывает этот native host path. Исправлять в новом reversible stage и новом артефакте, не менять нынешний as-built.

## Логи и восстановление

- [PLAN](PLAN.md), [checkpoint](checkpoint.json), `baseline.json`, `before/`: состояние до SQLite правок и новых записей. Не backup всей машины.
- `rust-tests.log` сохраняет первый cargo exit 127; успешный retry — `rust-tests-v2.log`, отдельный `real-projects.log`. `frontend-check.log`, `embedded.log`, `portable-workflow.log`, `builder-build.log`, `packaged-cli-result.json`, `migration-check.log` — отдельные области результата.
- `final-verification.json` и `roundtrip-verification.json` закрепляют allowed source edits, protected/frozen/observed hashes, package/source inventories и ограниченные результаты; generated Cargo target caches не входят в durable evidence inventory. Manifest PASS означает только эти проверки, не завершение U-01.
- [HANDOFF](HANDOFF.md): продолжение и точечное восстановление. Не повторять одноразовые scripts поверх outputs; failed attempts сохранять. Frozen preceding stage: [U-04](../tile-groups-2026-12-09/HANDOFF.md).

Независимого review нет: child session attempts завершились до старта. Self-tests не enforcement/audit. No commit/push/publication/install/ADB/hardware/RF. U-01/U-04/U-06/U-09 IN_PROGRESS; весь U-01…U-46 не завершён. Organizer/group persistence, scheduler/delivery/sound, полноценные процессы/IPC/authority, production Security/password manager/Mind, exact hardware/boot/recovery/modem/RF и Android/Windows/Linux runtime не квалифицированы. MEILFS01 read-only, storage/authority/hardware gates, A-03/A-04/D-01…D-12, D-02 deferred/V4 PROPOSED/Lite/T-P-08 ограничения сохранены.
