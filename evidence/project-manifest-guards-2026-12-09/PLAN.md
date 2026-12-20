# Plan · Project manifest guards

1. Freeze/read back prior U-08 stage and 303 baseline paths; raw-hash installed/profile only. No production/frozen SQLite open, app/package launch or network.
2. Capture copied actual Builder crate; add public-operation assertion tests to the copy and reproduce unsupported-version acceptance and oversized reads before changing production source.
3. Keep project format schemaVersion=1, SQLite v2, path/ID checks, legacy unknown-field tolerance and CRUD output unchanged. Read a regular project manifest through one descriptor, at most 65,537 bytes; accept only <=65,536 bytes and version 1 before open logging/update writes/delete staging. Return parsed manifest with validated directory to avoid open's duplicate read.
4. 64 KiB is a bounded private implementation limit, not a public storage protocol. Current writer limits 80 name/2000 description Unicode scalars; even worst JSON control escaping plus fixed metadata fits with substantial margin. Verify this using actual serializer/CRUD, not live project reads.
5. Test each public open/update/delete gate and no-write result using synthetic owned directories plus in-memory SQLite snapshots (including operation log/sequence/cascades), exact boundaries, malformed/UTF-8/version/ID/path cases and legacy CRUD. Compile assertion mutants to verify oracles; run full copied-crate offline suite repeatedly. Do not edit frozen evidence or reuse old target directories.
6. Independent read-only source review if available; record limitations honestly. Format/schema/package/device/persistent UI/app-data, general hostile-filesystem race protection, crash atomicity and all U-36 completion are out of scope.
7. Write contract/audit/handoff/status, append logs only after tests, preservation/readback, then continue next justified safe work. Keep all architecture/hardware/storage gates and optional Mind last.

## Correction to predecessor draft wording

Detailed source inspection confirms `safe_project_dir` already reads/deserializes the manifest before **all** managed open/update/delete calls; `open` then reads it a second time. The defect is unchecked version and **unbounded** reads, not an absence of all pre-update/delete manifest validation. This stage preserves prior ID/path validation and adds bounded version-aware loading.
