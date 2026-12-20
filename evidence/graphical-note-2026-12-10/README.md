# Graphical N-01 — copied ARMv7/QEMU acceptance

**Date:** 2026-12-10  
**Result:** PASS for the private graphical note-only composition, layered on the already accepted N-01a controller/recovery evidence.

## What ran

`attempt-v2` is a newly copied source tree and separately built ELF (`0d73bfe0f69c6c6613fc85e94864bfd7f670a6c2d79fe1817a32ceffcae70409`).  The canonical ELF remained
`944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`.

`acceptance-v5` seeded a valid empty private 262-sector `MEILTX01`/`MEILFS01` volume, launched the copied ELF with QEMU ramfb, virtio keyboard/tablet and QMP, and drove pointer input through the real organizer route. It did not use console note commands for the UI scenario.

1. Opened the private graphical note route, entered UTF-8 Cyrillic `темт` in both title and body via the on-screen ЙЦУКЕН keyboard, and captured opened/dirty frames.
2. Chose Close while dirty; the captured prompt offered cancel/discard/save. Cancel returned to the dirty editor.
3. Explicit Save produced the acknowledged saved frame; close followed only after that acknowledgement.
4. Terminated that QEMU process. A fresh process reopened the same volume; exact bytes independently decoded to ID `1`, revision `1`, title/body `темт`.
5. Edited the body to `темттемт`, explicitly saved, closed, and exact disk decoding confirmed ID `1`, revision `2`, title `темт`, body `темттемт`.
6. Captured a pre-I/O rejection (empty title) and a post-I/O synthetic flush failure (`UNCONFIRMED`). The graphical status implementation does not render either as saved; the uncertain draft remains in the active process and the N-01a adapter latches writes.

`acceptance-v5/result.json` contains the command result, exact final values and hashes. PPM frames `01`–`09`, process serial logs, and only disposable scratch volumes are retained beside it.

## Retained failures and runner history

- `attempt-v1` is retained: compilation stopped at the missing `type_keys` declaration.
- `acceptance-v2` is retained: the runner supplied a scratch path rejected by the copied-build guard.
- `acceptance-v3` is retained: its independent wire oracle expected the wrong Cyrillic word (`тест` rather than the actual tapped `темт`).
- `acceptance-v4` first passed the core create/cold-reopen/revision and failure paths. `acceptance-v5` is the authoritative final graphical run because it additionally records the Dirty Close prompt and cancel path.

## Boundaries

This is not a production storage format, common application-storage ABI, MEILFS01 writer/mount, migration, backup/export, authority/process isolation, installed Builder update, canonical-ELF publication, physical-media durability, device-EIO/power-loss test, or independent review. Existing RAM-only tasks/events/alarms remain separate. No frozen N-01a campaign or broad regression was replayed.
