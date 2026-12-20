# MEILIS Format — typed `.meilis` container proposal

**Status:** PROPOSED for user approval. Not a byte-level or signed production specification.

## 1. Purpose and conflict

`.meilis` was previously intended as a user-owned magnetic-canvas workspace/document extension. Stage 0 also requests a native installable application package `.meilis` and a system component package. Stage 0.1 must not erase either requirement silently.

**Preferred proposal:** one typed outer container with kinds:

- `Workspace` — user projects, magnetic canvas state and references/assets;
- `Package` — installable application/runtime component;
- `System` — signed system image/update component with a stricter activation path.

The extension is a file association, not proof of type or permission. The inner manifest, cryptographic verification and explicit user action determine safe handling. A separate suffix for packages remains a valid alternative.

## 2. Envelope sketch (fields are not final)

```text
MEILIS container
├── fixed bounded header
│   ├── magic
│   ├── envelope major/minor
│   ├── kind = Workspace | Package | System
│   ├── flags / required feature bits
│   ├── header and manifest lengths
│   ├── payload table location/count
│   ├── content digest
│   └── signature block location/length (optional only for data)
├── canonical manifest
├── payload table
│   ├── logical name / role
│   ├── target ISA/profile/API
│   ├── offset / compressed and expanded size
│   ├── digest and compression identifier
│   └── executable/data classification
├── payload bytes
└── signature / certificate chain / publisher metadata
```

Manifest encoding candidate: canonical deterministic binary encoding (CBOR is a study candidate) or a compact MEILIS-defined schema. Do not select one until parser complexity, canonicalization, signing and long-term compatibility are compared. No code or byte constants are specified here.

## 3. Per-kind rules

| Kind | Trust model | Contents and behavior |
|---|---|---|
| **Workspace** | User data; checksum detects corruption, signature optional. Opening never executes scripts or installs programs. | Canvas node graph, layout, theme references, attached document metadata and schema version. Unknown optional metadata may be preserved; unknown required features yield safe read-only/open-with-warning behavior. |
| **Package** | Publisher signature mandatory for installation; verify identity, version, ABI, target profile, permission manifest and all payload digests before staging. | Native AOT slices and/or future portable bytecode, assets, dependencies and migration hooks under constrained declarative policy. Install only after explicit user/admin confirmation. |
| **System** | Platform/release signing key and target-specific secure-update policy. | Kernel/boot/runtime/driver bundle with exact board profile, anti-rollback metadata, recovery slot and boot-health policy. Never handled as an ordinary app package. |

## 4. Safe parsing and integrity requirements

- Verify magic, kind, schema, header sizes, offsets, alignment, counts, integer overflow, total uncompressed size and payload overlap before allocation or decompression.
- Reject path traversal, duplicate manifest keys, unsupported mandatory fields, nested-container recursion and oversized compression ratios.
- Verify payload digests and signature before any install/activation; do not execute content merely to inspect it.
- Signature covers a canonical manifest and a deterministic list of payload digests/lengths/target IDs. Exact algorithms, certificate model and key rotation remain a Security ADR.
- Workspace parser is data-only. Package and System parsers have separate code paths and privileges.
- Do not use the filename extension as a security decision. Internal kind and signature are authoritative; UI must display a clear file type.
- A file that has an extension but lacks valid MEILIS magic is imported as untrusted/unknown, never silently opened as an app.
- All versions specify forward/backward compatibility, unknown optional/required fields and migration behavior.

## 5. Workspace and package lifecycle

### Workspace

`Select/Open → validate envelope and schema → render as data → user edits → write new transaction/temp file → flush → atomic replace/backup → verify reopen`.

The current UI prototype keeps layout in memory and has not established a serialized `.meilis` workspace format. Therefore this proposal cannot promise byte-compatibility with an existing persisted schema; the first real format must carry a version from its first release.

### Package

`Discover file/repository entry → show publisher/permissions/target → verify signature/digests/profile → explicit consent → stage in inactive app area → health test → commit/rollback`.

### System

`Validate signed system bundle → check exact hardware/boot path → stage update → reboot test slot → mark good or recover`.

Store is optional: local/offline install uses the same Package verifier and policy.

## 6. Alternatives and recommendation

| Option | Benefits | Costs |
|---|---|---|
| `.meilis` only for workspaces; distinct package extension | Strong file association and simpler opening behavior. | Conflicts with explicit Stage 0 request for `.meilis` app package. |
| Separate `.meilis` workspace and `.mepkg` package formats | Explicit types and independent evolution. | More formats/extensions, less unified UX; naming must be approved. |
| **One typed `.meilis` container** | One extension plus explicit Workspace/Package/System kinds; can preserve workspace and satisfy package intent. | More parser/security complexity and user-association ambiguity; must never auto-execute. |

**Recommendation:** take the typed-container option to user review, not approval. Keep package and workspace schemas, signing rules and UI actions separate inside the envelope.

## 7. Open questions

1. Approve one `.meilis` extension for Workspace/Package/System, or separate package suffix?
2. Must Workspace be signed, or is a content checksum and optional user signature enough?
3. Which publishers may sign Packages and System bundles; how are keys revoked/recovered?
4. Are System containers allowed to include drivers/firmware and under what device-profile checks?
5. Which encoding, compression and archive/streaming behavior meets RAM/storage targets?

## 8. Sources

- [RAUC signed bundles/manifests/slots](https://rauc.readthedocs.io/en/latest/basic.html): comparative update ideas only.
- [AOSP Verified Boot](https://source.android.com/docs/security/features/verifiedboot)
- [AOSP DEX format](https://source.android.com/docs/core/runtime/dex-format)
- [Microsoft PE/COFF format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format): executable-format comparator only.
- [`MEILIS_RUNTIME_DESIGN.md`](MEILIS_RUNTIME_DESIGN.md), [`MEILIS_SECURITY_DESIGN.md`](MEILIS_SECURITY_DESIGN.md).
