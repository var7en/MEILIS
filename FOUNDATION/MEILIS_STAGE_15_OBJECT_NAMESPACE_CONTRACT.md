# Stage 15 — G-02 object-namespace contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED PRIVATE HOST-ONLY SEMANTIC SUBSET — NO NAMESPACE OR STORAGE IMPLEMENTATION`  
**Authority:** D-13 C-03A/C-05A/C-06A; D-15; Stage 13 G-02; Stage 14 G-01.

## 1. Boundary

This contract defines future logical object identity and privacy rules required before record binding or Storage operations. It selects no path syntax, directory tree, filesystem, on-disk representation, object-ID encoding, IPC/API/ABI, process model, disk route or MEILFS01 write.

A namespace reference is not authority. Every operation requires a valid Stage 14 scoped authority before namespace resolution or object disclosure.

## 2. Required semantic entities

| Entity | Required property | Prohibited inference |
|---|---|---|
| Workspace | opaque owner-scoped logical container with a live generation | pathname, user label, profile axis or ambient current workspace |
| Object | opaque stable identity, object class and creation generation, bound to exactly one live workspace | raw sector/file/path or reusable numeric slot alone |
| Reference | bounded opaque tuple identifying an expected workspace/object generation/class | permission, existence disclosure or authority |
| Tombstone | non-content retirement state that prevents identity ambiguity for the stated retention horizon | retained user content, automatic recovery or identity reuse permission |

`systemTier`, `installPreset` and `personaTemplate` are never namespace identifiers, selectors or visibility bypasses.

## 3. Identity lifecycle

1. Creation allocates a fresh object identity under one workspace only after authority validation and a separately specified operation succeeds.
2. An object reference validates workspace, object class and both generations before record/content parsing.
3. Deletion retires the live generation before any replacement is visible. A deleted reference is never redirected to a newly created object.
4. Identity/generation values retire before wrap; neither a live nor a retired externally observable identity may be reused while stale references could be presented.
5. Creation collision, duplicate live identity, malformed reference, cross-workspace reference and generation mismatch must have no object-content side effect or disclosure.
6. Tombstone retention, compaction and eventual ID reuse beyond the externally valid horizon need a separately reviewed retention contract; this contract authorizes none.

## 4. Privacy-preserving resolution

Validation order is: malformed reference → authority structural/stale/revoked/Security validation → authority workspace/class scope → namespace generation/lifecycle check → separately specified object operation.

- A caller lacking workspace/class scope receives `DENIED` without an existence distinction.
- A valid scoped caller receives `NOT_FOUND` only for an absent or retired reference where disclosure is explicitly permitted by the future operation contract.
- A generation mismatch or deleted reference must not resolve to replacement content. It is `STALE_HANDLE` or privacy-preserving `DENIED`, as chosen by the future versioned operation contract.
- No diagnostic contains an object identifier, workspace label, path, record bytes or authority data by default.

## 5. Required future acceptance matrix

Before any candidate implementation: malformed/refconstructed references; foreign workspace/class; live collision; deletion/recreate non-aliasing; stale workspace/object generation; tombstone/compaction ambiguity; cross-principal disclosure; authority revocation before resolution; copied-reference mutation; bounded diagnostics; and mutation checks bypassing generation or workspace validation.

## 6. Non-claims

This creates no namespace implementation, filesystem, database, Storage API, object format, record binding, deletion/secure-erasure guarantee, quota, synchronization, Kernel enforcement, Security service, IPC/processes, QEMU route, durable medium, physical behavior or independent review. It changes no blocked task and authorizes no protected-artifact change.
