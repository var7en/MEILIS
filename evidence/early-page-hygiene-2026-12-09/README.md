# Existing early-page release hygiene · 2026-12-09

## Result and scope

**PASS for the bounded checks below.** `system/virt-armv7/pages.c` now volatile-writes every word of a released 4096-byte page to zero **after all existing owner/range/alignment/reservation checks and before marking the slot free**. Acquire-time wipe, API, original ARM addresses, owner semantics, four-page pool and boot-record ABI are unchanged. The existing boot self-check dirties and checks entire allocated pages, then checks zeros immediately after release, before reuse.

This is an improvement to the existing trusted serialized/single-CPU early pool, **not** a new allocator, capability mechanism, process/VM enforcement, concurrency guarantee or physical-remanence guarantee. Integer owner forgery/ABA, DMA, cache/register/external copies and hostile metadata are not covered. U-12/U-13/U-14/U-18 remain BLOCKED; no claim of full OS completion or independent review.

## Host acceptance

- [host-v3/result.json](host-v3/result.json): strict Clang C11 (`-Wall -Wextra -Werror -pedantic`), ASan/UBSan, two 100000-step seeds repeated with identical stdout: **200000 unique corpus steps / 400000 executed steps**, including dirty/verify operations, not all successful allocations. LeakSanitizer disabled as unsupported.
- All 16 reservation masks; full-byte comparisons of the pool and both adjacent host-page canaries after each checked operation; reserved-page contents/metadata preservation; zero/wrong/max owner, exhaustion, reuse/double release, below/above/wrapped address denials, every 4095 misaligned offset, boot self-check.
- `pages.c` is byte-identical to runtime. **The host header is adapted:** pool rebased from `0x40400000` to `0x140400000`, range base widened to `uintptr_t`. This avoids macOS's low-address `__PAGEZERO`/startup constraints; it does not qualify the original boot-record ABI. Original `early.h` is preserved and separately used in ARM/QEMU below.
- Mapping is hint-only private anonymous `mmap`, with no `MAP_FIXED` fallback; any unexpected address is unmapped and rejected. Host page sizes 4096…16384 are accounted for. This is test-process-only memory, not host physical RAM.
- Eight selected compiled, intentionally unsanitized release mutants rejected: **seven assertions (SIGABRT), one SIGBUS** for removal of range checks. The latter is invalid-index/undefined-behavior crash detection, **not an assertion or a safe rejection by the mutant**. Mutations are sensitivity samples, not exhaustive proof.
- [host-v1](host-v1) failed closed on mapping; [host-v2](host-v2) compiled with reduced page-zero but terminated by signal before output. Neither is PASS; logs/commands/source copies retained. Rebase/header adaptation was confined to the host fixture in v3. No runtime workaround was added.

## Original-header ARM/QEMU acceptance

- [qemu-v1/result.json](qemu-v1/result.json), [first.log](qemu-v1/first.log), [repeat.log](qemu-v1/repeat.log): two clean builds from a preserved source snapshot and two cold boot checks with the **unmodified original header and addresses**. Four published artifacts identical across builds and ELF matches separate regression output.
- ELF SHA-256: `6c5794047af168948db0a013f89568bf3ba4b0db95448909e45253a15cb0e3f8`, only in this evidence stage.
- [mutant.log](qemu-v1/mutant.log): separate copied source, only release wipe removed; builds successfully and both cold QEMU runs stop at exact `MEILIS ERROR PAGES`, without later boot stages or prompt. Mutant ELF `40bc60ba0092b2a9d01540b28efbe6030b726521715f9b4e6a232de04026ab8a`. Production/runtime source never swapped for mutation.
- [regression-v1.log](qemu-v1/regression-v1.log): **32/32 existing QEMU checks plus isolated persistence and reproducibility PASS**. Persistence here is only the prior scratch experiment, not new application storage, organizer persistence or physical durability. QMP input coverage is not native AppKit/mouse qualification.
- QEMU virt-11.1/Cortex-A15, single CPU, no network; not physical device qualification or the entire host randomized corpus on ARM.

## Preservation and readback

[Checkpoint](checkpoint.json): 290 baseline source files backed up before edits. [Final manifest](final-verification.json) and [separate readback](roundtrip-verification.json) cover the allowed source/document changes, two new test files, prior 11 frozen stages, all 46 backlog IDs, local links, append-only WORKLOG/DAILY_PROGRESS and raw installed/production inventories. Source snapshots, failed runs, logs, outputs and hashes are retained. No SQLite database opened for this stage.

Canonical `system/virt-armv7/build/meilis.elf` remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; installed Builder/shortcut, as-built Preview, production projects/disks and previous frozen evidence are not replaced. Builder package/native inputs unchanged; source `pages.c` will affect a future explicit source build, not an existing installed package. No installation/download/publication/commit/push/ADB/RF/hardware action. Failed child-session lookup attempts created no reviewer; independent review absent.

## Reproduce safely

Use a **new, nonexistent** isolated output; never reuse/fill frozen directories or default canonical output:

```sh
python3 system/virt-armv7/tests/test_pages.py --out evidence/early-page-hygiene-new-host
python3 system/virt-armv7/image.py test --out evidence/early-page-hygiene-new-qemu
```

`accept_qemu.py`, `start.py` and `finalize.py` are one-shot stage capture scripts and must not be rerun. See [HANDOFF.md](HANDOFF.md) for recovery and next scope.
