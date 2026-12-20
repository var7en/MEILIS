# Existing task lifecycle audit

This is the implementing agent's bounded source review, **not independent review/security qualification**. Repeated invalid child-session lookup attempts did not create a reviewer.

## Concrete change

Before this stage, `task_launch_step` unconditionally built mappings from `launch_page`/`launch_stack`, even when both were zero. `host-baseline-v1` preserves exact original source: the main directed cleanup suite passed, while `inactive-step` terminated on the mocked MMU's valid-stack assertion (SIGABRT, -6). This demonstrates reaching the MMU boundary without a live task, not an observed physical-device crash/exploit.

The only production-source change is an early `!task_launch_active()` → IMAGE_FAILED return at the start of `task_launch_step`. Final host and original-header ARM control-plane harness reject an inactive call without MMU/timer/User entry or exit-code modification. The no-guard compiled mutant is caught by the same assertions.

## Existing callers and shared state

- `ramfb.c:screen_step` returns while `running` is false; launch completion turns it false. Explicit close is dispatched between user intervals and also clears the UI running state. Existing UI avoided the newly guarded precondition violation.
- `console.c:176…199` rejects task/run/queue commands while a launcher task is active. The console loop calls `screen_step` before dispatching input. No scheduler/concurrent launch is introduced.
- `init_image.c:init_program_begin/run` performs private program validation; synchronous execution reaches `task_run_image`. Static map tables are shared across synchronous/async paths. Direct internal synchronous calls while async is active remain an unsupported precondition, not enforced at every function. Current console callers serialize them; this is **not** safe public re-entrant API/hostile-caller isolation. No speculative API redesign added.
- `task_entry.S:91…112` saves the 17-word launcher context on a timer pause. Initial synchronous entry does not write it; terminal async return after an earlier pause leaves the saved snapshot until `task_launch_close` zeros it. The final harness mock writes saved context only on unexpired async pause, not every synchronous return. `host-baseline-v1`/`host-v1` retain the earlier over-eager mock and are superseded by final `host-v2`.
- `platform.c` chooses PAUSED for non-final timer intervals and TIMEOUT for final ones; `task_timer_finish` also detects final expiration. The final directed harness accounts 127 non-final intervals plus one final interval at fixed simulated 8192 Hz and separately checks expiry overriding a nominal successful result. This is arithmetic/control flow, not a real IRQ latency measurement or all frequencies.

## Resource assertions and limitations

Code and stack use the existing integer owner 8 (sync) or 9 (async). Tests cover no/two-slot availability, first-page rollback when stack allocation fails, one unrelated retained page, all 1024 valid four-byte image lengths and all invalid lengths through PAGE_SIZE+4, pause retaining two pages/context and unmapping, exit/fault/timeout/explicit close returning pages, full-byte zeros before reuse, cleared mapping descriptors/context and immediate relaunch. Duplicate begin/close and inactive calls preserve checked memory. Two adjacent canaries/reserved page remain intact.

Metadata/owners/pool and pointer arguments are trusted. No null/unreadable input, forged owner, corrupted pool, concurrent caller, DMA/cache/register physical-erasure guarantee, multiple address spaces, fresh lifetime handles, permissions/public ABI or full background service model is qualified. The ARM directed harness executes privileged C with MMU/cache off and mocked MMU/timer/User boundaries; it checks original 32-bit header and address arithmetic only. Actual OS User-mode/IRQ/MMU behavior is covered only by the separately rerun existing 32/32 QEMU suite and cold boots, not by those mocks.
