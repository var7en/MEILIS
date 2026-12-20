# Native Preview keyboard · 2026-12-09

## Scope

U-01/U-06 remain IN_PROGRESS. Preserve Preview 20261209 as-built/test bundle, frozen evidence, production, installed Builder/shortcuts, canonical ELF/layout, PL011/SQLite, HOME4/MEILUI01. New native helper and disposable guest tests only. Baseline verified against preceding 265 source/438 evidence hashes and 56 observed production paths/hashes.

## Work

1. Replace limited send-key shortcuts with physical macOS virtual key → QEMU qcode down/up for letters, digits, punctuation, editing/navigation and separate Shift/Ctrl/Option. Guest owns QWERTY/ЙЦУКЕН layout, Ctrl+Space and Caps state; no host Unicode/IME/clipboard injection. Escape sends actual Escape, not digit 1.
2. Keep Cmd+W/Q and Cmd+ +/-/0 host-local; never forward Command chords. Release held keys when native first responder/window/application loses focus, before modal sheets and close. Inherited modifiers/repeats must not become fresh guest presses.
3. QMP has bool down, not a repeat value/focus token. Do NOT implement repeat as synthetic key-up/key-down, which would bypass guest focus-generation ownership. Qualify native down/up first; host autorepeat is deliberately suppressed pending an owner-preserving guest repeat contract. This limitation must be explicit, not described as full input completion.
4. Compile native helper. Exercise actual NSEvent methods and resulting QMP, then actual QEMU guest state through serial diagnostics, covering EN/RU, selection, both-side modifiers, Enter no-send, Home/Close/overlay ownership and host focus cleanup. Generated JSON alone is not guest acceptance. Synthetic NSEvents do not qualify physical hardware/AppKit routing or visual acceptance.
5. Attempt real native window inspection using approved Computer Use if available. Record blockers without substituting Builder mockup/serial/frame-ready for guest visual.
6. Update status/roadmaps/component instructions and append-only logs. Freeze limited evidence/readback; do not install or replace existing artifacts.

No independent child review has run (subagent attempts unavailable). No commit/push/publication/install/ADB/hardware/RF. Do not request routine permission to continue local reversible work; ask only for actual gated actions/decisions.
