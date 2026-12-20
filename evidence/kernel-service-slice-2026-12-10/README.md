# Stage 04 — copied ARMv7/QEMU Kernel/Core/Security slice evidence

**Date:** 2026-12-10  
**Authority:** [D-14](../../FOUNDATION/MEILIS_USER_DECISIONS.md) and [Stage 04 plan](../../FOUNDATION/MEILIS_STAGE_04_KERNEL_SERVICE_SLICE.md)  
**Authoritative result:** [`guest-v9/result.json`](guest-v9/result.json)

## Result

`guest-v9` is a fresh, disposable copied build. Its ARMv7 ELF SHA-256 is:

```text
4c504fe54cc8faec451884d166e38514b22e552b2b2aef9f767733ec439c7e5e
```

It passed two independent cold `qemu-system-arm` processes with identical exact PL011 transcripts. The transcript proves the existing ARMv7 User-mode/MMU/SVC path accepted the narrowly bounded control route, then passed the existing User-mode protection checks:

- sensitive request before Security-ready was denied;
- invalid version, opcode, length, and out-of-range User pointer were rejected;
- bootstrap set the test-only ready gate and supplied a copied reply;
- the permitted sensitive route supplied and re-read a bounded copied reply;
- after revocation, the fixed generation-bearing test token was rejected;
- unsupported legacy SVC, User read of unmapped guard/kernel image, and User write to RX code were rejected.

The copied output contains its source tree, commands, compiler/QEMU outputs, exact cold-run logs, ELF inspection, result, and hashes. It was built from source copies; it did **not** replace `system/virt-armv7/build/meilis.elf`.

## Retained failed attempts

All failed disposable outputs are retained and separate from the accepted `guest-v9`:

- `attempt-v1` — harness omitted its copied `build/` directory before invoking the existing image builder.
- `attempt-v2` — harness passed a string rather than a `Path` to `image.build`.
- `attempt-v3` — harness passed a string rather than a `Path` to `image.inspect`.
- `attempt-v4` — compiled and passed ELF inspection but reached `MEILIS ERROR STAGE04_SERVICE`; the original SVC route was terminal and discarded the control reply.
- `attempt-v5`–`attempt-v8` — successive copied-only fixes still timed out after a failing service/protection check; their exact build/inspection/QEMU stdout and stderr are retained. `attempt-v8` records `MEILIS STAGE04 FAIL protections` followed by `MEILIS ERROR STAGE04_SERVICE`.

None of these failures is presented as acceptance evidence. The terminal-SVC return design was corrected only in the accepted `guest-v9` copy.

## Exact reproduction

```sh
python3 system/virt-armv7/experiments/kernel_service/test_slice.py \
  --out /absolute/new/stage04-output
```

The destination must not already exist. The test copies virtual ARMv7 sources into that destination, patches only the copy, builds with already-installed local tools, runs ELF inspection and two cold QEMU processes. No disk, network, DMA, shared memory, physical device, installed Builder, canonical ELF, user data, or frozen earlier evidence is used or modified.

## Limits

This is a one-domain directed experimental adapter. Its `Security-ready` Boolean and token are test state inside Kernel code, not an independently scheduled Security service or a production trust root. It does not establish a public syscall ABI, capability ABI, process scheduler/isolation model, durable storage/recovery, filesystem, keys/cryptography, package identity, boot trust, hardware driver boundary, physical qualification, or independent review. It therefore does not close U-11 through U-18.
