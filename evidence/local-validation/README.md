# MEILIS — инвентаризация и локальная проверка, 2026-12-03

Проверены дерево `MEILIS`, родительский журнал, [дорожная карта](../../MASTER_ROADMAP.md), [канонические решения](../../FOUNDATION/MEILIS_USER_DECISIONS.md), [сводная архитектура](../../FOUNDATION/MEILIS_UNIFIED_SYSTEM_ARCHITECTURE.md), [границы компонентов](../../FOUNDATION/MEILIS_COMPONENT_BOUNDARIES.md), [историческая сверка](../../FOUNDATION/MEILIS_HISTORICAL_RECONCILIATION.md) и [V4](../../FOUNDATION/MEILIS_LITE_QUALIFICATION_SPECIFICATION_V4_PROPOSAL.md). Применимого `AGENTS.md` в проектном дереве и его предках не найдено. Корень проекта не содержит Git-репозитория.

## Что реально работает

| Компонент | Исходники и сборки | Проверка |
|---|---|---|
| Experience для macOS | [`src/`](../../src/), `Cargo.lock`, исторический `MEILIS.app`, новая проверка `target/debug/meilis` | Cargo offline: [7/7 тестов](experience-test.log), [сборка](experience-build.log), [запуск](experience-run.log) и [PNG 2880×1800](experience-desktop.png). Core, Mind, Adaptive и Connect здесь — модули демонстрации, а не службы ОС. |
| OS Builder Phase 1 | [`OS-BUILDER/src/`](../../OS-BUILDER/src/) и [`src-tauri/src/`](../../OS-BUILDER/src-tauri/src/): React/TypeScript, Rust/Tauri, SQLite и локальные метаданные | [238 совпадающих ключей локализации, TypeScript и Vite](builder-web.log); [6/6 Rust-тестов](builder-test.log), [release-сборка](builder-release.log), [локальный `.app`](builder-package/release/bundle/macos/MEILIS%20OS%20Builder.app) и [запуск со свежей SQLite в изолированном HOME](builder-launch.log). Проверка запуска не автоматизировала действия в UI. Сборочные движки, подпись, каталог, детектор устройств и установщик отсутствуют. |
| ARMv7 bare metal | [`experiments/legacy-first/`](../../experiments/legacy-first/): Assembler, преобразование ELF `.text`, QEMU runner | Исходник собран в временной копии; [оба профиля `virt/cortex-a15` и `vexpress-a9/cortex-a9`](armv7-qemu.log) напечатали маркер и завершились с кодом 0. Тестовая программа, не ядро. |
| Linux-компаратор | [`experiments/linux-boot/`](../../experiments/linux-boot/): Buildroot, внешнее дерево пакета, сохранённые `stage-6-2/qemu-input` | [Новая проверка консоли](../../experiments/linux-boot/scripts/check-qemu-console.py) зафиксировала [загрузку, devtmpfs, узлы устройств и приглашение входа](linux-qemu-console.log), без гостевого логина и без сети. [Тайм-аут с неполными маркерами](linux-qemu-timeout.log) корректно дал код 1. Гостевая настройка сети при отключённом NIC не прошла; сетевой результат не засчитывается. Использованы существующие образы, без пересборки Buildroot. |
| Самостоятельная MEILIS OS | [`FOUNDATION/`](../../FOUNDATION/) и [`ARCHITECTURE/`](../../ARCHITECTURE/): спецификации, требования, проекты и исторические сравнения | Собственный загрузочный образ, ядро, драйверы, MEL-компилятор, системный Runtime и нативные приложения ОС не найдены. macOS и Linux здесь — хост или сравнительная среда. |

## Изменения по результатам проверки

- [`project_manager/mod.rs`](../../OS-BUILDER/src-tauri/src/project_manager/mod.rs): неудачный `create_dir` больше не запускает удаление занятого каталога; ранняя ошибка SQLite/журнала не оставляет новой папки; при ошибке записи или commit выполняется очистка созданного этой операцией каталога. Синтетическая регрессия проверяет сохранение чужих файлов и откат строки проекта/операции. Старый каталог при коллизии оставляется на месте; автоматическое восстановление отложено.
- Там же: формирование `config.toml` экранирует управляющие символы; добавлена регрессия через публичную функцию создания проекта. Полная атомарность SQLite и файловых операций при аварийном завершении процесса не проверялась и не заявляется.
- QEMU console check завершает только запущенный им процесс, ограничивает ожидание и создаёт новый лог без перезаписи предыдущего. Два промежуточных сбоя устранены: inline-override Cargo ([лог](builder-build.log)) заменён переменной `TAURI_CONFIG`, а хеширование QEMU inputs совместимо со штатным Python 3.9.

## Повтор проверок

Среда: macOS arm64, Rust 1.99.1, Node 18.15.0, npm 9.5.0, Apple CLT Python 3.9.6, QEMU 11.1.3; использованы установленные инструменты и кэши. Из корня MEILIS:

```sh
"$HOME/.cargo/bin/cargo" test --locked --offline
"$HOME/.cargo/bin/cargo" build --locked --offline
MEILIS_VIEW=desktop ./target/debug/meilis --screenshot /path/to/new-desktop.png
npm --prefix OS-BUILDER run build -- --outDir ../evidence/local-validation/builder-web
"$HOME/.cargo/bin/cargo" test --manifest-path OS-BUILDER/src-tauri/Cargo.toml --locked --offline
TAURI_CONFIG='{"build":{"frontendDist":"../../evidence/local-validation/builder-web"}}' \
  "$HOME/.cargo/bin/cargo" build --manifest-path OS-BUILDER/src-tauri/Cargo.toml --release --locked --offline
python3 experiments/linux-boot/scripts/check-qemu-console.py --log /path/to/new-console.log
```

SHA-256 проверенных бинарников: Experience `8466cef734fa9d1197d14a7b77d7e09feee2bf20bc42c022e8cc32b93b3c7a15`; Builder внутри `.app` `d912c0e399f931fca8a8a5dd4870c7924fc7c91dc61c8623e4b7b302c1276bea`. Сборка Builder локальная, без Developer ID и нотарификации.

## Зависимости, которые остаются

- **Отдельное архитектурное решение:** `ARC-01…03` требует согласованного ограниченного контракта и входов. Первый собственный загрузочный артефакт зависит как минимум от выбора семейства ядра, языка/seed-toolchain и виртуального boot/handoff; системные службы требуют механизма authority, ABI, хранения и драйверной модели. Матрица — [TDB-01…16](../../FOUNDATION/MEILIS_TECHNICAL_DECISIONS_BLOCKED.md).
- **Реальное оборудование и разрешение:** `PHY-01…03`/`LITE-01…03` требуют exact SKU/build/firmware, допустимой загрузки и независимого подтверждения восстановления, затем фактических проверок дисплея, ввода, накопителя, телефона, RF, питания и сна. Результаты QEMU не закрывают ни одну из этих проверок.
- **Внешние ресурсы:** полная пересборка Linux-компаратора требует Linux build environment и проверенных Buildroot sources/toolchain; локальная проверка использовала готовые образы. Распространение подписанного Builder требует отдельно предоставленных credentials. Они не нужны для проверенной локальной сборки.
- **Квалификация:** D-02 остаётся `USER_DECISION — DEFERRED`; T-P-08 остаётся `BLOCKED` / `NOT TESTED`. A05-07 не повторялся. V4 остаётся `PROPOSED`; A-03/A-04 и D-01…D-12 совпадают с ранее записанной контрольной суммой. AI Delegation не реализовывался.
