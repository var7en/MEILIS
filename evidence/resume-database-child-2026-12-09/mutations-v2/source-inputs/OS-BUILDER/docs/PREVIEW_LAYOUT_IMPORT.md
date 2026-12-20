# Preview layout import (existing HOME2/HOME3/HOME4)

The Rust host importer reads the serial log of the explicitly associated preview session. It offers a candidate; the existing explicit Import action rechecks the project and log and commits the candidate to that project's SQLite row. This is not an arbitrary-file importer, a signed message protocol or a backup/restore mechanism.

## Record contract

`system/virt-armv7/ui/phone.h::report_layout` emits `HOME4` followed by 19 whitespace-separated fields:

```text
home effect0 effect1 effect2 effect3 folder0 folder1 outline quick wallpaper notice0 notice1 nav cols rows style material strength tiles
```

- `outline` and `wallpaper` must be exactly ASCII `0` or `1`; other spellings are rejected, not silently converted to false.
- `home`, effects, folder membership, shortcuts, notices, navigation, grid and controls pass the existing `Screen::validate`. `tiles` has exactly six ASCII digits, then the existing controls validator checks values/uniqueness.
- For existing legacy `HOME2`/`HOME3`, the accepted field counts remain 7, 8, 12, 13 or 15. Unspecified fields, including controls, retain the session snapshot values. No new legacy formats are invented.
- Records are selected newest-first, optionally prefixed by exactly `meilis> `. CRLF and ordinary whitespace separators are accepted. Empty/log noise lines are ignored. A line whose first token is `HOME` plus one or more ASCII digits is a layout record: unsupported numeric versions (including `HOME04`) or truncated supported records **error**, rather than falling back to an older valid record. Non-numeric `HOMEWORK`-style text is not a layout record.
- The newest accepted record equal to the snapshot means no change; older differing records must not resurrect earlier edits. Icons, wallpaper bytes, colours, folder titles and device labels are inherited; this log does not import them.

## Read / persistence boundary

The current local session name policy and eligibility query remain unchanged: the row has a session/snapshot and `config=snapshot`. The log is under `virtual-armv7/<session>.serial.log`. Existing metadata checks reject oversized/non-regular/symlink paths; the opened handle is additionally checked to be a regular file. Content reading consumes at most **2,000,001 bytes**, rejects more than 2,000,000, and requires valid UTF-8. An extra byte is read to reject overflow, not silently import a truncated prefix. Field collection is capped at 20 tokens, sufficient to reject extras beyond the 19-field current record.

This is a trusted local managed directory/session path, **not** a hostile-filesystem/no-follow/namespace-race defence or an atomic log snapshot. A file can still change while read; append during an incomplete record can produce a retryable error. Metadata checks/open/recheck do not establish authenticity, immutable provenance or a security sandbox. No locking/fsync/durability guarantee was added. The separate offline-input-inventory tool's POSIX protections are not borrowed by this importer.

Parsing and candidate queries do not write SQLite. Explicit import runs the existing compare-and-save transaction: current screen must equal the supplied previous screen, and the freshly read candidate must equal the supplied candidate. Failed parse/stale previous/changed candidate roll back without a row update. Other project rows/session metadata are not rewritten. The small private `import_preview` extraction allows this same production transaction body to be tested without Tauri app state; it adds no new command/API/schema.

## Host acceptance and limits

[2026-12-09 evidence](../../evidence/preview-import-validation-2026-12-09/README.md): baseline actual crate reproduced three assertion failures; final **27 passed / 1 intentionally ignored**, three full runs, 13 new import tests, 50,000 deterministic parser inputs per full run, and 8/8 compiled assertion mutants. Tests use in-memory SQLite and disposable local logs. Existing migrations/project/storage tests run too. The ignored test would build/run ARMv7 and was deliberately not enabled.

No new GUI/QEMU/package acceptance, installed update, production/frozen SQLite open, Windows/Linux runtime qualification, independent review or authority/storage/security gate removal is implied. The source change is not retroactively present in the frozen Preview package.
