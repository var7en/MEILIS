# Stage 04 copied ARMv7/QEMU Kernel/Core/Security slice

`test_slice.py` copies the complete virtual ARMv7 source tree to a fresh output directory, patches only that copy, builds an ARMv7 ELF, performs structural inspection, and runs two independent cold QEMU processes.

The copied test adapter exercises a bounded 16-byte User-stack request through the existing User-mode/MMU/SVC path. It checks Security-ready fail-closed behavior, malformed version/opcode/size/pointer requests, bootstrap, a sensitive copied reply, revocation of the test token, and the pre-existing privileged-image/RX write rejections.

```sh
python3 system/virt-armv7/experiments/kernel_service/test_slice.py \
  --out /absolute/fresh/output
```

It is not a production syscall ABI, process scheduler, independent Security service, persistent Storage service, hardware qualification, or durability/security review.
