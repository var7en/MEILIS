# Stage 04 copied ARMv7/QEMU kernel-service slice

This source is compiled **only** by `test_slice.py` into a disposable copied build. It uses the existing ARMv7 User-mode, MMU and SVC mechanisms to exercise a bounded 16-byte copied control request.

The request has four 32-bit words: version, opcode, generation-bearing test token and reply word. Kernel code validates that the full request lies in the mapped User stack before reading or writing it. The test sequence checks Security-ready fail-closed behavior, bootstrap, a sensitive request, stale/revoked token, malformed request, and pre-existing User-mode mapping denials.

It is a test adapter, not a public syscall ABI, Security service, production capability implementation, Storage service, or process scheduler. It has no disk, network, DMA, shared memory, persistent state or physical-device implication.

Run:

```sh
python3 system/virt-armv7/experiments/kernel_service/test_slice.py --out /absolute/new/output
```
