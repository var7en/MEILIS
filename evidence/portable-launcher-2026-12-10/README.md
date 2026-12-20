# Portable launcher — test-only host result

No new runtime defect was established in the tested scenarios. Launcher/helper/guest/runtime/embedded lists remain byte-identical to the preceding stage. The new file `OS-BUILDER/tests/test_portable_launcher.py` tests exact start.py bytes from real newly generated fixture ZIPs, without actual QEMU/GUI or protected state access.

## Accepted evidence

- [Checkpoint](checkpoint.json):335 prior source/doc paths snapshotted; prior ZIP manifest/readback verified, raw production56/installed5/canonical preserved.
- [Copied-source host tests](host-v1/result.json):27 tests×3 PASS, plus93 prior archive/ELF/inventory regression tests PASS. All copied input/work bytes verified after execution. Four scenarios per run execute generated start.py in a real private Python child and invoke a private fake QEMU executable; other cases use a subprocess adapter.
- Digest-before-disk rejection, missing/non-file QEMU, missing/corrupted ELF, exact new disk bytes, existing payload/metadata preservation, wrong header/size/empty/directory/symlink/dangling/hardlink rejection and no handoff; private script-directory cwd with Cyrillic/spaces, list argv, serial/portrait/NIC/monitor/semihosting/UI-drive/RTC/display/exit, exception identity and ignoring arbitrary CLI args.
- [Mutation tests](mutations-v1/result.json):10 distinct syntax-compiled template mutants are detected by actual unittest assertions, with no unittest errors. They remove digest/symlink/hardlink/size/tag checks or alter check/display, serial, executable, disk or exit behavior.
- [Final verification](final-verification.json) and [separate-process byte readback](roundtrip-verification.json) verify the evidence and protected bytes after docs/log updates.

[Contract and opt-in command](../../OS-BUILDER/docs/PORTABLE_LAUNCHER_TESTS.md), [plan](PLAN.md), [attempts](ATTEMPTS.md), [handoff](HANDOFF.md).

## Limits

No runtime fix, new QEMU/guest/Builder Rust/package/GUI/device/physical/cross-platform acceptance or independent security review. Branch tests with simulated sys.platform are not execution on those platforms. `--check` still starts QEMU headlessly; it is not validate-only. Static file guards are not race-free ownership/enforcement. A dangling symlink currently raises FileExistsError and remains untouched. No qualification for hostile-FS/TOCTOU, executable trust/version/fallback, symlinked ELF, blocked/special paths, partial disk creation/cleanup/short writes, fsync/crash durability, concurrency/locking or subprocess descendants. No frozen tests replayed, no protected SQLite opens or installation/network/publication/commit/push. All46 statuses/gates/Mind-last preserved; this is not completion of MEILIS or exhaustion of safe local work.
