# Calendar month navigation boundary · plan

Continue after game-history manifest `22cf77731354598cf13c2534f0dcc75a10e0246ca2d030209be8de2cfc79b83a` and successful separate-process readback. No frozen replay or edits. Snapshot332 indexed source/doc paths and protected raw inventories before runtime change.

Read-only triage: tools.h calendar next action checks `first.y<2105`, blocking all advances starting January2105. Existing organizer UTC contract explicitly includes1970..2105, excluding2106-01-01. Hypothesis: accepted-year off-by-boundary in navigation; reproduce January..November2105 separately through exact `calendar_ui(false,...)` body, with December2105 remaining stopped. Do not silently expand supported years.

If reproduced, minimal condition allowing months within2105 only. Keep initial civil day/alarm default, date model, calendar/organizer IDs, store/time/delivery policy, selection, layouts and saves unchanged. Add opt-in exact-source host test with independent Python datetime corpus for all49673 days/1632 months if those counts agree with generated data; derive actual counts instead of assuming. Exercise forward/backward navigation, epoch/end saturation, month/day hit boxes, state isolation and no-save stubs. Rendering uses stubs, not pixel/physical/GUI qualification. No new persistence, scheduler, timezone, DST or external clock source.

Strict ASan/UBSan repeats, distinct compiled behavioral mutants, fresh private copied guest32/persistence/reproducibility/Builder57 as appropriate. Record failures honestly and distinguish harness errors. Preserve46 statuses/gates, installed/production/canonical; no protected SQLite opens. No subagent lookups or independent-review credit. Mind last.
