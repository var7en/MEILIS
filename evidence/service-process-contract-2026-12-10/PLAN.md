# Stage 08 — Service/Process Integration Contract v1 Acceptance Plan

**Date:** 2026-12-10  
**Status:** `PLANNED — NO IMPLEMENTATION OR ACCEPTANCE RUN EXISTS`  
**Contract:** [SPIC-1.0](../../FOUNDATION/MEILIS_STAGE_08_SERVICE_PROCESS_INTEGRATION_CONTRACT.md)  
**Authority:** D-13 C-01A…C-06A; D-15 §§1,4

## Purpose

This plan is a separate, disposable acceptance boundary for a later implementation profile of SPIC-1.0. It does not authorize an implementation by itself, select an ABI/kernel/scheduler, or make current host models and copied QEMU adapters conforming.

## Required declared profile before code

The candidate must publish, before its first acceptance run:

1. exact source tree/input hashes and the bounded copied output location;
2. message and reply byte maxima; sender/target/global request and byte quotas; and all service restart parameters used solely as fixtures;
3. monotonic-time provider semantics, including deadline representation and the treatment of maximum value;
4. mapping from Kernel/Core/Security/Storage logical owners to actual implementation components;
5. exact lifecycle event source for normal exit, fault, stop, readiness and reaping;
6. opaque-handle allocation, non-wrap/retirement, attenuation and revocation mechanism;
7. what its nonblocking/wait behavior is, without claiming unstated fairness or wakeups;
8. every data path that remains unavailable, especially shared pages/DMA, persistence, external side effects and real process teardown.

Any missing declaration is a blocked precondition, not a default selected by this plan.

## Mandatory acceptance cases

| Group | Required observations |
|---|---|
| Envelope refusal | Unsupported version, unknown operation, malformed size, null/invalid user input where applicable, unsupported enum, non-future/unrepresentable deadline, and each result preserves declared state/no dispatch. |
| Handle lifetime | Opaque target/authority/reply handles work only in exact generation; replaced/reaped handles yield `STALE_HANDLE`/`NOT_FOUND`; revoked live generation yields `REVOKED`; counters retire rather than wrap. |
| Bootstrap/security | Only constrained bootstrap authority starts Core; Security precedes sensitive services; Security unavailability fails new sensitive grant/package/app-data requests closed while declared safe recovery routes remain bounded. |
| Lifecycle | Every allowed state transition is exercised; forbidden transitions and stale ready/fault/heartbeat reports are refused; `STOPPING` routes no new requests; cleanup/reap exposes no replacement through old handle. |
| Delegation | Delegation only attenuates scope/rights/bounds/quota; recipient cannot amplify or retarget; replacement instance receives fresh authority; revoked old authority cannot operate. |
| IPC copy/ordering | Acceptance copies bounded request/reply bytes, does not retain caller pointers, has exact payload tail behavior, preserves state on denial, and does not route an old request to a replacement. |
| Cancellation/deadline | Cancellation before dispatch yields `CANCELLED`; cancellation/timeout of in-flight work makes no rollback/exactly-once claim; reply does not extend expiry; deadline expiration of unread reply is `TIMEOUT`; terminal state cannot be rewritten. |
| Backpressure | Each declared sender/target/global count and byte ceiling refuses before dispatch with `QUOTA`; terminal unread replies consume resource until consumption/close; cancellation cannot create a quota bypass. |
| Fault/restart | Fault closes/revokes old instance route first; backoff does not same-tick loop; each start consumes declared attempt; stale reports cannot affect replacement; exhausted policy enters `FAILED`; no automatic request replay. |
| Status precedence | Directed collisions demonstrate the SPIC-1.0 §7 order, including invalid vs stale/revoked, stale vs revoked, unavailable vs denied, timeout vs unread reply, and quota-before-acceptance. |
| Storage boundary | `COMMITTED` only permits saved UI; `NOT_COMMITTED`, `UNCERTAIN`, and `CORRUPT_OR_READ_ONLY` do not. `UNCERTAIN` requires reopen/query path and no automatic retry. No test describes a process restart as durability proof. |
| Diagnostics | Required lifecycle/authority/IPC/restart outcomes emit bounded metadata with no payload, secret, raw capability or arbitrary path leakage in retained diagnostics. |

## Evidence rules

- Build and run only from a fresh copied tree/output; never modify canonical ELF, installed Builder/launcher, production/user data, MEILFS01, N-01, physical device state, or frozen evidence.
- Retain failed attempts intact with command, output, source hashes and the exact failed criterion. Do not reuse a failed output directory as acceptance.
- An authoritative `accepted/` run requires at least two independent cold executions where the selected implementation can run, structural inspection appropriate to that implementation, exact hashes, and an explicit result mapping every mandatory group above.
- A host model may validate policy semantics, but it does not qualify kernel enforcement, user-pointer validation, process isolation, scheduling, IPC transport, timers, disk durability, or hardware.
- A copied QEMU fixture may validate only its observed route. It does not qualify a physical device, Security independence, public ABI, performance, power behavior, independent review, or production readiness.
- Mutation/property/fault tests are useful additional evidence but are self-tests unless independently reviewed. Their limits must be retained.

## Stop conditions

Stop and document the blocker rather than broadening scope if the candidate requires a syscall/register ABI choice, scheduler policy, production quota, shared-memory/DMA rule, filesystem/durability promise, encryption/key design, package/boot trust decision, external dependency, canonical artifact change, or physical-device action. Any such requirement begins a separate written decision and acceptance plan.

## Current result

[Stage 09 SPIC-H1 host model](../../FOUNDATION/MEILIS_STAGE_09_SPIC_H1_HOST_MODEL.md) has a **partial** bounded private host-only candidate with [extended fresh evidence](../../evidence/service-process-h1-extended-2026-12-10/README.md). It now covers delegation, stop/reap, bounded metadata diagnostics and full fixture pressure in addition to the original lifecycle/IPC subset. The remaining H1 gap is intentionally the Storage `UNCERTAIN → reopen/query` prerequisite and all persistence/durability semantics; its Python oracle independently exercises lifecycle events only. It is not a full SPIC-1.0 implementation/conformance result and does not change the blocked state of U-11/U-15/U-12/U-13/U-14/U-18.

Existing private `authority`, `ipc`, and `supervisor` host models, and Stages 04/06/07 copied QEMU adapters, remain inputs for comparison only. They are not silently promoted by this result.
