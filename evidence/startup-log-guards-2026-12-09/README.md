# Startup log guards · 2026-12-09

Bounded U-36 source-only stage after [resume receipt](../resume-receipt-guards-2026-12-09/README.md), prior manifest `037c305d5b65f0d4072779299c732ddbca59fa76348cc1f03eeb9828b52d4e13`.

## Results

- [Checkpoint](checkpoint.json): 307 baseline source/document paths, 1,215 prior evidence files, raw protected inventories of 56 production/5 installed files; no production/frozen database open.
- [Baseline stdout](host-baseline-v1/stdout): copied actual crate compiled, **3 passed/6 assertion failures**, static FIFO skipped to avoid known blocking original open. [Extraction](host-baseline-v1/baseline-extraction.json) distinguishes original file-read expressions from added generic reader shim; original `start` unchanged and never invoked.
- [Accepted final](host-final-v1/acceptance.json): **68 passed/1 ignored ×3**, **10 new tests, 12/12 compiled assertion mutants**, accepted copy restored, locked/offline production-library check PASS. All 381 captured input files unchanged; final docs intentionally follow test capture. `real_projects` explicitly ignored.
- All three unbounded reads in startup polling/exit diagnostics replaced with private regular-file bounded read: **2,000,000 accepted/2,000,001 observed bytes per file**. Missing remains empty; other I/O/type/size errors fail through existing kill/wait cleanup. No writer/schema/SQLite/guest format changes.
- [Prior log observation](prior-log-observation.json): 457 historical evidence logs, largest 143,061 bytes. Supporting local compatibility evidence only, not a live launch or future-size guarantee.

[Contract](../../OS-BUILDER/docs/STARTUP_LOGS.md) · [Audit](AUDIT.md) · [Plan](PLAN.md) · [Handoff](HANDOFF.md)

## Acceptance scope

Exact boundaries, short reads (1/7/4096-byte chunks), consumed-byte cap, injected errors, byte preservation, missing/directory/static symlink/dangling/FIFO, 32 boot/prompt/frame/portrait combinations, invalid UTF8, oversized marker inputs and lossy/4000-character diagnostic formatting. Structural source integration test checks bounded call sites and existing owned-child kill→wait→error order. **No actual start, SourceDirectory, workflow, GUI or QEMU executed.** Only compiler/test processes and private FIFO creation tool ran.

12 mutants cover truncation/unbounded read/exact-boundary/size refusal/static symlink/read errors/missing-log behavior/frame/boot/prompt/invalid UTF8/early return before cleanup. Baseline and symlink-bypass mutant skip FIFO to prevent intentional blocking; restored final executes it. No independent review occurred: child-session lookups failed, no child ran. Existing environment lacks rustfmt; no toolchain component/dependency installed.

## Preservation and limits

[Final manifest](final-verification.json) and [separate-process readback](roundtrip-verification.json) are the checkpoint only after both report PASS. 18 prior frozen stages, canonical ELF/installed package/as-built Preview/production protected. Frozen scripts must not be rerun or prior snapshots restored over new work.

Trusted quiescent filesystem guard only, not hostile-FS races/FIFO substitution/hard-link ownership/concurrent edits, deadline on every blocking read, disk-growth quota, streaming supervisor, artifact authenticity, runtime process cleanup proof, GUI/package/device acceptance or full backlog completion. Cleanup OS errors remain ignored as before. U-36 IN_PROGRESS; all storage/authority/hardware gates intact, optional Mind last. Local changes remain uncommitted/unpushed.
