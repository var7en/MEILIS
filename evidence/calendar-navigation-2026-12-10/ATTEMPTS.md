# Attempts

- baseline-v1: harness compile failed because the renderer stub omitted BACKGROUND. No runtime evidence or baseline reproduction from this attempt. Output retained; not replayed. Added only missing stub constant; baseline-v2 uses a fresh directory.
- host-v1: test driver was invoked from the evidence location without --source; sibling tools.h did not exist. Fresh output directory contains no runtime results. Subsequent calls pass --source explicitly; eventual live opt-in test keeps sibling default. Before host-v2, read-only review corrected expected past flag for date selections (the controller intentionally clears it); no runtime behavior or baseline result changed.
- Predecessor game-history independent readback completed PASS, manifest22cf77731354598cf13c2534f0dcc75a10e0246ca2d030209be8de2cfc79b83a. It is frozen, not an independent review.
