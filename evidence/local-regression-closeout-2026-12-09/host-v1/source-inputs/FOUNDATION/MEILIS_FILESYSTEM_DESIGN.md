# MEILIS Filesystem and storage design

**Status:** own on-disk format research; no filesystem code, formatter or disk image.

## 1. Storage constraints

Legacy phones commonly use eMMC/SD behind an internal Flash Translation Layer. MEILIS normally sees logical block devices, not raw NAND erase geometry; the FTL, cache-flush behavior, wear leveling and failure modes are controller-specific. A filesystem should not assume it can optimize hidden physical geometry.

The filesystem must target:

- low RAM use on 512-MiB Lite;
- bounded mount/recovery time;
- integrity checks and reliable crash recovery;
- power loss during metadata/data writes;
- safe update/rollback interaction;
- flash write amplification and wear;
- clear permission, ownership, encryption and backup semantics.

## 2. Existing design families studied as references

| Family | Advantages | Risks/trade-offs |
|---|---|---|
| In-place block allocation (FAT-like/ext2-like) | Simple, compact metadata and often low write amplification. | Crash during metadata update can leave inconsistent references unless wrapped in another atomic protocol. |
| Metadata journaling | Recovery can replay complete committed transactions; widely understood. | Journal writes and replay policy; metadata-only journal does not automatically make user file contents atomic or durable. |
| Log-structured / FTL-aware (F2FS-style concepts) | Sequential writes, checkpointing and cleaning can suit flash behavior. | Garbage collection, overprovisioning, checkpoint latency and RAM; device FTL makes exact alignment uncertain. |
| Copy-on-write/checkpoint tree | Atomic root update, snapshots and checksumming are possible. | Metadata write amplification, fragmentation, space pressure and complexity. |
| Small embedded flash FS (littlefs-style concepts) | Bounded RAM, metadata-pair commits and power-loss design for small flash. | Designed for embedded flash/block devices such as MCU NOR; its constraints and format should not be imported wholesale to phone eMMC. |

## 3. MEILIS Storage Format candidate

Proposed research candidate: a **bounded metadata journal plus copy-on-write root/checkpoint**:

1. A small replicated superblock/checkpoint identifies format version, generation, feature flags, root metadata and clean/dirty state.
2. Metadata updates append a transaction record with checksums and commit marker; uncommitted transactions are ignored on recovery.
3. Large file data uses extents; update/rename commits new metadata references atomically, while data blocks are checksummed in chunks.
4. Recovery validates both checkpoint copies, replays only complete transactions and can mount read-only if integrity is uncertain.
5. Background cleanup is bounded and may be deferred; foreground write must not trigger unbounded GC latency.
6. Reserved recovery space prevents a nearly full device from losing the ability to journal/delete/repair.

This is a candidate, not an asserted novel invention. It combines well-known design ideas and must be compared with simpler append-log, journal and COW variants. MEILIS must define its own exact on-disk structures, algorithms, test vectors, file API and implementation; copying another filesystem code or format is not proposed.

### Transaction promises to specify

- What is durable after `flush/fsync` equivalent?
- Are file data, directory entry and metadata committed atomically or separately?
- What happens on torn block, checksum mismatch, duplicate sequence, counter wrap, interrupted rename and full storage?
- How is replay idempotent and bounded in RAM/time?
- How are updates, snapshots, rollback and user `.meilis` document migration coordinated?

## 4. Boot, system and user-data partitions

Proposed logical classes (physical partition map depends on device):

- **Boot/recovery:** signed loader/kernel/profile and minimal recovery tools; as small/read-only as practical.
- **System image:** versioned read-only base, verified before activation; rollback slot only if the bootloader/storage actually support it.
- **Mutable system state:** logs, caches and service state with quotas/retention.
- **User data:** `.meilis` workspaces, settings and application data; separate keys/permissions/backup/migration.
- **Packages/apps:** separately signed artifacts or image extensions, not silently mixed with user documents.

Do not assume A/B space exists on legacy eMMC. Do not write to physical storage until a test device, stock restore plan and user approval exist.

## 5. Integrity, encryption and recovery

- Per-block/chunk checksums detect accidental corruption; authentication requires a key/MAC or signed metadata chain.
- Encryption is a separate design: key derivation, hardware-backed key availability, user recovery, device loss, offline unlock and factory reset must be defined before claiming encrypted storage.
- Do not invent a cryptographic primitive; select reviewed standards and audited implementations after a separate security decision.
- Repair mode should prefer read-only access and export user data before destructive rebuild.
- Test injected power loss at every transaction step; check idempotence, no cross-file data leak, correct free-space recovery and persistent `.meilis` data.

## 6. Memory and performance targets

The 512-MiB profile needs bounded metadata cache, read-ahead, dirty pages, journal and GC. Start with explicit caps and low-water thresholds; do not make background cleaning wake the device continuously. Report bytes read/written, write amplification at the logical-device boundary, mount/recovery time, p50/p95 I/O latency, memory high-water and number of flushes.

No measured filesystem budget or flash benchmark exists. Stage 6.4 Linux initramfs measurements are not storage-driver or persistent-filesystem measurements.

## 7. Sources

- [Linux F2FS design](https://docs.kernel.org/filesystems/f2fs.html): flash/FTL, log, checkpoint and cleaning trade-offs.
- [ext4/JBD2 journal](https://docs.kernel.org/filesystems/ext4/journal.html): transaction and replay behavior; metadata journal limits.
- [littlefs design](https://github.com/littlefs-project/littlefs/blob/master/DESIGN.md): bounded-RAM flash design, atomic metadata pairs, COW trade-offs; reference, not code/format selection.
- [UEFI Forum specifications](https://uefi.org/specifications/) and [Device Tree Specification](https://devicetree-specification.readthedocs.io/en/stable/).
- [RAUC slot/update model](https://rauc.readthedocs.io/en/latest/basic.html): comparative signed-update/slot concepts, not selected.
