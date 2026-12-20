# Stage 22 — confidentiality/key-policy evidence

**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`

Two copied cold runs in [`accepted/`](accepted/) pass six checks with equal normalized transcript SHA-256:

```text
1d2eacfae19194acaec1f2bd3f83c6db6c1383e62e4e34f3477b709d6997866d
```

The runner retains copied source hashes and detects a lock-state bypass. The fixture models only policy-state/refusal and bounded audit shape; it contains no key material, cryptography or user data.

It is not encryption, key management, secure deletion, confidential backup, secure hardware, Storage service/API, filesystem, Kernel/QEMU result or production confidentiality proof. No protected artifact changed; blockers remain.
