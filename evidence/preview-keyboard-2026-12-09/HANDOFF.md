# HANDOFF · Native Preview keyboard · 2026-12-09

## Зафиксированный объём

- Native physical-position bridge реализован в исходниках; 67 mappings/down/up/dual modifiers/Caps, Command isolation, inherited flags/repeat suppression и lifecycle release.
- `matrix-v5` 5/5 PASS: synthetic реальных Display handlers → actual QEMU runtime/organizer/groups и organizer/groups no-volume. [Подробные границы](README.md).
- Disposable Home/часы наблюдались в настоящем окне. Diagnostic window получил программный A down/up при active/key/ready=1 и послал QMP. Это не ввод текста, физическая клавиатура или acceptance packaged Preview.
- Mouse delivery в diagnostic Display не установлена: app_post/sky_click/auto не дали mouse handlers, Home без изменения. Причина не определена. Ограниченная диагностика завершена, не повторять те же клики без новой гипотезы.
- Autorepeat подавлен до отдельного owner-preserving guest contract; не заменять synthetic key-up/key-down. Native driver readiness override не проверяет настоящие AppKit focus/sheet conditions.

## Что не закрыто

Physical/AppKit routing, реальные window text/EN-RU/Command/focus, Caps на hardware, packaged visual/organizer/groups; old-package GUI/full profile restore; installed package/ярлык; organizer/groups persistence, alarm delivery; process/IPC/authority enforcement; independent review, Android/Windows/Linux runtime, exact hardware/RF/Lite, QEMU warm reset и весь U-01…U-46.

## Следующая безопасная работа

1. Сверить `final-verification.json` и `roundtrip-verification.json`, не запускать `start.py`/launchers/`run_matrix.py` поверх evidence.
2. Найти прежний GUI-package и механизм выбора profile **до** запуска; запуск разрешён только если можно доказать изоляцию от production. Иначе зафиксировать blocker, ограничить restore tests private copies, не подменять этим full rollback.
3. Изучить существующие memory/process/IPC/storage/authority contracts и выбрать bounded local testable срез без изменения согласованных решений/форматов. Не снимать BLOCKED только наличием draft.
4. После устранения отдельной причины mouse routing — новая disposable оконная кампания. Для production install/ярлыка, риска пользовательским данным, физического boot/RF и публикации требуется отдельное согласование.

## Восстановление и ограничения

`before/` + `baseline.json` содержат предыдущие исходники/документы; восстанавливать только в новой копии. Canonical ELF/layout, frozen evidence, installed Builder/ярлык, production и предыдущий as-built сохранены. Diagnostic copy не включается в Builder. [window-cleanup.json](window-cleanup.json) фиксирует SIGTERM только identity-matched собственным helper PIDs; это не само по себе доказательство reaping. Final preservation manifest не release certification.
