# U-40 · Real ramfb material-draw rendering · evidence-only acceptance

## Result

**render-v2 PASS**. No live runtime changes. Two identical ARM fixture builds (`d7aeb59dc6ecddbb232d5884f2dd00e87aee8f5328dfab4551a21eca0b8746ce`), four cold QMP runs: two without disk, two with separate 5632-byte MEILUI01 disks. Actual ramfb, glyph decoder/coverage/blending, chess pieces, kernel and virtio pointer run without platform/drawing stubs. One separately compiled wrong-text mutant is caught by the intended pixel assertion.

| Evidence | What it proves |
| --- | --- |
| [checkpoint](checkpoint.json), [baseline](baseline.json) | 311 predecessor source paths checkpointed; prior frozen manifest and raw protected inventories checked before work |
| [render-v2 result](render-v2/result.json), [commands](render-v2/commands.json) | Two equal ELF builds, four successful scenario processes, expected wrong-text process failure |
| [fixture diff](render-v2/fixture.diff), [layout-tag diff](render-v2/layout-tag.diff) | Complete intentional test-copy adaptations: synthetic setup/selected view and tag declaration |
| [source hashes](render-v2/source-hashes.json) | 120 captured source inputs; actual rules/bot/games headers unchanged |
| [diskless1](render-v2/none1/result.json), [diskless2](render-v2/none2/result.json) | Repeatable full frames and lifecycle without a disk |
| [disk1](render-v2/disk1/result.json), [disk2](render-v2/disk2/result.json) | Same checks plus private-disk final byte identity |
| [draw frame](render-v2/disk1/draw.ppm), [Undo frame](render-v2/disk1/undo.ppm), [Close/menu frame](render-v2/disk1/closed-menu.ppm) | Full real-renderer captures; per-run folders also retain serial, QMP commands/responses and expected status bytes |
| [wrong-text assertion](render-v2/text-mutant.stderr) | Mutant reaches actual move1 and fails `draw` status-band comparison: 6867 differing channel bytes |
| [render-v1 failure](render-v1/result.json), [build log](render-v1/build1.stdout) | Initial raw-layout build failed on undeclared volume_tag before QEMU; retained, not reported as a passing execution |
| [final manifest](final-verification.json), [separate-process readback](roundtrip-verification.json) | Final source/evidence preservation and frozen-stage/protected inventories; no test replay |

## Scenario and oracle

The copied `screen_init` fixture has white king e1, black king e8, white bishop c1, white to move, two local players and light 480×800 portrait UI. It is a synthetic legal piece arrangement, not a replayed complete game. Its material is already dead before input; no initial-position adjudication path is added. An actual QMP pointer move e1→d1 makes the unchanged controller/rules finish the move and produce draw3. The fixture does **not** inject the result or substitute rules/rendering.

The raw default layout lacks the `volume_tag` normally supplied by Builder's generated header. Version2 appends a standard-shaped MEILUI01+lowercase-SHA256 declaration only in copied `layout.h`; it does not call or qualify the Builder generator. Diskless and disk-backed paths both use this tagged test build. Private disk initially consists of that tag padded with zeros; initial fixture installs chess only in RAM.

A separately implemented Python oracle uses the shipped font atlas as data and computes the whole x=[24,456), y=[120,180) status band, including blank pixels and coverage blending over white. It is an independent implementation, **not independent font provenance/design review**. Initial `Ход белых`, draw and restored active status must exactly match. The five reference strings (active/material draw/stalemate/two winners) have distinct pixel hashes; the compiled mutant changes only the material-draw text to stalemate and fails at the expected draw frame.

After draw, attempted black king/white bishop taps leave the turn and full frame unchanged. Home/reopen retains the full frame, Undo restores the initial full active frame, the same move recreates the draw frame, and Close/reopen changes the board region to the game menu. Eight full frames per successful run match across cold repeats within each disk mode. Final private disk bytes equal initial bytes; no transient-write trace was collected.

## Boundaries

This accepts **one synthetic light 480×800 QEMU fixture**. It does not qualify production setup, a complete replay, arbitrary themes/styles/scales, all chess dead positions/legality, complete tournaments, unfinished-game persistence, physical input/AppKit, installed package/device, storage/authority/process security, or measured energy/performance. Home retention is not persistence; Close/menu is not RAM wiping or process teardown. No independent reviewer ran: invalid subagent session lookups failed and are not review evidence.

The previous [material stage](../dead-material-draws-2026-12-09/README.md), including its OS32/32 and Builder regression/readback, remains frozen; those tests were not replayed here because runtime is unchanged. U-40 remains **IN_PROGRESS**. Other storage/authority/hardware gates, U-12/U-13/U-14/U-18 BLOCKED and Mind-last remain. Production SQLite was not opened; production/installed files were raw-hashed only. No canonical output, package, shortcut, as-built bundle, dependency, device, RF, network publication, commit or push was changed.

See [audit](AUDIT.md), [handoff](HANDOFF.md), [original plan and deviation](PLAN.md), and [runtime contract](../../system/virt-armv7/ui/DEAD_MATERIAL.md). These are frozen one-shot scripts after finalization: **do not rerun or restore their snapshots over newer work**. New questions require fresh copied inputs/output.
