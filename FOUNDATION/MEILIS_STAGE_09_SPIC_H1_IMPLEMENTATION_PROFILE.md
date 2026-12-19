# Stage 09 — профиль реализации SPIC-H1

**Дата:** 2026-12-10  
**Статус:** `ЧАСТИЧНЫЙ HOST-ONLY CANDIDATE ПРИНЯТ; ПОЛНАЯ H1-ПРИЁМКА НЕ ВЫПОЛНЕНА`  
**Нормативный контракт:** [SPIC-1.0](MEILIS_STAGE_08_SERVICE_PROCESS_INTEGRATION_CONTRACT.md)  
**План приёмки:** [Stage 08 acceptance plan](../evidence/service-process-contract-2026-12-10/PLAN.md)  
**Полномочие:** D-13 C-01A…C-06A; D-15 §§1,4

## 1. Назначение и граница

`SPIC-H1` — следующий, исключительно локальный **host-only semantic candidate**. Его единственная задача — воспроизводимо проверить часть семантики SPIC-1.0 в доверенном сериализованном model harness до предложения какого-либо нового ARMv7/QEMU adapter. Это не реализация процесса, IPC транспорта или Security service и не может само по себе дать полное соответствие SPIC-1.0.

Кандидат не должен изменять canonical ELF, установленный Builder/ярлык, MEILFS01, N-01, пользовательские/production данные, frozen evidence, сеть, RF, загрузчик или физическое устройство. Допустимы только новый отдельный private experiment, copied inputs и disposable evidence output. Никаких загрузок или новых зависимостей.

## 2. Состав будущего candidate

Новая реализация, если начнётся, располагается отдельно в:

```text
system/virt-armv7/experiments/service_process/
```

и может читать только copied inputs следующих уже существующих private-model семантик:

```text
system/virt-armv7/experiments/authority/
system/virt-armv7/experiments/ipc/
system/virt-armv7/experiments/supervisor/
```

Ни один из этих исходников не становится public ABI или production service. Harness обязан сначала копировать все использованные inputs в новый output и записывать SHA-256 каждого фактически скомпилированного/интерпретированного файла в `result.json`. Результат с другими hash не продолжает ранее принятый запуск.

## 3. Зафиксированный H1-профиль

Все числа ниже — **только test fixtures**, не Lite/production quotas и не выбор ресурсо-политики.

| Параметр | Значение H1 | Значение |
|---|---:|---|
| protocol version | `1` | semantic tag, не wire/syscall ABI |
| services | 1 sensitive + 1 safe-recovery fixture | позволяет проверить fail-closed без DAG |
| live instance на service | 1 | replacement всегда имеет новый generation |
| sender identities | 2 | один разрешённый, один отказной fixture |
| request payload | 0…64 байта | copied bytes; pointer/packing не ABI |
| reply payload | 0…64 байта | copied bytes |
| outstanding/sender | 2 | включает unread terminal reply |
| target credit | 2 | включает queued/in-flight/unread reply |
| global requests | 4 | фиксированная тестовая граница |
| payload + reply bytes global | 256 + 256 | отдельные bounded counters |
| start attempts | 2 | fault → one bounded replacement, затем `FAILED` |
| retry delay | 1 logical tick | положительный; same-tick restart запрещён |
| deadline | absolute `uint64` logical time | `deadline <= now` истекает; backstep invalid |
| diagnostics | 16 events × 32 public metadata bytes | без payload, secret и raw capability bytes |

При достижении generation/order/time maximum slot/route должен быть retired, а не обёрнут. Если выбранная representation не может это доказать, candidate обязан отказаться до мутации состояния.

## 4. Отображение логических владельцев

| Роль SPIC | H1 fixture | Разрешённое наблюдение | Недопустимое утверждение |
|---|---|---|---|
| Kernel | trusted model boundary + private authority validator | проверка generation/rights/revoke в model | kernel enforcement, unforgeable capability, user-pointer validation |
| Core | serialized controller | lifecycle, route close, retry budget/backoff | процесс creation/teardown, scheduler, dependency orchestration |
| Security | explicit boolean/policy fixture | sensitive start/send deny while unavailable | independent service, consent/audit authority |
| Storage | outcome-only stub | terminal outcome never converted to saved success | filesystem, MEILFS01 write, durable commit |
| Client/service | trusted test actors | request/reply/cancel/fault/ready | authentication of hostile code |

`safe-recovery` имеет только заранее заданный status operation и не получает Storage/package/sensitive grant. `sensitive` не запускается и не получает новый sensitive route, пока Security fixture unavailable.

## 5. События и lifecycle

H1 использует исключительно явные вызовы harness, а не реальный timer/scheduler/process event:

| Событие | Источник | Допустимый переход |
|---|---|---|
| `start` | Core fixture с bootstrap authority | `CREATED/BACKOFF → STARTING` |
| `ready` | exact current instance fixture | `STARTING → ACTIVE` |
| `stop` | Core fixture | `STARTING/ACTIVE → STOPPING → EXITED` |
| `fault` | exact current instance fixture | `STARTING/ACTIVE/STOPPING → FAULTED → BACKOFF/FAILED` |
| `advance(now)` | monotonic harness clock | IPC expiry, затем один due restart |
| `reap` | Core fixture после route/capability cleanup | `EXITED/FAILED → REAPED` |

H1 обязан отвергнуть stale report, out-of-state report и report неизвестной/reaped service generation без изменения replacement. `STOPPING` закрывает intake до `EXITED`; старый queued/in-flight request не route-ится replacement instance и не replay-ится.

## 6. Authority, IPC и статус

- Bootstrap identity — единственный fixture, который может вызвать start; он не передаётся service/client.
- Core создаёт для каждого instance новый private scoped authority set. Делегирование может только удалить right/снизить byte/request bound и никогда не добавляет право или не меняет object.
- H1 использует copied request/reply data; не хранит caller pointer после submit.
- Все H1 вызовы non-blocking: `submit`, `receive`, `reply`, `take`, `cancel`, `advance`. Нет wait, wakeup, IRQ, fair scheduling или notification delivery.
- `cancel` до dispatch даёт `CANCELLED`; после dispatch запрещает delivery позднего reply, но не утверждает cancellation acknowledgement, preemption, rollback или exactly-once.
- `deadline <= now` даёт `TIMEOUT`, включая unread reply; reply deadline не продлевает.
- Квота проверяется до enqueue/dispatch. Unread terminal reply удерживает sender/global resource до `take`/sender close.
- Внешние status и precedence совпадают с SPIC-1.0 §7. `GONE` остаётся только internal semantic label.
- Storage stub допускает только scripted `COMMITTED`, `NOT_COMMITTED`, `UNCERTAIN`, `CORRUPT_OR_READ_ONLY`; он не хранит bytes на disk и не реализует reopen/query. Последний пункт фиксируется как **непокрытый prerequisite**, а не подменяется fake persistence.

## 7. Обязательная H1-приёмка

Перед кодом должен быть добавлен exact test matrix, но минимум включает:

1. version/opcode/size/deadline отказ и full state/output preservation;
2. Security unavailable: sensitive start/send deny, safe-recovery status-only route available;
3. start → ready → request copy → reply → take; изменение caller buffer после submit не меняет accepted bytes;
4. delegation attenuation, revoked current grant, stale replaced generation и reaped record;
5. each sender/target/global count+byte quota, unread reply accounting и cancellation-without-quota-bypass;
6. queued cancellation, in-flight cancellation, deadline expiry of queued/in-flight/replied, and immutable terminal status;
7. current fault → route revoke → positive-delay replacement → stale old report refusal; second fault → `FAILED`; no automatic replay;
8. `STOPPING` refusal of new submit and explicit cleanup/reap;
9. SPIC precedence collisions and diagnostic event shape/no-payload checks;
10. each Storage terminal status UI-eligibility check, with `UNCERTAIN` explicitly marked as no-retry/no durability proof.

Нужны strict C11 `-Wall -Wextra -Werror -pedantic` host build, ASan/UBSan, separately implemented Python oracle/event model, directed tests, at least two deterministic generated corpora with byte-identical repeat, and retained selected assertion-detected mutants. Это self-test, не independent review. ARMv7 compile/QEMU execution может быть добавлен только отдельным written slice plan после host result; он не является частью H1.

## 8. Stop conditions и non-claims

Остановиться и записать blocker вместо расширения объёма, если H1 потребует syscall/register ABI, task/process primitives, scheduler/timer policy, real Security decision engine, actual user pointer, shared memory/DMA, filesystem/FLUSH/power-loss claim, key/crypto, package/boot trust, new dependency или любой protected/physical change.

H1 не доказывает и не реализует Kernel enforcement, hostile caller isolation, processes/address spaces, real Core/Security/Storage services, public ABI, wait/wakeup, clock/timer, disk persistence, migration/backup, encryption, hardware, performance/energy, independent audit/review или готовность U-11…U-18. Existing private models and Stage 04/06/07 results stay separate and must not be relabelled as H1 acceptance.
