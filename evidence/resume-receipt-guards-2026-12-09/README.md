# Resume receipt guards · 2026-12-09

Bounded U-36 source-only stage after [managed manifests](../project-manifest-guards-2026-12-09/README.md), whose manifest SHA-256 is `1cf96a06b147d9345180d1f13406433d7de0f328e63602871628792f4b6fad24`.

## Result

- [Checkpoint](checkpoint.json): 305 baseline source paths/1,206 predecessor evidence files, protected raw inventories of 56 production and 5 installed files. Production/frozen SQLite never opened.
- [Baseline](host-baseline-v1/stdout): actual copied crate compiled, four tests passed and **six assertion failures** on mechanically extracted original read+JSON expression. Original resume was not invoked or modified in that baseline copy. [Extraction receipt](host-baseline-v1/baseline-extraction.json).
- [First final](host-final-v1/stdout): 55 passed/1 ignored. [Expanded acceptance](host-final-v2/acceptance.json): **58 passed/1 ignored ×3**, 15 new tests, **12/12 compiled assertion mutants**, accepted source restored and production-config `cargo check --locked --offline --lib` PASS. 379 captured input paths; documentation snapshots intentionally precede final documentation changes.
- [Writer compatibility](writer-compatibility.json): AST evaluation of actual return dictionary, no import/prepare/build/QEMU, three synthetic path scenarios 467/2,401/12,631 encoded bytes and downstream ASCII grammar cross-check.
- Runtime change limited to `virtual_machine.rs`: bounded regular-file receipt reader and four consumed-field checks before unpack/launch/database. Writer/unversioned shape/unknown metadata/bank != session preserved; not managed project.json or generated screen format.

[Contract](../../OS-BUILDER/docs/RESUME_RECEIPTS.md) · [Audit](AUDIT.md) · [Handoff](HANDOFF.md) · [Plan](PLAN.md)

## Evidence scope

Exact 65,535/65,536 acceptance and 65,537/1 MiB rejection; short reads at 1/7/4,096 bytes, injected I/O errors and consumed-byte bound; malformed UTF-8/JSON/truncation/deep nesting; required string fields and ASCII matrix; static symlink/nonregular/missing paths; unknown/Unicode/unused metadata and sentinel no-write checks. Source structural ordering test is not runtime resume acceptance. Tests do not launch SourceDirectory, app, workflow or QEMU. Existing importer/CRUD/configuration/SQLite tests retained; `real_projects` ignored.

No independent review: child-session lookups failed and no child ran. No formatter available in the existing toolchain; no component installed. Static regularity guard is not hostile filesystem/race/hard-link/FIFO-substitution/concurrency/crash-atomicity protection. `managed_directory` precedes the loader and may prepare directories. No GUI/package/device/trust/enforcement/persistence qualification or full backlog completion.

## Preservation

Final preservation receipts: [manifest](final-verification.json), [separate-process readback](roundtrip-verification.json). These are produced only after source/protected/predecessor checks. Frozen one-shot runners must **not** be rerun; create a fresh version/stage for new work. Do not restore `before` over newer user work. Installed Builder/shortcut/as-built Preview/canonical ELF/projects/disks remain protected; changes local, uncommitted/unpushed. U-36 IN_PROGRESS, authority/storage/hardware gates intact, optional Mind last.
