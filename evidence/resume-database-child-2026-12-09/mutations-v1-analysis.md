# Partial mutations-v1 classification

The original runner is retained as mutations-v1-runner.py. Two compiled mutants were test-detected, then the runner stopped before creating the third mutant: its global exact-text uniqueness assertion found two copies of the cleanup sequence (open_saved_then and existing start). No compiler/runtime defect or escaped mutant was inferred from this tooling failure. mutations-v1 is partial, not PASS, and is not replayed.

The fresh mutations-v2 runner scopes edits to the intended production method before synchronizing exact-body adapters. Runtime sources/tests are unchanged by this correction. V2 uses a distinct exclusive directory and must independently compile and test all eight unique variants; no result is carried forward as v2 evidence.
