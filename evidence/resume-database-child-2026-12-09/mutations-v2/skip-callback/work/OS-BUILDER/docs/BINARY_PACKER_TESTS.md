# Binary packer conformance · opt-in tests

`system/virt-armv7/test_binary_packers.py` tests existing MINI (`initpack.py`) and MEILFS01 (`pack_disk.py`) serialization. Production writer/guest/format/index code is unchanged. This is U-42 test coverage, not writable app storage or a new storage contract.

From a fresh copy of `system/virt-armv7` containing both packers and the test:

```sh
python3 -B -m unittest -v test_binary_packers
```

The24 tests cover:

- MINI golden bytes, counts1…8, duplicate/name/text/UTF-8/executable alignment-size rejection, byte-based1024-text limit, exact16384-byte image limit, input order/no mutation, all five existing negative fixture generators plus unknown rejection;
- MINI512 generated mixed text/executable images per run with fixed seed, independent serialized field/payload checks;
- MEILFS01 golden bytes, counts1…16, names and flat regular source policy, all unsupported byte values, file lengths1/511/512/513/4095/4096 and rejection outside1…4096, lexical order, sector offsets/padding, header/directory/payload CRCs, maximum66560-byte image and source bytes/mode/mtime preservation;
- MEILFS01256 seeded generated directory fixtures/run; independent field/padding/CRC checks (`struct` and `binascii`, no production decoder);
- real pack_disk CLI subprocesses on private disposable files: new output mode0444, exact format, existing file/symlink output refusal and unchanged target, invalid input creates no output.

Fresh copies pass24 tests×3, and eight unique syntax-valid writer mutants are caught by actual assertions: MINI count/alignment/offset/total size and MEILFS01 payload CRC/directory CRC/first sector/exclusive output. [Evidence](../../evidence/binary-packer-conformance-2026-12-09/README.md).

No production defect reproduced, therefore no production patch. No new QEMU/Builder/package/physical qualification is claimed by these host tests. They are not arbitrary-reader validation, crash durability/rollback, hostile filesystem race/symlink sandbox protection, malicious archive/resource-exhaustion proof or authenticity/provenance/license checks. Existing `initpack` inputs are trusted in-memory data; `pack_disk` uses its existing bounded file read and flat directory policy. CLI success tests do not guarantee recovery from mid-write/chmod failure. Existing MINI CRC enforcement and guest filesystem parsing are separate code and are not reimplemented here.

No runtime/Cargo/GUI wiring and no change to57 embedded source inputs. Protected canonical/installed/as-built/production/shortcut remain unchanged. All46 backlog IDs/storage-authority-hardware gates and Mind-last retained; frozen one-shot evidence runners must not be replayed.
