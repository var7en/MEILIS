# U-36 · ELF inspection bounds evidence

Local helper-only structural fix in [image.py](../../system/virt-armv7/image.py), with [reusable opt-in test](../../system/virt-armv7/test_image_inspect.py) and [contract/limits](../../OS-BUILDER/docs/ELF_INSPECTION_BOUNDS.md).

## Evidence map

- [Plan](PLAN.md), [checkpoint](checkpoint.json), [319-path baseline](baseline.json); original source copies in `before/`.
- [Baseline](baseline-v1/result.json): six selected methods,22 assertion failures (`ValueError not raised`), no harness error. Includes a private canonical copy truncated after its program table.
- [Host v1](host-v1/result.json) and [final host v2](host-v2/result.json):16 tests×3 each. V2 additionally pairs both zero initial-image size fields to exercise the preserved nonempty rule. All160 shortened fixture prefixes, canonical/private copies, returned bytes/hash/no writes, valid BSS/gapped table, old memory checks and4096 seeded independent range classifications per run. No test execution on protected canonical bytes in place.
- [Mutants](mutations-v1/result.json), [records](mutations-v1/records.json): eight unique syntax-valid image.py variants detected by actual unittest assertions, not import/syntax errors.
- [Builder](builder-v1/result.json): fresh copied actual crate,88 passed/1 ignored plus non-test lib, locked offline. Not actual preview start/GUI/package acceptance.
- [Regression v1 failure](regression-v1/failure-analysis.json): both OS32/32+persistence/reproducibility and Builder57 compile/boot returned0, then the runner incorrectly asserted equality with the older protected canonical. Runner bytes at failure retained. Both fresh outputs equal `40d05b1c8972d94a27b43a9fa5cd90ab696fab918c149786d3f68d9bbe8cacbc`; canonical remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`. This is not reported as a complete v1 PASS.
- Fresh `regression-v2/` repeats OS/Builder checks and adds a build with original-helper bytes, holding all other source inputs fixed. Acceptance requires before/after/embedded guest ELF equality, **not equality with the old canonical**. See its `result.json`, `commands.json`, raw stdout/stderr and source hashes.
- [Audit](AUDIT.md), [handoff](HANDOFF.md), [final manifest](final-verification.json), [separate-process readback](roundtrip-verification.json). Finalization records source/evidence hashes,25 frozen predecessors, raw production56/installed5/canonical preservation and append-only log receipts.

## Safety and scope

No frozen one-shot runner is replayed. All build/test outputs are private copies, no live/frozen SQLite opens or installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push. Unrelated guest C/assembly and57-file Builder index unchanged. Failures retained, independent review unavailable. A structural PASS is not a loader/ABI/trust/security/hardware qualification; file reading remains whole-file/unbounded. U-36 IN_PROGRESS/all46 IDs/storage-authority-hardware gates/Mind-last remain.
