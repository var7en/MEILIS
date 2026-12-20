# ARM ELF inspection: bounded structural contract

`system/virt-armv7/image.py::inspect` is a structural sanity check for the existing three-segment ARMv7 virtual image. It returns the exact input bytes and prints their SHA-256 only after all checks pass. It does not modify the file.

## Reproduced defect and minimal change

The original checker constrained the guest-memory layout but did not check whether segment bytes actually existed in the file. Six selected baseline tests produced22 assertion failures, including accepting a copy of the canonical ELF truncated immediately after its program-header table.

Before parsing program headers, the checker now requires:

- at least52 bytes for the supported ELF32 header;
- ELF `e_version=1`, `e_ehsize=52`, `e_phentsize=32`, `e_phnum=3`;
- the program table starts at or after byte52 and all three entries fit in the file;
- each segment has `p_filesz <= p_memsz`, `p_offset <= file length` and `p_filesz <= file length - p_offset`.

The existing magic/class/endian/ident-version/type/machine, RX/R/RW, entry, initial-image and disjoint guest-memory bounds remain. A zero-file-size data segment with nonzero memory size remains supported (BSS); its offset must still lie within or at the end of the file. A valid gap between the ELF header and program table is supported. Section headers are not used or newly validated.

## Tests and evidence

[Opt-in unittest suite](../../system/virt-armv7/test_image_inspect.py):16 tests, all160 shortened fixture prefixes, real canonical copies, segment overflow/truncation/memory-size failures, supported header shape, preserved memory checks, BSS/table-gap successes, exact return bytes/hash/no input writes, and4096 deterministic independently classified file-range cases per run. It does not execute ELF instructions.

For a fresh copied tree with its copied `build/meilis.elf`, from `system/virt-armv7`:

```sh
python3 -B -m unittest -v test_image_inspect
```

[Versioned evidence](../../evidence/elf-inspection-bounds-2026-12-09/README.md) records host repetitions, eight unique syntax-valid source assertion mutants and fresh isolated actual-OS/Builder regressions. Frozen one-shot evidence runners must not be replayed.

## Explicit limits

This is not a general ELF loader, exhaustive ELF/ABI/instruction validator, authenticity/signature/provenance/license/compatibility verifier or a sandbox/security boundary. Passing does not qualify hardware, packages or physical input. Reading the entire local file is unchanged: there is no new file-size cap, no hostile-filesystem race/symlink policy and no storage-atomicity guarantee. Memory-field checks do not establish that instructions implement MEILIS correctly.

Only the Python build/inspection helper changed; guest C/assembly, formats, the57-entry Builder index, installed/as-built packages, canonical ELF, shortcut and production profile are not replaced. U-36 remains IN_PROGRESS; storage/authority/hardware gates and Mind-last remain.
