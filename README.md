# MEILIS OS

[Build and run the ARMv7 console](docs/RESTORE.md) · [Builder](OS-BUILDER/) · [Contribution guide](CONTRIBUTING.md)

![MEILIS desktop prototype](screenshots/02-desktop.png)

Start with a clean checkout. Help wanted with macOS Builder packaging, keyboard accessibility and reproducing the Docker research environment. Include your commit, host, tool versions and the first failing step in an issue.

**An independent, open-source operating-system project. Legacy devices first.**

[Русская версия](README.ru.md) · [Vision](docs/MEILIS_VISION.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

MEILIS began as a personal idea in my early teens: computers and mobile devices should belong to their users, remain useful for longer, and adapt to people instead of forcing people to adapt to them. The goal is to develop an independent platform and a community capable of carrying that idea forward.

### What we are building

- Our own operating-system platform, including its own kernel and foundational system components. Linux/Buildroot experiments are research references, not the intended MEILIS kernel.
- **LEGACY FIRST:** start with constrained ARMv7 hardware, including the 512 MiB target class; expand to modern phones and computers after proving the foundation.
- **MEILIS Builder:** an environment to select compatible system components, configure an installation, identify exact hardware profiles and explain unsupported features before deployment.
- An adaptable magnetic workspace and three independent profile axes: resource tier (Lite/Standard/Advanced), initial installation preset (Minimal/Standard/Personal), and persona template (Simple/Kids/Creator/Developer).
- Local-first operation, user-controlled applications, explicit permissions, protected essential system components, and verifiable recovery.
- An ecosystem of native applications, developer tools and the planned `.meilis` format, with separately researched compatibility layers. Optional Mind/AI and AI delegation must never be requirements for the operating system.

### Status — experimental development

MEILIS is not a ready-to-flash Android or iOS replacement. No universal phone support or production security is claimed. Historical ARMv7 Linux/QEMU experiments, native experiments and prototype interfaces must be read according to their respective evidence; emulator results are not hardware certification. Refer to the project status and build instructions included with this repository. Experimental builds, if released, are clearly identified as such.

### Get involved

Help with reproducible engineering, documentation, hardware research, accessible UI, low-resource performance and security reviews. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues as described in [SECURITY.md](SECURITY.md).

Founder: **Savich / [var7en](https://github.com/var7en)**.

Consult the repository license and third-party notices for the applicable terms. A component's availability in this repository does not change the license of third-party code.


[Start here / С чего начать](docs/BUILD_AND_RUN.md) · [Roadmap](docs/ROADMAP.md) · [Status](docs/STATUS.md)

GPL-3.0-only for original project code except where specified otherwise. See [third-party notices](THIRD_PARTY_NOTICES.md).

[Original project notes](PROJECT_README.md)
