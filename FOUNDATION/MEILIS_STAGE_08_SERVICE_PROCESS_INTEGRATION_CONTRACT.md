# MEILIS Stage 08 — Service/Process Integration Contract v1

**Date:** 2026-12-10  
**Status:** `SPECIFIED — NOT IMPLEMENTED; NOT A PUBLIC ABI`  
**Authority:** D-13 C-01A…C-06A; D-15 §§1,4  
**Scope:** the first reviewable boundary between Kernel mechanisms, Core service supervision, Security policy, Storage, and application/service clients. This is an integration contract only: it selects no kernel family, syscall calling convention, wire encoding, scheduler, storage format, boot trust scheme, or physical platform.

## 1. Purpose and applicability

This contract defines observable ownership and failure semantics required before a production service/process implementation may be proposed. It applies to control-plane interactions only. Messages are bounded, copied values; bulk/shared-memory/DMA transfer remains out of scope.

A conforming implementation must preserve the separation below:

| Owner | Owns | Must not claim or do from this contract alone |
|---|---|---|
| Kernel | privileged enforcement, isolation mechanisms, opaque handle validation, and revocation enforcement | service policy, consent, audit decisions, scheduling policy, storage placement |
| Core | service registration, lifecycle orchestration, restart policy invocation, non-sensitive dependency ordering | privileged-policy override, ambient authority, Security policy |
| Security | policy/consent/audit decision service for sensitive grants and activation | override a Kernel denial, become an implicit app-data owner |
| Storage | object/workspace placement and transaction recovery under explicitly delegated capability | raw-sector/path authority to clients, durability beyond its declared device contract |
| Service/client | requests only with delegated scoped authority; consumes terminal outcomes | inheriting supervisor or sibling authority |

`systemTier`, `installPreset`, and `personaTemplate` remain product configuration values, not principals, authority classes, or a bypass of this contract.

## 2. Terms and identities

- **Principal:** Kernel-recognized execution identity. How an implementation creates or represents it is deferred.
- **Service record:** Core-owned logical record, identified by a non-reused service identifier and a monotonic nonzero service generation.
- **Instance:** one attempted execution of a service record, identified by a new opaque instance handle and generation. An old instance handle must never name its replacement.
- **Capability:** opaque Kernel-validated reference to exactly one object, carrying object type, allowed operation set, scope/bounds, generation, and enforceable quota. A capability is neither a path nor ambient identity.
- **Request:** a client-owned control-plane operation identified by an opaque reply token. It has at most one terminal outcome.
- **Deadline:** caller-supplied absolute expiry interpreted by an implementation-provided monotonic time basis. This contract defines expiry behavior but does not select a timer, clock driver, or wall-clock conversion.
- **Sensitive service:** a service whose activation, authority delegation, or requested object class is designated by Security policy. This label cannot grant authority by itself.

All externally supplied identifiers, handles, lengths, version fields, and enum values must be validated before use. Invalid input must not be reinterpreted as an alternate operation.

## 3. Lifecycle ownership and state machine

Core is the sole owner of a service record's lifecycle state. A service can report its own readiness, health, stop acknowledgement, or fault only for its exact live instance; it cannot directly transition itself to a replacement instance.

```text
CREATED → STARTING → ACTIVE → STOPPING → EXITED → REAPED
                    ↘ FAULTED ───────→ REAPED
                    ↘ BACKOFF ───────→ STARTING | FAILED
STOPPING ────────────────────────────→ FAULTED | EXITED
FAILED ──────────────────────────────→ REAPED
```

- `CREATED`: record exists but no instance is authorized to execute.
- `STARTING`: Core has accepted exactly one new start attempt and delegated only the instance's startup authority.
- `ACTIVE`: Core accepted `READY` from that exact instance. A readiness report is not proof of useful work, scheduler progress, or health beyond the report.
- `STOPPING`: Core accepted a stop request and has withdrawn authority specified for stopping; no new client request may be routed to the instance.
- `EXITED`: the instance ended after stop or normal exit; Core closes the instance route.
- `FAULTED`: Core observed a valid fault, lease/health policy failure, or defined abnormal exit. It closes the instance route before considering a restart.
- `BACKOFF`: Core has a retained record, no live instance route, and may make one later start attempt under its declared per-service policy.
- `FAILED`: no automatic attempt remains or the policy cannot safely proceed. Recovery is explicit and auditable; it does not silently reset budget.
- `REAPED`: Core has removed the record after cleanup. Future use of all record/instance handles fails as `STALE_HANDLE` or `NOT_FOUND` according to whether the caller presented a previously valid generation.

Only Core may perform `CREATED→STARTING`, `BACKOFF→STARTING`, `STOPPING→EXITED`, and final `→REAPED` transitions. Security may deny a sensitive start or delegation; denial leaves no live instance. Kernel denial always prevails. A new instance consumes a fresh generation even if launch later fails. Generation counters retire before wrap; no handle may be reused after retirement.

A service dependency is not automatically restarted, retried, or granted authority by this v1 contract. Core must make every dependency ordering and restart relationship explicit in its service record.

## 4. Bootstrap and authority delegation

1. Kernel mints one constrained bootstrap-supervisor domain with only named startup capabilities.
2. Core uses that domain to start Security before it activates any sensitive service.
3. Until Security is available, recovery/console and pre-designated safe local operations may run; new sensitive grants, package activation, and app-data access fail closed as `UNAVAILABLE` or `DENIED`.
4. For each accepted instance start, Core delegates a new, attenuated instance capability set. The set must declare service identity, permitted object classes, operation rights, bound/quota, and lifetime. It must not include Core's bootstrap root or another service's broad authority.
5. Delegation may only reduce rights, scope, duration, or quota. A recipient cannot amplify, retarget, or extend it.
6. Core must revoke/close the instance capability set before exposing a replacement route. Subsequent use fails `REVOKED` for a revoked live-generation capability and `STALE_HANDLE` for a former/replaced generation.
7. Revocation prevents future authorized operations. It does not assert immediate preemption, reversal of an external side effect, erasure of caller-owned copies, or safe revocation of future shared-memory/DMA paths.

Authority transfer is explicit: a request carries (or is bound to) the caller's scoped capability; routing a request does not lend recipient authority back to the sender, and a reply token does not become an authority capability.

## 5. IPC v1 control-plane envelope

The normative logical envelope is:

| Field | Requirement |
|---|---|
| `protocol_version` | exactly `1`; unsupported versions return `INVALID` without dispatch |
| `operation` | typed operation within the recipient service's declared control surface |
| `request_id` | caller-chosen correlation value; duplicate handling must be explicit per operation and never imply exactly-once side effects |
| `reply_token` | Kernel/Core-generated opaque generation-scoped token; sender-owned until terminal result is consumed or discarded |
| `target` | exact service/instance route validated against its live generation |
| `authority` | scoped capability or a route binding to one; validated before dispatch |
| `deadline` | absolute monotonic deadline; no deadline means the operation is rejected in v1 |
| `payload_length` and payload | bounded copied bytes; max size is an implementation-declared conformance parameter, not a public ABI constant |

An implementation may encode this envelope as a syscall, message object, copied struct, or another bounded mechanism only after a separate ABI design. Native struct layout, pointer width, endianness, packing, and register assignment are expressly non-normative here.

Before accepting a request, the receiving boundary must validate version, operation, exact target lifetime, authority, deadline representability/future status, and size. Rejection must not dispatch the operation. Acceptance copies the bounded payload before the caller may reuse its source memory.

Replies are bounded copied values with one terminal status class, bounded component code, and optional bounded non-secret diagnostic reference. Neither endpoint retains caller pointers after acceptance. An implementation must declare and test all payload/reply bounds before claiming conformance.

## 6. Request state, cancellation, deadline, and backpressure

```text
NEW → QUEUED → IN_FLIGHT → REPLIED → CONSUMED
       │          │            │
       └──────────┴────────────┴→ CANCELLED | TIMEOUT | REVOKED | GONE | UNAVAILABLE
```

- A sender may request cancellation while a request is `QUEUED`, `IN_FLIGHT`, or `REPLIED` but not consumed.
- Cancellation winning before dispatch yields `CANCELLED` and the payload/route copy is discarded.
- Cancellation after dispatch is a transport result only: it must stop later reply delivery, but cannot promise interruption, rollback, erasure, or non-observation of service side effects. A service may supply an operation-specific cancellation acknowledgement only in a later operation contract.
- At `now >= deadline`, an unconsumed request/reply becomes `TIMEOUT`; an implementation must not transform expiry into success. A reply does not extend the deadline.
- Instance stop/fault/revoke destroys nonterminal routes with `GONE`, `REVOKED`, or `UNAVAILABLE` according to the precedence below. A replacement instance must not receive an old request automatically.
- `REPLIED` is terminal to the service but not yet consumed by the sender. It remains subject to deadline, cancellation and sender-close cleanup until consumption.
- Sender close discards its outstanding reply tokens and any retained request/reply bytes. It cannot undo work already dispatched.

Backpressure is mandatory rather than advisory. Before accepting an operation, the boundary must enforce declared bounded quotas for at least: per-sender outstanding requests, per-target queue/credit, global control-plane request count, payload bytes, and reply bytes. Exceeding a bound returns `QUOTA` without dispatch or partial enqueue. Terminal-but-unconsumed requests continue to consume the sender/global reply-token resource until consumed or sender close, so cancellation cannot bypass quota.

No fairness, blocking wait, notification delivery, work scheduling, retry, or priority guarantee follows from v1. The first implementation must document whether it offers nonblocking submit/poll only or a separately specified wait mechanism.

## 7. Status and precedence

All common control-plane results use the D-13 C-06A vocabulary: `OK`, `INVALID`, `DENIED`, `NOT_FOUND`, `CONFLICT`, `QUOTA`, `TIMEOUT`, `CANCELLED`, `UNAVAILABLE`, `REVOKED`, `STALE_HANDLE`, `NOT_COMMITTED`, `UNCERTAIN`, `CORRUPT_OR_READ_ONLY` plus bounded component code.

For one attempted operation, required rejection precedence is:

1. malformed/unsupported envelope or impossible length → `INVALID`;
2. known old/replaced handle generation → `STALE_HANDLE`;
3. live handle/route whose authority has been revoked → `REVOKED`;
4. absent/reaped target/object with no prior generation evidence → `NOT_FOUND`;
5. unavailable required Security/service route → `UNAVAILABLE`;
6. policy/rights refusal → `DENIED`;
7. expired request/reply → `TIMEOUT`;
8. bounded-resource exhaustion before acceptance → `QUOTA`;
9. caller cancellation that wins before terminal result → `CANCELLED`.

`GONE` in the abstract state diagram is represented externally by `REVOKED`, `STALE_HANDLE`, `NOT_FOUND`, or `UNAVAILABLE` using this precedence; it is not an additional public status. A service-specific successful response is `OK`; only Storage `COMMITTED` permits saved-success UI. `NOT_COMMITTED`, `UNCERTAIN`, and `CORRUPT_OR_READ_ONLY` never permit saved-success UI.

## 8. Restart and recovery boundary

Core's per-service policy must declare: eligible fault causes, maximum attempts, monotonic backoff rule, service dependency behavior, and terminal `FAILED` recovery authority. These values are configuration inputs subject to future resource-policy review; v1 defines no production numeric default.

Before restart, Core closes the old instance route and revokes its instance capabilities. Requests not already terminal receive the applicable terminal status and are never replayed automatically. Core may start a new instance only after the policy's backoff/dependency conditions are met. A fresh instance has a fresh identity and capabilities; old readiness/fault/heartbeat reports cannot affect it.

A restart is not data recovery. Storage must independently return `COMMITTED`, `NOT_COMMITTED`, `UNCERTAIN`, or `CORRUPT_OR_READ_ONLY` under its own transaction/recovery contract. On `UNCERTAIN`, the caller must reopen/query rather than retry automatically. No process restart, failed IPC reply, or QEMU/host observation proves disk flush, power-loss, OS recovery, backup, or migration.

Core-supervisor failure, Kernel restart, device reboot, and Security recovery are outside v1. They require a later bootstrap/recovery contract and must not be described as covered by a service's restart policy.

## 9. Audit, diagnostics, and privacy

For lifecycle transition, authority denial/revocation, queue quota refusal, cancellation, timeout, fault, restart decision, and Storage uncertain/recovery outcome, the responsible component must retain one bounded local diagnostic/audit event. By default it contains time-basis value, component, event/status, service/instance generation reference, and bounded reason code—not application payload, user content, secrets, raw capability values, or arbitrary paths. Retention, export, and user visibility require separate Storage/Security contracts.

## 10. Conformance prerequisites and non-claims

A future implementation cannot claim Stage 08 conformance until it has a written implementation profile and independently reproducible acceptance evidence covering every test in [the Stage 08 acceptance plan](../evidence/service-process-contract-2026-12-10/PLAN.md). It must also state its concrete maximum sizes/quotas, time basis, lifecycle route, authorization object mappings, and cleanup behavior.

This document does **not** implement processes, tasks, address spaces, a scheduler, IPC transport, user-pointer validation, wait/wakeup, timer, independent Security service, policy engine, Storage service, filesystem, writable MEILFS01, encryption/keys, package identity, boot trust, shared-memory/DMA, durable data, hardware driver, or physical-device qualification. It is not a syscall/API stability promise, performance target, security audit, independent review, or completion of U-11 through U-18.

## 11. Change control

The semantic version is `SPIC-1.0`. Changes that alter lifecycle transition ownership, authority attenuation/revocation, request terminal state, status precedence, or Storage-result interpretation require a new major version and migration/coexistence plan. Additive bounded operations that preserve all v1 meanings require a minor version and explicit capability negotiation. No producer may silently reinterpret a v1 field or status.
