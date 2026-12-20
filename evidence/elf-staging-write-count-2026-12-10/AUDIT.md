# ELF staging count · audit

## Minimal implementation and reproducibility

Checkpoint329 current paths from resume manifest a75190a87bd9f038dd4d3e5da10eed6639d626416ae171e037fb2c88580dffaa before source changes. Current helper change is exactly one ignored write replaced by a bytes binding and equal-length write-count guard. No other runtime/Rust/guest/format change. Count mismatch is OSError before os.replace/portable; finally cleanup unchanged. Full successful return metadata/digest/content unchanged in prior and new tests.

Baseline real prepare/private deterministic stream proxy writes the specified byte prefix and reports its count. Actual target stat proves truncated output published under original digest. Eight assertion failures and one full-write success; no import/test errors. Original runner postcheck failed because raw assertion text appears twice (source traceback and message), not because reproduction failed. classify_baseline.py reads existing raw files/command returncode/source hashes/byte reports, writes separate classification without executing tests; no replay, no baseline source edit. The original host.py postcheck remains retained as run.

Host120×3 comprises43 inventory+24 packers+16 inspect+37 staging, where37=14 existing ELF+14 real ZIP+9 new write-count. New fixture reuses prior setup/cleanup by composition, not inherited test duplication. Real staging bytes/replaces, mock build/header/screen/portable; zero, positive, one-byte-short, None/negative/overreported count, no-target, unlink refusal and full-write control. Refusal checks no replace/portable/retry, original target or absence, sentinel/mode/mtime, pending attempt, error message/type, temp teardown. New tests are opt-in; build.rs literal57 list unchanged.

Fresh actual crate98 passed1 ignored and non-test library locked/offline PASS. Fresh syntax-compiled Python8 unique source mutants each fail behavioral assertions, no syntax/import/test errors; this is not Rust/native compilation. Mutant/work/source snapshots retained independently. No new full guest/embedded/native/GUI results are inferred from prior runs; no independent review.

## Limits/preservation

Return-count validation cannot detect a lying full-count stream or a source change between digest and staging reads. Normal buffered file.write generally writes all or raises; fixture injection proves only the defensive unchecked-return boundary, not a measured field failure. No general ZIP writer fix, disk-full proof, context-entry-after-allocation recovery, crash atomicity/durability/hostile-FS/trust/security qualification. Prior layout/log writes not rolled back, unlink best effort, published ELF retained after later bundle failure. Resume cleanup remains direct-child best effort, not cross-resource rollback.

Finalization/readback checks330 current source/doc paths,31 frozen predecessors, production56/installed5/canonical raw bytes, unchanged46 statuses/IDs/Mind-last and append-only logs/local links. No live/frozen SQLite opens, installed/as-built/shortcut changes, external actions, install/device/RF/publication/commit/push. All U-36/U-40/U-42 remain IN_PROGRESS. [Handoff](HANDOFF.md).
