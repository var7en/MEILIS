# MEILIS Security design

**Status:** independent trust-boundary proposal; no kernel, signing chain, crypto library or security audit is present.

## 1. Threats and protected assets

Assets include user documents/workspaces, credentials, signing keys, application data, boot integrity, hardware capabilities, battery/availability and device identity. Threats include malicious apps, malformed hardware/profile input, compromised driver/service, DMA, package/update compromise, privilege confusion through Mind, memory/CPU/storage exhaustion, power loss and OEM firmware that is outdated or unverifiable.

The attacker model does not assume that old ROM/boot firmware is correct, open, updated or capable of secure boot. Physical attacks, compromised silicon, side channels and absolute prevention are out of scope unless later specifically addressed.

## 2. Proposed security boundaries

```mermaid
flowchart TB
  ROOT[Hardware ROM / OEM trust state]
  LOADER[MEILIS loader + signed image/profile]
  K[Kernel TCB: address spaces / capabilities / IRQ / IPC]
  CORE[Core and Security policy services]
  DRIVER[Driver domains / hardware DMA boundary]
  APP[App sandbox and MEILIS Runtime]
  FILE[User data / .meilis workspaces]
  MIND[Optional Mind advisory service]
  ROOT --> LOADER --> K
  K <--> CORE
  K <--> DRIVER
  CORE --> APP
  APP --> FILE
  MIND -. suggestion only .-> CORE
```

Trust chain includes OEM firmware and bootloader, MEILIS loader/signature policy, kernel, initial policy/bootstrap and any driver with hardware side effects. Signing a kernel cannot make an untrusted boot ROM trusted.

## 3. Principles

- **Least authority:** object/capability grants are scoped, revocable and auditable; no ambient root/admin access for apps.
- **Isolation:** per-process address spaces, validated IPC, data ownership, service restart and driver containment.
- **Explicit permissions:** file, display/input, network, radio, location, camera/mic, clipboard and cross-device Connect are separate user-facing grants.
- **Safe parser boundaries:** fuzz FDT/ACPI, package manifests, filesystem metadata, images, fonts, media, app bytecode and IPC.
- **Memory and resource safety:** quotas/reserves, bounded queue sizes, finite restart loops, OOM prioritization and read-only recovery.
- **Secure update:** signed target profile and image, staged activation, anti-rollback policy, boot confirmation, recovery and key rotation.
- **Privacy by default:** local diagnostics, no mandatory cloud or AI; telemetry opt-in and minimized.
- **No homegrown cryptography:** MEILIS may own policy/protocol integration but must use reviewed, standard cryptographic algorithms and well-reviewed implementations after a separate decision.

## 4. Language/compiler contribution to security

MEL may make unsafe operations explicit and statically enforce ownership/effects. It cannot prove:

- the compiler, linker and assembler are correct;
- a proof/borrow checker matches implementation behavior;
- volatile/MMIO/DMA and cache barriers follow hardware rules;
- driver protocol and permission logic are correct;
- build inputs, firmware, bootloader or silicon are uncompromised.

Require small `unsafe` boundaries with documented invariants, negative capability tests, differential compiler tests, reproducible toolchains, fuzzing and review. Use Diverse Double-Compiling or independent builds as added evidence under their assumptions, never as “compiler is certainly safe”.

## 5. Boot, packages and updates

- Verify boot stage, kernel, board profile and system image using a trust chain only where platform firmware supports it.
- Bind signatures to architecture, profile, version and package type; reject rollback according to a user-recoverable policy.
- Separate release build, review, signing and store roles; signing keys are not in normal device runtime.
- Package install requires explicit permission preview and transaction/recovery plan; app payload is never auto-executed just because a file was downloaded.
- Protect `.meilis` documents from system/app updates and package import. If one `.meilis` container supports both workspace and package types, use a strict magic/type discriminator, disallow implicit execution and keep separate parsers/signature rules.
- A locked old-phone boot chain may reject unsigned MEILIS images; report this as a hardware restriction, never bypass it.

## 6. Driver, DMA and Mind safeguards

Driver isolation is conditional on device hardware. A process boundary cannot stop unrestricted bus-master DMA; use a verified IOMMU/SMMU domain, bounded bounce buffers, a trusted driver classification or mark the device unsupported.

Mind may describe evidence, identify likely compatibility gaps and produce a suggestion for developer review. It cannot:

- generate and auto-load kernel code;
- grant itself or another process permissions;
- change bootloader state or flash a partition;
- approve a package signature, bypass a policy failure or act without required user confirmation.

## 7. Assurance steps

1. Threat model and trust-boundary review before code.
2. Formal interfaces and invariants for memory mapping, capability grants, boot manifest and package parser.
3. Fuzz parsers and APIs; inject driver crashes, invalid IRQs, full memory, torn writes, interrupted update and corrupted signature.
4. Verify data recovery and permission denial on every target architecture/profile.
5. Independent review of kernel `unsafe`, boot chain, crypto integration and update signing before hardware qualification.

## 8. Sources

- [AOSP Verified Boot](https://source.android.com/docs/security/features/verifiedboot)
- [AOSP app sandbox](https://source.android.com/docs/security/app-sandbox)
- [seL4 verification scope](https://docs.sel4.systems/projects/sel4/verified-configurations.html): proofs apply to specific configurations and exclude some boot/device-address-translation boundaries.
- [Diverse Double-Compiling (DDC)](https://dwheeler.com/trusting-trust/), [Reproducible Builds](https://reproducible-builds.org/docs/definition/)
- [`MEILIS_KERNEL_RISK_REGISTER.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_RISK_REGISTER.md)
