# MEILIS — текущий статус проекта

2026-12-20 · [Сборка из GitHub](docs/RESTORE.md). Проверены веб-интерфейс Builder и консоль ARMv7 в QEMU 10.0.13 на Linux. Остаются нативная сборка macOS, независимая проверка Docker и сверка не опубликованных локальных данных.

## 2026-12-11 · Stage 23 — G-10 private delivery-qualification model accepted

[Stage 23 contract](FOUNDATION/MEILIS_STAGE_23_DELIVERY_QUALIFICATION_CONTRACT.md) and [accepted copied evidence](evidence/delivery-qualification-2026-12-11/README.md) add only a bounded host candidate-manifest validator. Two cold runs match transcript SHA-256 `e87cdc60a0cd51bb24c08d90e8943795cdeac88e282ed0eec25bddef0c1e1dfd`; required-evidence bypass is detected. This is not a release, signing/provenance/licensing proof, installation, hardware qualification or independent review.

## 2026-12-10 · Stage 22 — G-09 private confidentiality/key-policy model accepted

[Stage 22 contract](FOUNDATION/MEILIS_STAGE_22_CONFIDENTIALITY_KEY_POLICY_CONTRACT.md) and [accepted copied evidence](evidence/confidentiality-policy-2026-12-10/README.md) add only a bounded host policy-state/refusal fixture with redacted audit shape. Two cold runs match transcript SHA-256 `1d2eacfae19194acaec1f2bd3f83c6db6c1383e62e4e34f3477b709d6997866d`; lock-state bypass is detected. No encryption, key management, secure deletion, confidential backup, Storage API/service or Kernel/QEMU integration follows.

## 2026-12-10 · Stage 21 — G-08 private resources/concurrency model accepted

[Stage 21 contract](FOUNDATION/MEILIS_STAGE_21_RESOURCES_CONCURRENCY_CONTRACT.md) and [accepted copied evidence](evidence/resources-concurrency-2026-12-10/README.md) add only a bounded host fixture for admission, reservation release, exhaustion, cancellation and per-object serialization. Two cold runs match transcript SHA-256 `932efa0cfaa65366468b8cbccc0be4e7885315a51790398cd442f16a207a150e`; byte-release bypass is detected. This is not a concurrent runtime, scheduler, IPC, fairness/isolation, Storage API/service or Kernel/QEMU integration.

## 2026-12-10 · Stage 20 — G-07 private migration/backup model accepted

[Stage 20 contract](FOUNDATION/MEILIS_STAGE_20_MIGRATION_BACKUP_CONTRACT.md) and [accepted copied evidence](evidence/migration-backup-2026-12-10/README.md) add only a bounded host fixture for immutable export/restore, integrity/version/identity refusal, monotonic restore and truthful no-op/conflict results. Two cold runs match transcript SHA-256 `66838745806ea999ab1aa63ecca6d428f540b18c2d455a595a9b5b2615927e46`; bundle-integrity bypass is detected. This is not actual migration, backup delivery, a format, encryption, durable restore, Storage API/service or Kernel/QEMU integration.

## 2026-12-10 · Stage 19 — G-06 private recovery-selection model accepted

[Stage 19 contract](FOUNDATION/MEILIS_STAGE_19_RECOVERY_CONTRACT.md) and [accepted copied evidence](evidence/recovery-selection-2026-12-10/README.md) add only a bounded host fixture for exact highest valid published selection, known-unpublished reservation and integrity/conflict refusal in read-only recovery. Two cold runs match transcript SHA-256 `38f1da6fd7d830ba7dc7f9b39661ab1fe5fe519fe40991e7a471c752cc276f5c`; full validation bypass is detected. This is not crash/restart, scan, repair, filesystem, power-loss/durable recovery, Storage API/service or Kernel/QEMU integration.

## 2026-12-10 · Stage 18 — G-05 private medium/transaction model accepted

[Stage 18 contract](FOUNDATION/MEILIS_STAGE_18_MEDIUM_TRANSACTION_CONTRACT.md) and [accepted copied evidence](evidence/medium-transaction-2026-12-10/README.md) add only a bounded host fixture for logical payload/descriptor/barrier/verify ordering, no-false-success `UNCERTAIN`, instance read-only latch and integrity-validated recovery. Two cold runs match transcript SHA-256 `5c9b77e00d29d217f92aba32d08ff969249c90c1392d040be2f07afb8cbe11b1`; descriptor-pair validation bypass is detected. `attempt-v1/` is retained as a non-acceptance test assertion defect. This is not a medium choice, filesystem, flush/power-loss/durability, Storage API/service or Kernel/QEMU integration.

## 2026-12-10 · Stage 17 — G-04 private Storage operation model accepted

[Stage 17 contract](FOUNDATION/MEILIS_STAGE_17_STORAGE_OPERATION_CONTRACT.md) and [accepted copied evidence](evidence/storage-operations-2026-12-10/README.md) add only bounded host semantics for validation, revoke/scope refusal, cancellation/deadline before dispatch, idempotent retry, same-ID retarget denial and no-side-effect outcomes. Two cold runs match transcript SHA-256 `77c5499f8f5bfc80c51399c36b3bcb66b60b86cc217d6d10658726e1c4111a1c`; a deadline-validation bypass mutation is detected. This is not a Storage API/service, filesystem, transaction/durability, real timer or Kernel/QEMU integration.

## 2026-12-10 · Stage 16 — G-03 private record/object binding accepted

[Stage 16 contract](FOUNDATION/MEILIS_STAGE_16_RECORD_OBJECT_BINDING_CONTRACT.md) and [accepted evidence](evidence/record-object-binding-2026-12-10/README.md) add a bounded fixture for exact record/reference/generation binding, replay refusal and monotonic revision. Two copied cold runs pass; object-binding bypass mutation is detected. This is not Storage integration, a format, filesystem, durable medium or Kernel enforcement.


[Stage 15 contract](FOUNDATION/MEILIS_STAGE_15_OBJECT_NAMESPACE_CONTRACT.md) and [accepted copied evidence](evidence/object-namespace-2026-12-10/README.md) now cover the bounded G-02 fixture. Two equal cold runs pass 10 checks; object-scope mutation is detected. Retained `attempt-v1/` and `attempt-v2/` are non-acceptance failures. No filesystem, Storage/API, Kernel namespace, QEMU or blocker claim follows.


## 2026-12-10 · Stage 14 — G-01 private authority model accepted

Private host-only [candidate](system/virt-armv7/experiments/principal_object_authority.py) and [accepted copied evidence](evidence/principal-object-authority-2026-12-10/README.md) now exercise all 10 planned checks. Two cold runs have matching transcript digest `63142f5a14b67234c5d563ca115ebd1a019a1dd486ab901d7edb14be33cca887`; 128 forged-authority cases refuse and an ancestor-revocation-bypass mutation fails deterministically. The fixture preserves stale-before-revoked precedence, attenuation-only delegation, recursive revocation, quota/expiry refusal, Security fail-closed handling, non-disclosing foreign scope refusal and bounded diagnostics.

It remains a trusted deterministic Python semantic fixture—not Kernel enforcement, a capability ABI, identity/namespace, Storage/API, process/IPC, Security service, QEMU/durability or independent review. U-11/U-15/U-12…U-18 remain BLOCKED; canonical ELF/protected artifacts are unchanged.

## 2026-12-10 · Stage 13 prerequisite audit and consistency records

Созданы [Stage 13 audit](FOUNDATION/MEILIS_STAGE_13_STORAGE_PREREQUISITE_AUDIT.md), [matrix Stage 05–13](FOUNDATION/MEILIS_STAGE_05_13_SEMANTIC_CONSISTENCY_MATRIX.md), [evidence integrity manifest](FOUNDATION/MEILIS_REPRODUCIBILITY_EVIDENCE_MANIFEST.md) и private [public-release readiness ledger](FOUNDATION/MEILIS_PUBLIC_RELEASE_READINESS_LEDGER.md). Они фиксируют 10 обязательных будущих gates между private fixtures и реальным Storage, проверяют отсутствие semantic contradiction в outcome/UI/validation rules и готовят публикационные prerequisites без внешнего действия.

Это только written/audit work: не выбраны Storage API, filesystem, on-disk format, лицензия, public platform или runtime route. U-11/U-15/U-12…U-18 и public release остаются BLOCKED.

## 2026-12-10 · Stage 12 — recovered-record binding accepted

Private host-only [model](system/virt-armv7/experiments/recovered_record_binding.py), directed suite and copied-input [accepted evidence](evidence/recovered-record-binding-2026-12-10/README.md) now satisfy the Stage 12 boundary. Two cold runs have equal transcript digest; all 9 check groups pass and a copied checksum-validation bypass is detected. `UNCERTAIN` remains non-success; only a new session observing an exact fully validated v2 candidate can expose `RESOLVED_COMMITTED`.

This is not Stage 10/11 runtime integration, a Storage API/service, filesystem, durable medium or QEMU result. The retained `attempt-v1/` is a failed harness output, not acceptance evidence. U-11/U-15 and U-12…U-18 remain BLOCKED.

## 2026-12-10 · Stage 12 — recovered-record binding contract specified

Созданы [узкий private contract](FOUNDATION/MEILIS_STAGE_12_RECOVERED_RECORD_BINDING_MODEL.md) и отдельный [acceptance plan](evidence/recovered-record-binding-2026-12-10/PLAN.md). Они разрешают только будущую host-only проверку: `UNCERTAIN` record commit остаётся non-success, а reopened candidate может стать saved UI лишь при exact ticket match и полной v2 record validation. Malformed/wrong-ID/wrong-revision/future-schema/corrupt/ambiguous recovery обязан оставаться unavailable-read-only.

Кандидат, исходники и acceptance output ещё отсутствуют. Это не объединяет Stage 10/11 runtime, не выбирает Storage format/API или MEILFS01 path и не авторизует QEMU. U-11/U-15 и U-12…U-18 остаются BLOCKED.

## 2026-12-10 · Stage 11 — private app-data record/authority/migration model PASS

После отдельного [контракта Stage 11](FOUNDATION/MEILIS_STAGE_11_APP_DATA_RECORD_CONTRACT.md) принят [fresh copied host-only output](evidence/app-data-record-contract-2026-12-10/README.md). Он ограниченно проверяет private v1/v2 envelope одного Organizer-style record: exact validation до migration/export/state mutation, deterministic v1→v2 in-memory migration, canonical v2 export, record-bound attenuating test handles/revoke, ID/revision invariants, 512-case malformed corpus и detected checksum-validation mutation. `UNCERTAIN` остаётся non-success.

Это не общий Storage API, MEILFS01/on-disk format, Organizer persistence, migration rollout, backup/export delivery или соединение с Stage 10 medium. Нет filesystem/disk/FLUSH/power-loss/durability, Kernel enforcement, processes/IPC, QEMU route или OS restart. U-11/U-15 и U-12…U-18 остаются BLOCKED; canonical ELF/protected artifacts не менялись.

## 2026-12-10 · Stage 10 — `UNCERTAIN → reopen/query` private host-only model PASS

Созданы отдельные [границы Stage 10](FOUNDATION/MEILIS_STAGE_10_STORAGE_REOPEN_QUERY_MODEL.md) и [fresh copied evidence](evidence/storage-reopen-query-2026-12-10-v2/README.md). Две изолированные copied Python-приёмки подтверждают только bounded in-memory semantics: каждый injected I/O fault остаётся `UNCERTAIN`, originating session read-only и не может query ticket; новый session возвращает `RESOLVED_COMMITTED`, `RESOLVED_NOT_COMMITTED` либо при corruption/ambiguity только `UNAVAILABLE_READ_ONLY`. UI success разрешён лишь после отдельного `RESOLVED_COMMITTED`, не задним числом для `UNCERTAIN`.

Это supplemental model, не интеграция в Stage 09 или runtime. Нет filesystem/disk/FLUSH/power-loss/durability, Storage service/API/IPC, Kernel enforcement, processes, QEMU route или OS restart. U-11/U-15 и U-12…U-18 остаются BLOCKED; canonical ELF/protected artifacts не менялись.

## 2026-12-10 · Stage 09 — extended partial SPIC-H1 host-only evidence

В новом, не заменяющем прежний, [fresh copied output](evidence/service-process-h1-extended-2026-12-10/README.md) расширен private C11 fixture: delegation attenuation и recursive revoke, `STOPPING → EXITED → REAPED`, per-sender/per-target/global request и payload/reply pressure, cancellation queued/in-flight/replied, bounded metadata diagnostics и Storage saved-success UI eligibility. Пройдены strict C11/ASan/UBSan, пять directed групп, два повторяемых Python lifecycle corpus по 4096 событий и fail-closed mutation. `UNCERTAIN` не превращается в saved success.

Результат остаётся `PARTIAL`: fixture H1 сам не содержит Storage `reopen/query`/durability; отдельный Stage 10 model не интегрирован в него. Python oracle намеренно независимо моделирует только lifecycle events. Это не Kernel enforcement, процессы, transport, scheduler/timer, independent services, public ABI или QEMU runtime; блокеры не снимаются. Canonical ELF/protected artifacts не менялись.


Предыдущий [baseline output](evidence/service-process-h1-2026-12-10/README.md) сохранён без изменений и остаётся доказательством более узкого подмножества. Новый output, а не он, покрывает delegation, stop/reap, metadata diagnostics и full fixture pressure; оба H1 outputs не включают Storage `reopen/query`/durability, а отдельный Stage 10 model не становится H1 integration proof.

Это не полное соответствие SPIC-1.0: отсутствуют Kernel enforcement, hostile isolation, процессы, scheduler/timer, IPC transport, independent Security/Storage и durable media. Новый ARM/QEMU adapter не авторизован этим результатом; U-11/U-15 и U-12…U-18 остаются BLOCKED. Canonical ELF и protected artifacts не менялись.

## 2026-12-10 · Stage 09 — bounded SPIC-H1 implementation profile specified

[SPIC-H1](FOUNDATION/MEILIS_STAGE_09_SPIC_H1_IMPLEMENTATION_PROFILE.md) fixes the next candidate as a private host-only semantic model: declared fixture bounds, logical time, nonblocking operations, owner mapping, lifecycle events, authority/IPC semantics, mandatory checks and stop conditions. It deliberately has no source tree, candidate, test matrix, or acceptance result yet. It cannot claim full SPIC-1.0 conformance because Kernel enforcement, processes, transport, real Security and Storage remain unavailable.

The next permitted work is creation of the separate copied-input H1 model and its exact acceptance matrix; no new ARM/QEMU runtime adapter follows from this profile. Protected artifacts and task states remain unchanged.

## 2026-12-10 · Stage 08 — service/process integration contract v1 specified

[SPIC-1.0](FOUNDATION/MEILIS_STAGE_08_SERVICE_PROCESS_INTEGRATION_CONTRACT.md) and its separate [copied/disposable acceptance plan](evidence/service-process-contract-2026-12-10/PLAN.md) now define, without implementation, lifecycle ownership, Kernel/Core/Security/Storage authority boundaries, generation/revocation, copied IPC v1, cancellation/deadline/backpressure, status precedence, restart/recovery limits, diagnostics and change control. It makes no ABI, scheduler, process, storage-format, time-source, hardware, durability, Security-review, or independent-review selection. No acceptance run exists.

This resolves a specification prerequisite only; it does not lift U-11/U-15 or U-12…U-18 from BLOCKED and does not promote Stage 04/05/06/07 or private models into production. The next code proposal must publish a bounded implementation profile against the plan before any new adapter or runtime work. No protected artifact changed.

## 2026-12-10 · Stage 07 — copied ARMv7/QEMU supervisor lifecycle adapter accepted

[Stage 07](FOUNDATION/MEILIS_STAGE_07_SUPERVISOR_SERVICE_SLICE.md) has bounded [retained copied evidence](evidence/supervisor-service-slice-2026-12-10/README.md). Authoritative fresh `accepted/` output passed ELF inspection and two identical cold ARMv7/QEMU processes: copied ELF `908be9190462c4e57f040beb8a7e742c755cc25349fab0d6403d0b160ecc821e`, transcript `8f6c0a927e09c10a4d62fe848363d4e6f29badc4cce463aef958e11646af8877`. It observes only a 16-byte test lifecycle route: malformed/stale refusal, copied first/second generation token replies, current ready/fault, bounded backoff/restart, stale reports and exhausted retry refusal, plus existing User protection checks. Failed `attempt-v1`/`attempt-v2` and earlier pre-acceptance passes are retained.

This is neither a process supervisor/scheduler/IPC implementation nor an independent Core/Security service, public ABI, real timeout/quota policy, Storage service, durability proof, hardware qualification or independent review. Canonical ELF remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; protected artifacts did not change. U-11/U-15 and U-12…U-18 remain BLOCKED. [Stage 08 SPIC-1.0](FOUNDATION/MEILIS_STAGE_08_SERVICE_PROCESS_INTEGRATION_CONTRACT.md) now defines the reviewable service/process boundary; the next prerequisite is its bounded implementation profile, not promotion of any private model or adapter.

## 2026-12-10 · Stage 06 — copied ARMv7/QEMU Storage outcome adapter accepted

Under [D-15](FOUNDATION/MEILIS_USER_DECISIONS.md), the bounded [Stage 06 plan](FOUNDATION/MEILIS_STAGE_06_STORAGE_SERVICE_SLICE.md) has [retained copied evidence](evidence/storage-service-slice-2026-12-10/README.md). A fresh copied build passed structural ELF inspection and two identical cold ARMv7/QEMU processes; copied ELF SHA-256 is `7d1ef072c4072f19cf8ccd318850d75a8aaf10712c2aa86f68701464c231f2a1`, and exact transcript SHA-256 is `cb0aecccfd87f53128c24abd264d640b72a74717811c9dd59342db816e18c8c7`.

The single test adapter observes only a bounded 16-byte User→Kernel request: malformed/pre-ready rejection; bootstrap; copied `COMMITTED`; attenuated-token `NOT_COMMITTED`; injected `UNCERTAIN` followed by no retry on that instance; in-memory adapter reset plus read of the prior committed value; revoked-token rejection; and prior User protection checks. It is not a public ABI or an independent Storage/Core/Security service, filesystem, MEILFS01 write path, disk/FLUSH/power-loss proof, OS recovery, process isolation, migration/backup, hardware qualification, or independent review. Canonical ELF and all protected artifacts remain unchanged; U-11/U-15 and U-12…U-18 remain BLOCKED.

## 2026-12-10 · Stage 05 — private Storage transaction/recovery contract accepted

The [Stage 05](FOUNDATION/MEILIS_STAGE_05_STORAGE_RECOVERY_SLICE.md) host-only conformance model is accepted in [retained copied evidence](evidence/storage-recovery-contract-2026-12-10/README.md). Two independent fresh copied Python processes passed `py_compile` plus five targeted tests with identical transcript SHA-256 `ab8347ebd452c96236f9e0ee8c9e3d801dfe23d0878344a4bda3ae0c57be9fc2`. The model proves only the narrow C-05/C-06 observation: scoped test rights and revocation, `COMMITTED` restart/export, preflight `NOT_COMMITTED`, phase-injected `UNCERTAIN` without false saved success or automatic retry, and corrupt/ambiguous recovery lockout.

This is an in-memory host model, not QEMU or OS storage recovery. It selects no filesystem/on-disk format or production durability contract and does not implement a common app-data API, Storage service, IPC, Security, migration/backup or process isolation. Canonical ELF, MEILFS01, N-01, Builder, user/production data, frozen evidence and physical devices were unchanged. U-11/U-15 and U-12 through U-18 remain BLOCKED; the next dependency is a separately approved runtime/service integration boundary, not promotion of this model.

## 2026-12-10 · Stage 04 — copied ARMv7/QEMU Kernel/Core/Security slice accepted

The [D-14](FOUNDATION/MEILIS_USER_DECISIONS.md) Stage 04 experiment is now accepted in [retained evidence](evidence/kernel-service-slice-2026-12-10/README.md). Fresh copied source/build `guest-v9` passed two identical cold QEMU processes; ELF SHA-256 `4c504fe54cc8faec451884d166e38514b22e552b2b2aef9f767733ec439c7e5e`. It uses the existing MMU/User-mode/SVC boundary for a bounded 16-byte request: fail-closed sensitive start, invalid version/opcode/length/out-of-range pointer refusal, bootstrap and copied reply, revoked test token, plus existing User privileged-image and RX-write denial. All failed harness/runtime revisions `attempt-v1`…`attempt-v8` are retained. The canonical ELF, installed Builder, user data, physical devices and frozen campaigns were not changed.

This is one directed Kernel test adapter, not an independent Core/Security service or production capability/syscall ABI. It does not close U-11…U-18; the next meaningful boundary is a separately scoped storage-only service/recovery path rather than repetition of this test.

## 2026-12-10 · Stage 04 authorized virtual Kernel/Core/Security slice

User direction is recorded as [D-14](FOUNDATION/MEILIS_USER_DECISIONS.md): implement the narrowly specified disposable [Stage 04](FOUNDATION/MEILIS_STAGE_04_KERNEL_SERVICE_SLICE.md) with existing local tools. The virtual arrangement is experimental hybrid only, not a selection of production kernel family. It permits an actual copied ARMv7/QEMU User-mode→Kernel bounded control-plane test with Security-ready gating and negative enforcement checks; it does not authorize canonical/installed/user-data changes or physical-device activity. U-11…U-18 remain blocked until such a slice is implemented and its still-larger dependencies are resolved.

## 2026-12-10 · Stage 03: частная ARMv7/QEMU-приёмка общих контрактов

После D-13 создан направленный copied ARMv7 fixture, не затрагивающий основной образ: [источник](system/virt-armv7/experiments/common_contract/GUEST_README.md), [evidence](evidence/common-contract-2026-12-10/README.md). Два независимых cold QEMU запуска PASS для fail-closed sensitive start, bounded lifecycle, attenuated/revoked test rights, bounded copied message и publish-only-on-`COMMITTED`; ELF SHA-256 `f20b74794dc4edd5a7d7b9dbe692fe4cf4103d4ff04db06c41364e0a7600b130`. Host-модель остаётся 4/4 PASS, `py_compile` PASS. Первая compile failure (`attempt-v1`: missing `puts` declaration) сохранена; `guest-v2` — авторитетен. Это один privileged fixture без MMU/caches, диска или main runtime, не QEMU kernel/service integration. U-11…U-18 всё ещё BLOCKED; kernel family/filesystem/DMA/crypto/physical target не выбраны.

## 2026-12-10 · Stage 03: частная модель утверждённых общих контрактов

Пользователь утвердил все шесть вариантов A в [D-13](FOUNDATION/MEILIS_USER_DECISIONS.md): разделение Kernel/Core/Security, fail-closed bootstrap, generation-bearing attenuating handles, copied bounded IPC control plane, scoped Storage commits и общий vocabulary статусов. На этом основании добавлена только [copied/disposable host-модель](system/virt-armv7/experiments/common_contract/README.md), объединяющая данные границы без изменений kernel/runtime/ELF/Builder/N-01/user data. Точечная self-acceptance: **4/4 PASS**, включая fail-closed sensitive start, lifecycle, attenuation/revoke/stale, IPC copy/version/size/backpressure/deadline/cancel, storage isolation и `COMMITTED`/`NOT_COMMITTED`/`UNCERTAIN`; `py_compile` PASS. Это не kernel IPC, процессы, unforgeable capabilities, durable storage или реализация Security. U-11…U-18 остаются BLOCKED до отдельного enforcement/integration evidence; kernel family/filesystem/DMA/crypto/physical target всё ещё не выбраны.

## 2026-12-10 · Stage 02: пакет минимальных общих контрактов утверждён

## 2026-12-10 · N-01: private graphical persistent note accepted

N-01a controller/recovery evidence is now composed with an opt-in **copied graphical ARMv7/QEMU build**. Real ramfb/QMP pointer input opened the organizer’s private note route, entered UTF-8 Cyrillic `темт` through the on-screen ЙЦУКЕН keyboard, showed dirty state, opened Dirty Close and cancelled back to the retained draft, then explicitly saved. A fully new QEMU process reopened the same disposable 262-sector volume; an independent byte oracle confirmed ID `1`, revision `1`, exact title/body. A second graphical edit/save produced exact ID `1`, revision `2`, title `темт`, body `темттемт`. Targeted graphical pre-I/O rejection and synthetic post-I/O FLUSH uncertainty are captured without a saved indication. [Evidence, PPM frames, exact disks and retained failed attempts](evidence/graphical-note-2026-12-10/README.md).

This remains one private note-only composition: RAM-only tasks/events/alarms are separate; it is not production storage, shared ABI, writable MEILFS01, migration/backup, authority/process isolation, physical durability, installed Builder update, canonical ELF replacement or independent review. The copied ELF is `0d73…e70409`; canonical ELF remains `944e…cdb`. Earlier N-01a fault/recovery proof is not replayed. All changes are local, uncommitted and unpushed. The next roadmap work is architectural contracts, not another expansion of this private writer.

## 2026-12-10 · U-36 переносимый запуск: проверка существующего контракта

Нового runtime-дефекта в проверенных сценариях не найдено, код запуска/guest/Builder не изменён. Добавлены **27 opt-in tests×3 PASS** для exact start.py из реального fixture ZIP: ELF digest-before-disk, статические disk guards/links/размер/tag, сохранность payload/metadata, cwd с пробелами/кириллицей, argv/display/exit/no arbitrary CLI forwarding. Четыре сценария на прогон исполняются отдельным Python child с private fake QEMU; настоящий QEMU/GUI не запускался. **93 прежних Python tests и10 distinct syntax-compiled assertion mutants PASS.** `--check` остаётся headless запуском QEMU, не режимом только проверки. Не новая package/platform/physical/review/security/TOCTOU/disk-write durability qualification. Все46 статусов/gates/Mind-last/production/installed/canonical сохранены, U-36/U-42 IN_PROGRESS. [Контракт](OS-BUILDER/docs/PORTABLE_LAUNCHER_TESTS.md), [evidence](evidence/portable-launcher-2026-12-10/README.md).

## 2026-12-10 · U-36 переносимый ZIP: проверка длины записи

Воспроизведены9 baseline assertions: неверный write-count не мешал публикации ZIP; отдельное наблюдение байтов подтвердило7 невалидных архивов из9 случаев (два случайно читаемы). Private delegating writer теперь требует count==len(data) для каждой записи ZipFile, иначе OSError до replace с прежним cleanup. **13 новых real-ZIP tests,133 Python tests×3,31 nonempty-write fault sweep,8 unique syntax-compiled assertion mutants, свежий actual crate98 passed1 ignored/locked-offline lib check PASS.** Успешные baseline/fixed fixture ZIP побайтно равны при одинаковых timestamps/metadata. Первая observation harness ошибочно ожидала8 невалидных архивов; partial attempt сохранён, v2 фиксирует фактические7. Не field macOS/полная package/GUI/QEMU/physical/review qualification, не dishonest full-count/crash/hostile-FS/durability/rollback defense. Guest57/installed/production/canonical/all46 statuses/gates/Mind-last сохранены; U-36/U-42 IN_PROGRESS. [Контракт](OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md), [evidence](evidence/portable-write-count-2026-12-10/README.md).

## 2026-12-10 · U-09 календарь: переходы внутри последнего года

Воспроизведены11 baseline assertions: календарь останавливался в январе2105, хотя диапазон включает весь2105 год. Единственное runtime-изменение — forward guard разрешает январь→…→декабрь2105, не переходя в2106. **155598 grouped checks×3 strict ASan/UBSan, независимые49673 Python datetime dates/1632 месяца в каждую сторону и10 unique compiled assertion mutants PASS.** Exact date/controller bodies, stub rendering/platform; исходные compile/missing-source harness failures сохранены. Свежие copied OS32/32+private persistence/reproducibility и Builder57 closure/compile/ELF/console boot PASS; два свежих ELF одинаковы, canonical сохранён отдельно. Не новый framebuffer/physical/AppKit/GUI/package/review PASS, не persistence/delivery/timezone/storage contract; U-09/U-42 IN_PROGRESS, все46 статусов/gates/Mind-last/production/installed сохранены. [Контракт](system/virt-armv7/ui/CALENDAR_NAVIGATION.md), [evidence](evidence/calendar-navigation-2026-12-10/README.md).

## 2026-12-10 · U-40 Undo: история и владелец поиска

Четыре baseline assertions воспроизвели отмену чужого поиска бота при Undo. Минимальная правка учитывает владельца поиска; прежний Undo хода человека вместе с ответом бота сохранён. **26800 grouped history/ownership checks×3 ASan/UBSan, пять прежних игровых suites×3,10 unique compiled assertion mutants, две одинаковые directed ARM builds/cold runs PASS.** Проверены ёмкость64/129 ходов/все64 Undo, ветвление, capture chains/free-stop/give-away, promotion при полной истории, другая игра/настройки/no-save. Свежие copied OS32/32+private persistence/reproducibility и Builder57 closure/compile/ELF/boot PASS; два свежих ELF одинаковы, canonical сохранён отдельно. Первый ARM link failed на отсутствующем adapter memcpy4, исправлен только частный v2 adapter; failed attempt сохранён. Ошибочная попытка review с invalid session не запустила child, независимого review нет. Не physical/AppKit/render/package acceptance, persistence, process enforcement или полные tournament rules. Все46 статусов/gates/Mind-last/production/installed сохранены, U-40/U-42 IN_PROGRESS. [Контракт](system/virt-armv7/ui/GAME_HISTORY.md), [evidence](evidence/game-history-ownership-2026-12-10/README.md).

## 2026-12-10 · U-36 ELF staging: проверка длины записи

В fault-injected stream воспроизведены8 assertion failures: обрезанный ELF публиковался под SHA полного источника. Теперь `prepare` требует write-count==len(data) до replace/portable, иначе OSError и прежний best-effort cleanup.9 новых opt-in tests, **120 Python cases×3, свежий actual crate98 passed1 ignored/offline lib,8 unique Python syntax-compiled assertion-detected mutants PASS.** Baseline runner ошибочно считал текст assertion дважды; raw outputs отдельно классифицированы без replay. Не полевой macOS short-write, не защита ZIP/dishonest counts/source TOCTOU/crash/hostile-FS/rollback; guest/native/QEMU/GUI не повторялись.330 source/doc paths/31 predecessors/protected inventories/all46 statuses/gates/Mind-last сохранены; U-36/U-40/U-42 IN_PROGRESS. [Контракт](OS-BUILDER/docs/PROJECT_ELF_STAGING_CLEANUP.md), [evidence](evidence/elf-staging-write-count-2026-12-10/README.md).

## 2026-12-10 · U-36 resume: SQLite error и собственный preview child

Пять baseline child-liveness assertions подтвердили: поздний отказ profile SQLite оставлял собственный preview работающим. Private post-save callback теперь удерживает direct child до успешного AppState/open/lock/UPDATE; ошибка → best-effort kill/wait и исходная ошибка, успех → waiter. **10 новых Unix exact-body tests, actual crate98 passed1 ignored×3 + offline lib,8 unique compiled test-detected mutants PASS.** Partial mutations-v1 global-match tooling failure сохранён, v2 авторитетен. Опубликованная квитанция/ранние файлы/DB initialization могут остаться: это не storage rollback/crash/descendants/kill-failure guarantee. Actual start/unpack/QEMU/GUI/device не проверялись; прежние guest32/57 не повторялись.329 source/doc paths/30 predecessors/production56/installed5/canonical/all46 statuses/gates/Mind-last сохранены, U-36/U-40/U-42 IN_PROGRESS. [Контракт](OS-BUILDER/docs/RESUME_DATABASE_CHILD.md), [evidence](evidence/resume-database-child-2026-12-09/README.md).

## 2026-12-09 · сводная локальная регрессия после ZIP/ELF cleanup

Без новых runtime-изменений: **111 Python tests×3, native67 synthetic strict compile, fresh OS32/32 QEMU + private persistence/reproducibility, embedded57 closure/compile/ELF/console boot PASS**. Два свежих ELF одинаковы; прежний canonical сохранён отдельно. Builder88/1 + offline lib только ссылка на предыдущий зафиксированный этап, не новый запуск.327 source/doc paths/29 predecessors/production56/installed5 защищены; физический ввод/AppKit/mouse/GUI/package/device/security не квалифицированы, независимого review нет. Все46 ID/статусы/gates/Mind-last неизменны, U-36/U-40/U-42 IN_PROGRESS; это не завершение MEILIS и не утверждение, что исчерпана вся локальная работа. [Результаты](evidence/local-regression-closeout-2026-12-09/README.md), [оставшиеся prerequisites](evidence/local-regression-closeout-2026-12-09/REMAINING.md).

## 2026-12-09 · U-36/U-42 project ELF — bounded staging cleanup

Воспроизведены6 baseline assertions: `prepare` оставлял неопубликованный временный ELF после ошибок. Минимальный owned-path `finally` до успешного rename; original error/прежний ELF/посторонние файлы сохранены, unlink best-effort. **14 новых +14 прежних ZIP tests×3/8 syntax-valid assertion mutants/actual crate88 passed1 ignored + offline lib/embedded57 compile-ELF-boot PASS.** Частичный mutations-v1 (неожиданная mock allocation) сохранён, свежие v2 авторитетны. Не crash recovery/hostile-FS/multi-artifact rollback: опубликованный ELF остаётся при поздней ошибке архива; layout/log не откатываются. Guest/installed/production/canonical/gates/Mind-last неизменны, U-36/U-40/U-42 IN_PROGRESS. [Контракт](OS-BUILDER/docs/PROJECT_ELF_STAGING_CLEANUP.md), [evidence](evidence/project-elf-staging-cleanup-2026-12-09/README.md).

## 2026-12-09 · U-36/U-42 portable ZIP — bounded failure cleanup

Воспроизведены8 baseline assertions: `phone_project.portable` оставлял временный ZIP после ошибок. Minimal owned-path `finally` cleanup до успешного rename; прежний опубликованный bundle/посторонние файлы и original error сохранены, unlink OS errors best-effort. **14 tests×3/8 unique syntax-valid assertion mutants/actual Builder88 passed1 ignored + offline lib/embedded57 compile-ELF-boot PASS.** Baseline-v1 helper collision и partial mutations-v1 oracle-order issue сохранены отдельно, не PASS. Guest/format/receipt/SQLite/installed/production/canonical неизменны; не crash recovery/hostile-FS/full-package acceptance. U-36/U-40/U-42 IN_PROGRESS/gates/Mind-last сохранены. [Контракт](OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md), [evidence](evidence/portable-archive-cleanup-2026-12-09/README.md).

## 2026-12-09 · U-42 MINI/MEILFS01 — test-only conformance

**24 tests×3,512 MINI+256 MEILFS01 generated fixtures/run,8 unique syntax-valid writer assertion mutants PASS.** Independent bytes/offsets/padding/CRCs, count/name/text/size boundaries, source preservation and real CLI exclusive-output checks on disposable paths. Production defect не найден: packers/guest/runtime/index неизменны; новый QEMU/Builder/package/physical PASS не заявлен. Не writable storage/crash-atomicity/trust/security qualification. Canonical/installed/production/gates/Mind-last сохранены, U-42 IN_PROGRESS. [Контракт](OS-BUILDER/docs/BINARY_PACKER_TESTS.md), [evidence](evidence/binary-packer-conformance-2026-12-09/README.md).

## 2026-12-09 · U-36 ELF inspection — границы файла

Исправлен воспроизведённый дефект `image.inspect`: ELF без загрузочных байтов проходил проверку. Добавлены проверки ELF32 header/table и file-size/memory-size/file-range перед прежними memory-layout checks. **22 baseline assertion failures → 16 tests ×3 / 4096 oracle ranges за прогон / 8 source mutants PASS**. Изолированная регрессия32/32+persistence/reproducibility и Builder57 compile/boot; offline crate88 passed1 ignored/check PASS. Regression-v1 сохранил ошибочное harness-требование равенства старому canonical; свежий v2 сравнивает сборки до/после правки. Не loader/trust/ABI/security qualification; guest/installed/production/canonical не заменены. U-36 IN_PROGRESS, gates/Mind-last сохранены. [Контракт](OS-BUILDER/docs/ELF_INSPECTION_BOUNDS.md), [evidence](evidence/elf-inspection-bounds-2026-12-09/README.md).

## 2026-12-09 · U-36 preview receipt failure — owned child cleanup

Пять baseline assertions подтвердили: `open_saved` возвращал ошибку записи/rename квитанции, оставляя собственный preview-процесс работающим. Теперь передача фоновому waiter происходит только после сохранения; при ошибке прежний best-effort kill/wait собственного direct child и возврат прежней ошибки. **8 новых Unix tests, actual crate 88 passed/1 ignored ×3**, exact-body adapter с изолированным `/bin/cat`, без actual start/QEMU/GUI/production DB. Успех сохраняет живой child/JSON/PID/metadata, pre-start errors не запускают child. Не process-tree supervisor/атомарное сохранение/гарантия при отказе kill/wait; поздний resume SQLite failure вне scope. U-36 IN_PROGRESS; guest/canonical/installed/as-built/профиль/ярлык/gates/Mind-last сохранены. [Контракт](OS-BUILDER/docs/PREVIEW_CHILD_HANDOFF.md), [evidence](evidence/preview-receipt-child-2026-12-09/README.md).

## 2026-12-09 · U-40/U-42 special chess transitions — test-only

Добавлен opt-in `test_chess_special.c`: **326 fixture/probe/controller checks ×3 ASan/UBSan**, рокировки обоих цветов/сторон, права/препятствия/шах, en passant/self-check/expiry/byte-preserving legality probes, четыре превращения и фактический controller undo/pending choice в двух ориентациях. Две идентичные directed ARM builds/два cold QEMU и11 compiled assertion mutants PASS с exact headers и stub graphics/timer/save. **Дефект runtime не воспроизведён, runtime/board/save/build.rs57 не изменены**. Это не повтор 6338 позиций/perft, не full tournament rules/реальный rendering/physical input/package/review. Host-v1 остановлен unsupported LeakSanitizer; v2 PASS, v3 отдельно усиливает независимый promotion-button oracle; исходы сохранены. U-40/U-42 IN_PROGRESS, все gates/Mind-last/installed/production/canonical сохранены. [Покрытие](system/virt-armv7/ui/CHESS_SPECIAL_TESTS.md), [evidence](evidence/chess-special-transitions-2026-12-09/README.md).

## 2026-12-09 · U-36 rejected project updates — bounded source-only fix

В `project_manager::update` воспроизведены **семь baseline assertions**: при отказе SQLite файлы проекта уже перезаписаны. Один вызов file writer перенесён после успешного начала SQL transaction, metadata UPDATE/count и operation log, перед прежним commit. **12 новых tests, полный actual crate 80 passed/1 ignored ×3**: in-memory SQLite/owned temp projects, active transaction/query_only/ABORT/FAIL/IGNORE/log refusal/trigger rollback, static file guards/success/TOML/other project/manifest ordering. Это защита от ранних SQL отказов, **не** atomic files+SQLite: partial write/COMMIT failure/power loss/concurrent hostile FS не решены. U-36 IN_PROGRESS, gates/Mind-last неизменны; production/frozen SQLite не открывались, canonical/installed/as-built/ярлык не заменены. [Контракт](OS-BUILDER/docs/PROJECT_UPDATES.md), [evidence](evidence/project-update-order-2026-12-09/README.md).

## 2026-12-09 · U-40 Close/remove RAM cleanup — bounded PASS

Пять baseline assertions воспроизвели остатки доски/history/управления/search и отмену чужого поиска. Минимальная source-only правка `end_game`: volatile full-byte clear целевой доски/64 history и target controls; сохранены другая игра и game_mode. Shared nodes/counters очищаются при idle/target owner, чужой активный поиск сохраняется; Home ничего не стирает. **ASan/UBSan ×3, 5712 cleanup checks/run плюс три прежних suites ×3, 12 compiled assertion mutants, две одинаковые directed ARM builds/runs; свежие actual OS 32/32+scratch persistence/reproducibility и Builder57 closure/compile/boot PASS.** Две identical real-OS fixture builds/четыре QMP cold runs: ELF-address read-only RAM dumps подтвердили Home retention/target zero/cross-game-search preservation/owner-stack zero/catalogue confirmation/remove, кадры и RAM повторяемы по disk mode. seed_state оптимизирован из actual-OS ELF: QMP его отдельно не наблюдает, source/host/directed ARM checks сохранены; первый observer failure отдельно. Private disk bytes равны до/после Home+Close; new-game/remove намеренно сохраняют конфигурацию, не whole-scenario no-write. Только copied legal played fixtures/volume tag, не physical/AppKit/package/device/process enforcement/all-copy secrecy/independent review. U-40 **IN_PROGRESS**, gates/Mind-last неизменны; canonical/installed/ярлык/as-built/production сохранены. [Контракт](system/virt-armv7/ui/GAME_LIFECYCLE.md), [evidence/audit](evidence/game-close-cleanup-2026-12-09/README.md).

## 2026-12-09 · U-40 real ramfb draw-screen follow-up — bounded PASS

Без новых runtime-правок: **две identical ARM builds, четыре cold QMP runs** (дважды без диска/дважды с private MEILUI01). Настоящие ramfb/font/pieces/kernel/virtio pointer; полный status band побайтно совпал с отдельно реализованным Python atlas/blend oracle на том же font data. Terminal taps не меняют кадр/turn, Home→reopen сохраняет его, Undo восстанавливает active frame, повторный ход снова даёт ничью, Close→reopen показывает меню. Кадры повторяемы внутри каждого disk mode, final private disk bytes unchanged; это не transient-write trace. Compiled wrong-text mutant дошёл до move1 и ожидаемо провалил pixel oracle. Начальная K+B/K-позиция/вид и volume tag заданы только в тестовой копии; не full replay/production setup. Первый build failure (missing volume_tag) сохранён. Это приёмка одной light 480×800 QEMU fixture, не physical/AppKit/package/device/всех тем/производительности; независимого review нет. U-40 **IN_PROGRESS**, storage/authority/hardware gates и Mind-last сохранены; canonical/installed/ярлык/as-built/production не заменены. [Evidence/audit](evidence/dead-material-render-2026-12-09/README.md), [контракт](system/virt-armv7/ui/DEAD_MATERIAL.md). Ранее принятые 32/32/Builder regressions ниже относятся к предыдущему неизменённому runtime-этапу, не повторялись.

## 2026-12-09 · U-40 limited dead-material draws — bounded PASS

Автоматическая шахматная ничья добавлена только для K/K, K+B/K, K+N/K и bishops-only с одинаковым цветом всех полей слонов; не полный dead-position solver/validator. Сохранены board layout/wins ±1/stalemate2/шашки; новый draw3 отдельно отображается и оценивается ботом в ноль. Baseline: четыре assertion failures. Final **ASan/UBSan ×3, 146403 predicate/leaf checks/run, actual bot/controller/undo/no-save, 10/10 compiled assertion mutants**; directed exact-header ARM две identical builds/runs со stub drawing/platform. Actual OS **32/32 плюс scratch persistence/reproducibility, 57-file Builder closure/compile/boot**: subprocesses PASS, wrapper wording check failed; separate readback без повторного исполнения подтвердил outputs/121 source files/ELF. Ранние fixture/harness/report failures сохранены. UI text actual atlas metrics fit, не screenshot/physical/AppKit/package qualification; независимого review нет. Сохранения партий/repetition/move-count/full tournament rules нет; **U-40 IN_PROGRESS**, остальные gates/Mind-last неизменны. Canonical/installed/ярлык/as-built/production не заменены. [Evidence/audit](evidence/dead-material-draws-2026-12-09/README.md), [контракт](system/virt-armv7/ui/DEAD_MATERIAL.md).

## 2026-12-09 · Startup log guards — bounded U-36 PASS

Три unbounded read startup logs заменены private regular-file reader: ≤2 000 000 байт приняты/≤2 000 001 наблюдаются. Missing остаётся empty, прочие ошибки идут через прежний owned-child kill/wait; serial boot/prompt, portrait frame, strict UTF8, lossy 4000-character diagnostic, deadline/cadence сохранены. Baseline copied actual crate: 3 passed/6 assertion failures; final **68 passed/1 ignored ×3, 10 новых тестов, 12/12 compiled assertion mutants**, offline lib check PASS. Helper tests/structural integration, не actual start/GUI/QEMU/process-cleanup proof; independent review отсутствует. 457 prior logs, max 143061 bytes — только observational compatibility. Форматы/SQLite/guest/installed/production unchanged; не hostile-FS races/disk quota/storage/trust/завершение U-36. [Evidence/audit](evidence/startup-log-guards-2026-12-09/README.md), [контракт](OS-BUILDER/docs/STARTUP_LOGS.md). Все gates и Mind-last сохранены; следующий scope — только новый конкретно воспроизведённый дефект, не повтор frozen tests.

## 2026-12-09 · Resume receipt guards — bounded U-36 PASS

Чтение unversioned last-screen.json ограничено 65 536 байтами (наблюдается ≤65 537); static regular-file и sha256/session/bank/tag checks выполняются до unpack/launch/database. Unknown metadata и bank ≠ session сохранены; managed_directory по-прежнему может подготовить каталоги до чтения. Baseline extracted original reader: шесть assertion failures; final actual crate **58 passed/1 ignored ×3, 15 новых тестов, 12/12 compiled assertion mutants**, offline lib check PASS. Ordering проверен structural source test, не запуском resume; writer dictionary — AST-only compatibility. Форматы/SQLite/guest/installed/production неизменны. Не hostile-FS races/atomic storage/trust/GUI/package/device или завершение U-36; независимого review нет, gates/Mind-last сохранены. [Evidence/audit](evidence/resume-receipt-guards-2026-12-09/README.md), [контракт](OS-BUILDER/docs/RESUME_RECEIPTS.md). Далее — read-only assessment оставшихся start-log/snapshot boundaries; новая правка только после конкретного воспроизведённого дефекта.

## 2026-12-09 · Managed project manifest guards — bounded U-36 PASS

Общий loader managed project.json допускает schemaVersion=1 и до 65 536 байт, считывая максимум 65 537; open повторно не читает манифест. Отказ происходит до open log/update writes/delete staging. Baseline: шесть assertion failures; final actual crate **43 passed/1 ignored ×3, 16 новых тестов, 12/12 compiled assertion mutants**, offline production-lib check PASS. Exact-boundary/short reads/errors/unsupported/malformed/static path/ID/no-write и прежние importer/CRUD/SQLite tests сохранены. Manifest v1/SQLite v2/config.toml не изменены; unknown fields по-прежнему допускаются, update не обещает их сохранять. Это не race-free filesystem security, storage transaction/migration/backup, GUI/package/device acceptance или завершение U-36. Guest/canonical ELF/installed/production не менялись; независимого review нет, gates/Mind-last сохранены. [Evidence/audit](evidence/project-manifest-guards-2026-12-09/README.md), [контракт](OS-BUILDER/docs/PROJECT_MANIFESTS.md). Далее — source-only audit оставшихся screen/snapshot boundaries с synthetic fixtures, без нового storage format.

## 2026-12-09 · U-08 reduced panel effects — bounded PASS

Добавлен обратимый **RAM-only** режим непрозрачных панелей: Settings и панель оформления переключают общий флаг, не стирая effects/material/strength и не вызывая emit/save/HOME4. Home/Close сохраняют системный режим, новый boot сбрасывает. Acceptance-v4: **3 × 100 000 actual-body ASan/UBSan transitions, 7/7 compiled assertion mutants, actual guest 32/32 плюс scratch persistence/reproducibility**, 22 identical fixture files. С диском/без: три стиля, группы/папки/шторка/оформление, по девять enabled style/nav Home-retain/Close-wipe сочетаний; прежние host/input runtime/organizer/groups и legacy/current controls PASS. Ранние oracle failure/v2 PASS/timeout v3 сохранены отдельно. Не persistent preference, все эффекты ОС, измеренная экономия энергии/RAM/latency, Lite, physical/AppKit/GUI/package/device приёмка; независимого review нет. Canonical ELF/installed Builder/ярлык/as-built/production не заменены. U-08 IN_PROGRESS; U-07 импорт значков/U-40 сохранение партий/solar providers отсутствуют, storage/process/authority/hardware gates и Mind-last сохранены. [Evidence/audit](evidence/reduced-panel-effects-2026-12-09/README.md), [контракт](system/virt-armv7/ui/REDUCED_EFFECTS.md). Далее — отдельный ограниченный audit project manifest version/content guards в U-36, не новый storage format.

## 2026-12-09 · Existing Preview import — bounded host PASS

Исправлен существующий HOME2/3/4 импортёр Builder: флаги только ASCII 0/1, последняя numeric HOME unknown/incomplete запись не откатывается к старой, чтение реально ограничено 2 000 001 байтом с rejection >2 000 000. Baseline actual crate сохранил 3 assertion failures; final **27 passed/1 ignored ×3, 13 import tests, 50 000 corpus/run, 8/8 compiled assertion mutants**. Существующие Screen validation и compare-and-import transaction сохранены; rejection/stale/changed log без записей, icons/photo/colours/device/other project сохранены. U-36 IN_PROGRESS; не новый формат, hostile-filesystem security, backup или GUI/package acceptance. Guest/native/build.rs/canonical ELF/installed/ярлык/as-built/production не менялись; production/frozen SQLite не открывались. Независимого review нет, process/storage/authority/hardware gates и Mind-last неизменны. [Evidence](evidence/preview-import-validation-2026-12-09/README.md), [контракт](OS-BUILDER/docs/PREVIEW_LAYOUT_IMPORT.md). Далее — audit U-07/U-08/U-40 без произвольного расширения storage.

## 2026-12-09 · Offline source-input inventory — bounded PASS

Добавлен opt-in developer helper для существующего 57-file списка `build.rs`, без интеграции в Cargo/GUI/runtime. Final isolated host-v3: **43 теста × 2, deterministic snapshots/local pin MATCH, 8/8 assertion mutants PASS**; ранние ошибки тестовых фикстур сохранены. Strict literal/schema/unknown/path/case/duplicate/size checks, no-follow/nonregular/hardlink rejection; trusted quiescent POSIX root, не atomic hostile-race/security boundary. Это byte identity, **не подпись, лицензия, полная build closure или feature-tested compatibility**. U-34 IN_PROGRESS только как prerequisite; U-35 repository/resolver/download/install NOT_STARTED, Rust capabilities не изменены. Runtime/canonical ELF/installed Builder/ярлык/production не менялись; новых QEMU/package/device результатов нет, независимого review нет. U-12/U-13/U-14/U-18 BLOCKED, Mind последний NOT_STARTED. [Evidence/audit](evidence/offline-input-inventory-2026-12-09/README.md), [контракт/команды](OS-BUILDER/docs/OFFLINE_INPUT_INVENTORY.md). Следующий безопасный проход — аудит оставшихся локальных prerequisites U-07/U-08/U-36/U-40 без расширения storage/authority/hardware gates; внешний repository требует отдельного trust/recovery контракта.

## 2026-12-09 · Existing task cleanup — bounded PASS

`task.c` теперь отклоняет inactive step до MMU/timer/User entry; baseline failure сохранён. Exact-source host-v2 strict ASan/UBSan/repeat и 9/9 assertion mutants PASS: все 1024 valid lengths/invalid bounds, allocation rollback, full-page wipe, pause/resume/close/exit/fault/timeout/relaunch/context/maps. Тот же directed C дважды прошёл в original-header ARM control-plane harness, но **MMU/timer/User entry там тоже mocks**, не enforcement. Отдельная actual OS regression 32/32 плюс прежний scratch persistence/reproducibility и два exact-source cold boot PASS. Shared sync/async state остаётся private serialized API; не полная процессная модель/независимый review. Canonical ELF/installed Builder/ярлык/production не заменены, U-12/U-13/U-14/U-18 BLOCKED, Mind последний NOT_STARTED. NEXT — read-only audit существующих offline manifests/profiles/inventory для bounded U-34/U-35 без сети/установки. [Evidence](evidence/task-cleanup-2026-12-09/README.md).

## 2026-12-09 · Existing early-page release hygiene: isolated PASS

- В существующем `pages.c` вся освобождаемая страница volatile-обнуляется после проверок и до `owner=0`; boot self-check проверяет полные страницы и нули сразу после release. API/ARM addresses/boot-record ABI/owner semantics не менялись; не новый allocator или process/security enforcement.
- **Host-v3 PASS:** exact pages.c с явно adapted host header (rebase/uintptr_t, не original ABI), strict ASan/UBSan, 16 masks/4095 offsets/full-byte comparisons/canaries, 200000 unique corpus steps с повтором (400000 выполненных). 8 mutants обнаружены: **7 assertions, 1 SIGBUS/UB crash**, не восемь assertions; failed host-v1/v2 сохранены. LSan disabled, независимого review нет.
- **Original-header ARM/QEMU PASS:** две идентичные clean builds/два cold boots; отдельный no-wipe mutant дважды останавливается на ERROR PAGES. Regression 32/32 плюс прежний isolated scratch persistence PASS. Новый ELF только в evidence; canonical ELF/installed Builder/ярлык/production не заменены.
- **U-12/U-13/U-14/U-18 BLOCKED**, storage/delivery/hardware gates сохранены; Mind последний NOT_STARTED. Следующий bounded prerequisite — аудит существующих task launch/close/failure cleanup и отдельные resource-return tests, не полная процессная модель. [Evidence](evidence/early-page-hygiene-2026-12-09/README.md).

## 2026-12-09 · Private supervisor/restart budgets: host-only PASS

- Отдельная trusted serialized модель на неизменных authority/IPC: 4 службы, 1…4 попытки на явную recovery-эпоху, fixed backoff, startup/health lease, fresh domain/endpoint, stop/remove/crash/watchdog cleanup. Readiness/heartbeat/stop не восполняют бюджет, старые lifetime reports отвергаются, IPC не переигрывается.
- **Final run-v2 PASS:** strict C11 Clang ASan/UBSan, 2 × 100000 control-plane oracle transitions с повтором (400000 C executions), 390 полных snapshots/seed, 8/8 targeted mutants. Directed Q/I/R cleanup, domain/object/grant/endpoint exhaustion и partial cleanup, simultaneous leases/resource recovery/zeroed replacement root, generation retirement и uint64 limits PASS. ARMv7 **compile-only**, без supervisor link/boot/runtime; LSan disabled, независимого review нет.
- Не запускает реальные службы/процессы, не kernel enforcement/public ABI/architecture adoption; runtime/Builder не менялись. **U-12/U-13/U-14/U-18 BLOCKED**, Mind последний NOT_STARTED. Следующий безопасный код — очистка при освобождении существующих early pages с host и отдельной QEMU-проверкой, без нового allocator/снятия process gates. [Evidence](evidence/supervisor-lifecycle-2026-12-09/README.md).

## 2026-12-09 · Частная IPC lifecycle модель: host и отдельный ARMv7 harness

- Ограниченный copy request/reply: 4 endpoints, 16 slots, 64 байта в каждом направлении, квоты/credits, FIFO, поколения, cancel/timeout/revoke/close и очистка unread replies. Только trusted serialized harness; не kernel IPC, реальные процессы или утверждённый ABI.
- **PASS run-v2:** strict Clang ASan/UBSan, два seed × 100000 oracle transitions, каждый повторён (400000 C executions), полные snapshots 390/seed, все длины 0…64 и copy independence, 8/8 targeted mutants обнаружены. LeakSanitizer отключён как неподдерживаемый; независимого review нет.
- **PASS guest-v2:** тот же directed C suite скомпилирован/связан и дважды прошёл в отдельном ARMv7 Cortex-A15/QEMU ELF. Это один privileged test context без MMU/cache, не runtime integration/process isolation/драйверы/полный ARM corpus. Первая link failure сохранена; основной ELF/Builder/installed/production не заменены.
- **U-12/U-13/U-14/U-18 остаются BLOCKED.** Следующий bounded prerequisite — контракт supervisor/restart budgets, затем отдельная модель без запуска пользовательских служб. Storage/delivery/hardware gates сохранены. Mind U-37 последний, NOT_STARTED. [Evidence/передача](evidence/ipc-lifecycle-2026-12-09/README.md).

## 2026-12-09 · Частная authority/resource-lifecycle модель

- Изолированный host-only код: поколения владельцев/объектов/разрешений, сужение прав, квоты без двойного учёта объекта, отзыв поддерева и очистка при закрытии. Runtime/Builder/kernel ABI не изменены.
- **PASS:** ASan/UBSan, 200000 oracle transitions с повтором (400000 C executions), 390 полных semantic snapshots на seed, обратная цепочка глубины 32, stale/owner/range/quota/wipe/exhaustion, 7/7 намеренных ошибок обнаружены; ARMv7 freestanding **compile only**. LeakSanitizer недоступен на хосте; независимого review нет.
- **U-12/U-13/U-14/U-18 остаются BLOCKED** для полноценных результатов: это не процессы, защита ядра или утверждённый ABI. Следующий bounded candidate — отдельный контракт host-only IPC lifecycle. [Результаты/восстановление](evidence/authority-model-2026-12-09/README.md).
- **Уточнение пользователя U-37:** Mind реализовать в самую последнюю очередь; имя вызова по умолчанию «Мейлис», возможность сменить имя/фразу. Только запись требований, помощник NOT_STARTED; постоянное прослушивание не подразумевается.

## 2026-12-09 · Private full-profile file restore

- Offline backup→restore в новых private paths: **56/56 hashes, 55 non-DB files, schema/7 таблиц/33 строки, integrity_check=ok PASS**. SQLite открывалась только в writable analysis clones; frozen/production базы не открывались.
- Собственные Preview/helper/QEMU закрыты, отсутствие проверено через `ps` без повторного GUI launch. Sentinel sandbox guard PASS, но GUI tool может перезапустить app вне shell sandbox: old-GUI isolation не доказана, старый пакет **не запущен**, acceptance BLOCKED/NOT TESTED.
- U-01/U-36 IN_PROGRESS; это не live backup/full rollback/production restore. Installed/ярлык/canonical ELF/production сохранены. Далее — частный host-only ownership/lifecycle experiment, не public ABI и не снятие authority gates. [Evidence/восстановление](evidence/profile-restore-2026-12-09/README.md).

## 2026-12-09 · Native Preview keyboard: ограниченная приёмка

- В `preview.m` реализован physical-position bridge: 67 уникальных macOS keycodes → QEMU qcodes, down/up, обе стороны Shift/Ctrl/Option, Caps, guest-owned EN/RU; host Unicode/IME/clipboard injection нет. Cmd+W/Q и масштаб остаются на Mac. Потеря responder/window/app focus, modal sheets и cleanup освобождают удерживаемые клавиши.
- **PASS:** compile с warnings-as-errors, реальные `Display` handlers с synthetic NSEvents, затем actual QEMU runtime/organizer/groups с диском и organizer/groups без диска (`matrix-v5`, 5/5). Проверены guest focus ownership, EN/RU, Enter no-send, CRUD/UTF-8/lifecycle/no-write/cold boot и три стиля групп. Это не физическая клавиатура и не AppKit event-routing qualification.
- **Окно проверено лишь частично:** отдельные disposable bundles показывают настоящий Home; в window-v2 наблюдался переход к часам и обновление времени. Диагностический window-v3 получил программный A down/up при active/key/ready=1 и отправил QMP. Повторные background clicks не достигли `Display`; ввод в поля/EN-RU/organizer/groups/Command/focus через настоящее окно **NOT VERIFIED**. Это не приёмка прежнего packaged Preview.
- Host autorepeat намеренно подавлен: synthetic up/down обошёл бы guest focus ownership; нужен отдельный owner-preserving repeat contract. Installed Builder/ярлык, as-built Preview, canonical ELF/layout и production данные не заменены. U-01/U-04/U-06/U-09 IN_PROGRESS; persistence/delivery/security/hardware gates сохранены, независимого review нет. [Evidence и восстановление](evidence/preview-keyboard-2026-12-09/README.md).

Ниже — предыдущие контрольные точки; формулировки «следующий этап» относятся к моменту записи.

## 2026-12-09 · U-01: отдельный Preview с вводом, органайзером и группами

- Собран **MEILIS OS Builder Preview 20261209**, `org.meilis.osbuilder.preview20261209`, версия 0.3.2, отдельный профиль. В пакете 57 embedded inputs; installed Builder/ярлык, прежний Preview и canonical ELF/layout не заменялись.
- SQLite: неизвестная версия отклоняется до WAL/DDL; схема и `user_version=2` обновляются транзакционно. Synthetic v0/v1/v2, rollback/future-v3, frontend, Rust **14 passed/1 ignored + real_projects 1/1**, embedded compile/console boot, portable workflow и packaged prepare/check/boot PASS.
- На private копии observed v2 сохранены 7 таблиц/33 строки, integrity_check=ok; прежний storage code открывает возвращённую **копию базы**. Все 55 non-database files проектов/дисков неизменны. В reference copy появились SQLite shm/пустой wal, 56 исходных хешей неизменны. Это не старый GUI-пакет, не полный rollback и не live-backup contract.
- Builder GUI открыт и запускает guest; serial boot и native frame-ready 420×732 подтверждены логами. **Гостевое окно визуально NOT VERIFIED:** Computer Use `cgWindowNotFound`; проверка input/organizer/groups в packaged window не засчитана. `preview.m` пока передаёт ограниченный набор физических клавиш, общий text/modifier bridge требует отдельного исправления/приёмки.
- As-built пакет сохранён без переподписания (signature verification exit 1); отдельная ad-hoc тестовая копия проходит локальную integrity-проверку. Это не notarization/издательское доверие. 56 observed production paths/hashes неизменны; наблюдение не является атомарным аудитом всей машины.
- **U-01/U-04/U-06/U-09 IN_PROGRESS.** Organizer/group persistence, delivery, процессы/authority/security/hardware gates не закрыты; независимого review нет. [Evidence и восстановление](evidence/builder-preview-2026-12-09/README.md).

## 2026-12-09 · Необязательные RAM-only группы системных плиток: isolated PASS

- **U-04 IN_PROGRESS:** две плоские группы action IDs 1…8, один owner на действие, создание/перенос/переименование/двухшаговый разбор. Имена через общий EN/RU ввод: 1…12 Unicode code points, до 24 UTF-8 байт. Группы не смешиваются с папками приложений.
- `system_tiles[6]`/HOME4/MEILUI01/layout не расширены: группы — RAM projection поверх прежней видимости и порядка. Скрытые действия не включаются; group markers не сохраняются в slots. Back: группа → шторка → закрытие; Home/Close настроек отменяют rename и очищают его буфер/focus, committed groups остаются в RAM. Исправлен stale-open после перехода из группы к Wi-Fi.
- **PASS на final-source:** host actual UI/input ASan/UBSan, 6561 memberships × 4 projections и 100000 transitions; QEMU с диском/без во всех трёх стилях, CRUD/transfer/UTF-8 bounds/lifecycle/Back/drag/no-write и separate-process cold boot (пустые группы, прежние slots). Legacy input/organizer host и QEMU, controls 9 style/nav, communications с диском/без, regression **32/32 плюс persistence/reproducibility**. Все 23 regular files двух fixture сборок совпали. Итоговые экраны просмотрены.
- Builder **57-input** closure/compile/boot и Android ARM64/ARMv7 native compile/link PASS; APK/install/ADB/runtime NOT TESTED. Canonical ELF, installed Builder/ярлык/прежний Preview и production данные не заменены; локальных публикаций/commit/push/установок/RF не было. Независимый child review не состоялся; self-tests не security enforcement.
- **Не завершено:** persistence/migration/restore групп; U-01 новый пакет и migration/portable/GUI checks, U-06/U-09 и весь backlog. Storage/authority/hardware gates и ограничения органайзера сохранены. [Evidence и восстановление](evidence/tile-groups-2026-12-09/README.md).

## 2026-12-08 · Общий RAM-only органайзер: isolated acceptance PASS

- **Реализовано в исходниках:** один store заметок/задач/событий/сигналов, отдельные входы через часы и календарь без смены IDs/HOME4/MEILUI01; CRUD/revisions/квоты, страницы по пять записей, title/body 64/256 байт через общий UTF-8 ввод, выполнение задач, явные UTC controls, двухшаговое удаление. Legacy одиночные reminders остаются отдельно, не импортируются и не дублируются.
- **Lifecycle:** Home сохраняет RAM/draft; Back выходит из поля, отменяет draft, покидает панель. Close/remove часов или календаря стирает весь shared organizer RAM и инвалидирует focus; предупреждение видно. Это не полная процессная модель и не гарантия стирания всех копий памяти.
- **PASS:** actual UI/controller ASan/UBSan и 100000 controller transitions; модели и UTC oracle; QEMU CRUD/update/reopen/лимиты/квоты/UTC/Close/remove и настоящий separate-process cold boot с тем же временным диском, отдельно без диска. Диск не менялся от organizer operations, после cold boot store пуст. Legacy raw-input, controls (включая 9 style/nav), communications с диском/без, полный regression **32/32 плюс persistence/reproducibility** PASS. Все 23 regular files fixture-v2/repro побайтово одинаковы; итоговые снимки просмотрены.
- **Builder:** 55 bundled inputs closure/compile/ELF/console boot PASS; Android native ARM64/ARMv7 link PASS, **runtime/APK не проверены**. Installed Builder/ярлык и прежний Preview не пересобраны/не заменены этим этапом. Новые ELF только в isolated evidence.
- **Честные границы:** новые event/alarm всегда disabled; нет scheduler, доставки/звука, persistence, permissions/process isolation. U-01/U-06/U-09 IN_PROGRESS, U-04 NOT_STARTED; storage/authority/time/lifecycle/security/hardware gates не сняты. Независимого review нет. [Итоги, сохранность и восстановление](evidence/organizer-ui-2026-12-08/README.md).

Ниже — исторические контрольные точки; их ограничения и планы относятся к моменту записи.

## 2026-12-08 · Runtime input: приёмка изолированного образа PASS

- **Реализовано в исходниках:** общий bounded UTF-8 ввод dial/SMS/note, экранная EN/RU-клавиатура и raw virtio keys с release/repeat, dual Shift/Ctrl, Caps, Ctrl+A/Ctrl+Space, cursor/selection. Focus обновляется после каждого tap; held keys и stale modifiers не переносятся в другое поле. Home сохраняет RAM, Close/remove очищают буферы; Enter не отправляет и не звонит.
- **PASS на окончательных исходниках:** host ASan/UBSan actual-runtime-body и 200000 editor transitions; расширенный raw-input QEMU suite на fixture-v3; communications во всех трёх стилях с временным диском и без; controls legacy→new и 9 style/nav сочетаний; полный regression **32/32 QEMU плюс persistence** и две чистые одинаковые сборки. Все 23 файла fixture-v3/fixture-v3-repro совпали побайтово.
- **Builder/Android:** 52 bundled inputs include closure/compile/console boot PASS. Companion исправлен для focus/Back и прошёл native compile/link ARM64/ARMv7; **APK/runtime не проверены**, установки/ADB нет. Ранее собранный Preview не пересобирался под этот input.
- **Сохранность:** canonical ELF `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`, layout, защищённые решения, frozen evidence и все 56 observed production файлов совпали с baseline. Установленный Builder/ярлык и production проекты/SQLite/диски не заменены; новый ELF не опубликован.
- **Границы:** U-01/U-06/U-09 остаются IN_PROGRESS, U-04 NOT_STARTED. Это частный input для трёх полей, не стабильный ABI, IME/graphemes/bidi/полный Unicode font или security enforcement. Новый organizer store ещё не подключён к UI, persistence/delivery отсутствуют; storage/process/authority/time/security/hardware gates сохранены. Независимого review нет. [Доказательства и восстановление](evidence/input-runtime-2026-12-08/README.md).

Ниже — исторические контрольные точки; прежние «выполняются» относятся к моменту записи.

## 2026-12-08 · Runtime input: интеграция в исходниках, отдельная приёмка

Общий bounded UTF-8 editor/focus подключён к dial/SMS/note, добавлены raw virtio release/repeat/модификаторы, EN/RU, cursor/selection и Close/remove wipe. Две isolated ARMv7 fixture builds PASS; 52 Builder bundled inputs include closure/compile/boot PASS, модели повторно PASS, 200000 editor transitions и actual-runtime-body sanitizer harness PASS. Communications/settings QEMU с временным диском PASS; полный regression/controls и повтор нового raw-input сценария выполняются, итог ещё не заявлен. Первый raw-input тест исправлен после нажатия края кнопки; неудачные логи сохранены. [Доказательства/контрольная точка](evidence/input-runtime-2026-12-08/README.md). Canonical ELF/installed Builder/production данные сохранены, публикации нет. U-06 остаётся IN_PROGRESS; весь U-01…U-46 не завершён, storage/process/authority/time/security/hardware gates не изменены.

## 2026-12-08 · Runtime input: начат отдельный этап

Сверены оставленные инструкции и записи проекта; сохранён полный path/stat реестр родительской папки (325853 файла, без ошибок), hashes 236 собственных текстовых файлов и резервные копии будущих изменений. Это не семантический аудит всех зависимостей. [План/контрольная точка](evidence/input-runtime-2026-12-08/README.md). На начальной точке runtime edits/build/tests ещё не выполнялись; далее — bounded editor/focus/raw virtio и isolated QEMU. Canonical ELF/installed Builder/production данные сохранены. U-06 и остальные открытые задачи не закрыты; предыдущие результаты ниже относятся к предыдущему этапу.

## 2026-12-08 · Private input/organizer и отдельный Builder Preview

- **U-06/U-09 IN_PROGRESS:** создан изолированный C-код UTF-8 focus/edit/selection/delete/secret restrictions и QWERTY/ЙЦУКЕН mapping; RAM-only organizer на 32 записи с CRUD/revisions/квотами, задачами, несколькими событиями/сигналами и UTC validation. [Контракты](system/virt-armv7/experiments/organizer/README.md). В canonical runtime, persistence, службы и UI код **не интегрирован**.
- **PASS дважды:** Clang ASan/UBSan, 115805 UTF-8 oracle records, 30000 differential edits, 100000 input transitions, 50000 organizer transitions, 49673 UTC даты; ARMv7 A32 freestanding compile (не link/boot этих моделей). Self-tests не являются security enforcement или независимым review.
- **U-01 IN_PROGRESS:** собран отдельный Preview 0.3.2 с identifier `org.meilis.osbuilder.preview20261208`; исправлен выбор CLI app-data по compiled bundle identifier, добавлены две regression checks. Rust 11 passed/1 ignored + отдельно real_projects 1/1; 49 bundled inputs compile/console boot, portable workflow и packaged CLI prepare/check/boot PASS. [Evidence](evidence/backlog-development-2026-12-08/README.md).
- **GUI:** в Preview создан один synthetic project и запущен гостевой образ; serial подтверждает `MEILIS VIRTUAL BOOT OK`, launch log — frame 420×732. Визуальная проверка отдельного окна guest **NOT VERIFIED** (`cgWindowNotFound`); сообщение Builder не выдано за визуальное доказательство. Проверенная копия ad-hoc подписана локально, не notarized; as-built signature failure сохранён.
- **Данные:** все 56 observed production файлов совпали с baseline после CLI и GUI проверки, добавлений нет; полный user-data audit не заявлен. Установленный Builder/ярлык, production проекты/SQLite/диски не заменены. Canonical ELF остаётся `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; frozen controls release не переписан.
- **Весь U-01…U-46 не завершён.** U-04 группы, integration/storage/time/lifecycle/authority, защищённый password manager/Mind, exact device/boot/recovery/драйверы/modem/RF остаются открытыми. MEILFS01 read-only; A-03/A-04/D-01…D-12 сохранены, D-02 deferred, V4 PROPOSED, Lite не квалифицирован. Независимый review не состоялся. Следующий безопасный шаг — runtime focus/render/virtio integration с проверкой каждого текстового экрана; сохранение/доставка не обходят свои gates.

Ниже — исторические снимки.

## 2026-12-08 · Шторка системных функций и явный выбор навигации

- **COMPLETED в ARMv7/QEMU:** основной раздел «Шторка и функции» ведёт к системным плиткам; прежние app shortcuts сохранены отдельной необязательной настройкой. Тема/локальные уведомления реально переключаются; Wi-Fi/Bluetooth открывают подробности конкретной capability, не меняют состояние отсутствующего радио. Группы U-04 ещё не реализованы.
- **COMPLETED:** явный выбор «Жесты / Кнопки: Назад слева / Кнопки: Назад справа», нижняя подпись «Домой». «Закрыть» не выдано за «Недавние»; полная процессная модель не заявлена. HOME4, MEILUI01, числовые nav=0/1/2 и старые раскладки сохранены.
- **PASS:** 17 итоговых gates; четыре host ASan/UBSan suite и actual-action harness (16384 пары notification flags), 32/32 QEMU плюс persistence/reproducibility, legacy→new и девять style/nav сочетаний, Phone/SMS с диском/без, MEILUI01, приложения/магазин/игры, embedded/portable workflow; Builder Rust 9 + отдельный real_projects 1, desktop 7, frontend. Два устаревших pixel oracle Builder обновлены под подпись «Домой»; неудачные попытки сохранены.
- **Локально опубликован** `system/virt-armv7/build/meilis.elf`: `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`. Backup четырёх прежних артефактов проверен, ELF заменён последним. Повтор console/storage/namespace/all-display на опубликованных байтах — **PASS**. [Evidence](evidence/controls-navigation-2026-12-08/README.md).
- **Не выполнено:** общий ввод U-06, новая модель органайзера U-09, группы U-04 и отдельный пакет Builder U-01. Установленный Builder/ярлык, пользовательские проекты/SQLite/диски не заменены; полного побайтового user-data audit нет. Независимый review не состоялся.
- Аппаратные/authority/storage блокеры сохранены: MEILFS01 read-only, второй FLUSH EIO не гарантирует откат/физическую долговечность; exact device/boot/recovery/modem/RF и реальная связь не квалифицированы. Android/Windows/Linux runtime не проверены, D-02 deferred, V4 PROPOSED, Lite не квалифицирован. Следующий безопасный объём — общий ввод/изолированный органайзер и отдельный проверенный пакет Builder.

Ниже — исторические снимки, включая предшествующий documentation-only проход.

## 2026-12-08 · Сверка остатка работ, без новой сборки

- Создан [актуальный список из 46 групп незавершённых задач](UNFINISHED_TASKS.md): реальные границы текущей ОС, зависимости и предлагаемые критерии; ранние сведения пользователя учтены независимо от указанной на них даты.
- **Шторка уточнена:** требуются настраиваемые быстрые системные переключатели и необязательные группы/папки, не список приложений. По коду шесть плиток уже есть, но Wi-Fi/Bluetooth пока открывают сведения о доступности; папок быстрых переключателей нет. Исправленная трактовка ещё не реализована.
- Полноценные настройки ОС, сохраняемый органайзер/заметки, системные уведомления и фон, общий ввод, значки установленных приложений, password manager/Security, Mind, автоматический подбор и проверенная докачка компонентов остаются в плане с явными gates.
- В этом проходе изменена документация, не runtime-код; новый код органайзера, сборка и тесты не выполнены. Последний опубликованный ELF остаётся `5e2a47391ab1386b05ccbe1e322f76c9597e8d9b7153cdb808ac384bef0de498`; установленный Builder/ярлык не обновлены. Подготовленный baseline сам по себе не означает успешного этапа.
- Сохранены MEILFS01 read-only, ограничения FLUSH, физические/RF/authority-блокеры и защищённые решения; D-02 deferred, V4 PROPOSED, Lite не квалифицирован. Независимый аудит списка не проводился.

## 2026-12-07 · Настройки и проверка цепочки сборки

- **COMPLETED в исходниках и ARMv7/QEMU:** прямой вход адаптации в трёх компоновках; bounded-история страниц, возврат к вызывающей странице без циклов, согласованные Home/close; помощь о реальных границах MEILUI01/RAM/Android companion.
- **Исправлено в Builder:** отсутствовавшие `ui/adaptive.h` и `ui/services.h` в bundled inventory. Новые standalone-проверки include closure, изолированной сборки/boot и переносимого архива с настоящим launcher; повреждённые ELF/диск отвергаются без перезаписи данных.
- **PASS:** четыре host suite Clang + ASan/UBSan (включая overflow/100000 циклов истории); 32/32 QEMU плюс persistence и воспроизводимость; Phone/SMS/settings с диском и без во всех стилях; MEILUI01 14 групп; приложения/офлайн-магазин/игры; Builder Rust 9/9 плюс отдельный real_projects 1/1; ранний desktop Rust 7/7; TypeScript/Vite и 289 ключей локалей. Кадры окончательной сборки просмотрены.
- Рабочий ELF `5e2a47391ab1386b05ccbe1e322f76c9597e8d9b7153cdb808ac384bef0de498` опубликован после 15 проверок; прежние четыре артефакта сохранены. Повтор console/storage/namespace/all-display на опубликованном ELF — PASS. [Evidence](evidence/settings-readiness-2026-12-07/README.md).
- **Не выполнено / BLOCKED:** обновление установленного Builder/ярлыка, физический boot/recovery, универсальная аппаратная поддержка, modem/SIM/RF, реальные звонки/SMS, Android runtime. Companion в этом проходе не пересобирался; прежний build/signature PASS не означает runtime. Полная готовность всего проекта не заявляется.
- MEILFS01 read-only; второй FLUSH EIO не гарантирует откат или физическую долговечность. Защищённые решения и canonical layout неизменны; D-02 deferred, V4 PROPOSED, Lite не квалифицирован. Установленные приложения, пользовательские проекты/SQLite/диски не заменялись; побайтовой инвентаризации всех пользовательских данных не проводилось.

Ниже — исторические статусы.

## 2026-12-07 · Общий слой возможностей собственной ОС

- **COMPLETED в ARMv7/QEMU:** частная политика `ui/adaptive.h` и runtime adapter `ui/services.h` для десяти возможностей; Phone/SMS/browser, настройки и системные плитки используют согласованные состояния. MEILIS — собственная ОС-симбиоз; Android companion не является её фундаментом, Apple/Android — только компоновки.
- Адаптация не требует ручного выбора драйвера и не подменяет его отсутствие успехом. Различаются unknown/unavailable/local/session/external/failed; внешний запрос не равен выполнению. Номер/UTF-8 проверяются до запроса; без диска настройки явно ограничены RAM.
- **PASS:** host policy ASan/UBSan, 32/32 QEMU плюс persistence и две воспроизводимые сборки, Phone/SMS/capabilities во всех трёх стилях с диском и без, 14 групп MEILUI01, все встроенные приложения/офлайн-магазин и игры, canonical recheck до и после локальной публикации.
- Рабочий ELF: `a570c182637018fa43ac8fca9fa4bfaff844418a1ada004672ddd245ecc0ac4f`. Четыре прежних артефакта сохранены; публикация ELF последней заменой. [Доказательства и границы](evidence/adaptive-services-2026-12-07/README.md), [publication](evidence/adaptive-services-2026-12-07/publication.json).
- **BLOCKED / NOT TESTED:** универсальная аппаратная совместимость, физический boot/recovery и реальные звонки/SMS/RF; нужны exact device, разрешения и драйверы. Android — build/signature PASS, runtime NOT TESTED. Частный слой не является постоянным ABI. MEILFS01 остаётся read-only, D-02 deferred, V4 PROPOSED. Установленный Builder, пользовательские проекты/SQLite/диски и старый ярлык не заменялись.

## 2026-12-07 · Настройки устройства, шторка и проверка приложений

- **COMPLETED в виртуальном профиле:** сведения устройства из ядра/virtio-blk, компоновки MEILIS/Apple/Android, шесть редактируемых системных плиток с перестановкой и действиями, обычное/matte/wet/fog стекло с интенсивностью 0–100. Это оформление собственной ОС, не замена её Android/iOS.
- «Настройки», «Телефон» и СМС проверены в трёх компоновках. Проверены предел номера 20 символов, UTF-8/160 байт текста, редактирование, смена адресата, сохранение в RAM при Home и очистка при явном закрытии. Реальной связи без модема нет; недоступность показана явно.
- Исправлено перекрытие перехода «Системные плитки» нижним рядом приложений; добавлен постоянный регрессионный тест. Встроенные приложения, игры и отключение/восстановление из офлайн-магазина повторно прошли QEMU.
- Итог: **32/32 QEMU плюс persistence**, две воспроизводимые сборки, 14 групп MEILUI01, повтор console/storage/namespace/all-display до и после публикации — PASS. Рабочий `system/virt-armv7/build/meilis.elf`: SHA-256 `7a29216594cfdeb4ce28c50b82ace7c00da3f62bb0d35c444419fee83ae1bd18`.
- Исходники Builder поддерживают controls/HOME4 с импортом HOME2/HOME3. Rust 9 passed/1 ignored; отдельный real_projects 1/1, TypeScript/Vite и browser-harness — PASS. Harness использует настоящий WorkspaceCanvas, но mock IPC и память, не пользовательскую SQLite. Установленный Builder не обновлялся.
- Android companion: сборка двух ABI и проверка подписи v2/v3 — PASS; **runtime новой сборки не проверен**, установки и обращения к физическим устройствам не было.
- **BLOCKED / NOT TESTED:** универсальная аппаратная совместимость, физическая загрузка, модем/SIM/звонки/отправка SMS, Wi-Fi/Bluetooth и прочие отсутствующие драйверы. MEILFS01 остаётся read-only; новые настройки сохраняются только в отдельном MEILUI01 профиля проекта. После второго FLUSH EIO может восстановиться целое новое состояние; физическая долговечность не заявляется.
- Пользовательские проекты, SQLite, виртуальные диски и установленный Builder не заменены. Decisions SHA-256 остался `c7455c61e51c355c59d723e04af31c6cc8c0bac4f0527eeaa05b159bf5ab0b0e`: A-03/A-04 и D-01…D-12 сохранены, D-02 — `USER_DECISION — DEFERRED`, V4 — `PROPOSED`. A05-07 не повторялся, AI Delegation не реализовывался.

[Подробности, логи, снимки и границы проверки](evidence/device-settings-2026-12-07/README.md). Ниже сохранены исторические статусы.

## 2026-12-05 · MEILIS OS 0.3.2

В судоку 88 разных задач с единственным решением и тремя уровнями заполнения. Раскладки первых 12 сохранены. Список разделён на страницы по 12 задач. Выбор 88-го уровня и восстановление последней страницы после перезапуска проверены в QEMU. Сокобан сохранил 12 уровней. Ярлык открывает новый демонстрационный проект «MEILIS · Судоку 88». Предыдущие проекты и диски сохранены. Android-вариант не проверялся в этом выпуске.


## 2026-12-05 · MEILIS OS и конструктор 0.3.1

Установлен конструктор 0.3.1 и добавлен проект «MEILIS · Игры». В собственном ядре ARMv7 появились соперники из классических шахмат и русских шашек RealDreamV2, а также сокобан и судоку. Для запуска нужен только ярлык «Запустить MEILIS OS». Доступны лёгкий и сильный бот, игра вдвоём, выбор стороны, подсказки, отмена хода и поддавки. Все четыре игры можно убрать и вернуть в Магазине. Для старого проекта надо повторить сборку, чтобы включить новые версии программ.

Проверены 6 338 позиций по рабочему движку RealDreamV2, обе сложности в QEMU, первый ход компьютера за белых и отмена. Проверены 12 решений сокобана и единственность решения каждой из 12 задач судоку. Перезапуск с тем же файлом настроек восстановил выбор бота, стороны и текущие головоломки. Состояние самой партии в шахматы или шашки сохраняется только в памяти до её закрытия. Сетевой режим, 3D, магические шахматы и игровые награды Real Dreams не перенесены.

Повторно пройдены 32/32 QEMU, проверка сохранения, 13/13 сценариев MEILFS01 на временном томе, 9/9 Rust, тесты редактора, MEILUI01 и архива. Основной результат — собственная ОС в виртуальном телефоне. Прошивка физического смартфона, аппаратные звонки, полноценная защита, сторонние APK и iOS в ней пока недоступны. Ограничения версии 0.3.0 сохранены, кроме отдельно проверенных изменений игр.


[Протоколы и снимки](evidence/phone-builder-0.3.1).

Ниже сохранены сведения предыдущих этапов.

## 2026-12-05 · MEILIS OS и конструктор 0.3.0

MEILIS OS остаётся самостоятельной системой. Главная кнопка конструктора собирает ядро, встроенные программы и экран проекта, проверяет их и открывает в QEMU без Android или Linux. На Mac установлена версия 0.3.0 с проектом «MEILIS · Линии». Ярлыки «Запустить MEILIS OS» и «Открыть конструктор» есть в корне MEILIS и родительской папке. Первый продолжает последнюю успешную сборку и её виртуальный диск. Конструктор начинает новую сборку из редактора. Значок взят из оригинала владельца OeDVE1bywXs.jpg. Чёрный вариант основной, белый включается в боковой панели.

Добавлены контурные значки, смена темы по времени, обои, группировка перетаскиванием, настраиваемые сетка, навигация, шторка и уведомления. Собственная ОС сохраняет настройки при перезапуске. Раздел защиты проверяет встроенные файлы и блокирует запуск выбранных тестовых программ. Рабочий MEILFS01 доступен только для чтения. Запись настроек ведётся на отдельном диске MEILUI01. Есть часы, одно напоминание, будильник, секундомер, калькулятор, набор номера и черновик СМС. В 0.3.0 шахматы и шашки пока только для двух игроков.

Прошли 32/32 QEMU с отдельной проверкой сохранения, 13/13 гостевых транзакций, 9/9 Rust, проверки интерфейса и восстановления настроек. Ярлык вернул открытое окно и повторно загрузил ОС с того же диска. Внешний архив загрузился на Mac. Размер окна 420 × 732 пункта.

Подтверждённых моделей смартфонов для собственной ОС нет. Сборка Android — отдельная необязательная демонстрация интерфейса. Приложения Android и iOS в MEILIS пока не запускаются. Локальная модель Apple на этом Mac сообщила modelNotReady. Архитектурные решения A-03, A-04, A-05 и статус V4 сохранены. Квалификация Lite не проводилась.


[Протоколы и снимки](evidence/phone-builder-0.3).

Ниже сохранены сведения предыдущих этапов.

## 2026-12-05 · MEILIS OS Builder 0.2.0 и виртуальный телефон

Конструктор открывает экран выбранного проекта. Проверены русская чёрно-белая база, перемещение значков по сетке с нижней панелью, свои цвета и PNG/JPEG, генерация значка из букв, две папки, локальный магазин, ползунки прозрачности и размытия. Настройки и Магазин обязательны. Экран хранится по ID проекта в SQLite и входит в ARMv7 ELF. Установлена версия для Apple Silicon с оконным предпросмотром 420 × 732 пункта macOS. Добавлен проект «MEILIS · Простой».

Проверки дали 32/32 QEMU с отдельным тестом сохранения данных, 13/13 сценариев гостевой записи на временном томе, 9/9 тестов Rust, 12/12 запусков под нагрузкой. Через WebKit в тестовой копии проверены два проекта, перемещение мышью, папки, ползунки, цветовой круг, замена PNG, сборка и возврат правок. Установленный пакет отдельно собрал базу и запустил пример.

Рабочий том по-прежнему доступен только для чтения. Удаление приложения отключает его в мобильной оболочке, копия для восстановления остаётся во встроенном каталоге. Правки в эмуляторе требуют явного переноса и повторной сборки. Сетевого магазина, звонков, автономного сохранения на телефоне и установщика для физического устройства нет. Прежние архитектурные решения, открытые пункты V4 и требования квалификации Lite сохранены.

[Протоколы и снимки](evidence/phone-builder-0.2).

Ниже сохранены сведения предыдущих этапов.

## Продолжение проекта в отдельном чате — 04.12.2026

[Передача MEILIS OS](HANDOFF_2026-12-04.md) содержит рабочий корень, предыдущий чат и текущие границы готовности. При изменениях обновлять журнал и статус проекта, фиксировать проверки и блокеры. Дорожную карту и инструкции компонентов обновлять по затронутым частям.

**Последнее обновление:** 2026-12-05  
**Основная дорожная карта:** [`MASTER_ROADMAP.md`](MASTER_ROADMAP.md)

## Состояние до версии 0.2.0

- **Текущий результат:** [собственный образ MEILIS для ARMv7/QEMU](system/virt-armv7/README.md) поддерживает read-only namespace `MEILFS01` поверх virtio-blk: `disk ls` и `disk cat NAME`. Офлайн-сборщик создаёт том из тестовой папки; гостевой вывод каждого файла начинается только после полной проверки.
- **Графика:** [Launcher](system/virt-armv7/README.md#launcher) соединяет QEMU ramfb, virtio-клавиатуру и встроенный каталог программ. Запуск использует имеющийся загрузчик User mode; результат и тайм-аут показываются на экране. Без клавиатуры остаётся исходная панель, без дисплея — PL011.
- **Отдельный эксперимент:** [`persist-test`](system/virt-armv7/experiments/PERSISTENCE.md) проверил запись с `FLUSH`, перезапуск QEMU и восстановление предыдущего поколения после синтетического повреждения. В рабочий ELF запись не включена.
- **Foundation:** A05-07 завершён документально и не повторялся; V4 — `PROPOSED`, внутренний аудит — `AUDIT_PASS_WITH_BLOCKERS`.
- **Launcher.** Launcher сохраняет User-контекст на IRQ паузы и возвращает управление основному циклу. QMP переключил экран на диагностику при `RUNNING`, PL011 дважды подтвердила ноль тайм-аутов вокруг снимка. `longcalc` проверял контрольные значения регистров и стека, затем получил один тайм-аут. После него освободились страницы и `hello` вернул `451`. Полная серия: 30/30, две совпадающие сборки и изолированная персистентность.
- **Границы готовности:** виртуальный путь из [пакета первого образа](FOUNDATION/MEILIS_ARC_FIRST_VIRTUAL_IMAGE_DECISIONS.md) применён по запросу пользователя. Формат начального образа и приватный выход действуют только в этом образе. Внешние программы, writable storage, вытеснение, общий процессный/authority-контракт и IPC остаются открытыми. T-P-08 остаётся `BLOCKED` / `NOT TESTED`.

- MEILFS01 в отдельном гостевом эксперименте поддерживает добавление и замену файлов в многофайловом каталоге. QEMU подтвердил 13/13: отказ каждого из двух virtio FLUSH, четыре поколения с повторным использованием обоих банков и восстановление поколения 3. Рабочий образ сохраняет режим чтения. Переход к записи в рабочем образе зависит от формата монтирования, файлового API и полномочий. [QEMU](evidence/virtual-namespace-multifile/txn.log).

- Сверен переданный список: пункты 1–4 ARMv7 закрыты в виртуальном профиле, пункт 5 подтверждён в гостевом эксперименте, рабочая запись остаётся открыта. В первом открытом направлении Foundation подготовлено дополнение к V4 со статусом `PROPOSED`: принятие результатов повторного запуска по D-06, пять сценариев для проверки прав, минимальная запись об экземпляре сборки и критерии подготовки проверки D-11. Проверена структура четырёх разделов и пяти случаев. Реальные квалификационные исходы и статусы аудита требуют отдельной проверки. [Дополнение к V4](FOUNDATION/MEILIS_LITE_V4_CAMPAIGN_ADJUDICATION.md).

- Подготовлены 36 кандидатных сочетаний Q-00, карта затронутых проверок при смене осей, пять сценариев T-I-01 и условия кампаний Wi-Fi, энергии и температуры. Проверены мощность матрицы, уникальность сценариев и наличие источников. Статус `PROPOSED`; фактические Q-00, T-I-01 и физические измерения `NOT TESTED`. Ограничения по точному устройству, сетевому контексту, восстановлению и безопасному baseline сохранены. [Матрица и сценарии](FOUNDATION/MEILIS_LITE_V4_PROFILE_AND_INTEGRATION.md).

- MEILIS OS Builder на Apple Silicon выполняет локальную проверку инструментов, сборку встроенного ARMv7-профиля, штатную проверку в QEMU, установку ELF по SHA-256 и запуск в окне QEMU. Установленный `.app` подтвердил маршрут целиком. Сборка: 30/30 и отдельная персистентность, две сборки совпали; запуск подтверждён по PL011 в обычном и графическом режимах. Rust 6/6, TypeScript, 259 ключей локализации и release `.app` прошли. Проверена неизменность SQLite при установке виртуального образа. Установка на конкретные физические устройства остаётся открытой. [Builder](OS-BUILDER/README.md) · [QEMU](evidence/builder-virtual-install/qemu-build.log).

- Новая оболочка MEILIS в ARMv7/QEMU: Home, Apps, Files с чтением встроенных документов и System. Интерфейс рисуется в госте со сглаженным шрифтом и скруглениями. Один ELF поддерживает настольный режим 880×520 и портретный 480×800, клавиатуру и абсолютный указатель. Портретный тест без клавиатуры запустил `hello` с результатом `451`, открыл диагностику и переключил документ. Полная серия 32/32 с изолированной персистентностью, гостевая запись MEILFS01 13/13. Builder 0.1.1 собрал такой же ELF и открыл оба окна на Apple Silicon. Физический смартфон и другие платформы Builder ещё не проверялись. [QEMU](evidence/virtual-workspace/suite.log) · [Builder](evidence/virtual-workspace/builder-update.log).

## Блокировки и решения

- Все 12 решений A-05.4 записаны; повторно запрашивать их не нужно. D-02 намеренно `USER_DECISION — DEFERRED`: сетевой контекст не утверждён.
- По V3 audit findings: `RESOLVED` 0, `PARTIALLY_RESOLVED` 1, `OPEN` 5, `BLOCKED` 5. Остались Bluetooth-neutral contract, severity/retest adjudication, synthetic fixtures/permission oracle, exact-build inventory, commit/recovery semantics, integrated combinations, profile matrix, Wi-Fi campaign setup и safe energy/thermal baseline.
- Численные пороги не назначены. Энергетические/температурные пределы требуют безопасного baseline и отдельного review; физические измерения требуют отдельного разрешения.
- Архитектура ядра, boot path, язык/seed/toolchain, ABI, файловая система, драйверная модель и физический reference device не выбраны.
- `HW-01…03` находится в `REVIEW_REQUIRED`; физический boot/restore evidence остаётся закрыт до exact device и разрешений.
- A05-07 не зависит от D-02. Его desk research завершён без выбора профиля/сервиса; вывод не снимает blocker T-P-08. AI Delegation остаётся отдельным необязательным архитектурным предложением без реализации и смены приоритетов.
- **A-03/A-04 остаются `USER_APPROVED`; V2/V3 сохранены; V4 остаётся `PROPOSED`.**

## Проверки и последние файлы

- **Повторная проверка 04.12.2026.** QEMU 11.1.3: console, storage, namespace, screen, input и launcher прошли на рабочем ELF. [Чистая серия](evidence/virtual-launcher-recheck/suite.log) — 30/30 и изолированный опыт персистентности. Две чистые сборки совпали с рабочим ELF, SHA-256 `54ab1ca857194cae3551a616f94672bdf7668ff50bd49d56d8722971bb60696f`. Для полной серии использован отдельный каталог staging.

- Проверены 11 findings, все D-01…D-12, локальные ссылки, A-03/A-04 prefix, V2/V3 preservation и статусы V4. Audit result: `AUDIT_PASS_WITH_BLOCKERS`. A05-07 note и локальные ссылки проверены; Bluetooth вывод ограничен публичными спецификациями.
- Локальные проверки: Experience 7/7; Builder 6/6, TypeScript, 238 ключей локалей, Vite, release и `.app`; ARMv7 2/2; Linux console smoke и негативный тайм-аут. Испытания квалификации, звонки/SMS/RF и физические действия не выполнялись.
- [ARC ELF fixture](evidence/arc-first-image/toolchain-fixture.log): ASM + C, два сегмента ELF, совпадение двух сборок, проверка QEMU `e_entry`. [Отдельный PL011/handoff fixture](experiments/arc-virtual-handoff/README.md): 10 успешных приёмов и 15 ожидаемых отказов по последовательной консоли без semihosting. Boot ABI и проектный образ этим не утверждены.
- [QEMU-серия бюджета и очереди](evidence/virtual-task-budget/suite.log): 25/25, две идентичные чистые сборки, прежние команды и проверки образа, три доставленных IRQ завершения, очередь в обоих порядках и возврат счётчиков страниц. [Опубликованный ELF](evidence/virtual-task-budget/published-roundtrip.log) перепроверен отдельно.
- [QEMU-серия virtio-blk](evidence/virtual-block-storage/suite.log): 26/26, две одинаковые чистые сборки, бездисковый сценарий, реальные чтения, проверка границ и отказ виртуального устройства. Временный raw-файл не изменился; [опубликованный ELF](evidence/virtual-block-storage/published-roundtrip.log) прошёл повтор.
- [Серия файлового namespace](evidence/virtual-disk-namespace/suite.log): 27/27, включая прежние команды и отсутствие диска, двухсекторный файл, проверку целостности и отказ без частичного вывода при ошибке второго сектора. Для перехода к записи блокирует контракт commit/flush, владения размещением и восстановления.
- [Read-only регрессия](evidence/virtual-persistence/read-only-suite.log) — 27/27; [лог персистентности](evidence/virtual-persistence/final-experiment.log) — PASS. Следующая зависимость записи файловой системы — владение размещением, порядок commit/flush и независимое восстановление.
- [Первый экран](evidence/virtual-screen/published-screen.log) перепроверен на опубликованном ELF; [полная серия](evidence/virtual-screen/suite.log) — 28/28 плюс изолированная персистентность. Управление графическим буфером и ввод остаются следующими зависимостями.
- [Серия виртуальной клавиатуры](evidence/virtual-keyboard/suite.log) — 29/29 плюс изолированная персистентность. [Опубликованный ELF](evidence/virtual-keyboard/published-input.log) повторно прошёл переключения; [без клавиатуры](evidence/virtual-keyboard/no-keyboard.log) оба снимка совпали с прежними побайтно.
- [Серия Launcher](evidence/virtual-launcher/suite.log) — 30/30 плюс изолированная персистентность. [Опубликованный ELF](evidence/virtual-launcher/published-launcher.log) подтвердил `hello = 451`, тайм-аут `longcalc` по IRQ и возврат страниц. Эта серия относится к предыдущему синхронному образу.
- Последние изменения: `system/virt-armv7/`, `evidence/virtual-launcher/`, управляющие документы и append-only журналы.
- **Без участия пользователя:** документальные исследования, сверка источников/хешей, уточнение тест-процедур без изменения A-04, исправление собственных документов и безопасные локальные проверки.
- **Дата/контрольная точка:** 2026-12-04; подробности и SHA-256 — в последней записи [`DAILY_PROGRESS.md`](DAILY_PROGRESS.md).

## 2026-12-05 — Конструктор и запуск превью

Конструктор Builder открывается первым. Пользователь выбирает настольный или портретный экран и открывает превью. При отсутствии активного образа Builder сначала собирает и проверяет его. Выбор сохраняется локально. Для окон Cocoa включён параметр видимого курсора. Портретный запуск проверен по PL011. Редактор на телефоне, распознавание физического устройства и установка на него остаются открытыми.

## 2026-12-05 — Поле компоновки и крупное превью

В Builder добавлено крупное поле компоновки. Плитки добавляются, переставляются и удаляются, раскладка сохраняется локально. Телефон помечен как запланированная функция. Передача раскладки в образ остаётся открытой. Для QEMU Cocoa включены полноэкранный запуск, масштабирование и видимый курсор.

## 2026-12-05 — Чёрно-белый макет и оконный QEMU

Увеличено поле редактора, добавлено переключение белого и чёрного фона и уточнены русские действия. QEMU запускается в обычном окне с масштабированием и видимым курсором. Пропорциональное увеличение стартового окна вдвое, русский интерфейс гостя и перенос проекта в прошивку остаются открытыми.

### 2026-12-05 · Закрытие и повторное открытие окна

При выходе из короткой команды запуска окно закрывалось и оставляло QEMU в фоне. Предпросмотр теперь получает отдельную сессию и обрабатывает SIGTERM. После выхода команды измерено видимое окно 420 × 732. В отдельном тесте закрытие окна завершило его QEMU. Образ гостя не изменился. Окончательный пакет собран и установлен после 9/9 тестов Rust, проверки нативного окна, подписи и повторной загрузки базы. В evidence/phone-builder-0.2 сохранены demo-bounds.log, native-final.log, bundle-final.log и installed.sha256.

2026-12-20 · ARMv7 display capture on QEMU 10.0.13 passed with the control monitor and SeaBIOS ramfb ROM. See docs/RESTORE.md for prerequisites and initial failures.
