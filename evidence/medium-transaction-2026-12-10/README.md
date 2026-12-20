# Stage 18 — medium and transaction evidence

**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`

Two copied cold runs in [`accepted/`](accepted/) pass nine planned checks with equal normalized transcript SHA-256:

```text
5c9b77e00d29d217f92aba32d08ff969249c90c1392d040be2f07afb8cbe11b1
```

The runner retains copied source hashes and detects a deliberately introduced descriptor-to-frame integrity validation bypass. The fixture observes logical payload/descriptor/barrier/verify ordering, `UNCERTAIN` rather than false success at each modeled post-dispatch fault, originating-instance read-only latch/no retry, fresh read-only recovery, corrupt/mismatched descriptor refusal, read-only query and bounded audit output. `attempt-v1/` records the initial assertion defect and is not acceptance evidence.

The fixture has an in-memory test-controlled representation. It is not a selected medium, sector layout, filesystem, checksum selection, flush/barrier implementation, device/driver result, cache behavior, power-loss/durability proof, Storage API/service, concurrency model, Kernel enforcement, QEMU/ELF result or production persistence. No protected artifact changed; blockers remain.
