# MEILIS · настройки и готовность виртуальной цепочки · 2026-12-07

## Результат и границы

**PASS в проверенном ARMv7/QEMU-профиле; полной готовности всего проекта нет.** MEILIS — собственная ОС-симбиоз. Apple/Android являются вариантами компоновки; Android companion — необязательная интеграция, не фундамент ядра.

Локально опубликован `system/virt-armv7/build/meilis.elf`:

`5e2a47391ab1386b05ccbe1e322f76c9597e8d9b7153cdb808ac384bef0de498`

Публикация выполнена только после 15 gates. Сохранены четыре прежних артефакта, ELF заменён последним; post-publication console/storage/namespace/all-display — PASS. [Протокол](publication.json), [лог](publication.log), [повтор на опубликованном файле](published-recheck.log), [предыдущие байты](previous-published/). Итоговый [release audit](final-audit.log) — PASS: 129 source hashes, artifacts/backup, защищённые решения, 15 gates и документация; это внутренний аудит виртуального release, не аппаратная квалификация.

Установленный Builder, старый ярлык, пользовательские проекты/SQLite/диски не заменялись и не мигрировали. Новый базовый ELF не обновляет bundled sources установленного пакета или выбранную сборку проекта. Физические устройства, RF, загрузчик хоста и сетевые подключения не использовались; все тестовые записи — на выделенных виртуальных носителях. Сплошной побайтовый аудит всех пользовательских данных не проводился.

## Изменения

- `ui/settings.h`: прямой вход «Адаптация MEILIS» во всех трёх стилях, история до восьми страниц, корректный возврат к вызывающему экрану, обрезание циклов/безопасный overflow; согласованные Home/close/внешние входы. Помощь объясняет MEILUI01/RAM/ограничения и использует поддерживаемый разделитель заголовка.
- `ui/phone.h`: согласование жизненного цикла настроек. `ui/services.h`: точная граница собственной MEILUI01 и необязательного companion. Точные PL011 `screen` diagnostics сохранены.
- `ui/test_communications.py`: регрессия переходов/Back и снимки главного меню всех стилей.
- `OS-BUILDER/src-tauri/build.rs`: исправлены пропуски `ui/adaptive.h` и `ui/services.h`. Дефект source inventory мог ломать изолированную сборку упакованного guest-кода, даже если рабочее дерево собиралось.
- `OS-BUILDER/tests/test_embedded_sources.py`: замыкание include, изолированные compile/ELF/console boot только из bundled inputs.
- `OS-BUILDER/tests/check_virtual_workflow.py`: discovery, отказ для corrupt/symlink/malformed installed marker, переносимый архив и настоящий headless launcher, путь с пробелами/запятой, отказ для повреждённых ELF/диска без перезаписи.
- Корневой `ARCHITECTURE.md` разделяет собственное виртуальное ядро, Builder и ранний Rust/macOS Experience-прототип. Уточнены README/статус/roadmap/журналы компонентов.

## Итоговые проверки

| Проверка | Результат | Лог |
|---|---|---|
| Host adaptive/rules/games/history, Clang + ASan/UBSan | PASS, история overflow и 100000 циклов; шахматы depth 4: 197281 | [host](host-rerun-final.log) |
| Canonical build/reproducibility/QEMU/persistence | 32/32 + persistence; две чистые сборки совпали | [regression](regression-final.log) |
| Phone/SMS/settings, три стиля с MEILUI01 | PASS | [communications](communications-final.log) |
| Те же сценарии без диска, RAM fallback | PASS | [RAM](ram-final.log) |
| MEILUI01 | 14 групп PASS, включая второй FLUSH EIO | [volume](volume-final.log) |
| Встроенные приложения/действия/офлайн-магазин | PASS removal-and-restore | [apps](apps-final.log) |
| Игры в guest | PASS | [games](games-final.log) |
| Canonical console/storage/namespace/all-display до публикации | PASS | [recheck](recheck-final.log) |
| Builder bundled inputs | 49 inputs/include closure, изолированный compile/ELF/boot PASS | [embedded](embedded-final.log) |
| Portable launcher и discovery/install guards | PASS на частных копиях, без installed app/user storage | [workflow](workflow-rerun-final.log) |
| Builder Rust | 9 passed, 1 ignored; ignored integration отдельно 1 passed | [Rust](builder-rust-rerun-final.log), [real_projects](real-projects-final.log) |
| Ранний desktop Rust | 7 passed | [desktop](desktop-rust-rerun-final.log) |
| TypeScript/Vite/locales | PASS, 289 ключей en/ru | [frontend](frontend-rerun-final.log) |
| Python compileall | PASS | [syntax](python-syntax-final.log) |
| Canonical повтор после публикации | PASS на опубликованном ELF | [published](published-recheck.log) |

Все итоговые guest-тесты используют `device-final/` или `regression-final/`. Canonical layout не заменён all-apps fixture. Fixture ELF SHA-256 `9463c5dd8a15c236bf2e157a466c38af8ed80d241dbe2ecc77a2479d5f147319` — см. publication.json; fixture отличается от canonical из-за layout.

Окончательные кадры главных настроек, обзора, помощи и детали сохранения всех трёх стилей собраны и просмотрены: [contact sheet](settings-final-contact.png), [полные frames](communications-final/), [генератор](contact.py). Ранний `settings-contact.png` не является окончательным.

## Исправленная диагностика тестового окружения

Сохранены неуспешные попытки: `host-final.log` (unused static `completion` в включённом заголовке), `builder-rust-final.log`/`desktop-rust-final.log` (Cargo вне PATH), `frontend-final.log` (npm вне PATH), `workflow-final.log` (stdin отправлен до готовности гостя). Они не заменяются заявлениями об успехе: итоговые PASS находятся в явно указанных rerun-final логах. Games host harness локально отключает только unused-function warning, сохраняя остальные `-Werror` и оба sanitizer; production-код ради этого не менялся. Portable harness дожидается prompt, затем отправляет `adaptive`, и завершает собственную process group.

`pytest` не установлен; новые standalone scripts запущены напрямую, pytest suite не заявляется. Независимый subagent-аудит не состоялся из-за ошибки создания сессии. Текущий анализ компонентов выполнен основным агентом и не является независимым аудитом.

## Воспроизведение

Из корня MEILIS; каждый `--out` должен указывать **новую** папку. Не направлять тесты на пользовательские диски/проекты.

```bash
python3 evidence/settings-readiness-2026-12-07/test_host.py
python3 OS-BUILDER/tests/test_embedded_sources.py --out /path/to/new-private-output
python3 OS-BUILDER/tests/check_virtual_workflow.py evidence/settings-readiness-2026-12-07/device-final
"$HOME/.cargo/bin/cargo" test --offline --manifest-path OS-BUILDER/src-tauri/Cargo.toml
"$HOME/.cargo/bin/cargo" test --offline --manifest-path OS-BUILDER/src-tauri/Cargo.toml real_projects -- --ignored --nocapture
"$HOME/.cargo/bin/cargo" test --offline
python3 evidence/device-settings-2026-12-07/recheck.py system/virt-armv7/build
```

Frontend: из `OS-BUILDER` выполнить `PATH=/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin npm run build` (на этом Mac Node/npm в `/usr/local/bin`). Полные команды QEMU и flags сохранены в regression/recheck logs. В `publish_release.py` записаны gates; он **одноразовый**, повторная публикация намеренно отклоняется при уже существующем manifest/backup. Для нового release требуется новый каталог evidence и собственный baseline.

## Manifest и защита решений

[Baseline](baseline.json), [snapshot до изменений](before/), [129 source hashes на момент публикации](source-final.json). Документация, обновлённая после публикации, отдельно учитывается в `documentation-delta.json`; frozen manifest не переписывается. Исполняемый код после публикации не изменялся. Итоговый `audit_release.py` проверяет artifacts/backup/manifest, допустимую documentation-only delta, gates, post-check и локальные ссылки.

Decisions SHA-256: `c7455c61e51c355c59d723e04af31c6cc8c0bac4f0527eeaa05b159bf5ab0b0e`. A-03/A-04/D-01…D-12 и canonical layout неизменны. D-02 deferred, V4 PROPOSED, Lite не квалифицирован; A05-07 и AI Delegation не выполнялись.

## Что не готово

1. **Обновление установленного Builder/ярлыка:** отдельная сборка/проверка пакета и сохранения проектов ещё требуется. Старый ярлык сам не покажет эти изменения.
2. **Физическая загрузка и универсальность:** нужен exact reference device, разрешённый boot/recovery, драйверы и отдельная квалификация. QEMU `virt-11.1`/Cortex-A15 не заменяет аппаратные тесты и не утверждает постоянный ABI.
3. **Связь:** нет подтверждённых native call/SMS/modem/SIM/RF, Wi-Fi/Bluetooth и иных отсутствующих драйверов. External route подтверждает только запрос; наличие обработчика и выполнение не гарантируются. Черновики Phone/SMS живут в RAM до явного закрытия/перезагрузки.
4. **Android:** companion в этом проходе не пересобирался/не устанавливался. Прежний [build/signature PASS](../adaptive-services-2026-12-07/README.md) не подтверждает runtime и не делает MEILIS Android-системой. Произвольные APK/iOS не поддержаны.
5. **Хранение:** рабочий MEILFS01 read-only; writable mount/API/authority остаются открыты. MEILUI01 сохраняет только предусмотренные настройки. Второй FLUSH EIO может оставить целый новый кандидат; обязательный откат и физическая долговечность не заявляются.
6. **Платформы:** portable runtime Windows/Linux и полноценная безопасность/публичный ABI не квалифицированы.

Следующий безопасный этап — отдельный пакет Builder с проверкой обновления и сохранения проектов. Аппаратные/RF действия требуют отдельного разрешения и конкретного устройства.
