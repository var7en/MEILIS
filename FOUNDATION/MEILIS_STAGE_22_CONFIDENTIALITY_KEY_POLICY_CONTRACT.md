# Stage 22 — G-09 confidentiality and key-policy contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13; D-15; Stage 13 G-09; Stages 14–21.

## 1. Boundary

This contract defines policy boundaries a future confidential Storage design must satisfy. It does not choose or implement cryptography, generate/store keys, select hardware support, change existing data, create an encryption format, expose a key API, or authorize a Storage service/runtime integration.

A future Security-owned key policy must bind key use to a principal, scoped object class, declared purpose and lock state. Storage may request a bounded policy decision but must neither own broad master authority nor disclose key material. Kernel remains responsible for privileged enforcement mechanisms; Security remains responsible for consent/key-policy/audit decisions.

## 2. Required policy rules

1. A locked, revoked, expired, foreign, malformed or unavailable key-policy context fails closed before plaintext disclosure or write dispatch.
2. Diagnostic, backup, recovery and user-visible errors carry bounded component/reason/correlation metadata only: no plaintext, raw capability, key, nonce, placement, object identifier or inferable secret length.
3. Metadata minimization, secure-deletion claim limits, key rotation/revocation semantics and recovery/backup access must be separately versioned and reviewable before implementation.
4. A policy authorization is neither a decryption result nor proof of encryption, authentication, confidentiality, secure deletion, hardware binding or anti-rollback behavior.
5. Any unavailable/ambiguous policy state places sensitive operations into read-only/no-disclosure behavior; no fallback to an unprotected path is permitted.

## 3. Mandatory private acceptance boundary

A disposable host-only fixture may model only policy-state decisions and redacted audit shape. It must demonstrate locked/revoked/foreign/unavailable refusal, authorized decision without key disclosure, no unprotected fallback, bounded audit/result fields, generated hostile metadata cases and assertion-detected lock-state bypass. It must contain no real secret, encryption primitive, key generation, file write or user data.

## 4. Non-claims

This creates no encryption, keys, secure enclave, password manager, secure deletion, confidential backup, cryptographic review, Storage API/service, filesystem, Kernel enforcement, QEMU integration, device behavior or production confidentiality proof. U-11/U-15/U-12…U-18 remain blocked.
