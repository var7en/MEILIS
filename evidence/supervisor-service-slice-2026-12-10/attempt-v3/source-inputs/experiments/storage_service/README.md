# Stage 06 copied ARMv7/QEMU Storage outcome adapter

`test_slice.py` copies the complete virtual ARMv7 source tree to a new output directory, adds a test-only `stage_storage_service.c` to that copy, builds an ELF, inspects it, and runs two independent cold QEMU processes.

The copied adapter uses the existing User/MMU/SVC route with a bounded 16-byte record. It directs explicit `COMMITTED`, `NOT_COMMITTED`, and injected `UNCERTAIN` results, simulated in-memory service restart/read, token revocation, and malformed control-request rejection. It is not a public ABI, filesystem, Storage service, disk recovery or durability proof.

```sh
python3 system/virt-armv7/experiments/storage_service/test_slice.py \
  --out /absolute/new/stage06-output
```
