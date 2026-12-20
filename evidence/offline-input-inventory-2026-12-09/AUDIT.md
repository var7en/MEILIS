# Audit — existing offline inputs and bounded claims

## Existing implementation reused (read-only inspection)

| Source | Observed meaning; not inferred capability |
|---|---|
| `OS-BUILDER/src-tauri/build.rs:7–26` | Literal list of 57 ARMv7 source/data inputs generates `VIRTUAL_SOURCES` via `include_bytes!`. This is the index reused, not a signed external component manifest. Exact generator shape outside the list is pinned locally so later generator changes fail for review. |
| `OS-BUILDER/src-tauri/src/builders/virtual_machine.rs:39–78,100–127,142–165` | Private mktemp extraction of sources plus workflow and 9 host helpers; `inspect` calls `managed_directory`, which creates storage, extracts sources and executes Python. Therefore it was not used as a no-write production inventory API. |
| `OS-BUILDER/src-tauri/src/builders/virtual_workflow.py:25–58,65–81,164–193` | `discover()` executes QEMU/xcrun/rustc/linker checks. `installed()` checks a local digest-named ELF, not publisher authenticity. `inspect` also performs discovery; none was executed in this stage. |
| `OS-BUILDER/src-tauri/src/builders/phone_project.py` | Generates project-specific headers and artifacts in private unpacked tree; not an external component catalog. |
| `OS-BUILDER/src-tauri/src/{repositories,dependency_resolver,devices}/mod.rs` | STATUS_KEY placeholders, no existing applicable repository/dependency/profile format. |
| `OS-BUILDER/src-tauri/src/platforms/mod.rs`, `core/mod.rs:50–83` | Selection-only platforms; repositories/dependencyResolver remain `notImplemented`, devices `partial`. Helper does not promote these statuses. |
| `OS-BUILDER/src/WorkspaceCanvas.tsx:10–19,145` | Screen/project configuration and fixed built-in app IDs/labels, including offline built-in catalog. Not component repository metadata or hardware compatibility evidence. |
| `FOUNDATION/MEILIS_ADAPTIVE_SYSTEM.md:3,32–66,79` | Explicit proposal: discovery software/profile DB absent; precise measured resources, trust/signatures/dependencies and feature tests still required. No profile format adopted here. |

The examined implementation has no ready production signed repository/profile schema to extend. That finding is scoped to the cited implementation, not a claim about every historical proposal or vendor file in the workspace. No parallel production package/dependency/hardware format was invented. The JSON here describes only this **developer source-list snapshot**.

## Final acceptance

`host-v3`: isolated copies of the index, 57 inputs, helper and test (60 files). Python AST parsed; 43 unittest cases run twice. Two CLI snapshots byte-identical; explicitly pinned local baseline `MATCH`. Eight parsed mutants each fail by assertions, not import/runtime errors: allow symlinks, allow hardlinks, skip generator pin, skip baseline pin, allow duplicate JSON keys, false compatibility claim, skip total-byte limits, fake content hashes. Logs, exact source closure and hashes are retained.

`host-v1` stopped after an unreviewed-generator mutant reached missing fixture files and raised an unintended OSError rather than the intended assertion. Test changed to exercise `paths_from_index` directly. `host-v2` found the duplicate-key mutant survived: the earlier test supplied an otherwise-invalid incomplete object and could reject for the wrong reason. Replaced with otherwise-valid top-level and nested duplicate records, plus malformed/missing keys/metadata/record limit tests. These are test-development defects, not falsely reported as final PASS. The helper itself was unchanged across the three host runs.

## Limits / residual risk

- Trusted quiescent POSIX root/ancestors and baseline parent, not atomic multi-file snapshot/hostile race proof. Directory-relative no-follow below root; root final component only, not every ancestor. File identity/size/timestamps checked around read, index reread; no claim of complete concurrent mutation defense.
- Hardlinked regular input files rejected; FIFO nonblocking and rejected. Limits are local safety bounds, not approved package or Lite budgets.
- No signature/revocation/trust root, licensing/provenance clearance, hardware discovery/ABI/dependency resolution, build/feature tests, install/health/rollback or guest activation. The index and local SHA pin prove byte identity only. Generated/host/native/toolchain/project inputs excluded; unindexed files ignored by design.
- No imported source/index evaluation, subprocess/network/discovery in helper. Acceptance runner executes only its own Python tests/CLI/mutants in explicit evidence paths. `-B` avoids bytecode writes; access-time metadata/stdout destination are not covered by content no-write promise.
- No independent reviewer. Invalid child-session lookup calls did not create a child; no review conclusion is borrowed from them.
- No new QEMU/GUI/package/device acceptance: runtime/build.rs/Rust capabilities untouched. Prior actual OS 32/32 remains historical task-cleanup evidence, not rerun or relabeled.
- U-34 is IN_PROGRESS for bounded prerequisite only, U-35 repository remains NOT_STARTED. U-12/U-13/U-14/U-18 remain BLOCKED; all storage/authority/hardware and A-03/A-04/D-01…D-12 gates unchanged; D-02 deferred. Mind optional/last/NOT_STARTED.
