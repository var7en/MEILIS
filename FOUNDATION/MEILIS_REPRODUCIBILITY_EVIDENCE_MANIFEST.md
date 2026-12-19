# MEILIS — reproducibility and evidence integrity manifest

**Date:** 2026-12-10  
**Status:** `LOCAL AUDIT MANIFEST — NOT A RELEASE OR INDEPENDENT REVIEW`  
**Scope:** accepted private Stage 10 v2, Stages 11, 12 and 14–21 evidence, plus canonical ELF identity.

## Required local checks

1. Parse each accepted `result.json`; require `result = PASS` and two matching cold-run transcript hashes where that format is used.
2. For Stages 11, 12 and 14–21, hash every named source and compare it with both copied cold-run sources.
3. Compile and execute directed tests for Stages 11, 12 and 14–21 from current local sources only.
4. Hash canonical `system/virt-armv7/build/meilis.elf`; compare it with the recorded canonical digest.
5. Record verification date, commands and failures in `WORKLOG.md`; never overwrite accepted or failed evidence.

## Integrity boundaries

This manifest proves only current-byte correspondence for the listed local sources/evidence. It does not prove the original execution environment, source provenance, signature, third-party provenance, absence of a malicious host, independent review, production reproducibility, OS/device behavior or durable storage.

## Canonical protected digest

```text
944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb  system/virt-armv7/build/meilis.elf
```
