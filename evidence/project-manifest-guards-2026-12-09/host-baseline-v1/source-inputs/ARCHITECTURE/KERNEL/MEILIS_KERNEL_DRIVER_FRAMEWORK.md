# MEILIS Kernel — driver framework

**Status:** proposal only. No driver ABI, service manager, module loader or hardware profile database exists.

## 1. Driver placement policy

**Default:** a hardware driver is a user-space service with the minimum capability set needed for its device. The kernel provides controlled resource objects, IRQ delivery, memory mapping and IPC; it does not expose a raw “driver can access all physical memory” mode.

**Kernel-resident code initially limited to:** CPU/exception/interrupt-controller and timer primitives needed to run the kernel, early memory access, and a minimal boot/serial console. A later in-kernel driver requires a documented need, measured benefit on ARMv7, code review, fuzz/testing plan and explicit TCB expansion decision.

User-space placement improves fault containment only if kernel capability checks, MMIO mappings, IRQ ownership, shared-memory lifetimes and DMA are correct. A malicious/buggy bus-mastering device can still DMA into RAM if hardware lacks an IOMMU and the kernel fails to constrain it.

## 2. Unified device object model

```mermaid
flowchart TB
  FW[DTB / ACPI / bus enumeration] --> ENUM[Trusted enumerator + provenance]
  ENUM --> DEV[Device object: identity, resources, state, dependencies]
  PROF[Signed board/profile DB] --> MATCH[Compatibility and version matcher]
  DEV --> MATCH
  MATCH --> AUTH[Policy authorizes least-privilege capabilities]
  AUTH --> LOAD[Verified driver service image]
  LOAD --> API[Versioned MEILIS Driver Service Protocol]
  API <--> K[Kernel: IRQ, memory object, IPC, capability enforcement]
  API <--> CLIENT[Core / storage / display / input class service]
  LOAD --> MON[Health monitor, timeouts, revoke and bounded restart]
  MON --> DEV
```

Device lifecycle states: `discovered → resources-validated → matched → verified → authorized → starting → active → degraded/stopped`. Each transition can fail without escalating privilege or corrupting profile status. Device and driver identity are stable handles, not raw pointers or MMIO addresses passed to applications.

## 3. Driver class interfaces

The following are logical class contracts, not kernel-specific Rust trait ABI:

- **Platform controllers:** interrupt controller, timer, GPIO, clock/reset, PMIC, DMA/IOMMU. Platform adapters expose only approved resources to child devices.
- **Storage:** request queue with bounded scatter/gather descriptors, completion/cancel, timeout and media-change/error events. Filesystem is a separate user-space service.
- **Display:** mode enumeration, buffers with format/stride/modifier, present/fence, damage region, hotplug/power state. Canvas/compositor never maps arbitrary display MMIO.
- **Input:** timestamped key/touch/pointer events, device identity, calibration/orientation properties, suspend/wake state.
- **Network/radio:** packet buffer capabilities, link state and per-service access policy. Firmware is a signed profile dependency; no generic Wi-Fi support is implied.
- **Audio/sensors/camera:** later optional classes; permissioned access, explicit power/stream lifecycle and data format; omitted from Lite boot-critical scope.
- **Debug/console:** early boot UART output to a bounded log and recovery shell; raw debug ports are not automatically exposed to apps.

## 4. Driver ABI and IPC

- Kernel-internal Rust interfaces may use Rust types; they are not stable process or package ABIs.
- Cross-process driver protocol uses fixed-width fields, explicit endianness, version/size fields, bounded arrays and opaque capability handles. Unknown required fields cause a clean version error.
- Control path: bounded call/reply and notifications; data path: page-backed shared buffers or descriptor rings with ownership transitions and completion sequence numbers.
- Driver work is asynchronous where possible; callers can cancel/time out. Device reset/restart invalidates generation-tagged handles so stale mappings/requests cannot be reused.
- The kernel validates every mapping/IRQ/capability transition, range, alignment, access mode and lifetime. Services validate protocol data independently.

## 5. Interrupt and DMA model

**Interrupts:** kernel controller adapter owns controller registers; device endpoint receives an unforgeable IRQ capability and an event. Hard interrupt context performs only minimal mask/ack/record work; driver logic runs in a scheduled service. Repeated unhandled interrupts trigger rate limiting, device masking and health reporting. Level-triggered sources need explicit completion/unmask semantics to avoid storms.

**DMA:** a driver must request a DMA domain/buffer capability, declare address width and coherency, and follow cache-clean/invalidate/barrier requirements. Prefer IOMMU isolation where verified. If no IOMMU exists, options are constrained bounce buffers, a trusted driver domain, or marking the device unsupported. Never describe a user-space driver as fully isolated from memory if it can program unrestricted DMA.

## 6. Dependencies, matching and loading

1. Resolve device identity against a signed Hardware Profile plus live bus IDs and board revision.
2. Validate driver ABI, version ranges, dependencies, firmware hashes, memory/IRQ/DMA resource requirements, license and signature.
3. Build a dependency DAG (clock/reset → bus → device class → service); reject cycles, missing prerequisites and conflicting resource claims before start.
4. Grant a least-privilege capability set; start service in a limited domain; run a bounded health probe.
5. Publish only tested feature status. Failure revokes rights, releases resources, marks dependants degraded and selects the profile-defined fallback.

Default driver delivery is a signed user-space service. A kernel image/module update is boot-critical and must go through a signed, reviewable system update with recovery; Mind cannot inject or approve it.

## 7. Fault handling and recovery

- Detect service exit, watchdog deadline, repeated bad protocol messages, IRQ storm and hardware timeouts.
- Revoke device handle and shared mappings before restart; reinitialize only after hardware is placed in a safe state.
- Restart count/backoff is bounded. An essential storage or interrupt-controller failure routes to recovery/console, not an infinite reboot loop.
- A failed GPU/display service may fall back to software rendering/console; a missing radio driver must not block local boot.
- Record structured failure code, device/profile IDs, driver build and non-secret diagnostic evidence. The log does not include user data or network credentials.

## 8. ARMv7 performance and RAM control

ARMv7 phones make per-request IPC and copied buffers potentially expensive. Reduce cost without erasing isolation:

- batch storage, frame and packet operations;
- pass shared page capabilities rather than repeatedly copying large buffers;
- avoid a process/context switch per scanline, audio sample or interrupt;
- coalesce wake events and use bounded queues/backpressure;
- share read-only code pages across compatible services where safe;
- tune thread stacks and buffer pools per profile;
- benchmark driver-domain count, context switches, cache/TLB misses and memory traffic on real Cortex-A7/A9/A15 devices.

The provisional 512-MiB design envelope allows **8 MiB for in-kernel essential drivers and 32 MiB for aggregate user-space driver services**. Both are hypotheses and include no verified driver set. Stage 6.4 Linux RSS cannot confirm MEILIS driver RAM.

## 9. Portability and hardware profiles

Common device classes remain independent of SoC, while resource discovery and controller implementations are platform-specific. A shared `DisplayService` contract does not make an Exynos CLCD driver interchangeable with a Qualcomm DSI path. Profiles carry exact compatible IDs, board revisions, firmware dependencies, DMA limits, interrupt topology and test results. Device-tree `compatible` matches help bind a driver; they are not proof of operational support.

## 10. References

- [Linux driver model](https://docs.kernel.org/driver-api/driver-model/overview.html) — comparison for unified bus/device hierarchy.
- [Device Tree specification](https://devicetree-specification.readthedocs.io/en/stable/) — firmware-described resources.
- [seL4 capabilities and IRQ tutorial](https://docs.sel4.systems/Tutorials/interrupts.html), [platform list](https://docs.sel4.systems/Hardware/)
- [Redox user-space drivers](https://doc.redox-os.org/book/drivers.html)
- [`MEILIS_HARDWARE_ADAPTIVE_ARCHITECTURE.md`](MEILIS_HARDWARE_ADAPTIVE_ARCHITECTURE.md), [`MEILIS_KERNEL_SECURITY_MODEL.md`](MEILIS_KERNEL_SECURITY_MODEL.md)
