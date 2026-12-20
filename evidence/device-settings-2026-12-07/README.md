# 2026-12-07 · Настройки устройства, шторка и регрессия приложений

## Итог и область доказательств

PASS в собственной гостевой ОС: QEMU `virt-11.1`, Cortex-A15, ARMv7 A32, freestanding C/ASM, PL011 и приватный handoff. Linux/Android не заменяют гостевое ядро. Постоянные архитектура, ABI, драйверная модель и аппаратная совместимость этим не утверждаются.

Рабочий ELF опубликован локально **после** полной release-серии и заключительного повторного теста. После замены отдельно повторены console/storage/namespace и все режимы display. Источник — только `regression-release`, не старый `regression-final`.

## Реализовано

- Сведения устройства из ядра и virtio-blk; разделы настроек и честные статусы отсутствующих драйверов.
- Три компоновки MEILIS/Apple/Android собственной оболочки, не смена ОС.
- Шесть системных плиток со значками/действиями, редактор места и действия, перестановка drag-swap; пустая плитка отключена.
- Обычное, матовое, влажное и запотевшее стекло, интенсивность 0–100. Гостевые framebuffer-пиксели различают материалы и нулевую интенсивность.
- Controls в Rust/TypeScript Screen, Python/layout, HOME4 и MEILUI01. HOME2/HOME3 импортируются с совместимыми defaults.
- Исправлено перекрытие перехода к системным плиткам последним рядом quick buttons при полном наборе приложений: шаг рядов 56 вместо 62. Постоянный тест сравнивает кадр редактора из двух маршрутов во всех трёх стилях.

## Проверки

| Проверка | Результат | Протокол |
|---|---|---|
| Полная каноническая серия после исправления | 32/32 QEMU плюс persistence; две одинаковые чистые сборки | [regression-release.log](regression-release.log) |
| Заключительный повтор release ELF | console/storage/namespace/all-display PASS | [recheck-release.log](recheck-release.log) |
| Повтор опубликованного ELF | те же проверки PASS | [published-recheck.log](published-recheck.log) |
| MEILUI01 | 14 групп PASS, включая faults/restart, legacy/invalid controls, layouts/materials/tiles | [volume-release.log](volume-release.log) |
| Настройки/Phone/SMS в трёх стилях | PASS, включая контроль перекрытия | [communications-release.log](communications-release.log) |
| Все встроенные приложения, действия, офлайн-магазин: отключение/восстановление | PASS на одноразовом all-apps fixture | [all-apps-release.log](all-apps-release.log) |
| Шахматы, шашки, сокобан, судоку | PASS, ответы/undo/сторона и холодное восстановление | [games-release.log](games-release.log) |
| Rust Builder | 9 passed, 1 ignored; отдельно real_projects 1/1 с нестандартными controls | [rust-final.log](rust-final.log), [builder-controls-projects.log](builder-controls-projects.log) |
| TypeScript/Vite/локали | PASS, 289 ключей | [builder-web-final.log](builder-web-final.log) |
| Реальный WorkspaceCanvas с mock IPC/памятью | PASS: style/material/75/swap/empty no-op/остальные поля неизменны | [result.json](browser-harness/result.json), [снимок](browser-harness/screenshot.jpeg) |
| Гостевые namespace-транзакции, отдельный эксперимент | PASS; рабочий MEILFS01 не становится writable | [namespace.log](namespace.log) |
| Новый Android companion | build/content/apksigner v2/v3 PASS, runtime NOT TESTED | [android-release.log](android-release.log), [verify](android-release-verify.log) |

Номер ограничен 20 символами, SMS — 160 байт UTF-8; проверены удаление/пробел, смена адресата, сохранение в RAM после Home и очистка при явном закрытии. Перезагрузка не сохраняет SMS. Без модема вызов и отправка недоступны, успешная связь не имитируется.

Визуально просмотрены [контактный лист исправления](quick-buttons-release-contact.png), ранний набор гостевых экранов и screenshot Builder. Доказательства последнего communications-прогона — `communications-release-frames/`; все приложения — `all-apps-release-frames/`.

## Артефакты и сохранность

[publication.json](publication.json) содержит предыдущие/новые хеши и проверенные источники. `image.publish()` staging-копировал четыре артефакта и заменил ELF последним. Предыдущие файлы сохранены в `prepublish-build/`. `hello.bin`, `longcalc.bin`, `init.img` побайтно не изменились.

- Канонический и рабочий `meilis.elf`: `7a29216594cfdeb4ce28c50b82ace7c00da3f62bb0d35c444419fee83ae1bd18`.
- Отдельный all-apps/MEILUI01 fixture `device-release/meilis.elf`: `84288ed7183bc5da1245a19dcbba594e11526030697e00fff3f5c8c4c6341551`.
- Android APK: `3739e3fde8cf2ec64b2866682278934c5e59dab4c1f06a1a045db0260859b716`, arm64-v8a и armeabi-v7a, локальная development-подпись, не production identity. Приватный ключ не предназначен для распространения.
- Предыдущий рабочий ELF: `026bc83230a11977a51b2fc36d3432b979ad226973bcbc69e3bcc78ccbce1933`.
- Неизменённый `FOUNDATION/MEILIS_USER_DECISIONS.md`: `c7455c61e51c355c59d723e04af31c6cc8c0bac4f0527eeaa05b159bf5ab0b0e`.

Пользовательские проекты, SQLite, существующие виртуальные диски и установленный Builder не заменялись. Старый ярлык продолжает выбранную раньше сборку проекта; публикация базового ELF его автоматически не переключает. Исходники Builder изменены, установленный пакет ещё требует отдельного обновления. Harness не проверяет пользовательскую SQLite или установленный Builder, preview не пиксельно идентичен гостевому стеклу.

A-03/A-04 и D-01…D-12 сохранены; D-02 — `USER_DECISION — DEFERRED`, V4 — `PROPOSED`. A05-07 не повторён, AI Delegation отдельно не реализован, Lite не квалифицирован.

## Ограничения и зависимости

- Работа независимо от модели устройства **не подтверждена**. Нужны exact device, безопасное восстановление, разрешение на действия, boot и драйверы.
- Реальные звонки/SMS требуют модема/SIM и драйверов собственной ОС. Сотовые вызовы и сообщения не отправлялись, RF/сеть и физические устройства не использовались.
- Android companion — отдельное приложение: `ACTION_DIAL`/`ACTION_SENDTO` передают действие системному обработчику; отсутствие обработчика перехватывается. Новая APK не устанавливалась и не запускалась; проверка подписи не доказывает runtime.
- MEILFS01 read-only. Для рабочей записи открыты mount/API/authority-контракты. MEILUI01 — отдельный диск профиля проекта, а не произвольная запись в пользовательский носитель.
- Второй FLUSH EIO прекращает запись до reboot, но не гарантирует откат. После restart допустим целый новый кандидат, при отсутствующем/оборванном marker — предыдущее поколение. Физическая долговечность не заявляется.

## Повторение из корня MEILIS

Выбирать **новые** выходные каталоги: fixture и screenshots отказываются перезаписывать существующие. QEMU работает только с временными виртуальными дисками.

```bash
python3 system/virt-armv7/image.py test --out evidence/device-settings-retest/regression --scratch /private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode
python3 evidence/device-settings-2026-12-07/recheck.py system/virt-armv7/build
python3 evidence/device-settings-2026-12-07/build_fixture.py evidence/device-settings-retest/device
python3 system/virt-armv7/ui/test_volume.py evidence/device-settings-retest/device/meilis.elf --capture-dir evidence/device-settings-retest/volume-frames
python3 system/virt-armv7/ui/test_communications.py evidence/device-settings-retest/device/meilis.elf evidence/device-settings-retest/device/config.json --capture-dir evidence/device-settings-retest/communications-frames
python3 evidence/device-settings-2026-12-07/recheck_apps.py evidence/device-settings-retest/device evidence/device-settings-retest/apps-frames
python3 system/virt-armv7/ui/test_game_guest.py evidence/device-settings-retest/device/meilis.elf evidence/device-settings-retest/games-frames
```

Канонический default layout не включает все приложения на Home: SMS/игры доступны через встроенный магазин. Полнота коллекции проверяется отдельным fixture, без изменения канонического `ui/layout.h` и без пользовательских проектов.
