# Portable ZIP staging write-count — bounded local result

## Result

Nine baseline assertions reproduced `phone_project.portable` publishing ZIPs despite invalid underlying write results. A separate observation of exact baseline bytes found seven invalid archives among nine cases; a short rewritten header happened to remain readable, as did the case that wrote all bytes but returned an excessive count. All nine were published despite the invalid count.

The sole runtime file changed is `OS-BUILDER/src-tauri/src/builders/phone_project.py`: a private `_ZipStagingWriter` delegates positioning/file attributes and raises `OSError("Incomplete ZIP staging write")` unless each underlying write reports `len(data)`. `ZipFile` uses that adapter; temporary-file closure, pending-path cleanup, output naming and return value stay unchanged. No retry, additional full-archive read or new guest/schema input.

## Accepted evidence

- [Baseline](baseline-v1/result.json):13 tests,9 actual assertion failures,4 pass; fault tests use real Python ZIP creation and disposable files.
- [Published-byte observation v2](baseline-observation-v2/result.json):9 ignored invalid counts,7 invalid archives. ZIP samples retained. V1 is a failed harness attempt, not8-invalid evidence.
- [Host regression](host-v1/result.json):133 Python cases per run×3 PASS, including13 new tests,14 prior archive tests,14 prior ELF staging tests,9 prior ELF count tests,43 inventory,24 packers and16 ELF inspect tests. Copies/inputs unchanged.
- [All-write sweep](sweep-v1/result.json): each of31 nonempty real write positions rejects an injected short write before replace; old bundle/sentinel/source preserved. Empty writes/memoryview/seek/tell/flush/closed delegation pass. Successful old/fixed ZIP bytes identical under controlled ZIP timestamps and unchanged source metadata.
- [Mutation tests](mutations-v1/result.json):8 distinct syntax-compiled source mutants are detected by real assertions, not import/runtime errors.
- [Actual copied crate](builder-v1/result.json):98 passed/1 ignored; locked/offline non-test library check PASS. No GUI/profile/start/resume launch.
- [Final source/evidence manifest](final-verification.json) and [separate-process byte readback](roundtrip-verification.json), produced after documentation and protected-inventory checks.

[Runtime contract](../../OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md), [plan](PLAN.md), [attempts](ATTEMPTS.md), [handoff](HANDOFF.md).

## Boundaries

This is host-file fault injection, not field macOS disk-full/short-write qualification, physical/GUI/full-package/security acceptance, crash/durability/hostile-FS defense, or multi-artifact rollback. Dishonest full-count writes, source TOCTOU, repeated write/close errors preserving the first exception, allocation context-entry failure and unlink refusal remain unqualified. Published ELF/layout/logs are not rolled back after ZIP failure. No new QEMU campaign: guest sources and Builder57 list are unchanged. No independent review; two invalid review lookups started no child and were not credited.

All46 backlog status columns/gates/Mind-last stay unchanged. Production56/installed5/canonical/shortcut/as-built preserved; raw bytes only, no protected SQLite opens. No installation/network/device/RF/purchase/publication/commit/push. This bounded result does not complete MEILIS or establish that no other safe work remains.
