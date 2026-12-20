# Startup log audit

## Concrete defect

Original `VirtualMachine::start` called unbounded `fs::read` on early-exit launch diagnostics and unbounded `fs::read_to_string` on serial and portrait launch files every 100ms. A 25-second deadline does not bound per-read input; `diagnostic` limits output only after the file is allocated. Synthetic >2,000,000-byte fixtures reproduced acceptance of excessive data in the original expression extracted into a copied actual crate. No claim of a production exploit/end-to-end fault reproduction.

Original loop already used `Result` and centralized `child.kill` then `child.wait` on errors. This stage **retains**, not invents or repairs, that cleanup path. A targeted edit based on an incorrect assumed loop shape did not match and changed nothing; actual source was reread and only the three read sites changed. Baseline structural test stops at the real unbounded-read assertion; the final cleanup assertions were aligned with the existing Result loop before final capture. Do not interpret baseline as proof that original cleanup was missing.

## Fix and behavior

Private helper checks static regular/non-symlink path and opened descriptor regularity; accepts <=2,000,000 and observes <=2,000,001 bytes. Missing remains empty, other I/O/type/size errors now fail explicitly, routed through existing cleanup. Early-exit diagnostics remain lossy/trimmed/4000 characters; poll readiness retains strict UTF8 and existing boot/prompt/frame substrings. Nonportrait readiness does not consume launch log. 25-second deadline/100ms cadence/normal successful child ownership unchanged. No screen-art/project/resume/SQLite or log writer changes.

Bound matches existing preview import log scope. 457 historical evidence logs have maximum 143,061 bytes, not exhaustive all-future compatibility. Oversized historical/future logs intentionally fail without truncation/tail scanning. Static guard isn't hostile race/FIFO substitution/hard-link/concurrent-edit protection; allocation overhead/repeated I/O/disk quota and OS cleanup errors remain outside guarantee.

## Evidence

Baseline actual crate: 3 passed/6 compiled assertion failures, FIFO skipped because the original open would block. Exact file expressions retained mechanically; generic Read shim is equivalent unbounded read_to_end, not an original callable helper. Final actual crate: 68 passed/1 ignored x3, 10 new tests, 12 compiled assertion mutants and offline production-lib check PASS; 381 captured inputs unchanged. Accepted final tests execute static FIFO refusal; symlink-bypass mutant skips FIFO to avoid deliberately blocking open. Restoration verified.

Integration/cleanup ordering is structural source inspection with compiled early-return mutant, **not runtime start/child supervision testing**. Tests execute private file/readiness/diagnostic helpers, synthetic fixtures and FIFO creation, never SourceDirectory/workflow/GUI/QEMU. Prior SQLite/importer/managed manifest/resume suites retained, real_projects ignored. No independent child review: attempted session lookups failed, no child ran. No rustfmt in existing toolchain; no installation/dependency/network action.

## Read-only adjacent assessment

`phone.rs` already validates Screen on read (124–133), save before transaction and optimistic snapshot check (135–144), read/recheck around build (158–178), and transactional import with current log/snapshot recheck (255–262). Incoming preview logs already use static/descriptor regularity and <=2,000,001 consumption (188–207). Art accepts exact 144000-hex photo and 32768-hex icons; arbitrary 64KiB bound would break valid art. No new defect asserted there.

Other `.output()` collection and standalone exported launcher reads are not fixed by this stage. They have different child/build/template boundaries; no new claim that every Builder input/output is bounded, authenticated, race-free or qualified. Further work requires a concrete separately reproduced scope, not repeated reruns of frozen stages. U-36 and full backlog remain incomplete; Mind last and all gates preserved.
