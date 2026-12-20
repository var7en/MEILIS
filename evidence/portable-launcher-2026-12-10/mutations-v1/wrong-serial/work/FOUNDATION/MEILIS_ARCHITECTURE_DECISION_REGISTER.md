# MEILIS Architecture Decision Register — Stage 0.1

**Date:** 2026-12-01  
**Rule:** `PROPOSED` is not approval. Only a direct user decision can move a proposed design to `APPROVED`. Stage 0.1 creates no code and starts no experiment.

## 1. Status vocabulary

- **PROPOSED** — design recommendation for user review.
- **APPROVED** — explicitly stated/approved by the user; scope is exactly the wording in the row.
- **EXPERIMENTAL** — currently being tested under a documented experiment. No Stage 0.1 item is experimental because none ran.
- **REJECTED** — explicitly excluded from the product direction or rejected after review.
- **BLOCKED** — cannot be decided/implemented until a named dependency or user choice is resolved.

## 2. Register

| ID | Decision | Status | Basis / dependency / next action |
|---|---|---|---|
| **MAD-001** | MEILIS is an independent product; Linux/Android/Windows or a modified foreign kernel are not the product foundation. | **APPROVED** | Direct Stage 0 mission. Public standards and technical study remain allowed. |
| **MAD-002** | MEILIS should own its kernel, language/compiler direction, boot architecture, Runtime, filesystem, graphics, security, tools and ecosystem. | **APPROVED** | Direct Stage 0 mission; this approves the strategic goal only, not an implementation language, kernel model or schedule. |
| **MAD-003** | LEGACY FIRST, beginning with ARMv7-A and 512/768 MiB/1 GiB test classes; ARM64/x86-64 follow. | **APPROVED** | Numeric comfort/compatibility and exact device remain unverified. |
| **MAD-004** | Lite/Standard/Advanced are configurations of one ecosystem. | **APPROVED** | Direct requirement; resource thresholds remain hypotheses. |
| **MAD-005** | Initial installation names are Minimal/Standard/Personal; user templates are Simple/Kids/Creator/Developer. | **APPROVED** | Direct request for the names; their layered behavior and defaults remain PROPOSED in `MEILIS_PROFILE_MODEL.md`. |
| **MAD-006** | Use `Minimal/Standard/Personal` and `Simple/Kids/Creator/Developer` as separate profile dimensions, with editable post-install settings. | **PROPOSED** | Recommended reconciliation; requires user approval. |
| **MAD-007** | Resolve `.meilis` conflict between workspace documents and application packages. | **BLOCKED** | The typed-container design in `MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md` is a candidate; exact envelope/signatures and file associations await user approval. |
| **MAD-008** | Select Rust, C, C++, Ada or another existing language as the permanent MEILIS implementation language. | **BLOCKED** | User explicitly says not to choose one automatically; compare the custom MEL case, type/memory models, compiler bootstrap and costs first. |
| **MAD-009** | Investigate creation of MEILIS Language for systems, drivers, services, apps and tools. | **APPROVED** | Direct request as a research objective. Syntax, type system, ABI, runtime and feasibility remain PROPOSED/BLOCKED. |
| **MAD-010** | Choose the Stage 0 compiler implementation language or seed compiler. | **BLOCKED** | Requires MEL subset, trust model, host-tool review and explicit user approval. |
| **MAD-011** | Use a temporary hosted compiler/toolchain during bootstrap, then replace it with self-hosted MEILIS tools. | **PROPOSED** | Practical candidate; user must approve temporary trust/dependency boundary. |
| **MAD-012** | Choose a monolithic, microkernel, hybrid or Resource Authority Kernel implementation model. | **BLOCKED** | Stage 6.6 and Stage 0 candidate designs are not approval. Compare latency/RAM/security on the defined workload before a user decision. |
| **MAD-013** | Use a Resource Authority Kernel candidate: kernel enforces memory/CPU/IPC/IRQ/device capabilities; services/drivers are placed according to evidence. | **PROPOSED** | Candidate in `MEILIS_KERNEL_DESIGN.md`; not an adopted kernel architecture. |
| **MAD-014** | Investigate and design a MEILIS filesystem format. | **APPROVED** | Direct request as a research/design goal. On-disk format, journaling/COW design, encryption and hardware target remain BLOCKED pending failure model and tests. |
| **MAD-015** | Start with the bounded journal + COW checkpoint filesystem candidate. | **PROPOSED** | One design candidate, not claimed novel or proven. Must compare RAM, write amplification, recovery and flash behavior. |
| **MAD-016** | Research Android APK and old Windows application compatibility. | **APPROVED** | Direct request as research objectives, not a compatibility promise, default Lite feature or boot dependency. |
| **MAD-017** | Define `.meilis` as one typed container with safe data-only workspace handling and signed Package/System kinds. | **PROPOSED** | Requires MAD-007 user approval, signature/key policy and migration review before implementation. |
| **MAD-018** | Select an exact first physical test phone or unlock/flash it. | **BLOCKED** | No approved device or recovery evidence. Any physical action requires separate explicit approval. |
| **MAD-019** | Run the proposed MEL-0 → ARMv7-A QEMU kernel-entry experiment. | **BLOCKED** | Requires approvals in `MEILIS_FIRST_IMPLEMENTATION_PLAN.md`, a toolchain re-inventory and separate authorization. Not run in Stage 0.1. |
| **MAD-020** | Treat Stage 6.5 as complete or infer results from `output/build/`. | **REJECTED** | No Stage 6.5 report, Worklog section or `output/images` files were found; Stage 6.4 remains the latest documented test. |
| **MAD-021** | Claim “comfortable at 512 MiB”, broad phone support, APK/Windows compatibility or verified boot without evidence. | **REJECTED** | No MEILIS kernel/device test exists; Stage 6.4 is a minimal Linux/QEMU run. |
| **MAD-022** | Treat existing macOS Rust/egui prototype or Buildroot Linux image as MEILIS OS foundation. | **REJECTED** | They remain a UI prototype and a research/build experiment, respectively. Neither is the independent product kernel. |

## 3. Approval rules and change control

1. Do not change any `PROPOSED` or `BLOCKED` row to `APPROVED` without the user’s explicit decision.
2. An `EXPERIMENTAL` result must include a dedicated plan, artifact identity, test method, logs, limits and failure result; a proposal is not an experiment.
3. A rejected direction can be reopened only by a new dated decision with rationale.
4. Standards, external compilers and third-party OSes may be used for learning/interoperability; that does not make them an approved product dependency.
5. Existing `WORKLOG.md`, Stage reports and Stage 0 documents remain unchanged except for append-only records; this register is the Stage 0.1 decision snapshot.

## 4. References

- [`MEILIS_ARCHITECTURE_REVIEW.md`](MEILIS_ARCHITECTURE_REVIEW.md)
- [`MEILIS_COMPONENT_BOUNDARIES.md`](MEILIS_COMPONENT_BOUNDARIES.md)
- [`MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md`](MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md)
- [`MEILIS_PROFILE_MODEL.md`](MEILIS_PROFILE_MODEL.md)
- [`MEILIS_FIRST_IMPLEMENTATION_PLAN.md`](MEILIS_FIRST_IMPLEMENTATION_PLAN.md)
