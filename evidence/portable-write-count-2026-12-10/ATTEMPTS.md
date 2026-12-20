# Attempts and corrections

- Two pre-stage independent-review calls used invalid nonexistent session IDs. Both failed before spawning a reviewer. No independent review is credited; no more invalid-session lookups.
- Checkpoint: PASS,334 predecessor paths/calendar manifest+readback/raw production56/installed5/canonical. Protected SQLite was not opened.
- baseline-v1: valid reproduction,13 tests/9 distinct assertion failures/4 passes, no unittest errors. Counted by `^FAIL:` records and summary, not repeated traceback text.
- baseline-observation-v1: **failed harness assumption**. Expected all eight non-overreport fixtures to be invalid. It stopped on `rewrite-short`, which remained readable because unwritten header suffix bytes already existed. Exact runner and three sample ZIPs retained; no PASS/result file. The raw failure is recorded in that directory. The runtime defect still stands: the invalid count was ignored.
- baseline-observation-v2: fresh observation output, actual validity recorded rather than assumed. All9 publish;7 invalid archives,2 readable. Accepted.
- Runtime patch follows baseline reproduction. host-v1:133 tests×3 PASS. mutations-v1:8 distinct syntax-compiled mutants assertion-detected, no test errors. builder-v1:actual crate98 passed1 ignored/offline lib PASS. sweep-v1:31 nonempty write positions rejected, delegation and controlled successful bytes unchanged.
- No failed source runner was replayed into its existing output directory. No QEMU/GUI/physical/package/review campaign or toolchain installation.
