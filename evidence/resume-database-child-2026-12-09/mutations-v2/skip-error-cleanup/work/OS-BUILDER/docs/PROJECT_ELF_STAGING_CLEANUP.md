# Project ELF staging cleanup

`src-tauri/src/builders/phone_project.py::prepare` owns its `NamedTemporaryFile(delete=False)` ELF path until `os.replace` succeeds. The new `finally` makes a best-effort unlink of only that unpublished path on failure, including control-flow exceptions. After rename, ownership is released. Cleanup `OSError` cannot mask the original error. Digest naming, output bytes, screen gate, archive call and six return fields are unchanged. The preceding [portable ZIP cleanup](PORTABLE_ARCHIVE_CLEANUP.md) is unchanged.

## Reproduction and opt-in tests

An exact checkpoint helper copy produced six assertion failures: partial write, close, second ELF read, rename, control-flow cleanup, and absent cleanup attempt when unlink is denied. No errors in the accepted baseline. The 14 new `tests/test_project_elf_staging.py` cases run alongside the previous 14 real-ZIP cases, three times on fresh source copies. They use deterministic private build/screen/header/archive fixtures, not a real guest build or screen acceptance. They verify existing/new ELF publication, exact bytes/digest/return fields/call arguments, descriptor closure before rename, original exception identity, unrelated and previous bytes/mode/mtime on failure, no post-publication unlink, build/screen failure before allocation and retention of published ELF after a later bundle failure.

```sh
python3 -B -m unittest discover -v -s OS-BUILDER/tests -p 'test_p*.py'
```

Use a fresh private copied source tree. Eight unique syntax-valid prepare mutants are checked with assertion-only detection: no cleanup, wrong cleanup target, no ownership release, cleanup masking original error, missing ELF write, wrong returned artifact, bypassed screen check, wrong bank. A partial first mutation run exposed a default-MagicMock allocation in the pre-screen test; this could fabricate a path and cause a test error when the gate was bypassed. Its raw run is retained, not counted as eight-mutant PASS. The strengthened oracle rejects unexpected pre-check allocation with AssertionError; fresh baseline-v2/host-v2/mutations-v2 are authoritative.

[Evidence](../../evidence/project-elf-staging-cleanup-2026-12-09/README.md) records exact source snapshots, fresh actual Builder/embedded-source regressions and final byte readback. Unit fixtures do not qualify real QEMU screen behavior, GUI, installed package or physical device.

## Limits

Best effort only: an unlink OS error can leave staging; process termination can skip finally. No crash durability, filesystem transaction, short-write detection, hostile-directory/symlink/race protection, disk-full proof, new storage/receipt/SQLite protocol or security architecture. A failing context-manager `__enter__` after allocation is not qualified. Earlier layout/build log writes are not rolled back. A published ELF remains after subsequent portable failure; this stage does not provide multi-artifact rollback. Later resume/build-screen SQLite errors remain outside scope. Existing source ELF reads and whole-file allocation are unchanged.

Guest/57-source list/installed/as-built/production/shortcut/canonical are unchanged. U-36/U-40/U-42 remain IN_PROGRESS; architecture/storage/hardware gates, all46 IDs and Mind-last remain. No network/install/device/RF/publication or independent review is implied.
