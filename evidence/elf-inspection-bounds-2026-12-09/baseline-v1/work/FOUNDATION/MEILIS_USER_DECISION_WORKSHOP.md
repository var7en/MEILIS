# MEILIS — Stage 0.7 user decision workshop

**Stage:** 0.7 — architecture decision workshop  
**Date:** 2026-12-01  
**Status:** readable options for discussion. Recommendations summarize research; none is approval or permission to implement.

## How to use this packet

This is the short, user-facing companion to the [consistency audit](MEILIS_ARCHITECTURE_CONSISTENCY_AUDIT.md), [decision matrix](MEILIS_FUNDAMENTAL_DECISION_MATRIX.md) and [technical questions](MEILIS_OPEN_TECHNICAL_QUESTIONS.md).

“Ready now” means a **product-level direction** can be discussed with current information. It does not mean the boot path, code, ABI or numerical budget is ready to build. No choice in this packet changes the prior register; the user must state any approval explicitly and the normal ADR process must record its exact scope.

## 1. What should “Lite” promise?

**What needs a decision:** Should Lite mean a useful local experience on old hardware, or should every Lite device be a fully working smartphone?

**Why it matters:** Calls, SMS, modem access and call audio depend on the exact radio, firmware, network and board. A working canvas does not prove those functions.

**Options and likely result**

- **Local Lite first:** canvas, touch or alternate input, settings, local files and one native app; radio features reported separately. This matches the staged workload in Stage 0.3.
- **Full-smartphone requirement for every Lite device:** calls, messages, cellular, Wi-Fi/Bluetooth and required audio all qualify. It gives a stronger phone promise but excludes devices whose modem/firmware cannot be supported.
- **Two explicit labels:** “Lite local experience” and “full-smartphone qualified” are separate claims. It communicates partial hardware honestly, but needs careful product language.

**Research recommendation:** Keep local experience and full-smartphone qualification separate. The records do not show a complete phone-radio path on any MEILIS target.

**Unknown:** Which functions users consider essential for calling a device “Lite”; which networks/radio features remain viable for 2012-era phones.

**Decision timing:** **Ready for user direction now.** Performance/support claims still require exact-device testing.

## 2. How should the profile names fit together?

**What needs a decision:** Are Lite/Standard/Advanced resource tiers, Minimal/Standard/Personal setup choices, and Simple/Kids/Creator/Developer editable presentation templates separate?

**Why it matters:** Mixing hardware ability, app installation and appearance can make “Kids” look like security policy or “Minimal” look like a permanent restriction.

**Options and likely result**

- **Three separate axes:** system tier, install preset and user template. This fits the latest profile proposal and keeps customization editable.
- **One combined profile list:** simpler labels, but mixes unrelated concerns and makes “Standard” ambiguous.
- **Retain only some names:** less schema/UI work, but changes historical user-facing expectations and prototype migration.

**Research recommendation:** Keep the axes separate; treat Kids as presentation only unless a distinct guardian policy is designed.

**Unknown:** Exact defaults, precedence, old-profile migration, whether these choices are stored per-device or per-user, and how Adaptive Core proposes (not silently selects) a tier.

**Decision timing:** **Ready for user direction now.** Schema and defaults remain later design work.

## 3. What should `.meilis` represent?

**What needs a decision:** Should `.meilis` be only a canvas workspace, or can it also name an application/system package?

**Why it matters:** A document should never become executable just because a user opens an attachment. Workspace, app installation and system activation have different trust and recovery rules.

**Options and likely result**

- **Workspace-only suffix:** clearest document behavior; app/system artifacts need other names.
- **One typed container:** keep `.meilis` for Workspace, Package and System, with a mandatory validated inner kind and separate trust/actions.
- **Separate suffixes with shared tooling:** clearer file associations and schemas, more names and conversion paths.

**Research recommendation:** Preserve data/code separation under every option; opening Workspace never installs or executes. Current research favors a typed container for discussion, but does not approve it.

**Unknown:** User’s preferred naming, old workspace migration needs, exact container/parser, signatures, key ownership and update semantics.

**Decision timing:** **High-level naming is ready for user choice.** Byte format and trust policy are **not** ready. ADR-015 remains unapproved.

## 4. Which kind of kernel should MEILIS use?

**What needs a decision:** Not yet “pick a winner”; first decide what evidence should make one family preferable.

**Why it matters:** Kernel family changes fault boundaries, process count, driver organization, boot order, memory use and IPC.

**Options in plain language**

- **Monolithic:** more work stays in one privileged system. It may reduce transitions, but one driver fault can affect more of the OS.
- **Microkernel:** keep a smaller privileged core and put more services outside it. This may limit some software failures, but adds processes, IPC and memory.
- **Multiserver:** split services such as storage/network into separate servers. It is an organization that often sits on a microkernel, not a mutually exclusive family.
- **Hybrid/modular:** allow some paths inside and some outside. It can tune selected paths, but needs strict boundaries to avoid becoming an unclear monolith.
- **Exokernel/library OS:** expose low-level resources and let applications/libraries supply more abstractions. It is flexible but duplicates policy/runtime for a general phone ecosystem.
- **Unikernel:** combine one application and its libraries into one image. It may fit a small appliance/recovery task, but not the normal multi-app MEILIS experience by itself.

**Research recommendation:** Use “who may access which resource?” as a comparison lens, not as the name of a seventh kernel family. Compare candidate families using the same interactive ARMv7 workload. No winner is supported today.

**Unknown:** Actual service memory, process-switch/IPC cost, driver crash recovery, power and DMA isolation on chosen hardware.

**Decision timing:** **Not ready for kernel selection.** A user can approve the comparison method or defer the choice.

## 5. What do “Kernel” and “Core” mean?

**What needs a decision:** Should Kernel mean privileged machine mechanisms, while Core means the first user-space supervisor?

**Why it matters:** Older project text uses Core broadly for processes/resources; later design assigns mechanisms to Kernel and lifecycle coordination to Core. Stage 0.6 diagrams also leave unclear who launches the Security service.

**Options and likely result**

- **Reserve Kernel for enforcement; Core for service supervision:** clearer audit/TCB boundary.
- **Keep Core as an umbrella name:** possible if documents distinguish Kernel mechanisms from user-space Core services.
- **Use Core as a privileged umbrella including those mechanisms:** preserves older language but makes security ownership and failure boundary less clear.

**Research recommendation:** The first or second option best preserves current Kernel designs and C-06 without erasing history.

**Unknown:** The bootstrap authority that starts Core/Security, what grants it holds, and what remains usable if Security crashes.

**Decision timing:** **Terminology and ownership direction can be reviewed now.** The launch/authority mechanism needs additional design.

## 6. How should MEILIS start?

**What needs a decision:** Which boot path should future research target, once a specific allowed platform is identified?

**Why it matters:** On a phone, ROM and vendor loaders may reject or authenticate images before MEILIS code can run. MEILIS cannot replace immutable ROM or bypass a locked policy.

**Options and likely result**

- **MEILIS second-stage loader after an allowed handoff:** owns more verification and recovery logic if vendor policy permits it.
- **Adapt an existing interface such as UEFI:** useful on systems that actually expose a compatible implementation; not a universal old-phone route.
- **Device-specific adapter/chain-load path:** may reach a particular handset, but depends on exact SKU, firmware and restore evidence.
- **Direct kernel handoff through an existing loader:** fewer MEILIS stages, but inherits that loader’s contract/trust assumptions.
- **Documented removable/recovery boot route:** only if the device truly permits it and restoration is evidenced.

**Research recommendation:** Design MEILIS ownership only after a permitted firmware boundary; keep per-device adapters. Do not equate Linux’s ARM boot protocol with a chosen MEILIS ABI.

**Unknown:** Whether any exact target permits the image, its memory/CPU handoff, stock restore and security state. GT-I9300 remains a desk-research candidate, not an approved/tested phone.

**Decision timing:** **Not ready to choose a physical boot route.** High-level boundary principle can be confirmed; exact route needs target evidence.

## 7. How should scarce memory be planned?

**What needs a decision:** First approve an accounting method; do not approve numeric caps yet.

**Why it matters:** “512 MiB installed” is not 512 MiB available to MEILIS. Firmware, secure world, GPU and devices can reserve physical pages; buffers and caches can be counted twice.

**Options and likely result**

- **Exclusive physical-page ledger:** every managed physical page has one owner; report reserved, kernel, user, pinned DMA, shared, reclaimable and free/elastic pages distinctly.
- **One RSS/available-memory number:** simple but can double-count shared pages or confuse virtual space with physical RAM.
- **Old Stage 0.1/0.3 budget tables as targets:** useful planning arithmetic, but their categories differ and are not measurements.

**Research recommendation:** Use a single exclusive ledger. Treat DMA/shared/cache as page attributes or owner subcategories—not additive memory unless physically distinct. Virtual address reservations are not physical RAM.

**Unknown:** Exact 512/768/1,024 MiB usable maps, page-table/stack/process costs, display buffers, DMA pools, reserve size and workload peaks.

**Decision timing:** **Accounting principle can be reviewed now.** Numeric budgets and “Comfortable Lite” require prototype and physical evidence; current values remain hypotheses.

## 8. What is the minimum app platform?

**What needs a decision:** What high-level application contract should native MEILIS apps rely on?

**Why it matters:** A public ABI is costly to change. It must remain distinct from kernel internals and compiler memory layout.

**Options and likely result**

- **Native AOT binaries per processor family:** avoids a required virtual machine; needs separate artifacts per ISA.
- **Portable bytecode:** shares payload across architectures; requires interpreter/verifier/runtime memory and performance budget.
- **Hybrid package:** optional portable data plus native slices; flexible but increases tool and test matrix.
- **JIT-first:** may optimize runtime behavior but adds executable-memory, code-cache, startup, power and security costs.

**Research recommendation:** Keep app APIs versioned and separate from syscalls. Do not require JIT/large VM for Lite. Stage 0.2’s native AOT suggestion is still a proposal, not a selected ABI.

**Unknown:** Language/toolchain, object/image format, app resource limits, libraries, permissions, update migration and actual memory/startup costs.

**Decision timing:** **Not ready for payload or ABI selection.** A user can confirm native MEILIS app compatibility is the priority over APK/Windows support.

## 9. What keeps apps and drivers within their authority?

**What needs a decision:** Confirm least authority and identify who may approve sensitive actions.

**Why it matters:** A system UI, app signature or AI assistant does not by itself make a requested action safe.

**Options and likely result**

- **Scoped capabilities enforced by Kernel; policy/consent handled above:** separates “can access” enforcement from “should allow” policy.
- **Broad root/admin service:** simpler for early integration but creates a large trusted broker and high impact of compromise.
- **Mind as autonomous operator:** can automate, but risks accidental privilege escalation and privacy exposure; conflicts with the user’s no-unlimited-authority constraint.

**Research recommendation:** Kernel must enforce; app/driver rights should be scoped, revocable and explicit; Mind remains optional and may propose typed intents only. Driver process isolation does not stop unrestricted DMA.

**Unknown:** bootstrap root, capability types/transfer/revocation, guardian model, consent UX, audit retention, driver DMA classes and key recovery.

**Decision timing:** **High-level principle can be confirmed now.** Exact security model remains blocked by boot, DMA, update and recovery evidence.

## 10. What is needed for the first visible image?

**What needs a decision:** Confirm the minimum display objective and how it differs from a usable interface.

**Why it matters:** A renderer can draw pixels only if a scanout/controller/panel path is valid. A logo left by firmware is not proof MEILIS drew anything.

**Options and likely result**

- **Use a retained framebuffer:** fastest only if address, size, format, stride, lifetime, panel state and cache/DMA ownership are explicitly known.
- **Initialize MEILIS scanout and panel:** stronger ownership; requires board-specific power/clock/reset/timing evidence and a permitted driver path.
- **Console/recovery fallback:** keeps diagnostics possible where display is unavailable; not a graphical Experience.
- **Optional GPU:** potential acceleration later; not needed to draw a basic software pattern if scanout works.

**Research recommendation:** Define a MEILIS-rendered test pattern through a documented safe buffer path, then software 2D for a basic canvas. Treat framebuffer as a destination/presentation path and software renderer as a pixel producer; they can be used together.

**Unknown:** Physical GT-I9300 handoff/framebuffer, panel revision/init, DMA window, cache coherency and touch. QEMU can test renderer logic, not the phone panel.

**Decision timing:** **Software-first/fallback direction is ready for user review.** Device path and achieved frame/latency are not.

## 11. What stays optional in the first experience?

**What needs a decision:** Confirm whether Mind, Connect, Store and compatibility runtimes are outside boot/local Lite.

**Why it matters:** These features can need network, radios, models, keys and background services; none should block local recovery or work.

**Options and likely result**

- **Local-first; optional services:** base canvas/files/settings/app work offline; user enables Connect, Mind, Store or compatibility separately.
- **Include all at boot:** more ready features but more RAM/power, trust and driver dependencies.
- **Different per tier:** possible only if Lite floor stays explicit and feature reports remain honest.

**Research recommendation:** Keep Mind/Connect/Store and APK/Windows runtime optional; full-smartphone features separately qualified. Builder/Studio should begin as host tools.

**Unknown:** Feature roadmaps, profile defaults, privacy/data retention, local repository workflow and support obligations.

**Decision timing:** **Optional/non-boot principle can be reviewed now.** Specific Connect or compatibility scope requires later decisions.

## 12. What can be decided now, and what cannot?

### Ready for bounded user review

- Confirm local Lite and full-smartphone as separate product labels/workloads.
- Confirm resource tiers, install presets and presentation templates are separate axes, or revise that model.
- Choose a high-level `.meilis` naming direction without approving file bytes/signatures.
- Confirm software-rendered 2D fallback and optional GPU as a product direction.
- Confirm Kernel/Core terminology direction and that Mind has no blanket authority.
- Confirm host-first Builder/Studio and Store-late sequencing.
- Confirm that Linux, Rust, QEMU or community device status never substitute for MEILIS product/physical evidence.

### Still needs research, design or tests

- Kernel family, process granularity, driver placement and IPC fast path.
- Exact phone boot path, boot trust root, recovery and permitted handoff.
- 512/768/1,024 MiB memory numbers, performance, power, storage reliability and first pixel.
- Application ABI/payload type, `.meilis` envelope, cryptographic/key model, system update and filesystem family.
- Per-device DMA/IOMMU coverage and supported-feature matrix.

The recommendations in this packet are research conclusions, **not personal preference disguised as fact and not user approval**. Any accepted direction should be recorded with exact scope in the normal decision process. Stage 0.7 itself performed no implementation or experiment.

