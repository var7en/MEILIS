# Stage 18 — G-05 medium and transaction contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13 C-05/C-06; D-15; Stage 13 G-05; Stages 14–17.

## 1. Boundary

This contract defines the semantic commitments a future Storage publication unit and its selected medium must make after an operation has reached the G-04 dispatch boundary. It does not select a device, filesystem, sector layout, descriptor encoding, checksum algorithm, syscall, flush primitive, cache hierarchy, Storage API/ABI or MEILFS01 write route.

A publication contains exactly one fully validated object-bound candidate and one next logical generation. The medium must make a single generation descriptor identify the only candidate that recovery may expose as current. Candidate payload and descriptor are independently integrity-checked. No raw location, path, sector or device error text is exposed to clients.

## 2. Logical publication protocol

A future concrete design must have one reviewed atomic publication unit and a declared ordered protocol equivalent to:

1. reserve a non-reused logical generation and validate bounded payload/integrity metadata;
2. place candidate payload/metadata in a non-current location;
3. complete the declared payload durability/barrier observation;
4. place a descriptor naming exactly that generation and integrity identity;
5. complete the declared descriptor durability/barrier observation;
6. re-read or otherwise verify the declared published descriptor/payload relation;
7. only then return `COMMITTED`.

The names above are semantic ordering points, not an instruction to use a two-bank layout, `fsync`, cache flush, block device or a particular checksum. A concrete medium contract must state what each observation means for its selected device and what failures can still remain ambiguous.

## 3. Outcomes and failure handling

- Refusal before step 2 is `NOT_COMMITTED` and leaves the prior published descriptor unchanged.
- A fault, cancellation or deadline observed after the G-04 dispatch boundary but before the concrete design can establish the step-7 condition is `UNCERTAIN`, never `COMMITTED`.
- The originating service instance enters a write-refusing/read-only latch after `UNCERTAIN`; it performs no automatic retry, repair or replacement publication.
- A new recovery context may expose only a fully integrity-valid descriptor/payload pair. It may expose either the prior complete generation or a fully completed candidate; it must not invent, merge or disclose an unselected candidate.
- Missing, corrupt, conflicting or ambiguous descriptor/payload evidence is `UNAVAILABLE_READ_ONLY` and preserves the read-only latch until an independently specified repair policy.
- `COMMITTED` is the only immediate saved-success. Stage 10/12 recovery query rules remain controlling for subsequent user-visible recovery truth.

## 4. Required medium properties

1. **Generation integrity:** a descriptor binds exact object identity, object generation, record revision and candidate integrity identity; mismatch fails closed.
2. **No stale aliasing:** a retired generation cannot become current through identifier reuse, partial descriptor update or recovery fallback.
3. **Checksum scope:** the future design declares what metadata and payload bytes are authenticated for corruption detection. A checksum alone is not authority, confidentiality, authenticity or durability proof.
4. **Error model:** selected-medium errors are mapped without false success; unknown completion remains `UNCERTAIN`.
5. **Read-only latch:** the latch is instance-scoped after uncertain/corrupt operation; recovery and repair ownership are separately defined.
6. **Bounded diagnostics:** operation result and audit reveal only component/reason/correlation metadata, never raw placement, payload, authority or key data.

## 5. Mandatory private acceptance boundary

A new disposable host-only fixture may model ordered logical payload/descriptor/barrier/verify points only. It must demonstrate: normal `COMMITTED` visibility; pre-dispatch refusal without medium mutation; every injected post-dispatch phase returning `UNCERTAIN` rather than success; current-instance latch/no retry; fresh recovery selecting only prior or fully valid candidate; corrupted descriptor/payload and generation mismatch failing read-only; query/recovery read-only behavior; bounded diagnostics; and assertion-detected mutation of descriptor-to-payload integrity validation.

Two copied cold runs, source hashes, retained mutation failure and explicit bounds are required. Any pass is semantic evidence only and must not be represented as selected-medium, flush, power-loss, filesystem, durability or production-transaction proof.

## 6. Non-claims

This creates no filesystem, block protocol, record format, placement algorithm, checksum choice, flush/barrier implementation, device driver, Storage API/service, IPC/process, concurrent transaction policy, recovery repair, migration/backup, encryption/key policy, Kernel enforcement, QEMU integration, writable MEILFS01 route, physical device behavior or independent review. U-11/U-15/U-12…U-18 remain blocked.
