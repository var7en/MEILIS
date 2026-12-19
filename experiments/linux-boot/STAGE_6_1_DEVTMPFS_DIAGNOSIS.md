# MEILIS Stage 6.1 — devtmpfs diagnosis

Date: 2026-12-01. Read-only diagnosis of the Stage 6.0 boot. No source, configuration, image, Docker setting, or device was changed. No Buildroot rebuild or QEMU rerun was performed.

## Finding

**Primary cause confirmed:** this is an initramfs boot, and Linux documents that `CONFIG_DEVTMPFS_MOUNT` does **not** automount devtmpfs for initramfs-based boots. The kernel expects an initramfs init program to mount devtmpfs manually. The current QEMU command starts BusyBox directly with `rdinit=/sbin/init`; the current inittab/rcS does not mount devtmpfs. Consequently, userspace starts with the limited `/dev` entries in the CPIO archive and lacks `/dev/null` and `/dev/ttyAMA0`.

The exact behavior is supported by three source facts:

1. `/work/output/build/linux-6.18.7/drivers/base/Kconfig:50–60` says `CONFIG_DEVTMPFS_MOUNT` automounts after the kernel mounts the root filesystem, then explicitly states: “This option does not affect initramfs based booting” and that devtmpfs must be mounted manually.
2. `/work/output/build/linux-6.18.7/init/do_mounts.c:464–495` calls `devtmpfs_mount()` from `prepare_namespace()` after `mount_root()`.
3. `/work/output/build/linux-6.18.7/init/main.c:1600–1610` shows that when the requested `rdinit` exists, the kernel keeps that ramdisk init and skips `prepare_namespace()`. Stage 6.0 used `rdinit=/sbin/init`, which exists in the initramfs.

Thus `CONFIG_DEVTMPFS=y` and `CONFIG_DEVTMPFS_MOUNT=y` are present, and the kernel reports `devtmpfs: initialized`, but the automatic mount path is bypassed by the valid early initramfs `rdinit`.

## Evidence from the built system

- Buildroot config selects `BR2_ROOTFS_DEVICE_CREATION_DYNAMIC_DEVTMPFS=y`; kernel config has `CONFIG_DEVTMPFS=y` and `CONFIG_DEVTMPFS_MOUNT=y`.
- CPIO contents under `dev/` include `dev/console`, `dev/fd`, `dev/log`, `dev/pts`, `dev/shm` and standard fd symlinks, but **not** `dev/null` or `dev/ttyAMA0`.
- Buildroot uses `BR2_ROOTFS_DEVICE_TABLE="system/device_table.txt"`. `BR2_ROOTFS_STATIC_DEVICE_TABLE` is inactive because static device creation is not selected. The separate `system/device_table_dev.txt` lists `/dev/null` and tty devices, but is not the selected static device table.
- BusyBox `CONFIG_MOUNT=y`; target `/bin/mount` is a symlink to BusyBox. The inittab starts proc/remount/mkdir/mount-all actions and then `/etc/init.d/rcS`; neither it, `rcS`, nor the current `S99meilis-test` explicitly mounts devtmpfs.
- The VExpress A9 DTB’s `chosen/stdout-path` points to `serial0`, a PL011. Kernel config enables PL011 and its console; the kernel registered `ttyAMA0` and printed to it. Buildroot getty is also configured for `ttyAMA0`. **A board/CPU/console-name mismatch is therefore not indicated.**
- The Stage 6.0 serial log records `Unpacking initramfs`, `Freeing initrd memory`, and `Run /sbin/init as init process`, followed by normal BusyBox service startup and the MEILIS marker.
- The same log records four `can't open /dev/null` messages and eleven `can't open /dev/ttyAMA0` messages. The test binary ran and printed `MEILIS_LINUX_BOOT_OK`; the expected login prompt was not observed.

## Stage 6.0 outcome

- QEMU 11.1.3 supports `vexpress-a9` and `cortex-a9`; it was run with 512 MiB and the verified `zImage`, VExpress A9 DTB, and gzip CPIO.
- Kernel, initramfs, BusyBox init, and the MEILIS userspace smoke test **worked through the success marker**.
- The serial getty did **not** work because its `/dev/ttyAMA0` node was unavailable. The missing `/dev/null` also shows incomplete userspace `/dev` initialization.
- The QEMU serial log uses a file backend, so it does not provide keyboard input. That limits interactive-console testing, but it does not explain the explicit `can't open /dev/ttyAMA0` errors.
- QEMU remained alive after the marker. It was intentionally sent SIGINT after the marker and a 10-second serial-output grace period; QEMU returned exit code 0. This was not a guest self-shutdown and is not treated as a boot failure by itself.

Serial log: [`logs/stage-6-0-qemu-serial.log`](logs/stage-6-0-qemu-serial.log)  
Run/command/exit record: [`logs/stage-6-0-qemu-run.log`](logs/stage-6-0-qemu-run.log)  
QEMU stderr: [`logs/stage-6-0-qemu-stderr.log`](logs/stage-6-0-qemu-stderr.log)

Other nonfatal emulated-board messages include the GIC CPU-mask warning, device-link/deferred-probe notices, and the VExpress USB controller setup failure. The system continued to init and the MEILIS marker.

## Proposed correction — not applied

The least invasive proposed approach is an early initramfs wrapper, so devtmpfs is mounted **before** BusyBox init:

1. Add executable `buildroot-external/board/vexpress-a9/rootfs-overlay/init`.
2. Have it run `mount -t devtmpfs devtmpfs /dev`, verify `/dev/null` and `/dev/ttyAMA0`, then `exec /sbin/init`. On failure it should emit a distinct failure marker and not emit the normal MEILIS success marker.
3. Change the QEMU runner’s kernel command line from `rdinit=/sbin/init` to `rdinit=/init`; retain `console=ttyAMA0,115200`.
4. Rebuild the rootfs/kernel image as required by the approved workflow, then repeat QEMU with an interactive/recorded serial backend and verify: devtmpfs mount, `/dev/null`, `/dev/ttyAMA0`, `S99meilis-test`, success marker, and login prompt.

The existing config already enables dynamic devtmpfs and the kernel options. **No `.config` change is currently proposed.** A static-device-table alternative is possible but is less suitable than mounting devtmpfs for this dynamic setup.

Risks: the wrapper must be included at the initramfs root as executable `/init`, and its mount must succeed before BusyBox init. The existing `/dev/console` entry is present, so early serial output remains available. Rollback would remove the new overlay wrapper and restore the runner’s prior `rdinit` argument; preserve the Stage 5.9/6.0 artifacts and logs.

## Changes and next step

- Created this diagnostic report and appended a Stage 6.1 entry to `WORKLOG.md`.
- No Buildroot config, source, overlay, init script, DTB, image, or Docker setting was modified.
- No make, build, download, or QEMU command was run in Stage 6.1.
- No Real Dreams files were accessed or changed.

**Assessment:** partial success. The Linux initramfs and MEILIS test marker passed; the expected serial userspace device nodes/getty did not. The cause is confirmed from the kernel’s initramfs/devtmpfs control flow. Wait for separate approval before implementing the proposed correction or retesting.
