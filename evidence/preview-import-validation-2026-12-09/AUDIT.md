# Audit: existing preview importer, not a new format

## Evidence-backed defect

The frozen baseline `before/OS-BUILDER/src-tauri/src/builders/phone.rs:188–229` reads a session serial log, scans backwards for literal `HOME4 `/`HOME3 `/`HOME2 `, and parses the candidate. At lines 213/216, wallpaper and outline are assigned via `token == "1"`; any other token becomes false. Bare `HOME2` and unknown numeric versions are skipped as noise; a prior differing valid record can then be offered. The baseline metadata length check precedes an unbounded `read_to_string`, so the content limit is not enforced if a regular file grows after metadata inspection.

`host-baseline` compiled the real copied crate and ran nine integration-unit tests against this importer. Six passed, three failed by assertions, preserving examples: outline `2` accepted; bare latest HOME2 fell back; latest HOME0 fell back. This baseline did not reproduce a filesystem race. The growing-reader test subsequently verifies the new read primitive's bound independently of metadata/file timing.

## Narrow source changes

- `phone.rs::incoming` keeps existing SQL eligibility, session name checks and managed path. It opens the log, checks the opened handle is regular, delegates bounded UTF-8 read, then calls a private pure parser.
- `read_preview_text` consumes at most 2,000,001 bytes and rejects lengths above 2,000,000. This avoids silent truncation acceptance. Read/UTF-8 errors propagate. Growing reader deliberately never ends and delivers 137-byte short reads: test proves finite consumption/overflow rejection.
- `parse_layout` retains legacy counts (7/8/12/13/15) for HOME2/3, 19 fields for HOME4 and Screen semantic checks. Bool tokens are exactly ASCII 0/1. Newest first-token `HOME` + ASCII digits is authoritative: unsupported numeric version/bare or malformed supported record errors; no older fallback. Whitespace-token parsing also accepts tabs/leading whitespace; generated guest output remains the same ASCII-space form. `HOMEWORK`/nonnumeric suffix noise is not a numeric version record. Optional exact `meilis> ` and CRLF remain supported.
- `import_preview` is the unchanged existing transaction body extracted from Tauri command state acquisition for direct tests. It still checks previous screen and re-reads current candidate before UPDATE, sets only that row's config/snapshot and commits. No new command registration, DB schema, disk format, guest output, provenance/capability status or build dependency changed.
- Guest `system/virt-armv7/ui/phone.h:45–58` still emits HOME4 fields exactly as before; all 57 indexed guest inputs and build.rs unchanged. Existing imported icons/photo/colours/device/folder titles are inherited, not parsed from the log.

## Final host tests

Real crate, cached locked offline Rust dependencies, private source/work/target/temp. Final 27 passed + 1 ignored three times: 13 import tests plus 14 prior tests. The 50,000 deterministic Unicode corpus per full run is a no-panic/accepted-Screen invariant exercise, not exhaustive fuzzing or a malicious-input proof. Directed cases cover both bools/current+legacy, supported field counts/semantic limits, unsupported versions/bare tags/no fallback, newest no-change/prompt/CRLF/noise, nonregular/symlink/UTF-8/size/read failure, icons/photo/device/colours/titles retention, DB no-write rejection, stale previous/changed log/no repeat import and isolation of another project.

Eight exact source mutants compile and fail assertions: coercive booleans, unknown-version fallback, bare-tag fallback, omitted semantic validation, exact-limit truncation, oldest-first scan, omitted previous-screen check, omitted log-candidate check. After mutation tests, accepted source was restored and full suite repeated successfully. No failed final run is hidden. Baseline expected failures remain evidence, not PASS.

## Residual scope

- Trust local managed root/ancestors/session/filesystem. Metadata/open/recheck is **not O_NOFOLLOW or hostile namespace defence**, no file lock/atomic snapshot/stable-before-after identity guarantee. Concurrent append can reject an incomplete newest record; retry after guest finishes. No signed/authenticated serial protocol.
- No production/frozen SQLite opened, no GUI/QEMU/new package acceptance, no build/install/download/publication/commit/push/ADB/RF/hardware. Cargo itself builds the copied host crate and its cached dependencies, including build scripts; not a no-execution source inventory operation.
- No independent review was obtained: invalid child-session lookup calls created no child; no reviewer conclusions exist. U-36 remains IN_PROGRESS, U-01 package/window acceptance unchanged, U-07/U-08/U-40 persistence/features not solved by this host validation. Process/storage/authority/hardware gates preserved, Mind last/NOT_STARTED.
