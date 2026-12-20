# Calendar navigation · 2026-12-10

## Accepted bounded result

**PASS, not completion of U-09/U-42 or the OS.** Eleven January..November2105 baseline assertions reproduced a forward-navigation guard stopping at January2105. Only the existing guard in `tools.h` changed: later months of2105 are accessible, December2105 remains the last month. Existing UTC range, alarm/time/default/navigation layouts/save contracts are not expanded.

- [Plan](PLAN.md), [pre-change checkpoint](checkpoint.json), [attempt classification](ATTEMPTS.md).
- [Baseline-v2](baseline-v2/result.json):11 assertion failures, not sanitizer crashes. Baseline-v1 omitted a renderer stub constant and failed compile; retained.
- [Host-v2](host-v2/result.json), [v3](host-v3/result.json), [v4](host-v4/result.json):155598 grouped checks each, strict C11 ASan/UBSan (leak detection disabled), exact extracted date/calendar bodies. Independent Python datetime corpus covers49673 days;1632 months forward/back, every date/hit/render dispatch, epoch/end saturation, selected state/reminder/focus isolation. Host-v1 omitted explicit source path from evidence location and produced no runtime result; retained.
- [Mutations](mutations-v1/result.json):10 distinct compiled behavioral mutants, all assertion-detected without sanitizer errors.
- [Fresh regression](regression-v1/result.json):actual copied OS32/32 QEMU, private scratch persistence and reproducibility, unchanged Builder57 include closure/compile/ELF/console boot. Two fresh ELF hashes equal each other; protected canonical is checked separately, not required to match changed source.
- [Live bounded contract](../../system/virt-armv7/ui/CALENDAR_NAVIGATION.md), [live opt-in test](../../system/virt-armv7/ui/test_calendar_host.py).
- [Final verification](final-verification.json), [separate-process readback](roundtrip-verification.json), [handoff](HANDOFF.md).

## Limits and preservation

Drawing/alarm/focus/organizer adapters are host stubs, not new real-framebuffer/physical/AppKit/GUI/package acceptance. General malformed/out-of-domain date state, timezone/DST/leap seconds/clock jumps are outside this fix. No new persistence, scheduler, system notification delivery, sound, runtime architecture/security or hardware claim. Independent review was not performed or requested via invalid historical session lookups.

Protected production56/installed5/canonical and all46 status fields/gates/Mind-last are checked by raw hashing/status comparisons. No protected SQLite open, package/shortcut replacement, install/network/device/RF/purchase/publication/commit/push. Previous33 evidence stages are immutable; none of their runners were replayed. Current source index334 paths adds only the opt-in calendar test and contract to332 predecessor paths.

The stage becomes frozen after successful finalization/readback. Continue substantive safe local work with fresh bounded evidence, not edits or replay of these runners. It does not assert that all available local work is exhausted.
