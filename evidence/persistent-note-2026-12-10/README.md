# N-01a · изолированная сохраняемая заметка · 2026-12-10

## Подтверждённая возможность

В отдельном текстовом guest controller: кириллические title/body с LF → явный Save → Close/reopen → новый процесс QEMU → те же UTF-8 bytes, ID=1 и revision=1. Изменённый body после следующего Save сохраняет ID, получает revision=2 и читается в ещё одном новом процессе. Home удерживает draft без записи; dirty Close требует явного выбора; discard не сохраняет draft. Это **N-01a, не графический N-01**: обычный organizer остаётся RAM-only.

Пользователь разрешил ограниченный prototype: «Да делай попорядку». [Proposal](../../FOUNDATION/MEILIS_PERSISTENT_NOTE_SLICE_N01_PROPOSAL.md), [wire/lifecycle/acceptance contract](../../system/virt-armv7/experiments/note/README.md).

## Неизменяемые попытки и дополнительные новые случаи

| Каталог | Фактический исход и границы |
|---|---|
| `attempt-v1/` | Host ASan/UBSan прошёл; ARM link failed: undefined `__aeabi_memclr8`. Не PASS. В новых исходниках aggregate automatic zeroing заменён explicit volatile wipe. |
| `attempt-v2/` | Сборка прошла, guest exact byte assertion выявил испорченные title/body при штатном 4 КиБ стеке. Не PASS. Новый copied linker резервирует 16 КиБ SVC stack, copied console проверяет нижний marker после команд. Не guard page/high-water/изоляция. |
| `attempt-v3/` | Host strict C11/ASan/UBSan, отдельная ARM сборка и QEMU create/edit/Close/cold restart прошли. Десять synthetic after-IO faults: UNCONFIRMED, draft retention, latch до нового процесса; затем cold recovery ожидаемого old/new payload. No-disk и RO refusal. |
| `recovery-v1/` | Только новые случаи на уже построенном ELF: настоящее QEMU отсутствие FLUSH feature → open/save refusal; повреждение нового банка → явный read-only старый snapshot; unknown app version в новом **или старом** банке, равные поколения, неверная payload length → refusal. Disk bytes unchanged. |
| `controller-v1/` | Только новые случаи на том же ELF: title64/body256 байт, UTF-8, LF/tab; oversized fields, malformed hex/UTF-8, NUL, stale/overflow token/revision и trailing arguments не меняют draft/disk; cold maximum-size payload, empty body, discard/reopen и явное empty-body сохранение. |

Машинные исходы: `attempt-v*/result.json`, `recovery-v1/result.json`, `controller-v1/result.json`. `attempt-v3/result.json` записан до дополнений: его `not_tested: no-FLUSH negotiation fixture` закрыт **только** последующим `recovery-v1`, исходный JSON не переписывался. Логи каждой guest-сессии — `*.serial.log`, `*.stderr.log`, `*.argv.json`; host/build logs и input snapshot — внутри попыток.

Основной runner копирует virtual source tree без build/cache в новый каталог и патчит console/image/linker только там; не принимает пользовательский диск или ELF. Дополнения принимают успешный stage с проверенным ELF digest и создают новые собственные exact-name scratch volumes, не изменяют предыдущий stage. Запуски успешного N-01a не повторялись ради документации или дополнений.

## Идентичность и сохранность

- Отдельный успешный ELF SHA256: `c95e285fb2f87fd7dd85c4e2c004adc021cfdf790458e1335ff617f28c066df3`.
- Canonical ELF SHA256 до/после: `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; не заменён.
- Отдельное read-only сравнение с `attempt-v3/copied-inputs.json` подтвердило неизменность основных `image.py`, `console.c`, `link.ld`, `block.c`, `diskfs.c`, `early.h`, organizer/text_input/UI organizer headers. Это ограниченное наблюдение, не новый атомарный аудит всей машины.
- Installed Builder/ярлык/production/пользовательские диски и проекты не изменялись; production/frozen SQLite не открывались. Frozen campaigns/finalizers/старые manifests не запускались и не пересоздавались.
- `current-note-source/` и `final-observations.json` фиксируют исходники при закрытии этапа. После успешной сборки adapter/controller/host-test не изменены; README обновлён, runner получил только device-options для нового no-FLUSH случая, добавлены два supplement scripts. `manifest.json` — новая опись **этого** evidence, не пересоздание старого frozen манифеста.

## Чего результат не доказывает

Нет graphical organizer integration, actual GUI/render/input acceptance, production data format/storage service, многозаписной модели/удаления/миграций/export/backup. Все callbacks и editor доверенные и сериализованные, один writer; boot-local tokens подделываемы и не аутентификация. Нет kernel/process/authority enforcement, concurrency/IRQ safety, независимого review.

Synthetic fault возвращает ошибку **после реально выполненной операции**, не имитирует настоящий device EIO, torn write, power loss или host crash. FLUSH/readback — подтверждение ограниченного QEMU/backend контракта, не квалификация физического носителя. Второй FLUSH failure не означает rollback. CRC не криптография; Close не стирает все исторические stack/serial/host copies.

Все46 статусов неизменны; U-11/U-15 и прежние process/storage/authority gates не закрыты. Mind остаётся последним. Последующий отдельный copied graphical N-01 принят с явными состояниями save/dirty-close и новой UI/render/cold-restart приёмкой; [его evidence](../graphical-note-2026-12-10/README.md) не расширяет N-01a в production integration. Завершённые проверки не повторять без конкретного изменения или новой причины.
