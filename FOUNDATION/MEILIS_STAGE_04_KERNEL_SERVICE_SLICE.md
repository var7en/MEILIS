# Stage 04 — первый виртуальный Kernel/Core/Security срез

**Дата:** 2026-12-10  
**Статус:** ограниченный экспериментальный срез принят; [evidence](../evidence/kernel-service-slice-2026-12-10/README.md), D-14.  
**Область:** только disposable ARMv7/QEMU `virt` профиль; никакой физический телефон, сеть, RF, запись загрузчика, canonical ELF, installed Builder, пользовательские/production данные или frozen evidence.

## 1. Назначение

Stage 03 доказал только направленную логику контрактов в одном привилегированном fixture. Этот этап должен впервые проверить, что существующий ARMv7 механизм ядра может отклонять недопустимый запрос из User mode и принимать строго ограниченный copied control request, не называя это готовой ОС или полноценной service architecture.

Это **не** выбор production kernel family. Для виртуального исследования применяется временная гибридная организация: в Kernel остаются exception/MMU/SVC и enforcement механизмы; Core и Security представлены отдельными ограниченными протокольными ролями и не получают ambient kernel authority. Дальнейшая замена этой организации требует сравнительных измерений TDB-01.

## 2. Точный минимальный срез

Новый отдельный build input создаётся из копии нужных ARMv7 исходников; основной `build/meilis.elf` не переписывается.

1. Kernel создаёт ровно один User-mode service domain через существующее MMU отображение.
2. Bootstrap domain может выполнить только версионированный bounded SVC control request. Неизвестный version/opcode, неверные длины, неразрешённая операция, указатель вне user mapping и обращение после revoke завершаются явным отказом без kernel read/write за разрешёнными границами.
3. Security-ready gate находится в Kernel test adapter: пока он не подтверждён корректным bootstrap request, sensitive request отклоняется. Он не является реальным Security service или trust root.
4. Kernel копирует request/reply через проверенные User mapping bounds; shared memory, DMA, raw sectors и глобальные paths отсутствуют.
5. User-domain exit/revoke освобождает test-domain mapping/pages. Новый запрос со старым generation-bearing token должен быть отклонён.
6. Один directed user program проверяет положительный маршрут и отрицательные маршруты. Результат выводится через существующий PL011, а acceptance запускает два независимых cold QEMU процесса.

## 3. Обязательная приёмка

Каждый запуск строит из copied inputs в новый output directory и выполняет:

- строгую C11/A32 компиляцию с `-Werror`;
- structural ELF inspection;
- два independent cold QEMU run с одинаковым логом;
- positive path: `bootstrap → security-ready → bounded request → copied reply → exit/revoke`;
- negative path: sensitive request до ready, invalid version/opcode/size, out-of-range user pointer, stale/revoked token;
- already-existing User-mode protection check: user read privileged image и RX write остаются rejected;
- сохранение первого failed attempt, если он возникнет, без перезаписи successful output.

## 4. Явные не-claims

Не доказываются и не меняются статусы U-11…U-18: нет multi-process scheduler, независимого Security service, unforgeable production capability ABI, durable Storage, filesystem, migration/export, cryptography/keys, package identity, hardware driver isolation, power-loss safety или независимого review. QEMU не является физическим доказательством.

## 5. Инструменты и физическая граница

Для данного disposable виртуального исследования разрешены только уже локально установленные Clang/LLD/Python/QEMU/Rust toolchain utilities. Это не выбор постоянного языка MEILIS, seed compiler или production toolchain и не разрешение установки зависимостей.

Физические действия остаются вне Stage 04: перед подключением, unlock, flash, RF/SIM операцией, покупкой либо иной работой с точным устройством требуется отдельный device-specific план с моделью, recovery route, stop conditions и явным подтверждением. Общее пожелание «делать всё необходимое» не создаёт безопасный конкретный boot/RF/recovery контекст.
