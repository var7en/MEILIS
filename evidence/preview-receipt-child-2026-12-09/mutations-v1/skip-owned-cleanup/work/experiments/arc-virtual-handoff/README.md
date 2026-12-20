# ARC virtual handoff fixture

Standalone QEMU experiment: one ARMv7 ELF validates synthetic data and writes a single line to emulated PL011 at `0x09000000`. It is separate from both the earlier ELF/semihosting fixture and project boot code. The layout and status strings are experiment-local.

From the project root, on the tested Apple Silicon Mac:

```sh
python3 experiments/arc-virtual-handoff/run.py \
  --scratch "${TMPDIR%/}/opencode" \
  --log /path/to/new-pl011-handoff.log
```

The harness uses the installed CLT Clang/`llvm-objdump`, `rust-lld` from the local Rust sysroot and `qemu-system-arm`. It creates the ELF and input bytes in a temporary directory. The log records the exact commands, versions, source and ELF hashes, injected inputs, and separate serial and stderr captures. QEMU has no guest disks or network, and semihosting is explicitly disabled.

The generic loader injects a raw record and a mailbox pointer into guest RAM, beyond the ELF's load segments. The assembly shim reads the mailbox and passes the pointer in `r0`. All scenarios run the same ELF. The validator bounds the pointer and reads before it considers the header and the proposed reserve list; neither record nor mailbox comes from QEMU firmware. After sending its line, the guest parks in `wfi` and the harness stops the process. A case passes only with the exact expected serial line, empty stderr and a host stop; silence or a wrong/duplicate marker fails.

Coverage: ten valid runs and fifteen negatives for pointer/alignment, truncated header, declared length/slot/count, identity/version/profile, RAM overflow, invalid and out-of-RAM reserves, overlaps, and missing required reservations. The low RAM reserve is a synthetic fixture rule. No full CPU normalization, access tracing, FDT parser, production handoff, OEM behavior or Lite qualification is tested.

## Recorded result

The [passing run](../../evidence/arc-first-image/pl011-handoff-retry.log) recorded 25/25 exact PL011 lines: 10 `OK` and 15 expected rejections. Every QEMU process remained parked after its line until the host timeout; a timeout without the line scores as failure. The [initial run](../../evidence/arc-first-image/pl011-handoff.log) had zero guest results: QEMU rejected an overlap between a load segment and the separately injected record before running the ELF. The final linker layout reserves only the stack in that load segment and keeps the injected mailbox and slot outside both ELF segments.
