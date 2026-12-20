# MEILIS · Общий слой возможностей и адаптация · 2026-12-07

## Назначение и границы

MEILIS остаётся собственной гостевой ОС и симбиозом подходов, а не Android-системой. Этот этап делает адаптацию общей политикой для интерфейса и запросов приложений: одинаковый запрос получает честное объяснение доступного маршрута. Android companion — отдельная испытательная интеграция. Apple/Android в настройках — компоновки MEILIS, не другие ОС.

Реализован **частный слой внутри образа**, не стабильный публичный ABI, не автоматический генератор драйверов и не подтверждение поддержки любого устройства. Профиль исполнения: QEMU 11.1.3, `virt-11.1`, Cortex-A15, ARMv7 A32, собственные freestanding C/ASM и private handoff; сеть QEMU отключена.

## Что изменено

- `system/virt-armv7/ui/adaptive.h`: состояния `unknown/unavailable/local/session/external/failed`, разрешение маршрута, валидация номера и UTF-8, результаты intent.
- `ui/services.h`: единый runtime adapter десяти возможностей — звонки, СМС, браузер, Wi-Fi, Bluetooth, звук, сохранение настроек, ввод, калькулятор, часы.
- Телефон/СМС/браузер используют общую политику. Нет модема — нет заявления о звонке/отправке. Настроенный внешний mailbox выдаёт только «запрос передан», без доказательства обработчика или результата. Native executor звонков/СМС/браузера в этом этапе не зарегистрирован.
- Настройки: обзор возможностей (section 12), отдельная причина/границы каждой (section 13), согласованные статусы связи и плиток, помощь о собственной системе-симбиозе. Пользователь не выбирает драйвер вручную.
- Сохранение настроек: mounted volume → local, отсутствие диска → session/RAM, ошибка → failed; состояние ввода учитывает реальные flags. Android save/input → unknown, поскольку runtime не проверен.
- Диагностика `adaptive` через PL011 отдельно от прежнего контракта `screen`. Существующие строки `view=dial digits=N` и `view=sms bytes=N` сохранены.
- Номер: максимум 20 символов, цифры и необязательный начальный `+`; один `+` недостаточен. СМС: максимум 160 **байт** UTF-8, не символов. Отклоняются пустой/ASCII-пробельный текст, некорректный UTF-8, overlong, surrogate, out-of-range, запрещённые ASCII controls и DEL. Это проверка формата, не полная международная нормализация телефонных номеров.
- Home сохраняет номер/черновик в RAM; явное закрытие очищает. Перезагрузка черновик не сохраняет. Сбросы UI-результатов согласованы с lifecycle.

## Итоговые проверки

Все итоговые прогоны используют состояние [source-release.json](source-release.json); ранние `device/`, `regression/`, `communications.log`, `ram.log` не являются release-кандидатом.

| Проверка | Результат | Доказательство |
| --- | --- | --- |
| Host policy/adapter/input | PASS, Clang `-Wall -Wextra -Werror`, ASan + UBSan | [policy-release.log](policy-release.log), `ui/test_adaptive.c` |
| Canonical regression | 32/32 QEMU плюс изолированная persistence; две совпадающие чистые сборки | [regression-release.log](regression-release.log) |
| Повтор canonical до публикации | Console, storage, namespace, все display modes PASS | [recheck-release.log](recheck-release.log) |
| Настройки/Phone/SMS, диск | Три компоновки, десять capabilities, validation и внешний browser request PASS | [communications-release.log](communications-release.log), [serial](communications-release-frames/serial.log) |
| Настройки/Phone/SMS, без диска | Три компоновки, RAM fallback и те же маршруты PASS | [ram-release.log](ram-release.log), [serial](ram-release-frames/serial.log) |
| MEILUI01 | 14 групп PASS, включая recovery/faults/controls | [volume-release.log](volume-release.log) |
| Все встроенные приложения/действия/офлайн-магазин | PASS; удаление и восстановление на одноразовом fixture | [all-apps-release.log](all-apps-release.log) |
| Игры | Шахматы/шашки: ответ/undo/сторона; сокобан/судоку и cold restore PASS | [games-release.log](games-release.log) |
| Android companion | Изолированная сборка + проверка подписи PASS, runtime NOT TESTED | [android-release.log](android-release.log), [result](android-release/result.json) |

Финальные кадры: [contact sheet](adaptive-release-contact.png), каталоги `communications-release-frames/`, `ram-release-frames/`, `volume-release-frames/`, `all-apps-release-frames/`, `games-release-frames/`. На просмотренном contact sheet явных перекрытий содержимого/кнопок нет; это не аудит всех разрешений и шрифтов. Подписи над кадрами — вспомогательная host-разметка, не гостевой интерфейс.

## Локальная публикация

Канонический release: `regression-release/`, SHA-256 ELF `a570c182637018fa43ac8fca9fa4bfaff844418a1ada004672ddd245ecc0ac4f`.

[Скрипт публикации](publish_release.py) проверяет release markers, неизменность source manifest и защищённых решений, ожидаемый прежний ELF; сохраняет четыре артефакта в `previous-published/`, затем вызывает `image.publish()` с заменой self-contained ELF последним. Он намеренно одноразовый: повторный запуск не перезаписывает backup.

Рабочий путь: `system/virt-armv7/build/meilis.elf`. Прежний ELF `7a29216594cfdeb4ce28c50b82ace7c00da3f62bb0d35c444419fee83ae1bd18` сохранён. [Publication record](publication.json) фиксирует все hashes и статус заключительного повтора; [published-recheck.log](published-recheck.log) — повтор console/storage/namespace/all-display именно рабочего ELF. [Final audit](final-audit.log) проверяет markers, исходники, backup, опубликованные байты и локальные ссылки.

## Сохранность и ограничения

- Fixture с полной коллекцией приложений собран в частной копии через helper предыдущего этапа; canonical `ui/layout.h` не заменялся fixture-компоновкой. Все записываемые тестовые диски — выделенные disposable volumes. Существующие пользовательские проекты, SQLite, диски и установленный Builder не заменялись; это утверждение о действиях этапа, не сплошная побайтовая инвентаризация пользовательского каталога.
- Решения A-03/A-04/D-01…D-12 сохранены; SHA-256 `FOUNDATION/MEILIS_USER_DECISIONS.md` остаётся `c7455c61e51c355c59d723e04af31c6cc8c0bac4f0527eeaa05b159bf5ab0b0e`. D-02 deferred, V4 PROPOSED, A05-07 не повторялся, AI Delegation отдельно не реализован.
- Рабочий MEILFS01 остаётся read-only; изолированная транзакционная запись не превращает его в production read/write API. Второй FLUSH EIO может оставить целый новый кандидат для восстановления; откат и физическая долговечность не гарантированы.
- Нет подтверждения реальных звонков/СМС, modem/SIM/RF, Wi-Fi/Bluetooth/audio, аппаратной универсальности или физического boot/recovery. Отсутствующие драйверы не созданы. Настроенный мост не означает, что браузер или звук на хосте действительно сработали.
- Android APK не устанавливался и не запускался на устройстве. Успешная сборка/подпись не доказывает наличие Android handler или успешный вызов/SMS. Сеть, физические устройства и загрузчик хоста не затрагивались.
- Публикация базового ELF не переключает старый ярлык/проект Builder автоматически. Установленный пакет Builder и прежние пользовательские сборки сохраняют своё состояние.

## Воспроизведение

Из корня MEILIS; все output/capture каталоги должны быть новыми:

```sh
python3 system/virt-armv7/image.py test --out evidence/<new-release> --scratch <approved-scratch>
python3 evidence/device-settings-2026-12-07/build_fixture.py evidence/<new-fixture>
python3 system/virt-armv7/ui/test_communications.py evidence/<new-fixture>/meilis.elf evidence/<new-fixture>/config.json --capture-dir evidence/<new-frames> --scratch <approved-scratch>
# Отдельный повтор той же команды с --without-volume и другим capture-dir.
python3 system/virt-armv7/ui/test_volume.py evidence/<new-fixture>/meilis.elf --capture-dir evidence/<new-volume-frames> --scratch <approved-scratch>
python3 evidence/device-settings-2026-12-07/recheck_apps.py evidence/<new-fixture> evidence/<new-app-frames>
python3 system/virt-armv7/ui/test_game_guest.py evidence/<new-fixture>/meilis.elf evidence/<new-game-frames>
python3 evidence/device-settings-2026-12-07/recheck.py evidence/<new-release>
```

Рекомендуемый следующий отдельный этап — безопасная квалификация конкретного reference-профиля, boot/recovery и драйверных контрактов. Физические действия/RF требуют exact device, отдельного безопасного контекста и разрешения, а не вывода из успеха QEMU.
