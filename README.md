<p align="center">
  <img src="assets/branding/meilis.png" width="180" height="180" alt="MEILIS OS logo">
</p>

<h1 align="center">MEILIS OS</h1>

**[Русский](README.ru.md) · English** &nbsp; | &nbsp; [Run in QEMU](https://github.com/var7en/MEILIS/blob/meilis-os/docs/RESTORE.md) · [Development branch](https://github.com/var7en/MEILIS/tree/meilis-os) · [Contribute](CONTRIBUTING.md)

MEILIS is an experimental operating system for giving older phones a second life. The first target is an ARMv7 device with 512 MiB of RAM. The goal is a responsive phone you can configure yourself, from a minimal set of apps to a layout with large controls and just the essentials.

![The magnetic workspace in the MEILIS desktop prototype](screenshots/02-desktop.png)

*Desktop prototype · The magnetic workspace lets people arrange the tools they use. The ARMv7 system currently has a simpler interface, shown below.*

## What runs today

| ARMv7 in QEMU | Desktop prototype |
| --- | --- |
| ![Home screen captured from the running ARMv7 guest](screenshots/armv7-qemu.png) | ![Control center in the desktop prototype](screenshots/03-control-center.png) |
| MEILIS kernel, framebuffer, program tests and built-in files | A separate prototype exploring navigation and settings |

The kernel boots directly in QEMU. We tested the serial console, task time limits, page cleanup and display on an emulated Cortex-A15 with 512 MiB. The Builder web interface also builds from source. Native macOS packaging and a clean Docker rebuild still need verification. Linux and Buildroot are a separate research track.

**No phone is qualified for installation yet.** Calls, mobile data, radio drivers, battery management and recovery need testing on each exact device. Do not flash these experiments onto your phone.

## Try it

```sh
git clone --depth 1 --branch meilis-os https://github.com/var7en/MEILIS.git
cd MEILIS
```

Follow the [build and test guide](https://github.com/var7en/MEILIS/blob/meilis-os/docs/RESTORE.md). The console should print `MEILIS VIRTUAL BOOT OK` and a `meilis>` prompt. Build the [Builder](https://github.com/var7en/MEILIS/tree/meilis-os/OS-BUILDER) frontend before use.

## Where we’re going

I first imagined MEILIS when I was 13 or 14. I wanted devices to stay useful for years and adapt to the person using them. I’m sharing the project so others can build on it. — [Savich / var7en](https://github.com/var7en)

- **Legacy first.** Test older hardware before expanding to modern phones and PCs. Builder should explain what works on a particular model before installation.
- **One system, independent choices.** Choose a resource tier, an initial app set and an interface template separately. A simpler layout should never silently change permissions.
- **Local operation.** Keep essential functions usable without a cloud account. Native .meilis packages, compatibility layers and optional AI assistance are development goals.

## Help with a first contribution

Try a clean build, check keyboard accessibility or document a missing driver for an exact device revision. [Open an issue](https://github.com/var7en/MEILIS/issues/new) with your platform, commit, steps and first error. Send focused pull requests against **meilis-os**. Please redact personal paths and credentials.

[Vision](docs/MEILIS_VISION.md) · [Roadmap](https://github.com/var7en/MEILIS/blob/meilis-os/docs/ROADMAP.md) · [Security](SECURITY.md) · [GPL-3.0-only](LICENSE) for original code unless otherwise stated · [Third-party terms](THIRD_PARTY_NOTICES.md)


## Additional project archive

A separate [MEILIS archive repository](https://github.com/var7en/MEILIS-private-archive) is reserved for supplementary development snapshots. **No encrypted snapshot has been published there yet.** If snapshots are added, any encrypted content will require its corresponding recovery key. This repository remains the primary source for open-source development.


## Project founder and voluntary support

MEILIS OS was initiated by [var7en](https://github.com/var7en), the project founder and originator of the idea. Thank you to everyone contributing to its development.

If you believe in the MEILIS OS vision and would like to support its creator and continued development, voluntary donations of any amount are welcome. Donations are not required to use the project and do not promise any special privileges.

- **Bitcoin (BTC, Bitcoin network):** `bc1qx4rfje6pvxvcyhhp5ycg2f7nnrecrer0hqvq6a`
- **Toncoin (TON, TON network):** `UQC1uN5tZDq_EFY_u9kGcOSTF8LJI_vHcVleB2ygqCjK8xHp`

Please verify the address and network before sending. A GitHub star, feedback, or a code contribution is also valuable support. Thank you for believing in the idea!
