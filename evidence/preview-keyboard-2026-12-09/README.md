# Native Preview keyboard · ограниченная приёмка 2026-12-09

## Результат

**Source-level bridge и synthetic native → actual QEMU: PASS. Полная оконная/физическая/package приёмка: NOT VERIFIED.** U-01/U-04/U-06/U-09 остаются IN_PROGRESS. Это не release, security audit или hardware qualification.

В `OS-BUILDER/src-tauri/src/builders/preview.m` вместо прежнего ограниченного ввода реализованы 67 уникальных macOS physical-position → QEMU qcode mappings, явные down/up, обе стороны Shift/Ctrl/Option, Caps pulses, inherited-modifier gate, подавление duplicate/repeat и host-local Command. Раскладкой QWERTY/ЙЦУКЕН владеет guest; host Unicode/IME/clipboard injection не добавлены. Потеря responder/window/app focus, modal sheets, window close и cleanup освобождают held keys. При shutdown QMP write failure не вызывает рекурсивный terminate.

**Autorepeat намеренно подавлен.** QMP bool down не несёт guest focus-generation token; synthetic up/down мог бы превратить удерживаемую клавишу старого поля в новое нажатие. Нужен отдельный owner-preserving repeat contract. Caps/physical modifier semantics на реальной клавиатуре не квалифицированы.

## Проверки и границы доказательств

| Область | Наблюдение | Граница |
|---|---|---|
| Native compile | clang `-Wall -Wextra -Werror -Wno-unused-parameter`, helper и driver PASS | Не AppKit routing |
| Native handlers | Реальные методы `Display`, synthetic NSEvents: 67 mappings, down/up, side-specific modifiers, focus release, Command isolation/zoom/exit, Caps/readiness PASS | Driver overrides keyboardReady; реальные active/key/sheet conditions не квалифицированы |
| Actual QEMU | [matrix-v5/result.json](matrix-v5/result.json): runtime, organizer, groups, organizer-no-volume, groups-no-volume 5/5 exit 0 | Клавиатурный transport synthetic; pointer regression через QMP, не window mouse routing |
| Guest assertions | EN/RU, focus/repeat ownership, Enter no-send; organizer CRUD/UTF-8/limits/UTC/lifecycle/no-write/cold boot; группы трёх стилей PASS | RAM-only; не persistence/delivery |
| Window-v2 | Computer Use показал настоящий Home → Часы; наблюдались часы/секундомер, вход в органайзер и выключенный legacy alarm | Нет надёжной дальнейшей навигации; не приёмка packaged Preview |
| Window-v3 diagnostic | [native.log](window-v3-diagnostic/native.log): программный `sky_key a` дал keyDown/keyUp code=0, active=key=ready=1 и QMP a down=1/0 | На Home нет editable target, гостевой текст не подтверждён; не физическая клавиатура |
| Window mouse | Background app_post/sky_click/auto не дали `EVENT mouseDown/mouseUp` диагностического Display, Home остался прежним | Причина/координатное преобразование не установлены; НЕ доказан дефект самого pointer bridge |
| Command оконный | `super+minus` отклонён инструментом как unsupported key | Host zoom/Command физически и через окно NOT VERIFIED |

Synthetic tests выполняют реальные handlers, а не собственную копию mapping logic. Существующие guest assertions адаптированы только по клавиатурному transport. Точное покрытие и assertions: [test_native_preview.py](../../OS-BUILDER/tests/test_native_preview.py), [native_preview_driver.m](../../OS-BUILDER/tests/native_preview_driver.m). Независимого child review нет: попытки не запустили child session.

## Воспроизведение на новых outputs

Из корня MEILIS, не поверх существующих evidence:

```sh
python3 OS-BUILDER/tests/test_native_preview.py --out /absolute/new-output
python3 OS-BUILDER/tests/test_native_preview.py --suite runtime --out /absolute/new-runtime-output --elf evidence/tile-groups-2026-12-09/fixture-v3/meilis.elf --config evidence/tile-groups-2026-12-09/fixture-v3/config.json
```

Аналогично `--suite organizer`/`groups`, с `--without-volume` и без. Нужны macOS/Cocoa/clang и QEMU. ELF fixture-v3: `c309d031d1ef90ad8b61e3aeb4712ef23f3818833628a1fc3ad85baa54abaaeb`. `run_matrix.py` и launch scripts — one-shot evidence producers, не повторять поверх frozen каталогов.

## Сохранность и восстановление

- [checkpoint.json](checkpoint.json), [baseline.json](baseline.json), `before/` сохраняют состояние до bridge; исходный код можно восстановить в новой рабочей копии, не перезаписывая текущую автоматически.
- Предыдущие frozen stages и as-built Preview не изменяются. Installed Builder/ярлык/предыдущий Preview/canonical ELF/layout/решения и production профиль не test targets. Проверка production — только point-in-time paths/file hashes без SQLite open, не atomic/full user-data audit.
- Diagnostic logging добавлено исключительно в отдельную копию `window-v3-diagnostic/preview-diagnostic.m`; исходный production `preview.m` не логирует клавиши. Test bundles имеют отдельные IDs, без settings volume/production DB. [Cleanup](window-cleanup.json) содержит identity-matched SIGTERM собственным helpers; завершение следует проверять отдельно.
- Ошибки native-v1/v2 и window-v1 оставлены. Window-v1 не запустил guest из-за относительного QEMU path; subsequent disposable launchers используют `/opt/homebrew/bin/qemu-system-arm`.
- Ни install/shortcut replacement, ни commit/push/publication, ни ADB/hardware/RF не выполнялись. Ad-hoc подпись тестовых копий — не notarization/publisher trust.

## Дальше

См. [HANDOFF.md](HANDOFF.md). Не повторять бесконечно одинаковые неработающие клики и не считать frame-ready/serial/synthetic tests оконной приёмкой. Продолжать доступные локальные задачи по зависимостям, не обходя storage/process/authority/hardware gates. Итоговый manifest отделяет ограниченный PASS от NOT VERIFIED; readback проверяет байты повторно, не запускает замороженные генераторы.
