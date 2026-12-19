# Portable launcher: bounded host contract

`src-tauri/src/builders/start_os.py` is a template embedded into the portable ZIP by `phone_project.portable`. This audit adds tests only; no runtime behavior or generated format is changed.

## Observed contract

- Resolve QEMU before reading the ELF or creating the disk. A missing/non-file executable stops; this is not executable provenance, signature or version validation.
- Verify the fixture ELF SHA-256 before disk creation/handoff. SHA is byte identity, not trust or ELF-loader qualification.
- Work in the unpacked script directory, including paths with spaces and Cyrillic characters, not the caller's directory.
- Create an absent `desktop.raw` exclusively with the72-byte MEILUI01 tag padded to512 bytes and5120 zero payload bytes. The tests observe successful creation, not failed-write rollback/durability.
- For existing data, reject symlink, non-file, link count other than1, size other than5632, or a mismatched full512-byte prefix before subprocess handoff. Preserve fixture bytes/mode/mtime/inode/link count. This is static fixture validation, not hostile-FS/TOCTOU defense. A dangling symlink currently fails via `FileExistsError` from exclusive create, rather than the translated disk message; it is preserved and no target is created.
- Preserve an accepted disk's payload rather than initializing it again.
- Replace the generated executable with the discovered QEMU path; use a list argv, serial stdio, portrait devices, disabled NIC/monitor/semihosting, one fixed private UI drive, localtime RTC. Ordinary extra CLI arguments are not forwarded.
- `--check` preserves headless display but **still launches QEMU**. Without it, Darwin selects Cocoa, other branches select default display. Return the subprocess status; preserve an injected subprocess exception object. Existing disk is left unchanged by the launcher before handoff.

## Evidence

`OS-BUILDER/tests/test_portable_launcher.py` contains27 opt-in tests of real scripts taken from newly generated fixture ZIPs. Most execute exact script bytes with a subprocess adapter; four execute the generated script in a private Python child and invoke a private fake QEMU executable. This observes cwd/list argv/exit status and pre-handoff rejection, without actual QEMU or GUI. Linux/Darwin/Windows selection in adapter tests is a branch test, not cross-platform execution.

```sh
python3 -B -m unittest discover -v -s OS-BUILDER/tests -p test_portable_launcher.py
```

Copied-source focused suite27×3 PASS; selected previous archive/ELF/inventory regression93 PASS. Ten distinct syntax-compiled template mutants exercise digest/symlink/hardlink/size/tag/`--check`/serial/executable/drive/exit semantics; accepted result and raw output are in [evidence](../../evidence/portable-launcher-2026-12-10/README.md). No new runtime defect was established; this is test coverage, not a fix or completion of U-36/U-42.

## Not qualified

Real QEMU boot/display/keyboard/package, native macOS/Windows/Linux acceptance, physical input, fallback executable existence/version behavior, permissions/blocked/FIFO/device paths, ELF symlinks/whole-file allocation, races after checks, dishonest writes, incomplete disk creation/cleanup, fsync/crash durability, signatures/trust/provenance, multi-process disk ownership/locking, hostile filesystem and rollback after handoff. The existing check-before-use launcher is not a sandbox. All46 statuses, storage/authority/hardware gates and Mind-last remain.
