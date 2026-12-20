# MEILIS Kernel — security model

**Status:** preliminary threat model; no implemented security mechanism, cryptographic boot chain or security audit is claimed.

## 1. Assets and trust boundaries

**Assets:** user files/workspaces (`.meilis`), credentials and private data, boot/update keys, system integrity, device and memory access, camera/microphone/network permissions, service availability, battery and recovery ability.

**Boundaries:**

```mermaid
flowchart TB
  ROOT[Hardware root of trust / Boot ROM]
  FW[OEM firmware, secure monitor, bootloader]
  BOOT[MEILIS verified boot stage + profile]
  K[Kernel TCB: exceptions, VM, capabilities, IPC, IRQ routing]
  INIT[Bootstrap / service supervisor]
  DRIVER[Driver domains + DMA-capable devices]
  BROKER[Core permission and update broker]
  APP[Apps / Experience]
  MIND[Optional Mind: advisory only]
  DATA[User data and .meilis files]
  ROOT --> FW --> BOOT --> K --> INIT
  K <--> DRIVER
  K <--> BROKER
  BROKER <--> APP
  APP --> DATA
  MIND -. proposes intent .-> BROKER
  BROKER -. explicit user consent .-> APP
```

Initial TCB includes more than Rust kernel source: boot ROM/firmware, secure boot configuration, boot stage, kernel and its unsafe boundaries, capability validation, initial service image and any in-kernel drivers. A user-space driver may be outside the kernel memory TCB but remains trusted for its hardware effects, data correctness and DMA behavior.

## 2. Attacker and failure assumptions

Assume malicious or compromised user application, parser input, malformed DTB/ACPI, faulty driver, compromised network service, malicious package, update interruption, privilege confusion through Mind, resource exhaustion, stale OEM firmware and physical device loss. Do not assume firmware is open, patched or authentic unless evidence says so.

Out of initial scope: protection from all physical attacks, compromised silicon/ROM, side-channel-proof computation, arbitrary vendor-firmware compromise, or a fully verified end-to-end software stack.

## 3. Capability security

- Kernel objects (address space, thread, IPC endpoint, interrupt, device, memory object, timer) are referenced through unforgeable handles.
- Capabilities carry rights, object identity, bounds and generation/lifetime; derivation only reduces authority. Revocation is explicit for device/service shutdown and driver restart.
- Initial root authority is held by a minimal bootstrap. It delegates narrowly to Core services; applications never receive raw physical memory, page-table control, global IRQ routing, unrestricted DMA or boot-update keys.
- Device access is mediated by driver/service capabilities; user consent and policy broker govern camera, microphone, input, network, storage and clipboard access.
- Mind returns an intent/proposal. Broker validates policy and user confirmation, then invokes a typed operation. Mind cannot run arbitrary kernel code, root shell, flash partitions, sign releases or self-grant permissions.

## 4. Isolation and memory safety

Each app, service and driver receives a separate address space where practical. The kernel checks all user pointers, page mappings, IPC sizes and object rights. No cross-process Rust references or pointers; only validated handles and shared memory objects with explicit ownership.

Rust lowers some memory-safety risk but does not prevent logical bugs, deadlocks, unsafe aliasing, incorrect MMIO/DMA, race conditions, integer overflow, faulty firmware parsing or insecure permission policy. Keep `unsafe` localized and documented with invariants; review unsafe abstractions; fuzz parsers/protocols; run concurrency/race and failure-injection tests; use formal methods for narrowly specified, high-impact primitives if resources permit.

The process ABI is not the Rust compiler ABI. User-space system calls and driver IPC must have explicit versioned layouts and validation.

## 5. Driver and DMA threat model

Run drivers in constrained user domains by default, with dedicated IRQ, MMIO, memory-buffer and device capabilities. Kernel validates ranges, mapping attributes, access permissions and resource conflicts. Faulting driver can be stopped/restarted without crashing the whole OS where the hardware permits.

**Non-negotiable caveat:** process isolation alone does not constrain an untrusted bus-mastering device. Without a verified IOMMU/SMMU domain, a driver may program DMA outside its assigned memory. Use hardware DMA isolation, strict bounce buffers, or keep the driver within the trusted computing boundary; otherwise do not claim memory-safe isolation and consider the device unsupported. Cache coherency, memory barriers and interrupt storm handling are part of the security boundary on ARM.

## 6. Secure boot, updates and recovery

- Verify each signed stage and kernel/profile image before execution; bind signature policy to device profile and version.
- Protect release signing keys offline and separate build, review and signing roles. A hash provides integrity only when its expected value is trusted.
- Define rollback/anti-rollback carefully: prevent downgrade to vulnerable code but retain a recoverable known-good image. Do not commit the new slot until boot health confirmation.
- Protect user `.meilis` and other personal data through system update; backup and key recovery are explicit user-visible operations.
- If bootloader or ROM cannot verify MEILIS or expose trustworthy state, report that limitation. Do not claim verified boot from a kernel signature alone.
- Recovery must be documented for each exact device before installation. Android OEM unlock requirements/wipe behavior and legacy download modes are per-device.

## 7. Security profiles and graceful degradation

| Condition | Required behavior |
|---|---|
| Unknown device/driver | Keep device disabled; boot console/recovery; report not qualified. |
| Invalid signature or profile mismatch | Reject image/driver; preserve known-good boot route; create local diagnostic. |
| Missing Mind/network | Boot and operate normally; no online dependency for critical decisions. |
| Driver crash/timeout/IRQ storm | Revoke capabilities, bound restart, mark dependent feature degraded; keep unaffected services running. |
| RAM pressure | Protect kernel/bootstrap/input/recovery reserve; stop optional tasks first; preserve user data; explain denial/OOM. |
| Permission broker unavailable | Deny new sensitive actions; do not bypass through direct device/syscall access. |
| No IOMMU or insecure boot chain | Reduce compatibility/security claim and profile status; do not silently label as sandboxed/verified. |

## 8. Verification and assurance ladder

1. Specify invariants and threat model per subsystem.
2. Unit/property tests for capability rights, memory ranges, IPC decoding, scheduling transitions and boot table parsers.
3. Fuzz all firmware tables, profile manifests, driver protocols and package metadata.
4. Model-check or formally verify small, stable algorithms (capability derivation, page mapping, IPC fast path) only after interfaces settle.
5. Add fault injection: invalid page, stale handle, driver crash, IRQ flood, allocation failure, corrupt profile, interrupted update.
6. Test privilege boundaries on each ISA/board; measure coverage and publish exclusions.
7. Independent code/security review before any physical-device or production trust claim.

seL4 is a useful assurance reference, but its documented proofs are for named configurations and exclude some boundaries such as startup and IOMMU/device address translation. MEILIS cannot inherit seL4’s proof by copying a capability idea or using Rust.

## 9. Open decisions

- What is the minimum trusted computing base and which components may be in kernel?
- Is formal verification a target for selected kernel primitives, or a full project requirement?
- Are proprietary boot firmware/device firmware acceptable on first legacy profiles, and how are their risks disclosed?
- What image-signing authority, key recovery, revocation and rollback policy is acceptable?
- What user consent model applies to input, sensors, camera/microphone, networking and cross-device Connect?
- Which precise physical device may be used for a test-only bring-up, after recovery evidence and separate approval?

## 10. Sources

- [seL4 verified configurations and proof scope](https://docs.sel4.systems/projects/sel4/verified-configurations.html)
- [seL4 capability tutorial](https://docs.sel4.systems/Tutorials/capabilities.html)
- [AOSP verified boot](https://source.android.com/docs/security/features/verifiedboot) and [bootloader locking/unlocking](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking)
- [Rust Embedded — no_std limits](https://docs.rust-embedded.org/book/intro/no-std.html)
- [Linux Rust abstractions vs. unsafe bindings](https://docs.kernel.org/rust/general-information.html) — comparison, not a prescription
- [`FOUNDATION_RESEARCH.md` §5–6](../../FOUNDATION_RESEARCH.md); physical-device risks remain open.
