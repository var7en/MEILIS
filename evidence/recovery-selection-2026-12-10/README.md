# Stage 19 — recovery-selection evidence

**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`

Two copied cold runs in [`accepted/`](accepted/) pass ten planned checks with equal normalized transcript SHA-256:

```text
38f1da6fd7d830ba7dc7f9b39661ab1fe5fe519fe40991e7a471c752cc276f5c
```

The runner retains copied source hashes and detects a deliberately introduced bypass of full candidate validation before selection. The fixture observes empty recovery, one unique highest valid published selection, an explicit known-non-published reservation, invalid/foreign/malformed evidence refusal, same-generation conflict refusal, no lower fallback after ambiguity, read-only selection and bounded audit output.

This has only a test-controlled immutable in-memory representation. It is not a crash/restart path, medium scan, journal, selected filesystem, repair, rollback/roll-forward behavior, user-recovery UI, Storage API/service, Kernel enforcement, QEMU/ELF behavior, power-loss result or durable-recovery proof. No protected artifact changed; blockers remain.
