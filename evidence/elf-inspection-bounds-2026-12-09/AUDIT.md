# ELF bounds · audit

## Reproduction and patch

Six selected original-source tests produced22 actual assertions, including malformed/truncated canonical copies. The final patch only changes `inspect`: minimum52-byte header, version1/header52/PH32/count3, table start/range, and each segment file<=memory plus complete in-file range. Existing supported executable/memory-layout predicate stays intact. No changes to build commands, guest source, formats or source index. [Contract](../../OS-BUILDER/docs/ELF_INSPECTION_BOUNDS.md).

## Positive and negative validation

Final reusable tests16×3, independent4096-range oracle/run, all160 fixture-shortening boundaries, valid BSS/gapped program table, unchanged returned bytes/hash/no writes, supported header and preserved guest-memory checks. Eight unique syntax-valid production source mutants fail assertions: skipped file range, file<=memory, ELF version, ELF header size, entry equality, permissions, nonempty initial image and guest memory end. They do not establish complete mutation coverage or adversarial ELF safety.

Actual copied crate88/1/check runs locked offline. Fresh regression-v2 completes32/32 QEMU checks plus disposable scratch persistence/FLUSH failures/reproducible builds, Builder57 literal-source include closure/compile/ELF/boot. Original-helper, fixed-helper and embedded-helper guest outputs all match SHA `40d05b1c8972d94a27b43a9fa5cd90ab696fab918c149786d3f68d9bbe8cacbc`.

## Retained failure and limits

Regression-v1 finished OS/Builder commands successfully but then failed an erroneous harness assertion that new outputs equal the old protected canonical. Failure analysis and exact runner-at-failure remain in v1. V2 uses fresh inputs/outputs and adds the controlled original-helper build; v1 was not replayed or relabeled PASS. The older canonical is independently preserved at SHA `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; it is not the identity oracle for current guest-source builds.

No independent review. Tests do not qualify general ELF loading, instruction correctness, ABI compatibility, trust/signatures/provenance/license, physical devices or enforcement. Whole-file allocation/hostile-FS races/section validation remain outside scope. No installed GUI/physical input/package acceptance. No production SQLite opening, publication, install or hardware action.

Finalization checks exact source diff and321 final paths from319 baseline,25 frozen predecessor evidence inventories, append-only logs, protected production56/installed5/canonical, links and46 backlog IDs. A distinct process rereads all frozen bytes without rerunning tests. [Manifest](final-verification.json), [readback](roundtrip-verification.json).
