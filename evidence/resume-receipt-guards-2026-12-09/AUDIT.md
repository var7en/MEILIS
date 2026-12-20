# Resume receipt guard audit

## Finding and correction

Original `VirtualMachine::resume` unbounded-read `last-screen.json` into arbitrary `serde_json::Value`, checked the old session string, then unpacked sources and entered `open_saved`. Existing Python already checked ELF hash/size/inspection and bank/tag/volume properties. The defect is **unbounded/late host receipt validation**, not a missing downstream hash/tag check or arbitrary execution via the unused `artifact` path. A malformed receipt could reach source creation, saved/digest writes and log rotation/workflow before downstream rejection; no production exploit or full end-to-end reproduction is claimed.

Baseline preserved the exact original read+parse expression as a private test helper in a copied actual crate. Six compiled assertions failed; four tests passed. This isolates the loader behavior and is not a test of original runtime side effects. Final production source uses a private bounded regular-file read/decode helper, validates sha256/session/bank/tag, and invokes it before SourceDirectory/open_saved/AppState. Parent managed-directory preparation still precedes validation.

## Compatibility

- Receipt is unversioned, not managed project.json or Screen; schemaVersion metadata remains unused.
- Unknown/Unicode metadata preserved; unused paths are not resolved. bank != session required for repeat resumes and accepted.
- Bank/tag grammar matches Python; session is confined to the current emitted Builder namespace. No caller API/schema/SQLite/guest format/dependency changes.
- AST evaluation of only the actual writer return dictionary supports three compact receipt scenarios. This is not execution of build/export or an absolute bound for future extensions. Oversized historical/future receipts are intentionally refused, not silently truncated.
- serde_json duplicate-key behavior remains unchanged; deeply nested JSON still follows its recursion limit.

## Tests

Final actual copied crate: 58 passed/1 ignored x3, 15 new tests, locked/offline production-lib check PASS. 12 compiled mutants fail assertions: truncated/unbounded reads, exact-boundary rejection, missing size rejection, symlink following, required-field bypass, sha/tag/name grammar bypass, 81-byte suffix, uppercase hex, validation after source unpack. The ordering mutant is caught structurally; **no actual resume/SourceDirectory/log rotation/child launch** was run. Mutants change copied source only, restored accepted inputs checked against source hashes.

Synthetic path snapshots cover input/neighbor bytes, not all-machine filesystem or SQLite no-write semantics. Existing SQLite/importer/CRUD suites pass; production/frozen databases were never opened. `real_projects` remains ignored, no QEMU/package/GUI result added. No independent review occurred: invalid child-session lookups failed; none of those calls constitutes review. The prior environment lacks rustfmt; no installation attempted here.

## Remaining limits

Static symlink/type checks and descriptor regularity are not hostile-FS race-free protection, hard-link ownership or concurrent-edit defense. A path substituted with a FIFO between checks remains outside scope. No atomic storage/recovery/durability, artifact authenticity, kernel authority, app persistence/delivery or architecture adoption. Other workflow reads and start-log reads remain outside this patch. Installed package/shortcut, canonical ELF, as-built evidence and production profile remain protected. U-36 and full U-01…U-46 backlog are not complete; Mind last and all gates retained.
