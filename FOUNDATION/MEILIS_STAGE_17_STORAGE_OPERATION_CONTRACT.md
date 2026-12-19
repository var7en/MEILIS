# Stage 17 — G-04 Storage operation contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13 C-03A/C-05A/C-06A; D-15; Stage 13 G-04; Stages 14–16.

## 1. Boundary

This contract defines the semantic envelope a future versioned Storage operation must satisfy after G-01 authority, G-02 namespace and G-03 record/object binding validation. It defines neither a public API nor an implementation: no syscall, IPC wire format, language binding, filesystem, record encoding, transaction/medium design or durable route is selected.

Each request carries an opaque operation identity, a bounded operation kind, one bounded reference/binding candidate where applicable, a logical deadline and a caller-controlled cancellation state. The operation identity is for idempotency only; it is not authority, a namespace reference, a recovery ticket or a disclosure right.

## 2. Operation classes and bounds

| Class | Permitted semantic result | Required bounds |
|---|---|---|
| `PUBLISH` | creates one future visible bound revision only on `COMMITTED` | one scoped object, one fully validated candidate, bounded bytes, positive deadline and opaque request ID |
| `QUERY` | returns bounded metadata/content only after independently specified scope and record validation | one scoped reference, bounded result bytes, positive deadline and opaque request ID |
| `RECOVERY_QUERY` | returns only the separately specified Stage 10/12-style recovery observation | fresh recovery context, bounded ticket/reference and opaque request ID |

A request has one terminal result. `COMMITTED` is the only immediate saved-success. `NOT_COMMITTED` means no publication occurred. `UNCERTAIN` is terminal for that originating request and never permits automatic retry, successful UI or later mutation in the same request context.

All fields have finite versioned maxima before allocation, parsing, lookup or dispatch. A request ID may be retained only for a separately specified bounded idempotency horizon; expiry, eviction and reuse rules are G-05/G-08 work and are not authorized here.

## 3. Required validation and precedence

Before object-content parsing, medium access or disclosure, a future operation applies this order:

1. malformed, missing, unsupported version/class, oversized or internally inconsistent request → `INVALID`;
2. Stage 14 authority structural/stale/revoked/Security/scope/lifetime/quota refusal in its inherited precedence → its corresponding refusal;
3. cancellation observed before dispatch → `CANCELLED`;
4. expired deadline observed before dispatch → `DEADLINE_EXCEEDED`;
5. an already terminal exact idempotent request → the retained exact terminal result; same ID with any semantically different request fields → `INVALID` without dispatch;
6. G-02 namespace and G-03 record/reference/binding validation → their non-disclosing refusal;
7. only then the separately specified operation-specific dispatch.

A terminal request must never be re-dispatched. `CANCELLED`, `DEADLINE_EXCEEDED`, `INVALID`, authority/namespace/binding refusal and `NOT_COMMITTED` have no publication side effect. A future G-05 contract must specify the precise dispatch boundary and whether a late cancellation/deadline yields `COMMITTED`, `NOT_COMMITTED` or `UNCERTAIN`; this contract authorizes no post-dispatch assumption.

## 4. Idempotency and outcome truthfulness

- An exact repeat that reaches idempotency step 5 with the same terminal request ID and canonical request semantics returns the original result without another dispatch or new revision.
- A request ID is never allowed to retarget another principal, authority, workspace, object, operation, candidate revision, deadline or payload.
- `PUBLISH` returns `COMMITTED` only after its future G-05 atomic publication condition. It must otherwise return a truthful non-success; ambiguous post-dispatch state is `UNCERTAIN`.
- A `QUERY` or `RECOVERY_QUERY` cannot publish, repair, migrate or silently retry.
- Diagnostics are bounded component/reason/correlation metadata only; they contain no record payload, path, raw authority, key or medium-placement detail.

## 5. Mandatory private acceptance boundary

A disposable host-only semantic candidate must demonstrate: malformed/oversize refusal pre-dispatch; inherited stale/revoked/scope refusal; cancellation and deadline pre-dispatch; exact replay caching; same-ID semantic mismatch refusal; no-side-effect non-success; `COMMITTED`-only saved truth; query read-only behavior; bounded diagnostic output; generated hostile IDs; and assertion-detected mutation of deadline/idempotency validation.

## 6. Non-claims

This creates no shared Storage API/ABI, service, process, IPC transport, record format, filesystem, on-disk layout, transaction, checksum, flush/barrier policy, durable medium, recovery, migration, backup, quota policy, concurrency rule, Kernel enforcement, Security service, QEMU integration, MEILFS01 write or physical behavior. G-05 is still required before any medium or publication guarantee; U-11/U-15/U-12…U-18 remain blocked.
