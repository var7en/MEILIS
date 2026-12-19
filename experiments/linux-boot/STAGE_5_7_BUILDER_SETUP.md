# MEILIS Stage 5.7 — Unprivileged builder setup

Date: 2026-11-30. This stage prepared a non-root identity for the new Buildroot workspace. No Buildroot build, `make` target, compilation, or QEMU run was performed.

## 1. UID/GID selection

The existing ARM64 tools image had no configured runtime user (`Config.User` was empty), so its default identity was root. A read-only probe of `/etc/passwd` and `/etc/group` found UID 1000 and GID 1000 free; the only pre-existing non-root ID was 65534. The image already contained `groupadd` and `useradd`; no packages were installed.

Created `builder` with **UID:GID 1000:1000** inside the persistent container’s writable layer. No user or group was created on macOS, and the base image was not modified.

## 2. Workspace ownership and permissions

Recursively assigned `builder:builder` ownership only within these six paths in the main volume:

- `/work/buildroot`
- `/work/buildroot-external`
- `/work/output`
- `/work/dl`
- `/work/logs`
- `/work/config`

The `/work` mountpoint remains `root:root`. The six workspace roots are mode `755`; existing file modes were preserved. Key checks showed the MEILIS init script at `755` and `.config` at `644`. A post-setup scan found no non-builder-owned entries below `/work` (excluding the root mountpoint).

## 3. Builder tests

Tests were run as `builder` and passed:

- UID/GID were non-root and resolved to `builder`.
- Read access to Buildroot, external package files, `.config`, and the Linux source archive.
- `.config` SHA-256: `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505`.
- Write/read/delete of test files in `output` and `logs`.
- Create, read, and delete a symbolic link.
- `make --version`: GNU Make 4.4.1.
- `gcc --version`: Debian GCC 14.2.0-19.
- `python3 --version`: Python 3.13.5.
- `tar --version`: GNU tar 1.35.
- `xz --version`: XZ Utils 5.8.1.

Only the requested `make --version` query ran; no `make` target was invoked. All test files and links were removed.

Configuration checks passed: ARMv7, Cortex-A9, EABIhf, Linux 6.18.7, `arm/vexpress-v2p-ca9` DTB, gzip CPIO initramfs, and the MEILIS test package are present. The config was read-only and unchanged.

## 4. Security and container state

Prepared container: `meilis-buildroot-builder-2026.08.2`, ID `ec0370bf381c9e89187725fd2d072b84bae14f9440bbc15f5dbfd5e74a59bec5`.

- Configured runtime user: `1000:1000`; `builder` exists in this container.
- `Privileged=false`.
- Mounts: only the `meilis-linux-boot-2026.08.2` local volume at `/work`; no host bind mounts and no Docker socket.
- The old `experiments/linux-boot/` workspace was not mounted in this container.
- The workspace mount is ext4.
- The container uses Docker’s default bridge network, has no published ports, and performed no downloads.
- After testing, the prepared container was **stopped but retained** so its `builder` account persists for a later, separately approved stage.
- No Docker Desktop limits/settings changed. No other volume was modified.

## 5. Space

Mac free space was **51.57 GiB** before setup and **51.52 GiB** at the final check. The 35 GiB reserve remains intact. Workspace usage is about **392,384 KiB** by `du` (Docker reports 331.7 MB for the volume), well below the 16 GiB budget.

## 6. Mode analysis

| Mode | Assessment |
|---|---|
| Root in the container | Simpler, but grants more privilege inside the writable volume and leaves root-owned build products. Buildroot’s manual recommends building as a normal user. |
| Non-root `builder` | Selected. Matches the Buildroot recommendation, limits the build process to its volume-owned files, and uses normal Linux UID/GID semantics on ext4. The workspace ownership now matches the user. |

This container is configured to start as numeric UID/GID `1000:1000`, and its container layer contains the `builder` passwd/group records. Its stopped state preserves that setup. The project still requires your approval before any build command is run.

## 7. Errors and changes

- The first UID/GID probe had a quoting error; it was read-only and made no changes. The corrected probe selected the free UID/GID 1000:1000.
- No permission, read/write, symlink, tool-version, or config-check failures occurred.
- Changed: ownership under the six approved workspace paths; created the `builder` account in the prepared container layer; created and stopped the named builder container; added this report.
- Unchanged: old workspace contents, old partial `linux-headers`, other Docker volumes, Docker limits/settings, and Buildroot configuration.

**No `make` build, Buildroot build, compilation, downloads, or QEMU run occurred. Stopping here for confirmation.**
