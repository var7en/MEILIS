# MEILIS Runtime, applications and package design

**Status:** architecture proposal; app ABI, package container and compatibility layer are open decisions.

## 1. Runtime goals

MEILIS Runtime provides stable, versioned APIs above the kernel and system services. Applications request capabilities; they do not depend on kernel objects, Linux syscalls, Android framework internals or compiler-specific in-memory layouts.

Proposed application lifecycle:

```mermaid
stateDiagram-v2
  [*] --> Discovered
  Discovered --> SignatureChecked
  SignatureChecked --> ProfileMatched
  ProfileMatched --> PermissionReview
  PermissionReview --> Installed
  Installed --> Sandboxed
  Sandboxed --> Running
  Running --> Suspended
  Suspended --> Running
  Running --> Stopped
  Installed --> Removed
  Running --> Quarantined: crash / policy violation / resource abuse
  Quarantined --> Sandboxed: review and user/system approval
```

### Package manifest candidate fields

- package ID, publisher identity, version/channel, manifest schema and content hashes;
- required MEILIS Runtime/API versions, architecture slices and optional portable payload;
- declared filesystem, network, display/input, audio, camera, sensor and storage permissions;
- memory/CPU/storage estimates and optional-service dependencies;
- update/migration metadata, signing certificate chain, revocation status and provenance.

Installing a package does not execute it. The system verifies signature, package contents, hardware/API compatibility, permissions and resource policy first; it installs transactionally and supports removal and user-data preservation.

## 2. `.meilis` document/package conflict

Two requirements currently meet at the same suffix:

- earlier project design reserves `.meilis` for the magnetic-canvas workspace/document;
- this Stage 0 request asks for a native application package `.meilis`.

### Candidate resolution: typed MEILIS container

Consider one `.meilis` outer container with a bounded magic/version header and a mandatory type discriminator, such as `workspace` or `application-package`. Each kind has a distinct schema, signature/permission rules and parser. File association uses the validated internal type, not the extension alone. Opening a package in a workspace viewer cannot install or execute it; package import requires explicit action and confirmation.

This keeps the familiar extension for both use cases while preserving the prior workspace concept, but increases format-parser and UX complexity. Alternative is keep `.meilis` for canvas data and choose a different app suffix. **No format is selected until the user resolves this trade-off.**

Any legacy workspace serialization needs an import/version migration path; current visual prototype layouts are in-memory and there is no existing implemented `.meilis` format to preserve byte-for-byte.

## 3. Native application execution

### Candidate deployment

- Native AOT code for ARMv7-A, ARM64 and x86-64 is compiled per target profile; one binary is not assumed to run on all ISAs.
- A portable verified MEILIS bytecode/IR could offer multi-architecture app distribution, but needs an interpreter/runtime, validation and a benchmark on 512-MiB devices.
- A hybrid package may carry a portable payload plus optional signed native slices. Lite should not require JIT; JIT adds executable-memory policy, attack surface, startup time and memory use.
- Runtime libraries are capability-scoped. The application cannot access device MMIO or raw storage.

**Recommendation for research:** initially test native AOT on the actual device and compile from a stable MEILIS source/API contract. Consider portable bytecode only if it improves distribution/compatibility without harming Lite latency or memory. This is not a binary/package format decision.

## 4. Android APK compatibility

An Android APK is a package/container with Android manifests, resources, DEX code and sometimes architecture-specific native libraries. ART executes DEX and depends on Android runtime/framework behavior; many apps also call Android system services, Binder, Bionic, graphics, permissions and vendor APIs. A raw APK is not a native MEILIS executable.

Possible support tiers:

1. **Metadata/import only:** inspect signature, manifest and architecture; no execution.
2. **App repack/porting aid:** expose required APIs and missing features to developers; still not runtime compatibility.
3. **Isolated Android compatibility environment:** provide an Android userland/ART/framework-compatible service domain and map selected devices/graphics/input/permissions. This is a separate platform project with much higher RAM/storage/maintenance cost.

For 512-MiB Lite, do not load an Android stack in the baseline boot path. Any future APK support must specify Android API level, ABI, native library support, permission mapping, graphics/input behavior, app test matrix, resource cost and sandbox boundaries. “Opens APK” is not a valid compatibility claim.

## 5. Legacy Windows applications

PE/COFF describes executable/object file structures, but parsing/loading PE alone does not provide Windows process semantics, DLL imports, Win32/NT APIs, COM, registry, services, graphics, fonts, drivers or installers. Old programs can have 16-bit, 32-bit x86, 64-bit x86 and vendor-specific dependencies.

Research path:

- begin with a named list of old applications and required API surface;
- optionally implement a user-space compatibility subsystem first on x86-64 MEILIS;
- treat API translation, syscall emulation, PE loading and x86 execution on ARM as separate features;
- do not load Windows kernel drivers or claim “Windows support” from file-format recognition;
- on ARMv7 phones, legacy Windows compatibility is not a Lite requirement unless the user chooses a concrete use case.

## 6. MEILIS Store and update boundary

MEILIS Store is a catalog/client and consent UI, not part of kernel trust. Package/update security:

- signed repository metadata and packages, pinned publisher identity and revocation path;
- offline verification; TLS/network delivery is not a substitute for signatures;
- staged install/rollback/boot-health policy on the exact storage/boot profile;
- permissions and target architecture visible before install;
- no hidden background installs; no runtime package may replace boot/kernel without the protected system-update path;
- `.meilis` documents remain user-owned data and are not overwritten by app updates.

Store, payment, moderation, publisher verification and long-term repository governance are later product and legal decisions.

## 7. References

- [AOSP — Android Runtime (ART)](https://source.android.com/docs/core/runtime)
- [AOSP — DEX format](https://source.android.com/docs/core/runtime/dex-format)
- [AOSP — application sandbox](https://source.android.com/docs/security/app-sandbox)
- [Microsoft PE/COFF format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)
- [AOSP — verified boot](https://source.android.com/docs/security/features/verifiedboot)
- [`MEILIS_KERNEL_SECURITY_MODEL.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_SECURITY_MODEL.md), [`MEILIS_LANGUAGE_DESIGN.md`](MEILIS_LANGUAGE_DESIGN.md)
