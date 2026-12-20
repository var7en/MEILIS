# Stage 14 — principal/object-authority evidence

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Contract:** [Stage 14](../../FOUNDATION/MEILIS_STAGE_14_PRINCIPAL_OBJECT_AUTHORITY_CONTRACT.md)  
**Plan:** [PLAN.md](PLAN.md)

## Accepted output

[`accepted/result.json`](accepted/result.json) records two fresh copied-source cold runs with identical transcript SHA-256:

```text
63142f5a14b67234c5d563ca115ebd1a019a1dd486ab901d7edb14be33cca887
```

The runner copied only `principal_object_authority.py` and its directed test suite before each run. Both runs passed `py_compile` and all 10 planned check groups. A controlled copied-source mutation that bypasses ancestor revocation fails the `parent-and-child revocation` check; the failing mutation output is retained in each cold-run transcript.

## What this bounded fixture observes

- opaque issued model objects reject forged/reconstructed authorities and route tokens before lookup;
- stale principal generation precedes a live revoked authority;
- parent revocation invalidates descendants, while child revocation does not revoke its parent;
- delegation refuses every exercised widening of scope, right, quota, lifetime, subject and sensitive condition;
- expiry, delegation reservation and quota refuse prior to lookup;
- a sensitive request is unavailable without Security and denied without its local fixture decision;
- foreign scope/object substitution produces only `DENIED`; audit output is bounded metadata;
- 128 generated forged authority cases refuse.

## Limits

This is a deterministic trusted Python host fixture. It is **not** Kernel enforcement, a capability ABI, unforgeable identity, an independent Security service, a namespace, Storage API, filesystem, IPC transport, process model, encryption, QEMU/ELF result, durable medium or security proof. The local `security_allowed` set, `Principal`, `Authority` object identity and logical clock are test controls.

No canonical ELF, MEILFS01, Builder/launcher, user/production data, physical device or frozen evidence changed. U-11/U-15/U-12…U-18 remain blocked.
