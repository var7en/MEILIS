# U-36/U-42 · portable archive cleanup evidence

A concrete local failure reproduced in `phone_project.portable`: unpublished temporary ZIPs survived constructor/write/close/rename errors. Minimal `finally` cleanup now tracks only that helper-owned path, releases ownership after successful rename and preserves the original error if unlink returns an OS error. [Contract](../../OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md), [live test](../../OS-BUILDER/tests/test_portable_archive.py).

- [Plan](PLAN.md), [checkpoint](checkpoint.json), [323-path baseline](baseline.json): frozen packer predecessor and raw protected production56/installed5/canonical identity.
- [Baseline-v1 failure analysis](baseline-v1/failure-analysis.json): test helper accidentally shadowed `TestCase.fail`; raw errors and exact runner retained. Not accepted reproduction.
- [Baseline-v2](baseline-v2/result.json): exact old helper,14 tests,8 actual assertion failures and no errors. No production patch until this reproduction.
- [Host-v1](host-v1/result.json): initial corrected helper suite14 tests×3 PASS; [host-v2](host-v2/result.json): final member-set-first oracle14×3 PASS. Real private ZIP fixtures, original exception object, ownership/cleanup/content/CRC/permission/old-file checks, no executable launcher invoked.
- [Partial mutations-v1](mutations-v1/failure-analysis.json): missing-license variant exposed content-read-before-member-set test issue; original runner/raw variants retained, not counted as eight-mutant PASS.
- [Mutations-v2](mutations-v2/result.json), [records](mutations-v2/records.json):8 unique syntax-valid helper variants, actual assertions and no errors.
- [Actual Builder](builder-v1/result.json):88 passed1 ignored, non-test library check locked/offline, fresh source copies and private cargo target/TMPDIR. No dependency download, GUI or protected SQLite open.
- [Embedded regression](embedded-v1/result.json): exact57-source include closure/compile/ELF/console boot PASS with explicit private output. Guest sources/index unchanged; no full32-check guest suite rerun or whole-package/physical qualification claimed here.
- [Audit](AUDIT.md), [handoff](HANDOFF.md), [manifest](final-verification.json), [separate-process readback](roundtrip-verification.json).325 final source/doc paths,27 frozen predecessors, append-only logs/protected inventories.

No installed/as-built/shortcut/canonical/production replacement, commit/push/network/install/device/RF/publication. Not crash recovery, hostile-filesystem defense, storage/receipt/SQLite protocol change, process supervisor, trust/security/ABI/license/physical acceptance or independent review. U-36/U-40/U-42 IN_PROGRESS/all46 IDs/architecture-storage-hardware gates/Mind-last retained. Never replay frozen one-shot runners.
