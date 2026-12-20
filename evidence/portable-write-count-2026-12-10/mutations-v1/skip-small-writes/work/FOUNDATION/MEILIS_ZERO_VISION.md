# MEILIS ZERO — vision and Stage 0 scope

**Stage:** 0 — independent platform research and design  
**Date:** 2026-12-01  
**Status:** concept and architecture proposal; not an implementation plan authorization or product support claim.

## 1. What MEILIS is

MEILIS is a proposed independent computing platform and operating-system ecosystem. Its long-term ambition is to control the product-defining software layers—from system language/toolchain and boot path through kernel, services, Runtime, developer tools and user experience—rather than depend on Linux, Android, Windows or a modified third-party kernel as its product foundation.

“From zero” means **MEILIS owns its architecture, specifications, source, implementations, build provenance and release decisions**. It does not mean MEILIS can ignore processor manuals, firmware conventions, storage protocols, public hardware interfaces or standards. Those describe the machine MEILIS must operate. Existing OSes and compilers are study objects and may be temporary development aids only after a deliberate, documented bootstrap decision; they are not the target OS base.

MEILIS does not design a processor in Stage 0. First target families remain ARMv7-A smartphones from roughly 2012, then ARM64 and x86-64. This is **LEGACY FIRST**. Comfort and responsiveness on 512 MiB are product goals, not established results.

## 2. Scope: a platform, not just a kernel

```mermaid
flowchart TB
  HW[Existing CPU, memory, SoC, display, storage and radio hardware]
  FW[ROM / OEM firmware / UEFI / platform boot handoff]
  BOOT[MEILIS boot stages and verified platform profile]
  K[MEILIS Kernel + memory/process/security mechanisms]
  DEV[MEILIS device adapters and driver services]
  SYS[MEILIS Core, Security, Adaptive Core, storage and system services]
  ABI[MEILIS System Interface + Runtime]
  APP[MEILIS Package / apps / .meilis documents]
  UX[MEILIS Experience: magnetic canvas]
  TOOL[MEILIS Language, compiler, build, SDK, Studio and Builder]
  STORE[MEILIS Store / signed repository]
  HW --> FW --> BOOT --> K
  K <--> DEV
  K <--> SYS
  SYS <--> ABI
  ABI --> APP
  ABI --> UX
  TOOL --> APP
  TOOL --> K
  STORE --> APP
  STORE --> SYS
```

The diagram is a target boundary map, not a component list that must all ship in the first boot. Tooling is initially developed on a host platform; host macOS is a development environment, not part of MEILIS OS. A service such as Mind, Store, Connect or Studio must not become a hidden dependency of boot, local documents or offline use.

## 3. Product principles retained from the project

- **LEGACY FIRST:** old ARMv7-A hardware defines the minimum test pressure; modern ARM64/x86-64 machines are additional targets, not the minimum specification.
- **One ecosystem, resource configurations:** Lite / Standard / Advanced describe capability/resource envelopes, not three unrelated OSes.
- **Magnetic workspace:** retain the magnetic canvas as an Experience concept and preserve `.meilis` as an important user-facing file extension. The exact data/package meaning is unresolved (see Decisions).
- **Safe by architecture:** least authority, explicit permissions, signed updates, transparent failure and local operation; no claim of absolute security.
- **Mind optional:** no AI, network, cloud service or model is required for boot, hardware discovery, permission enforcement or offline work.
- **Honest compatibility:** “CPU family recognized”, “driver exists”, “device tested” and “MEILIS-qualified” are separate statuses.
- **Independent product:** no project code or data is mixed with Real Dreams.

## 4. Stage 0 rules for evidence

Every technical statement in the FOUNDATION documents is labelled in substance as one of:

- **Observed fact:** directly present in a project report or authoritative hardware/software specification.
- **Standard/interface:** published external contract that MEILIS may implement or interoperate with; using a standard is not inheriting an OS architecture.
- **Design proposal:** a MEILIS-specific architecture recommendation to review.
- **Hypothesis/target:** an untested performance, memory or usability estimate.
- **Open decision:** requires a user choice, prototype, or device-specific evidence.

Stage 0 performs no implementation. No kernel, compiler, filesystem, SDK or runtime project is created.

## 5. Existing state and superseded assumptions

### Confirmed project evidence

- The current MEILIS UI is a macOS application prototype, not an OS. It demonstrates a magnetic canvas and old prototype persona names; layout/settings are not persisted.
- The ARMv7 legacy experiment ran a tiny bare-metal marker on QEMU `virt/cortex-a15` and `vexpress-a9/cortex-a9`, each assigned 512 MiB. It did not boot an OS or exercise the memory.
- Stage 5.9 built Buildroot/Linux for ARMv7 Cortex-A9/EABIhf. Stage 6.2 booted that Linux/initramfs in QEMU. Stage 6.3 measured the test image and host-side timing. Stage 6.4 measured a minimal Linux guest.
- The latest worklog record is Stage 6.6. A Stage 6.5 report was not found in the repository; do not infer one from build output.
- Only the 512-MiB Linux guest has post-userspace memory observations: `MemTotal=505,016 KiB` and 30-second-idle `MemAvailable≈472.67 MiB`. This is not a MEILIS ZERO measurement, phone test, or available budget for a future graphics stack.

### Direction superseded by this Stage

Stage 6.6 records “own MEILIS Kernel” and recommends a Rust kernel model. Stage 0 retains the strategic goal of an own kernel but supersedes **Rust as a default implementation-language decision**. Likewise, the earlier “microkernel-first hybrid” is one candidate, not an adopted structure. The older Linux/Buildroot recommendation remains valid only as an experimental reference; it is not the product foundation.

## 6. Product naming and profiles

Keep three different ideas separate:

1. **System resource tiers:** Lite / Standard / Advanced (same MEILIS ecosystem).
2. **User Experience personas:** the new request names Minimal / Standard / Personal.
3. **Historical UI prototype personas:** Simple / Kids / Creator / Developer, currently only presentation presets.

Do not silently migrate the prototype persona names into the new OS profile model. The intended relationship and whether persona settings map to system capabilities require user review. The previous `<code>.meilis` canvas document idea and the new `<code>.meilis` application package request also need an explicit file-format decision.

## 7. Stage 0 completion boundary

Stage 0 documents:

- an independent layered platform architecture with explicit standards/firmware boundaries;
- a candidate MEILIS Language design and a compiler bootstrap strategy without fixing the host implementation language;
- an own-kernel design candidate and alternatives;
- boot, device discovery, driver and adaptive-configuration models;
- Runtime, graphics, filesystem, security and developer-platform proposals;
- a dependency-based implementation roadmap, decision register and risk register.

Stage 0 does **not** make a claim that a MEILIS kernel boots, that an old phone is compatible, that a `.meilis` package can run, that Android APKs work, or that performance goals have been met.

## 8. Sources and project records

- [`WORKLOG.md`](../WORKLOG.md), [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md)
- [`ARCHITECTURE/`](../ARCHITECTURE/): Stage 6.6 and MEILIS Lite research; earlier recommendations are dated context.
- [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md)
- [`experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md)
- [`experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md)
- External references and their caveats are collected in the corresponding design files and [`MEILIS_TECHNOLOGY_DECISIONS.md`](MEILIS_TECHNOLOGY_DECISIONS.md).
