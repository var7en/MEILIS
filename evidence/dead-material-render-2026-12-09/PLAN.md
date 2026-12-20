# U-40 follow-up · real ramfb draw rendering

## Scope decided before execution

No live runtime change. A fresh copied ARM tree gets one explicitly recorded `screen_init` test-only fixture injection: legal synthetic K+B/K position, white to move, two local players/light theme, chess visible. No adjudication is injected; QMP pointer selection e1→d1 must use the actual controller/rules to finish draw3. Actual ramfb, font decoder/coverage/blending, board pieces, virtio pointer, kernel and QEMU run without stubs. The fixture is not an imported/replayed full game and not a production build.

Build twice identically. Run twice without disk and twice with a private 5632-byte MEILUI01 test disk; never production/canonical output. Compare whole status band to independent Python atlas coverage/blending oracle (new draw text, not stalemate/winner), take full PPM frames, assert no board move after draw, Home→reopen retains draw, Undo restores active state, same move draws again, Close→reopen shows menu. Record fixed fixture/full-frame matching across repeated runs and disk byte identity. Privileged test setup does not qualify package/AppKit/physical input, game persistence, tournaments, other device/theme/style/screens or process/security isolation.

A compiled text-only mutant in a separate copied tree must reach the same move count yet fail the status pixel oracle. Preserve failures in versioned output; do not rerun one-shot frozen predecessors. No external review occurred (two further invalid session lookups also did not create a child). Prior material stage frozen manifest bd967553679b80dba9ea98119ec3b781f0979a32a38b4b43a66ec89f9dad5a4c remains immutable.

Finish with precise docs/status/log updates and a new manifest/separate-process raw-hash readback: 311 predecessor paths, 20 frozen stages, production56/installed5/canonical preserved. Storage/authority/process/hardware gates, U-40 IN_PROGRESS and Mind-last remain.

## Recorded deviation and outcome

render-v1 failed compilation before QEMU: raw default layout.h lacks volume_tag normally emitted by Builder. Original outputs/runner retained; render-v2-runner.py creates fresh outputs and adds only a copied-layout standard-shaped MEILUI01+SHA256 tag declaration, recorded in layout-tag.diff alongside fixture.diff. Builder generator itself is not qualified. Version2 produced identical builds/four successful scenario runs and expected assertion failure from a separate compiled wrong-text mutant. Final disk-byte identity is not a transient-write trace. Pixel algorithm is separately implemented but shares shipped font data. No reviewer ran; additional invalid session lookups also failed without creating a child. No new runtime patch.
