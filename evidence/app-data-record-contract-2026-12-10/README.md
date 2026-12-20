# Stage 11 — private app-data record / authority / migration evidence

**Date:** 2026-12-10  
**Result:** `PASS` — bounded deterministic host-only semantic model; two isolated copied host processes.  
**Contract:** [Stage 11 contract](../../FOUNDATION/MEILIS_STAGE_11_APP_DATA_RECORD_CONTRACT.md)  
**Authoritative result:** [`accepted/result.json`](accepted/result.json)

## Scope

The fixture validates one private bounded `ORGANIZER_NOTE`-style envelope, never an existing Organizer data file or a production storage format. It uses an exact `MAPP` marker, v1/v2 only, a 16-byte opaque test ID, revision `1…2^63−1`, copied UTF-8 payload up to 256 bytes and a checksum over canonical metadata/payload. Valid v1 decodes only as input and deterministically maps in memory to v2 `state=open`; a validated record exports only canonical v2 bytes.

It also models test-controlled, forgeable record-bound handles with attenuable `read`, `write`, `commit` and `export` rights. Delegation may only reduce rights; recursive revoke closes descendants. Handle/ID/rights refusal happens before record observation or publishing.

## Acceptance

The runner copies exactly `app_data_record.py` and `test_app_data_record.py` before every cold process. Each copied run passes `py_compile`, seven directed test methods covering the nine contract checks, and a deterministic 512-input malformed/version/revision corpus. It then applies an isolated checksum-validation bypass mutation; the test suite must fail. The expected mutation failure is canonicalized only for copied directory and elapsed time before the two transcripts are compared.

`attempt-v1/` is retained because its mutation initially was not discriminating. `attempt-v2/` is retained because mutation-failure traceback paths caused a non-identical cold-run transcript. Neither is acceptance evidence. The authoritative `accepted/` output is newly created and never overwrites either attempt.

## Observed limits

This is not a filesystem, MEILFS01 writer, on-disk format selection, durable transaction, FLUSH/power-loss proof, common runtime Storage API, Organizer persistence, migration rollout/rollback, backup/export delivery, public ABI, IPC/process service, Kernel/Security enforcement, QEMU route, OS restart, physical-device result or independent review.

The model deliberately does not join its record bytes to Stage 10's in-memory medium or uncertainty ticket. Its `UNCERTAIN` mapping remains non-success; only the separately bounded Stage 10 reopen/query model describes a later session observation. Test handles, IDs and state are forgeable objects and do not prove authority isolation.

No canonical ELF, Builder/launcher, N-01, MEILFS01, production/user data, frozen evidence or physical state was modified. Canonical ELF SHA-256 remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`.
