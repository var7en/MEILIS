# Backlog development · 2026-12-08

## Результат и границы

**Весь U-01…U-46 не завершён.** Этот этап переводит U-01/U-06/U-09 в IN_PROGRESS: проверенные private модели и отдельный Preview пакет, не новый интегрированный органайзер и не установка рабочего Builder. Базовый ELF остаётся `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`. Предыдущий [controls release](../controls-navigation-2026-12-08/README.md) frozen; его manifests не обновляются под новые изменения.

Исходный scope: [PLAN.md](PLAN.md), [baseline.json](baseline.json), `before/`. Модели и тесты: [experiments/organizer](../../system/virt-armv7/experiments/organizer/README.md).

## Матрица доказательств

| Проверка | Фактический результат | Доказательство / ограничение |
|---|---|---|
| Private input/organizer host suite | PASS дважды | [models-first.log](models-first.log), [models-repeat.log](models-repeat.log); Clang ASan/UBSan, 115805 UTF-8 oracle records, 30000 Python differential edits, 100000 input transitions, 50000 organizer transitions, 49673 Python datetime dates |
| ARMv7 моделей | Compile PASS | Freestanding A32 object, не link/boot/UI integration; same logs |
| Builder Rust | 11 passed, 0 failed, 1 ignored | [builder-rust.log](builder-rust.log); две новые namespace regression checks |
| real_projects | 1 passed, 0 failed | [real-projects.log](real-projects.log); synthetic projects/in-memory SQLite, не production DB |
| Bundled guest | 49 inputs closure/compile/console boot PASS | [embedded.log](embedded.log); ELF воспроизвёл canonical digest |
| Portable workflow | PASS на controls project fixture | [portable-workflow-final.log](portable-workflow-final.log); corruption/symlink/marker/disk guards и headless boot, не physical deployment |
| Preview build | Два release build завершены успешно | [builder-build.log](builder-build.log), [builder-build-final.log](builder-build-final.log); первый пакет `builder-first.app/`, окончательный as-built `builder-target/release/bundle/macos/` |
| Preview package integrity | Локальная ad-hoc копия PASS | [preview-local-signing.log](preview-local-signing.log), [builder-signature.txt](builder-signature.txt); не notarization/доверие издателю |
| Packaged CLI | prepare/check/actual guest boot PASS | [preview-verification-tools.log](preview-verification-tools.log), [builder-preview-result.json](builder-preview-result.json), prepare/check stdout/stderr; отдельный private HOME |
| GUI Preview | Один synthetic project создан, guest serial boot PASS | [gui-verification/result.json](gui-verification/result.json), project.json, SQLite read-only inventory, build/launch/serial log snapshots в `gui-verification/`; окно Builder просмотрено в Computer Use |
| Отдельное guest window | **NOT VERIFIED визуально** | Computer Use lookup `MEILIS-preview` вернул `cgWindowNotFound`; live processes/serial и frame log не заменяют визуальную проверку |
| Production observed baseline | 56/56 неизменны, новых файлов нет | [production-observed-hashes.json](production-observed-hashes.json), [gui-verification/result.json](gui-verification/result.json); после CLI, затем после GUI; не полный user-data audit |
| Независимый review | **НЕ СОСТОЯЛСЯ** | Вызовы агента завершились lookup error до его старта; self-tests не названы независимым аудитом |

## Что изменено

### U-06 — частный ввод

`text_input.h`, `text_keyboard.h` и тесты: bounded strict UTF-8, focus/generation, selection/cursor/delete, failure without mutation, alias rejection, secret copy restriction/wipe, QWERTY/ЙЦУКЕН evdev mapping. Caller-owned valid buffers, code points не graphemes; фильтрация ASCII controls не полная Unicode security policy. Tokens scoped to instance, не authority. Экранная клавиатура, virtio dispatch, общий renderer и все текстовые экраны пока не подключены.

### U-09 — частный органайзер

`organizer.h`: RAM-only 32 записи (note/task по 16, event/alarm по 8), title64/body256 bytes, IDs/revisions, CRUD и UTC 1970…2105. `org_due()` возвращает полный count и пишет до capacity, не доставляет/не подтверждает/не подавляет повтор. Host store 11528 bytes — не бюджет всего приложения/target ABI. Нет persistence, экранов, службы времени, permissions или шифрования. Данные не добавлены в MEILUI01.

### U-01 — отдельный Builder

Preview 0.3.2 / identifier `org.meilis.osbuilder.preview20261208`. В `src-tauri/src/lib.rs` CLI получает compiled bundle identifier; `builders/virtual_machine.rs` выбирает namespace и валидирует его, production identifier сохраняет прежний путь. Это устраняет обход изоляции Preview через прежний hardcoded CLI path. Installed Builder и ярлык не заменены.

Проверяемая копия: `MEILIS OS Builder Preview.app/` в этом каталоге. Binary SHA-256 `6bc92b9c384028c4eff3ef662067c53e91c1035972e55b732705d209b2ae7015`; package details: [builder-as-built-manifest.json](builder-as-built-manifest.json), [builder-first-manifest.json](builder-first-manifest.json). Эти manifests относятся к соответствующим as-built/первым байтам; отдельная ad-hoc копия учитывается новым stage manifest.

GUI profile: `~/Library/Application Support/org.meilis.osbuilder.preview20261208/`; проект `Preview isolated verification 2026-12-08`, ID 1. GUI guest ELF `4dde2be320f56380fd2fa0b532e6bb3f1be7646e6880d49eb02e549acacf08ef`; launch frame 420×732, serial `MEILIS VIRTUAL BOOT OK`. Это project ELF, не замена canonical base.

## Неудачные попытки сохранены

- As-built подпись: `code has no resources but signature indicates they must be present`, [preview-verification.log](preview-verification.log). Отдельная копия ad-hoc подписана, as-built не переписан для сокрытия ошибки.
- Private HOME без полного Rust discovery: [preview-verification-final.log](preview-verification-final.log). Успешный tools-HOME использует symlink к локальному compiler, [preview-verification-tools.log](preview-verification-tools.log). Новых toolchain downloads нет.
- Portable тест сначала получил embedded fixture без нужного MEILUI01 project marker: [portable-workflow.log](portable-workflow.log); retry использовал controls `fixture/`, не изменял тест ради PASS.
- `verify_preview.py` и `verify_gui.py` одноразовые: выходные каталоги создаются с `exist_ok=False`; повтор поверх имеющихся данных намеренно не перезаписывает evidence. Создавать новый evidence destination для нового прогона.

## Сохранённые ограничения и следующий шаг

A-03/A-04/D-01…D-12 и canonical layout неизменны; D-02 deferred, V4 PROPOSED, T-P-08 BLOCKED/NOT TESTED, Lite не квалифицирован. MEILFS01 read-only; storage/API/authority/process/lifecycle/delivery не заменены RAM-моделью. Exact physical profile/boot/restore/modem/SIM/RF и реальные звонки/SMS не квалифицированы. Android и Windows/Linux runtime не проверены этим этапом. Внешняя публикация, прошивка, покупки и замена пользовательских данных не выполнялись.

Следующий безопасный программный объём — runtime focus/render/virtio routing, проверка каждого текстового экрана и UI органайзера; persistence/delivery только после отдельных контрактов. Для обновления установленного Builder остаются проверка миграций на реальных копиях, корректный production package/подпись и штатный ярлык. [Полный backlog](../../UNFINISHED_TASKS.md) сохраняет все 46 ID и их зависимости.
