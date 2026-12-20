# MEILIS Kernel — memory budgets and performance criteria

**Status:** quantitative envelope is a testable hypothesis; no MEILIS kernel/driver/UI metrics exist.

## 1. Evidence versus planning

| Source / configuration | Result | What it establishes |
|---|---|---|
| Stage 5.9 Buildroot 2026.08.2, ARMv7 Cortex-A9/EABIhf | Full Linux build succeeded; `zImage` 6,202,776 B; no QEMU boot in that stage. | Build provenance for Linux experiment only. Does not size a custom Rust kernel. |
| Stage 6.2 Linux 6.18.7, QEMU VExpress A9, 512 MiB | Boot, devtmpfs, BusyBox services, MEILIS marker and login prompt succeeded. | One Linux/initramfs/QEMU combination works. |
| Stage 6.3 | Three short QEMU runs passed; bundle 7.600 MiB; kernel boot line `483632K/524288K available` before userspace. | Repeatable smoke evidence and artifact sizes. Not runtime `MemAvailable`, phone RAM, or timing on Cortex-A9 silicon. |
| Stage 6.4 | Two correct guest snapshots: QEMU-assigned 512 MiB; `MemTotal=505,016 KiB` (493.18 MiB); after 30s idle `MemAvailable=483,996–484,032 KiB` (472.65–472.69 MiB); `MemFree=476.57–476.61 MiB`; slab 6.17–6.22 MiB; CMA 16 MiB total/15.75 MiB free. | Baseline for that minimal Linux guest after services and root serial shell. No graphics, MEILIS Kernel, hardware drivers, memory pressure or physical phone. |
| Stage 6.5 | **No Stage 6.5 report found** in the project; `WORKLOG.md` ends at Stage 6.4; `output/images/` returned no image entries. | Do not infer a 6.5 kernel/boot result from Buildroot `output/build/` contents. |

On Linux, `MemAvailable` is not additive with `MemFree`; `Slab` includes `SReclaimable` and `SUnreclaim`; `CmaFree` is a pool, not additional RAM; `Cached`, `Shmem`, `Buffers` can overlap; summed RSS double-counts shared pages; `Vmalloc` is virtual address space. These accounting caveats describe the old Linux measurement only. MEILIS Kernel must publish its own allocator/page statistics with explicit disjoint categories.

## 2. Provisional RAM envelopes

Units are MiB (2²⁰ bytes). **Every entry below is a hypothesis / proposed maximum planning allocation**, not a measured result or approved minimum. The rows are mutually exclusive budget buckets for planning; actual allocators, shared buffers, firmware reservations and page ownership may not align exactly and must be reconciled in prototypes.

| Bucket | 512 MiB Legacy Lite | 768 MiB Legacy Standard test | 1 GiB Standard test | Meaning |
|---|---:|---:|---:|---|
| Firmware/bootloader/device carve-outs (unavailable to OS) | 64 | 64 | 96 | Conservative placeholder; actual value must come from exact boot map and may make a device fail the profile. |
| Kernel core: code/data, page tables, scheduler, IPC metadata | 16 | 20 | 24 | Resident privileged mechanisms and metadata. |
| In-kernel essential drivers | 8 | 12 | 16 | Architecture/timer/IRQ/boot-console and explicitly approved low-level driver footprint. |
| User-space driver services | 32 | 40 | 56 | All driver processes and driver-owned buffers. |
| Core/system services | 32 | 40 | 56 | Bootstrap, device manager, security broker, logging, service lifecycle and minimal runtime. |
| Graphics/input working set | 40 | 48 | 64 | Scanout/compositor buffers, input processing, fonts and effects. Software fallback must fit. |
| Foreground application working set | 96 | 160 | 280 | Aggregate interactive app memory, not a promise for any particular app. |
| Reclaimable cache and IPC/shared-buffer budget | 48 | 80 | 128 | Tunable, reclaimable working cache and in-flight shared buffers. |
| Emergency/safety reserve | 96 | 96 | 128 | Kernel/recovery headroom, interrupt/driver bursts, OOM avoidance and short peaks; never marketed as app memory. |
| Unallocated/elastic headroom | 80 | 208 | 176 | Uncommitted margin for measurement error, platform variation and workload-specific redistribution. |
| **Total assigned/nominal RAM** | **512** | **768** | **1,024** | Arithmetic budget, not device usability result. |

At 512 MiB these proposed maxima are intentionally restrictive: no always-on AI model, no mandatory Android runtime, no heavy multitasking, and no assumption of hardware GPU acceleration. If the measured firmware carve-out exceeds its row, reduce optional working sets or reject that device/profile; do not silently consume the safety reserve.

The Stage 6.4 `MemAvailable≈472.67 MiB` is **not** a direct comparison to the MEILIS buckets. It belongs to Linux 6.18.7 with its kernel, CMA, initramfs, services and shell, and excludes neither the new kernel’s allocations nor phone firmware carve-outs in the same way.

### Budget gate

Before any “512-MiB comfortable” claim, test:

1. Exact profile reports usable RAM and reserved ranges from boot handoff.
2. Kernel + mandatory services + driver services + graphics fit their envelopes under cold boot and steady state.
3. At least the 96-MiB emergency reserve is retained in the 512-MiB envelope and remains available to recovery/essential work.
4. Foreground canvas + one representative app stays within target, with no unbounded swap-like thrash, driver reset loop or loss of input.
5. Under memory pressure, optional services are reduced first; user data remains consistent and the console/recovery path works.
6. Repeat on actual 512-MiB physical hardware; QEMU `-m 512M` cannot validate board carve-outs, DRAM bandwidth or thermal throttling.

## 3. Performance acceptance metrics

Draft acceptance targets below are **hypotheses for review**, not achieved results. Report hardware-specific absolute values and p50/p95/p99, not a single best run.

| Metric | Proposed initial target | Measurement method / constraint |
|---|---|---|
| Cold boot handoff → usable local console | ≤2 s for kernel+bootstrap on reference QEMU; ≤5 s to first interactive Experience frame on selected physical device. | Timestamp bootloader handoff, kernel entry, core-ready, services-ready, first frame separately. QEMU timing is regression data only. |
| Core mandatory RAM | Stay within the RAM envelopes above at idle and boot peak. | Kernel-owned page counters + process/service working sets; publish reserved, pinned, reclaimable, shared, free and peak categories separately. |
| Service startup | Each required service has a declared start budget; all boot-critical services ready before Experience, without waiting on network/Mind. | Per-service monotonic timestamps, dependency graph, cold/warm runs; report failures/restarts. |
| Scheduler wake-to-run | p99 ≤5 ms for interactive tasks under a defined 1-vCPU CPU/memory load. | Instrument enqueue→first-run; measure physical Cortex-A9/A7 and QEMU separately. This is not a hard real-time guarantee. |
| IPC control message | p99 ≤50 μs for same-core small call/reply as a research target; large transfers use shared pages and batch operations. | Cycle/monotonic counter microbench; payload sizes, cache state, scheduling priority, CPU frequency and build recorded. Target needs calibration on hardware. |
| Touch event → visible frame | p95 ≤50 ms, p99 ≤100 ms at the chosen Lite display mode. | Device input timestamp to KMS/scanout presentation; ideally photodiode/video analysis. QEMU has no real panel/touch. |
| Idle energy | No universal mW target before selecting board and battery. | Measure current/power at battery rail with display/network states fixed; report wakeups, residency and battery state. QEMU cannot measure phone power. |
| Suspend/resume | ≤2 s from wake trigger to responsive input on a qualified board; zero lost user data. | Physical device only; include repeated suspend, wake sources, storage and battery health. |
| Memory-pressure stability | No kernel panic; essential input/recovery survives; optional app/driver failure is isolated and reported. | Deterministic allocation pressure, service crash, OOM/kill policy and recovery; repeat 512/768/1024 MiB. |
| Reliability | 24-hour QEMU stress/soak with no kernel panic or corrupted test data, then staged multi-hour physical soak before device qualification. | QEMU catches logic regressions only; the physical result is independently recorded. |

## 4. Test profiles

| Profile | Primary purpose | Required observations |
|---|---|---|
| **ARMv7-A / 512 MiB** | Minimum Legacy Lite functional and memory-pressure gate; initially Cortex-A9 `vexpress-a9` QEMU, later a user-approved exact phone. | Boot stages, memory map/reservations, peak kernel/service/driver/graphics/app RAM, IPC/scheduler, console/display/touch, recovery and power on physical device. |
| **ARMv7-A / 768 MiB** | Intermediate resource/feature scaling, e.g. possible older 768-MiB handset class. | Same workload/metrics; no linear extrapolation from 512 MiB. |
| **ARMv7-A / 1 GiB** | Bring-up workload headroom and second resource class. | Same; a 1-GiB S III candidate cannot qualify 512-MiB Lite. |
| **ARM64** | Separate AArch64 port, page-table/boot/interrupt and feature validation. | QEMU `virt` functional path plus one named board only after profile/recovery review. Not a substitute for ARMv7. |
| **x86-64** | UEFI/PC boot, APIC/timer/PCI and portability validation. | UEFI handoff, firmware memory map, PCI, storage, display/input and suspend behavior on a named machine. Not a Legacy First minimum. |

## 5. Benchmarks and instrumentation policy

- Functional QEMU tests may assert outputs and invariants; do not present TCG host time as silicon latency, energy, thermal behavior or memory bandwidth.
- Use a monotonic counter with known frequency/uncertainty; record host/emulator version and scheduling/polling method.
- Keep performance builds distinct from debug/instrumented builds; publish both instrumentation overhead and stripped results.
- Every memory report defines what is resident, pinned, shared, reclaimable, reserved and excluded; avoid summing overlapping metrics.
- Fix workload, profile, CPU frequency/governor, display mode, thermal state, storage, network and repetition count before comparing architecture variants.

## 6. References

- Local evidence: [`STAGE_5_9_FIRST_BUILD.md`](../../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md).
- [Linux kernel memory management docs](https://docs.kernel.org/mm/index.html), [cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html) — accounting/reference concepts, not MEILIS Kernel implementation.
- [Linux scheduler design](https://docs.kernel.org/scheduler/sched-design-CFS.html) and [seL4 benchmarking documentation](https://docs.sel4.systems/projects/sel4bench/).
- [QEMU TCG instruction counting](https://www.qemu.org/docs/master/devel/tcg-icount.html): not cycle-accurate physical performance.
- [MEILIS Lite baseline report](../MEILIS_LITE_ARCHITECTURE.md) is superseded as a Linux-default recommendation by Stage 6.6; its Stage 6.4 measurements remain historical facts.
