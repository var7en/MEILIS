# Stage 05 — private Storage transaction/recovery contract model

**Date:** 2026-12-10  
**Status:** bounded host-only conformance experiment authorized by D-13 C-05/C-06; not a Storage-service implementation or a U-11/U-15 completion.  
**Scope:** only copied Python inputs and a deterministic in-memory two-bank medium. The canonical ELF, MEILFS01, N-01 writer, Builder, installed artifacts, user/production data, frozen evidence and physical devices are outside the stage.

## 1. Purpose

D-13 assigns placement and recovery to a Storage service and requires the only externally visible commit outcomes to be `COMMITTED`, `NOT_COMMITTED`, and `UNCERTAIN`. Earlier private N-01 and `MEILTX01` work establishes useful failure lessons, but it does not supply a common app-data API or select a filesystem format.

This stage exercises only the smallest model that makes the specified no-false-success behavior observable:

- scoped, generation-bearing test capabilities with read/write/commit/export rights; delegation only attenuates and revocation is terminal;
- a bounded object value (maximum 256 bytes) with no path or raw-sector interface;
- a two-generation private medium with a bank checksum and generation-bearing descriptor;
- serialized publication in the order `bank → flush-bank → descriptor → flush-descriptor → readback`;
- normal restart selection of the highest valid descriptor/bank pair, or a reportable read-only state if the medium is corrupt or ambiguous;
- test-only deterministic failures after each I/O phase. An I/O failure produces `UNCERTAIN` and latches the current service read-only; it never reports `COMMITTED` and it does not automatically retry.

`NOT_COMMITTED` is reserved here for pre-publication refusal: invalid capability, missing commit right, latched service, or invalid draft. Only `COMMITTED` lets the caller treat the value as saved.

## 2. Required acceptance

The copied-only harness must create a new output directory and run two independent Python processes from two copied input directories. Each run must pass `py_compile` and targeted tests for:

1. `COMMITTED` value survives an independent service restart and remains available to separately authorized local export.
2. Invalid/unauthorized preflight is `NOT_COMMITTED` and leaves the medium unchanged.
3. Rights attenuation and revocation deny post-revoke access.
4. Every injected I/O phase returns `UNCERTAIN`, never `COMMITTED`; the current service refuses writes until restart; restart yields either the prior committed value or the fully published candidate, never an invented success state.
5. A damaged or same-generation ambiguous medium becomes `CORRUPT_OR_READ_ONLY`, not a silent overwrite.

A partial failed output is retained rather than overwritten. An accepted result requires equal copied-input and transcript digests from both cold host processes.

```sh
python3 system/virt-armv7/experiments/common_contract/run_storage_recovery.py \
  --out /absolute/new/stage05-output
```

## 3. Explicit limits

This does **not** select an on-disk format, filesystem, MEILFS01 write path, sector layout, `fsync`/rename contract, encryption/key policy, migration format, backup format, production quota, principal identity, public IPC/syscall ABI, process isolation, Security implementation, concurrent transaction semantics, physical FLUSH behavior, power-loss safety, or a durability guarantee. The Python handles and in-memory medium are forgeable/test-controlled. A host-process restart is not an OS restart or QEMU/disk recovery qualification.

This stage does not promote the private N-01/`MEILTX01` experiment into a common API. U-11, U-15, and U-12 through U-18 remain blocked.
