# Stage 19 — G-06 recovery contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13 C-05/C-06; D-15; Stage 13 G-06; Stages 10–12 and 14–18.

## 1. Boundary

This contract defines future recovery observation after a Storage instance has closed or a separately specified restart boundary is crossed. It selects no crash detector, filesystem scan, journal, device, repair operation, process restart mechanism, UI implementation or OS/QEMU behavior.

Recovery begins in read-only mode. It scans only bounded candidate publication records for one already-authorized object and evaluates descriptor/payload integrity before parsing or disclosing record content. The recovery context is distinct from the originating operation; it never changes that operation's `UNCERTAIN` result into immediate saved-success.

## 2. Candidate selection rules

1. A candidate is eligible only when its descriptor and payload independently validate, their identity/generation/revision/integrity fields exactly agree, and it belongs to the expected scoped object.
2. From eligible candidates, recovery selects the unique highest non-retired generation.
3. No candidate is selected when the highest observable generation is malformed, integrity-invalid, foreign, conflicting or has more than one distinct complete descriptor/payload relation. That state is `UNAVAILABLE_READ_ONLY`.
4. A lower complete generation may be selected only when every higher observed generation is conclusively known to be non-published, not merely missing, corrupt or ambiguous. The precise representation of that distinction is a future medium contract.
5. No eligible candidate yields `NOT_COMMITTED` with no current record disclosure.
6. Recovery does not repair, rewrite, compact, retry, roll forward, roll back, migrate, delete or consume a candidate. Each such action requires a separately authorized visible operation.

## 3. User-visible truth

- `RECOVERED_CURRENT` may be presented only in a fresh recovery context after exact candidate selection plus separate G-01/G-02/G-03 record validation.
- `UNCERTAIN` remains non-success for the originating request even if a later recovery selects that candidate.
- `UNAVAILABLE_READ_ONLY` cannot show a saved record or imply that a repair occurred.
- Diagnostics are bounded reason/correlation metadata and omit payload, authority, raw medium placement and key information.

## 4. Mandatory private acceptance boundary

A disposable host-only fixture must cover empty recovery; unique valid selection; corrupt/foreign/mismatched highest candidate failure; equal-generation conflicting valid candidates; prevention of lower-generation fallback after ambiguous higher evidence; read-only/no-mutation recovery; no original-operation success rewrite; bounded diagnostics; generated conflict cases; and an assertion-detected selection-validation mutation.

## 5. Non-claims

This creates no actual crash/restart path, filesystem scan, journal, repair, rollback/roll-forward implementation, Storage API/service, medium/format, UI route, Kernel enforcement, process/IPC/QEMU integration, power-loss or durable-recovery proof. U-11/U-15/U-12…U-18 remain blocked.
