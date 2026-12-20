# Private Stage 03 common-contract conformance model

**Status:** copied/disposable experimental model, authorized by [D-13](../../../../FOUNDATION/MEILIS_USER_DECISIONS.md); it is not a kernel, process runtime, storage service, public ABI, security enforcement or production integration.**

This small host-only model joins the six approved *contract boundaries* into one targetable acceptance surface without modifying the canonical image, private N-01 writer, MEILFS01, Builder, user data or devices.

## What it models

- a constrained bootstrap domain and Security readiness gate;
- Core-supervised domain states `CREATED → STARTING → ACTIVE → STOPPING → EXITED | FAULTED → REAPED`;
- opaque test handles with rights attenuation, generations and recursive revocation;
- copied, bounded version-1 control messages with a deadline, cancellation and endpoint backpressure;
- Storage-owned workspaces, scoped data capabilities and the three commit terminal outcomes;
- bounded diagnostic status codes with no payload/content field.

The values in this model are deliberately small test fixtures. Handle objects are forgeable Python values because this is a trusted host model; no unforgeability, isolation, concurrent use, clocks, user-pointer validation, syscalls, VM, scheduler, external I/O, durable storage, encryption, package identity, export implementation or physical failure behavior is claimed.

## Targeted acceptance

```sh
python3 system/virt-armv7/experiments/common_contract/test_model.py
```

The suite checks the six approved boundaries, including negative paths: fail-closed sensitive startup, invalid authority escalation, stale/revoked handles, lifecycle refusal, copied-message isolation, version/size/backpressure/deadline/cancellation failures, workspace isolation, and no false successful save after `NOT_COMMITTED`/`UNCERTAIN`.

Run it only into a fresh copied working tree if producing evidence. It has no output directory and does not write persistent data.

## Stage 05 storage/recovery addendum

The separately scoped [Stage 05 plan](../../../../FOUNDATION/MEILIS_STAGE_05_STORAGE_RECOVERY_SLICE.md) adds `storage_recovery.py`: a private deterministic model of C-05/C-06 transaction outcomes and normal restart selection. It is deliberately separate from `model.py`; it does not transform the Stage 03 fixture or N-01 into a Storage implementation.

```sh
python3 system/virt-armv7/experiments/common_contract/run_storage_recovery.py \
  --out /absolute/new/stage05-output
```

The runner copies only `storage_recovery.py` and its targeted test into a new output, then uses two separate host Python processes. It checks equal copied-input/transcript hashes and writes `result.json`. An existing output is refused, so failures stay available for inspection.

Its coverage is bounded: successful restart/export, pre-publication `NOT_COMMITTED`, attenuated/revoked rights, `UNCERTAIN` at each injected I/O phase with no false success, and corrupt/ambiguous recovery lockout. It has no QEMU, ELF, disk, filesystem or physical durability claim.

## Relationship to earlier private experiments

The authority, IPC and supervisor models are earlier, more detailed private experiments with their own frozen evidence and limits. This model does not replace, modify or revalidate them. It is a deliberately minimal cross-contract composition created after D-13 approval. The `note/` and `NAMESPACE_COMMIT.md` experiments remain separate and do not become common storage APIs.
