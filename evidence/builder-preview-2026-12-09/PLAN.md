# U-01 · отдельный Preview · 2026-12-09

## Scope

Новый пакет `org.meilis.osbuilder.preview20261209` с текущими 57 embedded inputs (общий ввод, RAM-only органайзер и группы). Установленный Builder, старый Preview, ярлык, canonical ELF/layout и frozen evidence не заменяются. Сборка и CLI — отдельные outputs/private HOME, GUI — отдельный Preview profile. Production используется только для read-only проверки observed hashes и изготовления копий, не как test target.

## План и приёмка

1. Baseline/checkpoint: выполнено `start.py`, 257 preceding source / 1010 preceding evidence / 56 observed production files PASS; 264 исходных файла сохранены в baseline.
2. SQLite: запрет неизвестной future version; транзакционное обновление схемы. Проверить v0/v1/v2, сохранение данных, повторное открытие, rollback и future-version no-write на synthetic fixtures. Проверить миграцию/возврат на независимых копиях имеющейся базы/проектов, не на оригинале.
3. Проверить frontend/Rust, embedded closure/build/boot и portable workflow в новых выходных каталогах; failed attempts сохранять.
4. Собрать новый Preview с отдельным ID/output; сохранить as-built пакет, подпись/manifest; если нужна ad-hoc signature, только на отдельной копии. Не считать её notarization или подтверждением издателя.
5. Реальные packaged CLI prepare/check/boot; затем отдельная GUI-приёмка с synthetic/copied данными. Serial boot не равен визуальной проверке гостя.
6. Проверить protected/frozen/observed данные, обновить статус/журналы, записать handoff и итоговый manifest/readback. Не закрывать U-01 целиком без оставшихся gates.

## Ограничения

RAM-only organizer/groups не приобретают persistence от обновления Builder. APK/ADB/физические устройства/RF/публикация/установка/замена production исключены. Новый package не квалифицирует Android/Windows/Linux runtime. `before/` не полный backup пользовательских данных.
