# Audit · real ramfb material draw follow-up

## Before execution

[checkpoint.py](checkpoint.py) checked the prior material-stage manifest SHA `bd967553679b80dba9ea98119ec3b781f0979a32a38b4b43a66ec89f9dad5a4c`, all 311 source hashes and prior evidence hashes. It captured 311 source files under excluded `before/` for a preservation comparison, not an instruction to restore. Raw production56 and installed5 inventories matched their preceding checkpoint. No database connection was made.

## Executions and failures

1. [render.py](render.py) / render-v1: raw default layout had no volume_tag, required by `MEILIS_SCREEN_VOLUME`. Strict compilation failed before QEMU; original runner/diff/source snapshot/log/result retained untouched.
2. [render-v2-runner.py](render-v2-runner.py): fresh source/work/output, same position fixture plus recorded copied-layout tag declaration. Two equal ARM ELFs, four actual QMP scenario processes returned0; [result](render-v2/result.json) PASS. Source inputs120; game rules/bot/controller and actual renderer unchanged except copied setup.
3. Same runner compiled a separate copied games.h wrong-text mutant. It reached move1 and [failed](render-v2/text-mutant.stderr) the draw pixel assertion, not compilation/timeout/boot. Expected negative evidence, no live mutant overwrite.
4. Independent-review attempts failed at invalid subagent session lookup. No child ran and no peer review result exists. This is a coverage limitation, not a passed review.

## Evidence precision

- Entire status-band bytes are checked using separately implemented atlas/blend math sharing shipped glyph data; no claim of independently verified glyph provenance or complete render pipeline.
- Terminal input checks observe full framebuffer/turn and actual controller route, not a full-byte RAM mutation trace or enforcement boundary.
- Home retains the RAM game; Undo restores active rendering; Close/menu does not prove internal board/history/search-buffer wiping. A prior `end_game` cleanup concern is only an unaccepted hypothesis: no lifecycle runtime patch was justified or made.
- Final private disk-byte identity is not proof of zero transient writes. These workflows do not start a new game/save settings, and no new save call was added.
- Already-dead synthetic initial material plus a legal move tests the existing post-move hook, not initial-import adjudication or replay reachability. Single white light portrait setup only.
- Full-frame repeatability is compared per disk mode, not claimed across arbitrary clock/platform/theme inputs.
- Previous OS regression/persistence/reproducibility/57-file Builder results belong to frozen prior stage, not executions in this campaign.

## Finalization

[finalize.py](finalize.py) verifies source changes limited to contract/status/roadmaps/development/changelog/U-40 row and append-only logs. Runtime stays byte-identical. It checks 20 frozen predecessor stages, canonical ELF, raw production56/installed5, all46 backlog IDs/gates/Mind-last, source-copy hashes, execution records, per-mode repeated frames and links. `before`, disposable `work`, `mutant-work`, `__pycache__` are excluded from final evidence manifest; captured source-inputs, failed outputs, build products, captures and runners are included. Manifest/readback are not self-hashed.

[Separate-process readback](roundtrip-verification.json) verifies final source/evidence hashes, 20 frozen predecessor stage inventories, raw protected inventories and append prefixes without replaying tests. See [acceptance](README.md) and [handoff](HANDOFF.md). After successful finalization, do not edit/reexecute this stage.
