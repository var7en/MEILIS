# Private full-profile restore · 2026-12-09

## Проверенный результат

**PASS только offline file-copy rehearsal:** frozen `builder-preview-2026-12-09/migration-copies/new-version` проверен по 56 hashes и скопирован целиком в новые `private/backup` и `private/restored`. Все 55 non-database files и исходные database bytes совпали. SQLite открывалась только в двух отдельных writable analysis clones: `integrity_check=ok`, `user_version=2`, одинаковые schema, 7 таблиц/33 строки. Frozen базы и production SQLite не открывались. [Машинный результат](restore-result.json).

Тестовые Preview PID 58753/helper 53900 завершены после проверки identity; дочерний QEMU 53912 также отсутствует. Проверка через `ps`, **без** GUI state tool после закрытия, показала отсутствие Builder/helper/QEMU. Предыдущий UI tool после quit возвращал новый PID; причина повторного запуска не доказана, но его контракт допускает launch. Пользовательские приложения не закрывались.

## Old GUI: BLOCKED / NOT TESTED

Installed old binary найден, но **не запущен**, не скопирован/переподписан. `sandbox-exec` доступен; disposable sentinel подтверждает отказ read/write защищённого пути и разрешение private read/write. Однако GUI state tool может запустить/перезапустить bundle через LaunchServices вне shell sandbox. Постоянно sandboxed entrypoint и GUI profile isolation не доказаны: остановка **до запуска**. Изменение Info.plist или CLI HOME не считается доказательством изоляции GUI. [Результат guard](isolation-result.json), [probe](sandbox-probe/stdout.log).

Это не live backup, old-GUI acceptance, application rollback, production restore или security qualification. U-01/U-36 IN_PROGRESS; замена installed Builder/ярлыка требует отдельного согласования. Native window/physical keyboard gates предыдущего этапа остаются открытыми.

## Восстановление и повтор

- [План](PLAN.md), [checkpoint](checkpoint.json), `before/` сохраняют 267 source files до этапа; installed/production inventories — отдельные JSON.
- `start.py`, `restore.py`, `isolation.py`, `cleanup.py` — one-shot, **не запускать повторно в этом stage**. Для повторной кампании создать новый stage и новые private paths после baseline checks.
- `private/backup` и `private/restored` — локальные профили, не переносить автоматически в production. Analysis clones допускают sidecars и не являются frozen backup.
- Далее — небольшой host-only эксперимент generation/ownership/resource lifecycle по существующим Foundation proposals; без утверждения public ABI, процессной модели или снятия storage/authority gates.
- Commit/push/publication/install/ADB/RF/hardware не выполнялись. Canonical ELF/layout, installed bundle, production 56 paths/hashes и предыдущие frozen evidence сохранены. Независимый review отсутствует.
