# MEILIS Graphics — own graphics subsystem design

**Status:** design proposal; no compositor, rasterizer, display API or GPU driver selected.

## 1. Layers

```mermaid
flowchart TB
  APP[MEILIS apps and widgets]
  EXP[MEILIS Experience: magnetic canvas / windows / accessibility]
  COMP[MEILIS compositor and scene manager]
  R2D[MEILIS software 2D rasterizer]
  GPU[Optional MEILIS GPU API and verified device backend]
  DISP[MEILIS display service: modes / buffers / present]
  INPUT[MEILIS input service: touch / keys / pointer]
  K[Kernel: scheduling, memory handles, IRQ and DMA authority]
  HW[Panel, display controller, GPU, touch controller]
  APP --> EXP --> COMP
  COMP --> R2D
  COMP --> GPU
  R2D --> DISP
  GPU --> DISP
  INPUT --> EXP
  DISP <--> K
  INPUT <--> K
  GPU <--> K
  K <--> HW
```

The interface between Experience and the display/input services is a MEILIS-owned contract. A target adapter translates it to the actual SoC panel, framebuffer, display engine, touch controller and optional GPU. No Linux DRM/KMS or Wayland dependency is required in the product; their documentation may inform comparisons only.

## 2. Baseline for weak devices

- First usable GUI target is a single low-resolution-capable Experience session with a **MEILIS-owned software 2D renderer** and event-driven input.
- Magnetic canvas operations (drag, snap, resize, hide/restore) must work without 3D GPU, network or Mind.
- Renderer supports bounded damage regions, low-cost compositing, clipping, text/glyph caching limits and reduced animation.
- A console/recovery view is available if display service is absent or crashes.
- Optional GPU API/backends are device-profile extensions; failed GPU initialization falls back to software, never blocks boot.
- Display mode, pixel format and number of buffers are chosen from verified profile and memory budget, not an assumption that all screens are 480×854 or 720×1280.

### Buffer arithmetic (payload-only estimate)

One 32-bit full-frame buffer:

- 480×854×4 = 1,639,680 bytes ≈1.56 MiB;
- 720×1280×4 = 3,686,400 bytes ≈3.52 MiB;
- triple buffering multiplies those payload values by three.

This excludes stride alignment, intermediate surfaces, cursor, texture/glyph cache, kernel/device reservations and copies. It is not a measured MEILIS renderer footprint.

## 3. Hardware driver boundaries

The GPU does not necessarily drive the panel. A target may need separate display-engine, bridge, panel, touch, DMA and clock/PMIC adapters. Mali-400 is a weak Utgard-era GPU; open Mesa Lima knowledge is a research comparator, not a MEILIS driver. Proprietary firmware and display-controller documentation may remain blockers. A Mali family name does not prove a specific board’s full scanout path.

Driver discovery reports distinct states: display controller found; mode list read; scanout buffer allocated; safe frame presented; touch events verified; suspend/resume verified; sustained graphics tested. The Stage 6.2/6.3 VExpress QEMU CLCD failure means the current Linux boot result does not validate any display path.

## 4. User experience requirements

- Touch-to-visible-frame target and dropped-frame measurement are specified in [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md).
- Accessibility: keyboard navigation, focus order, scalable text, high contrast, reduced motion and semantic labels are system capabilities, not optional GPU features.
- Canvas layout data remains independent of display mode, architecture and rendering API; `.meilis` file semantics await the package/workspace decision.
- Multiple app windows can be staged later; initially the canvas may be one scene in one Experience session, but apps must not bypass the system permission/display contract.
- Screen transitions, low-memory degradation and GPU/driver failure have testable fallback states.

## 5. Graphics backend alternatives

| Backend direction | Benefits | Costs / uncertainty |
|---|---|---|
| Own software 2D first | Runs without GPU; predictable behavior and direct control over Lite memory/quality. | Requires rasterizer, font/text, compositing, color, input and accessibility engineering. |
| Direct framebuffer/present service | Low abstraction overhead for one shell. | Hardware-specific timing/modes; poor multi-client isolation if app-facing. |
| MEILIS compositor with client protocol | Supports windows/apps, isolation, animation, session policy. | More IPC, memory buffers, scheduling and crash-recovery work. |
| Optional GPU API/backend | More effects and throughput on supported hardware. | Requires real per-device GPU/display/firmware, formats, DMA and memory testing; never a baseline prerequisite. |

These are MEILIS-owned design options; no third-party renderer is selected as implementation foundation.

## 6. Development sequence

1. Define display/input contracts and deterministic software image format.
2. Build specification-only reference vectors and software rendering test cases after separate implementation approval.
3. Validate software canvas on virtual framebuffers/recorded inputs; virtual timing is functional evidence only.
4. Pick one signed hardware profile, bring up console and simple scanout, then touch.
5. Add compositor clients/accessibility; measure memory and input-to-frame latency at each tier.
6. Only after a stable baseline, prototype one optional GPU driver and compare battery/thermal behavior on physical hardware.

## 7. References

- [Devicetree display/device nodes](https://devicetree-specification.readthedocs.io/en/stable/devicenodes.html)
- [Linux DRM/KMS](https://docs.kernel.org/gpu/drm-kms.html), [Weston software/DRM backend](https://wayland.pages.freedesktop.org/weston/toc/running-weston.html): comparative interfaces only
- [Mesa Lima](https://docs.mesa3d.org/drivers/lima.html) and [Panfrost](https://docs.mesa3d.org/drivers/panfrost.html): GPU support scope, not MEILIS support
- [LVGL DRM backend](https://lvgl.io/docs/open/integration/embedded_linux/drivers/drm): reference feature/performance trade-offs
- [`ARCHITECTURE/MEILIS_LITE_GRAPHICS.md`](../ARCHITECTURE/MEILIS_LITE_GRAPHICS.md), [`FOUNDATION_RESEARCH.md` §4.5 and §11.1](../FOUNDATION_RESEARCH.md)
