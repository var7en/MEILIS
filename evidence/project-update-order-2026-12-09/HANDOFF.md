# Handoff · project update ordering

Read [README](README.md), [audit](AUDIT.md), [contract](../../OS-BUILDER/docs/PROJECT_UPDATES.md), [final manifest](final-verification.json), [readback](roundtrip-verification.json). Frozen one-shot scripts must not be rerun over existing outputs.

Only runtime change: existing project file writer moved after successful transaction/metadata UPDATE/count/log staging, before commit. Test module+12 actual-crate tests added. Seven original file-preservation assertions failed; final80 passed1 ignored×3,8 unique compiled assertion mutants across v1+v2, offline non-test lib check PASS. v1 partial missing-writer oracle failure retained, v2 uses existing direct manifest assertion and only last3 mutants. No live test/runtime change to satisfy observer, no earlier five replay.

Synthetic in-memory DB and owned temporary two-project trees only. No actual installed GUI/guest runtime/new package qualification. Database2/manifest1/TOML/schema/guest57 source list unchanged. Raw production56/installed5/canonical and22 frozen stages preserved. No production/frozen DB opens or replacement/publication/network/install/device/RF actions.

Bounded early-SQL failure ordering only. Partial file write/second-file failure/COMMIT error/crash can still leave file/database mismatch; real file journaling/recovery/authority contracts remain prerequisites. Do not claim atomic storage, hostile-FS enforcement or independent review. U-36/U-40 IN_PROGRESS, all46 IDs/gates/Mind-last retained. No child ran in failed reviewer lookups.

Next safe work: read-only inspect specific remaining local defects and reproduce before runtime patches; avoid arbitrary limits/features or replaying finished campaigns. Installer/package replacement, data migrations/recovery, physical/RF/network publication still need their explicit gates/permissions. Do not silently expand this fix into a storage protocol or restore snapshots over newer work.
