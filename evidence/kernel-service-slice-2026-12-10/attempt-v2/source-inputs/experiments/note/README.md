# N-01a — private note controller / wire contract

2026-12-10. Scope approved by user: «Да делай попорядку». N-01a is the private **guest text controller**. The separate copied graphical composition has now been accepted with real ramfb/QMP pointer input, explicit Save, Dirty Close prompt/cancel, UTF-8 Cyrillic entry, screenshot evidence and a new QEMU process exact-disk reopen; see [graphical evidence](../../../../evidence/graphical-note-2026-12-10/README.md). Neither stage is a public API, production format choice, process isolation, or approved authority gate.

## Isolation and build

The opt-in runner copies only the virtual source tree (excluding build outputs/caches) into a newly created evidence directory. It adds console hooks in that **copy**, builds a separate ELF, and creates its own exact 262-sector scratch volumes. It accepts no ELF, disk or project input path. The ordinary build, Builder inventory and graphical organizer are not changed. Existing frozen tests/finalizers are not run.

The copied linker script reserves a private **16 KiB SVC stack**, with a bottom marker checked after each command. The original 4 KiB stack was insufficient: attempt-v2 QEMU reproduced corrupted title/body state; that attempt is not PASS. This guard is not a kernel guard page, high-water proof, or qualification of other stack consumers. Aggregate automatic zeroing was replaced by explicit volatile wiping after attempt-v1 exposed an undefined `__aeabi_memclr8` freestanding dependency.

All state/I/O/codec pointers name real, nonoverlapping C objects, callbacks are trusted and serialized, and no other writer mutates this test volume. Calls are not IRQ/concurrency safe. Close does not erase every historical stack/serial/host copy. Stored text is not secret storage.


## Payload (all integers unsigned little endian)

One fixed `note.bin` file in a canonical 3-sector MEILFS01 bank. MEILTX01 geometry, descriptors, CRC and bank offsets remain as in the earlier experiment: descriptor sectors 0/1, 130-sector banks starting 2/132, exact capacity 262. Only the first 3 sectors of a bank contain its current snapshot. Descriptor generation uses the existing restricted 32-bit guest range; upper 32 bits must be zero.

| Offset | Bytes | Meaning |
|---|---:|---|
| 0 | 8 | `MEILNT01` |
| 8 | 4 | version = 1 |
| 12 | 4 | present = 0 or 1 |
| 16 | 8 | document ID |
| 24 | 8 | revision |
| 32 | 8 | next ID |
| 40 | 4 | title byte length |
| 44 | 4 | body byte length |
| 48 | variable | title then body, no terminators/trailing bytes |

Empty: ID/revision=0, next ID=1, lengths=0; payload exactly48 bytes. Present: ID=1, next ID=2, revision>=1; title 1..64 UTF-8 bytes, body 0..256. The existing `ti_utf8` policy applies: title has no ASCII controls; body allows LF/tab. Byte lengths, not graphemes. Candidate revision increments without wrap. Encoding is explicit, never a C struct dump. Payload <=368 bytes. CRC is accidental-corruption detection, not authentication/encryption.

The private binary bank validator verifies the **entire** canonical header/directory/data/padding, filename, file extent and all CRCs before decoding payload. Existing `disk_validate_snapshot` deliberately accepts ASCII text only and is not relaxed/reused for binary.

## Recovery and outcomes

- Read both descriptors and referenced 3-sector banks; never format, repair or write during open/read.
- All-zero descriptor means unused bank. Nonzero invalid descriptor/bank means damage. With one valid snapshot it can be read as `RECOVERED_READ_ONLY`, never silently called current/durable or overwritten. With no valid snapshot, refuse open.
- Any transport-valid but unsupported/malformed note payload in **either** bank refuses open; old writer never erases a newer app version by fallback. Equal valid generations refuse open. Generation exhaustion refuses writes.
- `ACKNOWLEDGED`: inactive bank writes, FLUSH1, descriptor write, FLUSH2, complete descriptor/bank readback comparison succeeded. This is the QEMU/backend contract, not physical-media qualification.
- `REJECTED_BEFORE_IO`: no mutating I/O started (bad session/revision/UTF-8, read-only recovery, exhausted counters). No success indication, draft unchanged.
- `UNCONFIRMED`: any error after entering the write sequence. Keep draft; latch the adapter against further writes/open in this process, even across Close. A new QEMU may recover old or new valid revision; do not promise rollback. Readback cannot turn a failed FLUSH into acknowledgement.

One serialized trusted adapter and one editor. Boot-local monotonically increasing session generation is checked on every editor request before I/O, never wraps, and is not authentication/an unforgeable capability. Cross-boot token replay and malicious code are outside this privileged experiment.

## Controller

`note open` issues token and loads snapshot; `note title TOKEN HEX` / `note body TOKEN HEX` set whole fields through UTF-8 validation (hex is ASCII serial framing, not a text restriction). `note save TOKEN EXPECTED_REVISION` explicitly commits; `note show TOKEN` prints exact payload bytes as hex plus ID/revision/state. `note home TOKEN` retains draft without I/O. `note close TOKEN` refuses dirty draft; `note discard TOKEN` explicitly closes without save guarantees. Close wipes owned editor/snapshot/temporary buffers, not recorded data or session counter/failure latch. Reopen gets a fresh token. No delete/remove or auto-retry. These commands do not affect the existing GUI organizer.

## New acceptance only

1. Host ASan/UBSan tests of the new codec/adapter: exact serialization, invalid payload/counters/UTF-8, session/revision preflight, close/wipe, injected bank/FLUSH1/descriptor/FLUSH2/readback failures, persistent uncertainty latch and independent recovery, damaged/unsupported/ambiguous snapshots refuse writes.
2. Real QEMU controller: Cyrillic title/body with LF → explicit save → Close/reopen → new QEMU exact bytes/ID/revision; edit revision+1 and repeat; dirty close/Home/stale token/stale revision retain draft without writes.
3. Real QEMU absence/RO/no-FLUSH refusal without modified disk; guest synthetic faults at each new adapter phase, followed by separate-process recovery. Synthetic error evidence is not real device EIO/power-loss proof; no physical durability claim.
4. Hash pre-existing canonical ELF before/after without rebuilding it. New logs, copied source snapshot and private disks retained in a new evidence output. No historical inventory recampaign or frozen finalizer.

Uncompleted or failed cases are retained and reported, never promoted to PASS. No independent review is implied.

## Recorded execution

[Evidence](../../../../evidence/persistent-note-2026-12-10/README.md): attempt-v1 link failure, attempt-v2 guest state-corruption failure, attempt-v3 successful host+ARM/QEMU controller/cold recovery; recovery-v1 adds real no-FLUSH negotiation refusal, damaged-read-only and unsupported/ambiguous/payload refusal; controller-v1 adds maximum UTF-8 lengths, bad framing/UTF-8/token/revision rejection, empty body and discard. Supplements reuse the successful ELF rather than rebuild/replay completed campaigns. Faults are synthetic **after actual I/O completion**, not device EIO/power-loss. [The copied graphical N-01 acceptance](../../../../evidence/graphical-note-2026-12-10/README.md) is separate and records its own failed attempts, actual UI frames and cold-process exact-disk evidence; it does not convert this private contract into production storage.

Opt-in commands (use new output names; existing outputs are never replaced):

```sh
python3 system/virt-armv7/experiments/note/run_note.py --out evidence/<new-note-stage>
python3 system/virt-armv7/experiments/note/check_note_recovery.py --stage evidence/<new-note-stage> --out evidence/<new-recovery-cases>
python3 system/virt-armv7/experiments/note/check_note_controller.py --stage evidence/<new-note-stage> --out evidence/<new-controller-cases>
python3 system/virt-armv7/experiments/note/build_note_ui.py --out evidence/<new-graphical-build>
python3 system/virt-armv7/experiments/note/check_note_ui.py --stage evidence/<new-graphical-build> --out evidence/<new-graphical-acceptance>
```

These are component commands, not instructions to rerun the recorded successful stage without a new reason. Supplement tools require the stage PASS/ELF digest before launching and only write newly created scratch inputs; the final ELF is not installed or published.

