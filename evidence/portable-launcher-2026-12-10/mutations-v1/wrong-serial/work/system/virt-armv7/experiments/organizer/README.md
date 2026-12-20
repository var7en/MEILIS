# Private text-input and organizer models

Этот каталог содержит частные модели U-06/U-09, не публичный ABI. `text_input.h` и `text_keyboard.h` подключены через `ui/text_entry.h` к runtime исходникам dial/SMS/note и title/body органайзера; raw virtio/focus/render/экранный ввод проверены в отдельных QEMU ELF. `organizer.h` теперь используется в общем RAM-only UI часов/календаря через `ui/organizer_state.h`/`organizer_ui.h`: четыре вида, CRUD, квоты, страницы, UTC controls и shared wipe. **Canonical ELF и установленный Builder не обновлены.** Persistence/delivery отсутствуют, новые event/alarm всегда disabled; legacy reminders отдельно. Наличие ввода не означает защищённый менеджер паролей. [Organizer runtime evidence](../../../../evidence/organizer-ui-2026-12-08/README.md).

## Контракт вызывающего кода

- Все указатели/размеры обозначают действительно доступные объекты C. Модель не проверяет mappings, полномочия или происхождение указателей. Объекты состояния, их буферы и выходные массивы не перекрываются. Вызовы сериализованы; атомарности между потоками/IRQ нет.
- `ti_field` первоначально обнулён; его поля не изменяются вручную. Владелец предоставляет изменяемый буфер `capacity` байт и корректную NUL-терминированную строку длиной `length < capacity`. Пока поле активно, буфер жив и не меняется извне. Перемещение/копирование активной структуры и повторная инициализация поколения запрещены.
- `ti_focus()` возвращает ненулевой generation token; ноль означает отказ. Токен действителен только вместе с **тем же экземпляром** `ti_field`, не является глобальным идентификатором, capability или защитой от недоверенного кода. Повторный focus после blur увеличивает поколение; переполнение отвергается.
- Текстовые аргументы имеют заявленную доступную длину; `NULL, 0` допустимы. Смещения и длины — **байты UTF-8**, движение/удаление — по code points, не grapheme clusters. Комбинируемые символы и emoji-последовательности могут разделяться. Нормализации Unicode, bidi-защиты, IME и shaping здесь нет.
- UTF-8 проверяется строго (без overlong, surrogate и > U+10FFFF). Фильтруются ASCII controls и DEL; multiline дополнительно разрешает LF/TAB. Это не фильтр всех Unicode controls: C1, format/bidi и Unicode whitespace не исключены. Title «видимый» означает только наличие байта > ASCII space, не визуальную непустоту при рендеринге.
- Ошибки focus/select/insert/copy не изменяют поле/выход; insert/copy отвергают перекрытие с буфером поля. Владелец не может передавать ложные размеры. Успешные правки очищают хвост буфера. `secret` запрещает copy-selection, очищает хвост при focus и весь буфер при корректном blur. Это не шифрование, блокировка RAM, запрет снимков/логов или аудит криптографии. Нельзя обойти blur повторным обнулением структуры.
- `text_keyboard.h` отображает ограниченный набор evdev key codes в EN/RU UTF-8 и команды правки. `out` для `ti_keymap()` вмещает 5 байт. Для неизвестного кода/раскладки map возвращает 0, выход не определяет результат операции. Команды навигации/удаления в `ti_key()` не зависят от раскладки. Shift задаётся вызывающим кодом; сама модель не ведёт CapsLock/repeat/modifiers/focus routing. Эти состояния, экранный ввод и raw virtio adapter теперь реализованы отдельно в `ui/text_entry.h`, `ui/tools.h`, `keyboard.c` и `ramfb.c`, проверены только в указанном изолированном runtime объёме.

## Органайзер

`org_empty()` создаёт RAM-only store: всего 32 записи, квоты note/task по 16, event/alarm по 8. Title до 64 байт, body до 256 байт плюс NUL; body допускает LF/TAB. Контент копируется в store. `org_find()` возвращает заимствованный указатель: не изменять его; после следующего изменения перечитать по ID.

- Создание: `org_save(store, 0, 0, content)`; обновление: существующие ID и revision. Тип существующей записи не меняется. ID не переиспользуются после удаления; revision увеличивается при правке. Переполнение счётчиков, конфликт, неверные данные и исчерпание квот отвергаются без изменения store. Состояние поддерживается только этими функциями, не ручными правками публичной структуры.
- Только task может быть completed. Note не имеет due/enabled. Event/alarm требуют due. Enabled требует due и запрещён для completed. Удаление проверяет revision и очищает слот; это не гарантированное удаление копий из backup, логов или памяти вызывающего кода.
- UTC: 1970-01-01 включительно — 2106-01-01 исключительно, секунды без leap second. `org_utc()` не меняет выход при ошибке даты. Часовой пояс, DST, повторяемость и преобразование локального времени отсутствуют.
- `org_due()` — чистый запрос: enabled, not completed, due <= now. Возвращает **полное число** совпадений, записывает не больше capacity ID в порядке слотов (не по времени). Для подсчёта допустимы `NULL, 0`; цикл чтения ограничивать `min(count, capacity)`. Выходной массив не перекрывает store. Повторный запрос снова возвращает те же ID: нет delivery, ack, dedup, snooze, scheduler или фоновой службы.
- Никакого сохранения на диск, migration/recovery, шифрования, будильника при выключенном приложении или политик permissions. Store не помещается в MEILUI01. Ограничения текущего storage/authority/lifecycle не сняты.

## Проверка

Из корня проекта (выходной каталог должен быть новым):

```sh
python3 system/virt-armv7/experiments/organizer/test_models.py --out /absolute/path/to/new-model-test-output
```

Нужны Python 3 и Clang с host ASan/UBSan и ARMv7 target. Runner создаёт детерминированные Python-oracle corpora: 115805 UTF-8 записей, 30000 differential string edits и 49673 UTC даты; C suite дополнительно проверяет 100000 input и 50000 organizer transitions, квоты/границы/stale tokens/отказ без изменения. Затем выполняется только ARMv7 A32 freestanding **compile**, не link, boot или UI-тест. Успешная проверка не заменяет независимый review.

Результаты первоначального этапа: [evidence](../../../../evidence/backlog-development-2026-12-08/README.md). Последующая runtime-интеграция ввода: [финальные host/QEMU/Builder/Android compile проверки](../../../../evidence/input-runtime-2026-12-08/README.md). RAM-only organizer UI теперь прошёл [actual UI/controller ASan/UBSan и 100000 transitions, QEMU с диском/без и cold boot empty, Builder 55-input и Android native compile/link](../../../../evidence/organizer-ui-2026-12-08/README.md). Freestanding копирование структур — через `org_copy()` (буферы не перекрываются), очистка — `ti_wipe()`; `ou_shift()` принимает checked UTC и безопасно обрабатывает `INT_MIN`. Home удерживает RAM/draft, Back покидает поле/отменяет/выходит; Close/remove WATCH либо CALENDAR стирает shared organizer RAM. Persistence и доставка по-прежнему требуют отдельных storage/time/lifecycle/authority контрактов. Canonical ELF автоматически не заменять.
