# Remaining work after local regression closeout

The authoritative task list is [UNFINISHED_TASKS.md](../../UNFINISHED_TASKS.md); all46 IDs and statuses are retained. This closeout is not completion of MEILIS or proof that every possible local improvement is exhausted.

## Prerequisites, not features to fake

- U-01/U-06: installed/shortcut replacement requires explicit approval. Physical/AppKit/mouse/full-window package acceptance remains separate from synthetic bridge tests. Old GUI requires permanent isolation before launch; file-copy restore is not whole-app rollback.
- U-03/U-05/U-10: real service availability, exact drivers, time/lifecycle/notification permissions and bounded delivery. RAM organizer is not a scheduler or audible alarm.
- U-04/U-07/U-08/U-09/U-11/U-15/U-40: accepted writable app-data ownership, storage format/API, durability, migration/recovery before persistent groups/icons/organizer/settings/unfinished games. Do not silently expand HOME4/MEILUI01 or write into read-only MEILFS01.
- U-12/U-13/U-14/U-18: normative process/authority/memory/IPC/supervisor contracts, enforcement and review. Private trusted serialized model PASS does not remove these gates.
- U-17/U-19/U-20/U-21/U-32/U-33/U-35: boot/trust/key/revocation/runtime/package/crypto decisions and verifier/recovery; SHA identity and HTTPS/GitHub are not trust roots. Password manager remains absent, not a form labelled secure.
- U-16/U-22…U-28/U-41/U-45: exact authorized hardware/SKU/revision/firmware/boot/recovery/profile, source/licensing/ABI validation and separately approved physical/RF/power campaigns. No phone call/SMS/network/audio/camera/battery feature inferred from QEMU.
- U-29/U-30/U-31/U-38/U-39/U-43/U-44/U-46: files/media/browser/connect/compatibility/language/tiers/device manufacturing depend on their explicit API/security/storage/requirements/approval gates. Do not invent universal compatibility or buy/publish/install anything.
- U-37 Mind stays last. Optional compatible downloaded local model or explicitly connected provider; invocation name configurable from «Мейлис», voice separately opt-in with no constant listening, no automatic secrets access.

## Concrete implementation limits still open

1. Helper staging cleanup is best effort: unlink refusal/process crash/context-entry allocation/short write/hostile-FS races are not solved. Layout/log writes and successfully published ELF are not rolled back after later bundle failure.
2. Project SQL/files are not crash-atomic; partial-file/second-file/COMMIT failures remain unqualified. Resume still opens preview before later SQLite update; no full transaction claim.
3. Preview ownership covers direct child until receipt save; descendants, OS kill/wait failures, mid-write durability and later callers are not qualified.
4. ELF inspection is structural, not a loader/signature/ABI/instruction/provenance verifier; whole-file allocation and hostile-FS policy remain out of scope.
5. Guest RAM cleanup is logical ownership/byte clearing, not process teardown/all-copy erasure; limited chess draw rules are not full tournament rules or persisted games.
6. Independent review remains unavailable; failed assistant session lookups did not start a review and earn no credit.

New bounded work should start with a fresh plan/checkpoint/copy, reproduce a specific defect before runtime changes, preserve unsuccessful attempts separately, and never replay frozen one-shot runners. Human decisions or a device authorization are prerequisites only for the gated actions; ordinary reversible local audit/test work need not be repeatedly reconfirmed.
