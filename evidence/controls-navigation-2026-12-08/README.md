# MEILIS · системная шторка и навигация · 2026-12-08

## Подтверждённый результат

**PASS в ограниченном виртуальном профиле ARMv7/QEMU, не полная готовность ОС.** MEILIS остаётся самостоятельной ОС; Apple/Android — компоновки, не замена ядра.

После 17 итоговых gates локально опубликован `system/virt-armv7/build/meilis.elf`:

`944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`

[Publication](publication.json), [успешный вывод](publication.log), [backup четырёх прежних артефактов](previous-published/). ELF заменён последним через `image.publish()`. Повтор **на опубликованных байтах** console/storage/namespace/screen/input/launcher/portrait — PASS: [отдельная запись](post-publication.json), [лог](post-publication.log). Поле PENDING в неизменяемом publication.json описывает состояние в момент замены; окончательный исход хранится отдельно и привязан SHA-256 к publication.json.

Установленный Builder 0.3.2 и привычный ярлык не заменены. Пользовательские проекты, SQLite и существующие диски не мигрировали; тесты использовали частные временные тома. Полного побайтового user-data audit не было. Сеть QEMU выключена, физические устройства/RF/загрузчик хоста не использовались. Внешней публикации/commit/push нет.

## Реализовано

- `ui/settings.h`: section 2 «Шторка и функции» — основной маршрут к системным действиям. Прежние app shortcuts перенесены в отдельную необязательную section 14, сохранённые значения не удалены. Редактор позволяет скрывать/возвращать/переставлять плитки; группы/папки системных элементов **ещё не реализованы**.
- `system_tile_action()` отклоняет ID 0/>8. Wi-Fi/Bluetooth выбирают конкретную ADAPT_WIFI/ADAPT_BLUETOOTH и section 13; отсутствие радио не превращается в on/off или успешный запрос. Тема и локальные уведомления действительно переключаются.
- Section 15: явный выбор «Жесты / Кнопки: Назад слева / Кнопки: Назад справа» вместо циклического переключения. Nav=0/1/2, HOME4 и MEILUI01 не менялись. Нижняя кнопка `phone.h` — «Домой»; «Закрыть» не выдано за ещё не реализованные «Недавние».
- `panels.h`: пустой app shortcut открывает отдельные настройки ярлыков, не основной раздел системных функций.
- `ui/test_controls.py`: legacy→new на disposable MEILUI01 с проверкой неизменности тома при boot; все три стиля, no-write routes, hide/restore/drag, локальные toggles, unavailable radio details, CRC/cold boot; девять style/nav сочетаний, Back/Home, RAM-состояние SMS при Home и очистка при Close.
- `ui/test_controls_actions.py`: выполняет извлечённое фактическое тело действия плиток под ASan/UBSan, не только отдельную модель. Проверяет invalid IDs, theme/capability routes и все 16384 пары notification flags.
- `ui/test_communications.py` согласован с новыми маршрутами. В `image.py:check_project()` оба старых pixel oracle заменены `navigation_visible()`: кнопочная подпись ищется в ограниченной области, жестовая полоска проверяется прежним пикселем.

## Итоговые gates

| Проверка | Результат | Доказательство |
|---|---|---|
| Четыре host suite Clang ASan/UBSan | PASS | [host.log](host.log) |
| Actual tile action, 16384 пары flags | PASS ASan/UBSan | [actions.log](actions.log) |
| Canonical build и QEMU | 32/32 + persistence, две чистые совпадающие сборки | [regression.log](regression.log) |
| Canonical recheck до публикации | PASS | [recheck.log](recheck.log) |
| Legacy settings → new, 3 стиля × 3 nav | PASS | [controls-final.log](controls-final.log) |
| Phone/SMS/settings с диском | PASS, три стиля | [communications.log](communications.log) |
| Без диска, RAM fallback | PASS, три стиля | [ram.log](ram.log) |
| MEILUI01 | PASS, 14 групп | [volume.log](volume.log) |
| Приложения/действия/офлайн-магазин | PASS removal/restore | [apps.log](apps.log) |
| Игры guest | PASS | [games.log](games.log) |
| Builder bundled-source isolation | PASS compile/ELF/boot | [embedded.log](embedded.log) |
| Portable/discovery/install guards | PASS на частных данных | [workflow.log](workflow.log) |
| Builder Rust | 9 passed; 1 ignored | [builder-rust.log](builder-rust.log) |
| Ignored real_projects отдельно | 1 passed; 0 failed | [real-projects-final.log](real-projects-final.log) |
| Ранний desktop Rust | 7 passed | [desktop-rust.log](desktop-rust.log) |
| Frontend TypeScript/Vite | PASS | [frontend.log](frontend.log) |
| Python syntax без pyc, до публикации | PASS, 25 файлов | [python-syntax-final.log](python-syntax-final.log) |
| Повтор опубликованных байтов | PASS отдельно после 17 gates | [post-publication.json](post-publication.json) |

Canonical staging — [regression/](regression/), all-apps staging — [fixture/](fixture/). Они не взаимозаменяемы: fixture имеет отдельную раскладку и MEILUI01 tag; canonical `ui/layout.h` не изменён. Fixture ELF SHA-256: `d864519b0f596830bcd3c7b34b9bc16786b69671eab956a5a426374b28bcc8ea`.

Сводные окончательные кадры [controls-contact.png](controls-contact.png) и [communications-contact.png](communications-contact.png) открыты и визуально просмотрены основным агентом; полные кадры — [controls-final/](controls-final/), [communications/](communications/), [ram/](ram/). Это не независимый review и не аппаратная квалификация.

## Сохранённая диагностика

Ранние `controls.log`, `controls-retry1.log`, `controls-retry2.log` — не финальный PASS; итог находится только в controls-final.log. `real-projects.log`/`real-projects-retry.log` и папки real-projects-first/second сохранены: два устаревших pixel oracle ожидали жестовую полоску в кнопочном режиме nav=1, grid=[40,40]. Исправлены оба места в check_project(), а не production UI ради прежних ожиданий. Третий integration run прошёл (27.83 s).

Первый publisher остановился **до backup/замены**: baseline содержал ELF, но не companion hashes. [publication-guard-first.log](publication-guard-first.log) сохранён. Guard исправлен: companion hashes берутся из предыдущего publication.json, а ELF дополнительно связывается с исходным baseline; успешный запуск — publication.log. Одноразовый publisher повторно не запускать.

Независимый subagent-review не состоялся: lookup с недействительным sessionID завершался до запуска агента. Никакой независимый аудит или его PASS не заявляется.

## Manifests и решения

- [baseline.json](baseline.json) — 126 исходных hashes; [before/](before/) — исходники до изменений. До публикации были ровно пять ожидаемых baseline delta: image.py, settings.h, panels.h, phone.h, test_communications.py. Два новых теста учитываются frozen manifest.
- [source-final.json](source-final.json) — 131 hash на момент публикации, не переписывается. Единственная последующая разница внутри этого набора — документация `system/virt-armv7/README.md`, отдельно в [documentation-delta.json](documentation-delta.json). Исполняемый код release не менялся после gates.
- [evidence-manifest.json](evidence-manifest.json) — hashes/размеры сохранённых evidence, включая неудачные попытки и backup; не включает себя и final-audit.log. [documentation-final.json](documentation-final.json) фиксирует обновлённые управляющие документы и журналы.
- [audit_release.py](audit_release.py), [final-audit.log](final-audit.log) — внутренняя сверка источников, артефактов, gates, post-check, документации, локальных ссылок и evidence hashes, не независимый аудит.
- Decisions SHA-256 `c7455c61e51c355c59d723e04af31c6cc8c0bac4f0527eeaa05b159bf5ab0b0e`; canonical layout `320b6dee61aaaaea1ab1733eb610ea25f0a39e5372811571060dda7dee1a0f36`. A-03/A-04/D-01…D-12 сохранены; D-02 deferred, V4 PROPOSED, T-P-08 BLOCKED/NOT TESTED, Lite не квалифицирован.

## Безопасное воспроизведение

Из корня MEILIS, новые частные output-папки; не использовать пользовательские тома/проекты:

```bash
python3 evidence/settings-readiness-2026-12-07/test_host.py
python3 system/virt-armv7/ui/test_controls_actions.py
python3 system/virt-armv7/image.py test --out /path/to/new-private-regression
python3 system/virt-armv7/ui/test_controls.py evidence/controls-navigation-2026-12-08/fixture/meilis.elf evidence/controls-navigation-2026-12-08/fixture/config.json --legacy-elf evidence/settings-readiness-2026-12-07/device-final/meilis.elf --capture-dir /path/to/new-private-captures
python3 OS-BUILDER/tests/test_embedded_sources.py --out /path/to/new-private-embedded
python3 OS-BUILDER/tests/check_virtual_workflow.py evidence/controls-navigation-2026-12-08/fixture
"$HOME/.cargo/bin/cargo" test --offline --manifest-path OS-BUILDER/src-tauri/Cargo.toml
"$HOME/.cargo/bin/cargo" test --offline --manifest-path OS-BUILDER/src-tauri/Cargo.toml real_projects -- --ignored --nocapture
python3 evidence/controls-navigation-2026-12-08/audit_release.py
```

Frontend из OS-BUILDER: `PATH=/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin npm run build`. Python syntax gate до публикации не включал добавленные позже recheck/audit scripts; они отдельно компилируются итоговой сверкой. `publish_controls.py` и `recheck_published.py` — одноразовые записи этого release, их **не запускать повторно**. Проверка `audit_release.py` без `--freeze` только читает файлы. Строки `no ELF published` в тестовых логах описывают собственный no-publish тест, а не отменяют отдельную успешную локальную публикацию.

## Что остаётся

U-02 закрыт лишь в проверенном виртуальном объёме. U-04 группы, U-06 общий QWERTY/ЙЦУКЕН-ввод, U-09 новая bounded-модель органайзера и U-01 отдельный пакет Builder **ещё не выполнены**. Следующий кодовый этап — общий ввод/изолированный органайзер; пакет Builder проверяется отдельно до замены установки.

MEILUI01 не общее хранилище органайзера; рабочий MEILFS01 read-only, mount/API/authority/полные процессы/permissions и службы не завершены. Второй FLUSH EIO не гарантирует откат/физическую долговечность. Нынешнее Close очищает сессию встроенного UI, это не доказательство полной процессной модели. Не заявлены защищённый password manager, production Security или реализованный Mind/ИИ.

Физический boot/recovery, exact reference device, modem/SIM/RF/реальные звонки/SMS и универсальные драйверы не квалифицированы. Android companion в этом этапе не пересобирался/не запускался; Windows/Linux portable runtime не проверен. Любые физические/RF действия, внешняя публикация и риск пользовательским данным требуют отдельного разрешения.
