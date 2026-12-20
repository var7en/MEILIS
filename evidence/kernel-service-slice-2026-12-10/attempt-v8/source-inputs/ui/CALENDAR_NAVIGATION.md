# Calendar month navigation · bounded contract

The private `tools.h` calendar permits month navigation from January1970 through December2105, inclusive. Previous at the epoch and next at the last month are no-ops. This matches the organizer's existing UTC date range; it does not expand the supported years. Civil clock initialization and legacy alarm policy are unchanged.

The original forward guard `first.y<2105` stopped at January2105. Eleven exact-controller baseline assertions reproduced the blocked January..November transitions. The replacement permits an advance while `first.y<2105 || (first.y==2105 && first.m<12)`; no other runtime body was changed.

## Opt-in verification

From the repository root, use a fresh private output directory:

```sh
python3 -B system/virt-armv7/ui/test_calendar_host.py --out /absolute/fresh/private/calendar-test
```

The driver extracts the current `put_uint`, date functions and full `calendar_ui` body using unique source delimiters. It compiles strict C11 with ASan/UBSan, with drawing/focus/organizer/alarm adapters stubbed. Python `datetime` generates an independent 49,673-day reference (1970-01-01 inclusive,2106-01-01 exclusive), including weekdays/month lengths. The program checks:

- each date conversion, exact formatted date, calendar day hit and rendering dispatch;
- all1,632 months forward and backward, repeated epoch/end no-ops and late2105 transitions;
- selected day independence from month navigation, expected `past` clearing on selection, untouched clock/alarms/notes/focus/organizer state outside their explicit actions;
- organizer and note entry dispatch and header vertical exclusion edges.

Three accepted runs each passed155,598 grouped checks. Ten distinct compiled private source mutants were assertion-detected: old/inclusive/absent/early end guards, forward/backward offset errors, Gregorian century error, weekday error, stale selection-past and unintended reminder clearing. No sanitizer diagnostic; leak detection is disabled on this platform.

See [evidence and attempts](../../../evidence/calendar-navigation-2026-12-10/README.md).

## Exclusions

This is stub-rendered host controller/date verification, not framebuffer pixel/physical/AppKit/package acceptance. It is not a public date API or a guarantee for arbitrary corrupted `shown_month`, unsigned overflow/out-of-domain inputs, timezones/DST/leap seconds/clock jumps. It adds no storage, delivery, scheduler, sound, signal service, process isolation or security guarantee. The shared organizer remains RAM-only, its new event/alarm delivery disabled. Existing legacy reminders retain their separate limited behavior. Canonical ELF and installed Builder are not replaced.
