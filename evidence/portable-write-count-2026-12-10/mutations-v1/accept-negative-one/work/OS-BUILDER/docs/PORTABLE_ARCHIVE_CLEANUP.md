# Portable archive staging cleanup

`src-tauri/src/builders/phone_project.py::portable` now owns the temporary ZIP path until `os.replace` succeeds. A `finally` block makes a best-effort unlink of that unpublished helper-owned path on error, including control-flow exceptions. After successful rename ownership is released; the published bundle is never selected for cleanup. Cleanup `OSError` is suppressed so it cannot replace the original error. ZIP members, contents, launcher permissions, output naming and return value are unchanged.

## Reproduction and tests

On an exact private copy of the original helper, baseline-v2 produced eight actual unittest assertion failures: constructor, ELF/script/license write, ZIP close, rename, control-flow cleanup, and missing cleanup attempt when unlink itself is denied. Existing bundle and unrelated sentinel were private fixtures. Baseline-v1 had a test-helper name collision with `TestCase.fail`; its source/raw results/runner and failure analysis are retained, not counted as valid reproduction.

The reusable opt-in suite is `OS-BUILDER/tests/test_portable_archive.py`:

```sh
python3 -B -m unittest discover -v -s OS-BUILDER/tests -p test_portable_archive.py
```

Run from a fresh copied MEILIS tree containing the helper, `start_os.py`, `image.py`, `initpack.py`, `pack_disk.py` and this test. Fourteen tests pass three times on fresh exact source copies. They exercise real ZIP creation and content/CRC checks, optional license, new/existing bundle, executable launcher metadata, original exception object identity, failure cleanup, unchanged old bundle/unrelated bytes/mode/mtime, temp descriptor closure before rename and no unlink after publication. No launcher, GUI or QEMU is started by these unit tests.

Eight unique syntax-valid helper mutants are detected by actual assertions: no cleanup, wrong cleanup target, failure to release ownership, cleanup masking original error, missing license, wrong executable permission, wrong return and missing ELF. A first mutation run found an oracle-order issue (missing member read caused KeyError before member-set assertion); that partial run is retained separately, not eight-mutant PASS. Fresh host-v2/mutations-v2 use the corrected member-set-first oracle.

[Evidence and regression results](../../evidence/portable-archive-cleanup-2026-12-09/README.md).

## Explicit limits

This is bounded cleanup, not a new filesystem/storage protocol, crash recovery, partial-file rollback, disk-full proof, hostile-directory/symlink/race defense, process supervisor, trust/signature/license/compatibility qualification or complete portable-package acceptance. An OS refusal to unlink can still leave the staged file; the original failure is preserved. A killed process cannot run `finally`. `prepare`'s separate temporary ELF publication is unchanged and remains outside this fix. ZIP close and temporary file close are attempted by their existing context managers. Cross-process interference and failures after a successful rename are not rolled back.

Guest sources,57-entry embedded source list, receipt/SQLite protocol and installed/as-built/production/shortcut/canonical outputs are unchanged. New Builder crate/embedded-source checks, when recorded in evidence, are local copied-source regression only, not GUI/device/physical qualification. U-36/U-40/U-42 remain IN_PROGRESS; all architecture/storage/hardware gates and Mind-last remain.
