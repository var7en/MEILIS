# Stage 14 — G-01 principal and object-authority contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED PRIVATE HOST-ONLY SEMANTIC SUBSET — NO KERNEL, SECURITY, STORAGE OR IPC IMPLEMENTATION`  
**Authority:** D-13 C-01A…C-06A; D-15 §§1,4; Stage 13 G-01  
**Dependencies:** SPIC-1.0 and the Stage 13 Storage prerequisite audit.

## 1. Purpose and boundary

This contract defines the minimum *semantic* vocabulary for a future Kernel-enforced principal and object-authority boundary. It lets later Storage/namespace proposals state whose scoped request is being evaluated without treating a fixture handle, service name, profile axis, package manifest field, UI selection or raw path as authority.

It selects no identity encoding, capability bit layout, syscall, IPC wire format, process representation, directory/filesystem model, key system, scheduler, QEMU adapter, disk target or MEILFS01 route. It authorizes no runtime implementation.

## 2. Normative terms

| Term | Required meaning | Non-meaning |
|---|---|---|
| Principal | Kernel-recognized non-reused execution identity with a generation and declared owner class | user name, PID, app label, package string, profile axis or UI session alone |
| Authority | Kernel-validatable opaque reference bound to one principal, object class, scope, operation subset, quota and lifetime | a path, ambient “root”, raw pointer, copied token or a mutable policy object |
| Object reference | Stable future namespace reference whose kind/scope is validated before operation dispatch | raw sector, globally enumerable pathname or another principal’s object |
| Delegation | Creation of a new authority whose effective bounds are the intersection of parent bounds and explicit requested bounds | sharing or widening parent authority |
| Revocation epoch | Kernel-owned lifetime value making an authority and all its descendants unusable for future authorization | rollback of completed external I/O, forced CPU preemption, erasure of copies or stopping DMA |
| Security decision | bounded allow/deny/limit/consent/audit result for a sensitive class | authority that overrides Kernel validation or an implicit grant |

The exact principal/object identifier structure remains G-02 work. This contract only requires them to be opaque, non-reused while live and generation-distinguishable after retirement.

## 3. Owner responsibilities

| Owner | Must own | Must not do |
|---|---|---|
| Kernel | principal recognition, authority structural validation, operation/right/scope/quota/lifetime enforcement, derivation relation and revocation epoch checks | decide user consent, choose Storage placement, or rely on Core/Security assertions instead of enforcement |
| Core | lifecycle-bound initial delegation and route closure before replacement | keep bootstrap authority in an app/service, mint arbitrary rights or bypass a Kernel refusal |
| Security | policy/consent/audit evaluation for designated sensitive object classes; bounded decision metadata | mint a capability, broaden a Kernel-valid authority, become ambient app-data owner or override Kernel denial |
| Storage | require scoped authority before any operation and apply its declared object/operation/quota limits | accept raw path/sector authority, infer principal identity from payload or claim durability beyond its own future contract |
| Client | present only its received scoped authority and truthfully handle outcomes | forge, extend, retarget, replay after revocation, lend or treat an ID/profile as authority |

`systemTier`, `installPreset` and `personaTemplate` must never appear as a principal, authority class, permission bypass or inherited scope.

## 4. Required authority fields and attenuation rule

A future concrete authority must bind all of the following logical fields, validated before dispatch:

1. issuer Kernel epoch and opaque authority identity;
2. subject principal plus principal generation;
3. exact object class and bounded object/workspace scope;
4. non-empty operation-right set;
5. independently bounded quantity/resource quota and consumption rule;
6. lifetime: expiry basis plus revocation epoch/derivation relation;
7. optional Security decision reference for an object class designated sensitive;
8. bounded non-secret audit correlation reference.

Delegation is valid only if every new field is equal to or narrower than the parent: same subject or explicitly Kernel-approved child principal; same object class; scope subset; right subset; quota no greater than unconsumed delegated quota; no longer lifetime; and same or stricter sensitive-policy condition. Empty, widened, foreign, expired, overflowed or cyclic derivations refuse before operation dispatch.

The Kernel must make parent revocation cause future use of every descendant to fail. A derived authority may be independently revoked without revoking its parent. Generation/epoch values retire before wrap; no previously valid authority identity may be reused.

## 5. Validation and rejection precedence

A future boundary must perform this order without parsing or disclosing protected object content first:

1. malformed/unrepresentable authority, request or bounds → `INVALID`;
2. known retired authority/principal generation → `STALE_HANDLE`;
3. live authority or ancestor whose epoch is revoked → `REVOKED`;
4. unavailable Kernel-required Security route for a sensitive class → `UNAVAILABLE`;
5. missing/denied Security decision or operation/scope mismatch → `DENIED`;
6. lifetime expiry → `TIMEOUT`;
7. quota/resource refusal prior to dispatch → `QUOTA`;
8. only then resolve the future object reference and dispatch a separately specified operation.

A future G-02 namespace contract may refine `NOT_FOUND` versus privacy-preserving `DENIED` for an object reference, but cannot move object parsing/disclosure before steps 1–7. Kernel denial always prevails. Diagnostics contain only bounded component/reason/generation references by default—never raw authority bytes, user payload, key material or paths.

## 6. Lifecycle binding and fail-closed policy

- Bootstrap authority is constrained to named startup actions and is never delegated to ordinary clients.
- Core closes/revokes an instance authority set before a replacement route is exposed. A route/reply token is not authority.
- While Security is unavailable, new sensitive app-data authority requests fail closed. Explicitly pre-designated recovery/console operations remain only as narrowly granted bootstrap actions.
- Authority use does not imply a retry. In particular, it cannot turn a Storage `UNCERTAIN` result into `COMMITTED`, reveal recovery bytes, or authorize repair.
- Revocation governs future authorization only. In-flight IPC, device/DMA, completed external effects, caller-owned copies and storage repair require independent contracts.

## 7. Required acceptance plan before any implementation

A proposal must publish an independently reviewable hostile-caller matrix covering at least:

1. malformed/missing/oversize/overflowing authority bounds refuse before object lookup;
2. stale versus revoked precedence across parent/child/replacement generations;
3. every widening attempt (right, scope, quota, lifetime, subject, sensitive condition) refuses;
4. recursive parent revocation and independent child revocation leave no usable descendant;
5. expiry and quota refuse before dispatch and cannot be bypassed by delegation/replay;
6. sensitive class fails closed on unavailable/denied Security decision, while a named safe bootstrap action remains bounded;
7. cross-principal/foreign-object and profile-axis substitution never disclose object existence/content;
8. route/reply/ticket/copy mutation is not accepted as authority;
9. bounded audit output omits authority bytes, payload, keys and paths;
10. assertion-detected mutations of structural validation, attenuation and ancestor-revocation checks fail in fresh copied runs.

The proposal must state which portion is Kernel-enforced versus modeled, retain failed outputs, use new copied sources, and have an independent reviewer before any claim of authority enforcement.

## 8. Non-claims and stop conditions

This is neither a capability ABI nor a security proof. It does not create processes, address spaces, identity provisioning, user accounts, Storage objects, a namespace, files, permissions UI, encryption, keys, quotas values, audit retention, IPC, real timers, Kernel enforcement, independent Security service, durable persistence, QEMU behavior, physical-device support or independent review.

## 9. Accepted bounded evidence

The private host-only candidate and two copied cold runs are retained at [principal/object-authority evidence](../evidence/principal-object-authority-2026-12-10/README.md). They exercise the ten planned hostile-caller checks and a deliberately failing ancestor-revocation-bypass mutation. This evidence realizes only trusted fixture semantics; all non-claims and stop conditions in §8 remain controlling. No canonical ELF, installed Builder/launcher, MEILFS01, user/production data, prior accepted evidence, network/account state or physical hardware changed. U-11/U-15/U-12…U-18 remain blocked.
