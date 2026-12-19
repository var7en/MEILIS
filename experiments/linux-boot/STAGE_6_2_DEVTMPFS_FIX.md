# MEILIS Stage 6.2 — devtmpfs fix and boot verification

Date: 2026-12-01  
Result: **BUILD SUCCESS (rootfs-only incremental build)**; **QEMU BOOT SUCCESS**.

## Root cause and inspected implementation

Stage 6.1 correctly identified that `CONFIG_DEVTMPFS_MOUNT` does not automount devtmpfs for initramfs boots, but the Stage 6.2 source inspection found an important existing Buildroot behavior: Buildroot 2026.08.2's `fs/cpio/cpio.mk` adds a pre-init `/init` script to dynamic-devtmpfs CPIO images. That stock script (`fs/cpio/init`) runs `/bin/mount -t devtmpfs devtmpfs /dev`, then redirects standard descriptors to `/dev/console` and executes `/sbin/init`.

Stage 6.0 passed `rdinit=/sbin/init`, which directly started BusyBox and bypassed Buildroot's `/init` pre-init script. In addition, the stock script does not check the mount command's result, so a failed mount would not stop it from continuing. The resulting CPIO had `/dev/console` but lacked `/dev/null` and `/dev/ttyAMA0`.

## Changes made

1. Added executable `buildroot-external/board/vexpress-a9/rootfs-overlay/init`. It replaces Buildroot's generated pre-init at the archive root and:
   - ensures `/dev` exists;
   - mounts devtmpfs before starting BusyBox;
   - fails explicitly with `MEILIS_DEVTMPFS_FAIL` and exits if the mount or a required device check fails;
   - verifies `/dev/null` is a character device and can be opened for reading and writing;
   - verifies `/dev/console` is a character device and can be opened, then attaches standard input/output/error to it;
   - verifies `/dev/ttyAMA0` is a character device and can be opened;
   - emits `MEILIS_DEVTMPFS_MOUNT_OK` and `MEILIS_DEV_NODES_OK` only after those checks pass, then `exec`s `/sbin/init`.
2. Updated `scripts/run-qemu-vexpress-a9.sh` to use `rdinit=/init`. Its post-run checks now require the device markers, the MEILIS success marker and a `login:` prompt, and reject the previous `/dev/null` or `/dev/ttyAMA0` open errors.
3. No `.config`, kernel config, kernel source, DTB, BusyBox config, package source, Docker setting or macOS setting was changed.

The wrapper uses the configured BusyBox `mount` applet (`CONFIG_MOUNT=y`, `/bin/mount -> busybox`), BusyBox `ash` (`CONFIG_SH_IS_ASH=y`), shell/test support (`CONFIG_TEST=y`) and shell `printf`. No new package, dependency, download or device-table change was needed.

## Build

Command run inside the existing builder container:

```sh
make -C /work/buildroot \
  O=/work/output \
  BR2_EXTERNAL=/work/buildroot-external \
  BR2_DL_DIR=/work/dl \
  rootfs-cpio
```

`MAKE_EXIT_CODE=0` (14:57:11–14:57:15 UTC). This was a **rootfs CPIO regeneration only**, not a full Buildroot, toolchain or kernel rebuild. Buildroot re-finalized the target tree, copied the overlay, and generated `rootfs.cpio` and `rootfs.cpio.gz`. The `.config` SHA-256 remained `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505` before and after. `zImage` and DTB hashes are unchanged from Stage 5.9/6.0.

The new gzip archive passed `gzip -t`; its CPIO listing has executable `/init` (mode 0755), `dev/console`, `/sbin/init`, and the MEILIS init script/program. As expected with dynamic devtmpfs, `/dev/null` and `/dev/ttyAMA0` are created after the runtime mount rather than stored in the CPIO archive.

Build log: [`logs/stage-6-2-rootfs-cpio-build.log`](logs/stage-6-2-rootfs-cpio-build.log)  
Build status: [`logs/stage-6-2-rootfs-cpio-build.status`](logs/stage-6-2-rootfs-cpio-build.status)

## QEMU test

QEMU 11.1.3 ran once on the same host-side emulator and hardware model as Stage 6.0:

- Machine `vexpress-a9`; CPU `cortex-a9`; one CPU; 512 MiB.
- Linux 6.18.7 ARMv7 `zImage` and `vexpress-v2p-ca9.dtb`.
- New gzip CPIO from `stage-6-2/qemu-input/rootfs.cpio.gz`.
- Kernel command line: `console=ttyAMA0,115200 rdinit=/init`.
- Serial output captured to a dedicated file backend; QEMU was manually sent SIGINT after all markers, the login prompt and a 3-second observation grace period.

Command used:

```sh
/opt/homebrew/bin/qemu-system-arm \
  -M vexpress-a9 -cpu cortex-a9 -smp 1 -m 512M \
  -display none \
  -serial "file:$PWD/experiments/linux-boot/logs/stage-6-2-qemu-serial.log" \
  -monitor none -no-reboot \
  -kernel "$PWD/experiments/linux-boot/stage-6-2/qemu-input/zImage" \
  -dtb "$PWD/experiments/linux-boot/stage-6-2/qemu-input/vexpress-v2p-ca9.dtb" \
  -initrd "$PWD/experiments/linux-boot/stage-6-2/qemu-input/rootfs.cpio.gz" \
  -append "console=ttyAMA0,115200 rdinit=/init"
```

Observed in order:

1. Kernel booted and reported `Unpacking initramfs...`.
2. Kernel executed **`Run /init as init process`**.
3. Pre-init mounted devtmpfs, successfully exercised `/dev/null`, opened `/dev/console` and `/dev/ttyAMA0`, and emitted both device markers.
4. BusyBox init proceeded; syslogd, klogd, sysctl, network and crond startup messages appeared.
5. MEILIS test emitted **`MEILIS_LINUX_BOOT_OK`** once.
6. BusyBox getty printed **`buildroot login:`**. The prompt was observed; no credentials were entered.
7. QEMU was intentionally stopped with SIGINT after the prompt and grace period; QEMU exit code was **0**. This is not a guest self-shutdown.

| Check | Result |
|---|---|
| Kernel and initramfs boot | PASS |
| devtmpfs mount | PASS — `MEILIS_DEVTMPFS_MOUNT_OK` once |
| `/dev/null` exists and opens for read/write | PASS — verified before init; no open errors |
| `/dev/console` exists and opens | PASS — standard descriptors attached to it |
| `/dev/ttyAMA0` exists and opens | PASS — verified before init; getty started |
| Previous `/dev/null` / `/dev/ttyAMA0` open errors | **0** |
| BusyBox init and service startup | PASS |
| `MEILIS_LINUX_BOOT_OK` | PASS — once |
| Serial login prompt | PASS — `buildroot login:` observed |

Serial log: [`logs/stage-6-2-qemu-serial.log`](logs/stage-6-2-qemu-serial.log) (215 lines, SHA-256 `bbdb6f7fdb48282837e7291e544003e8121829d6b8b7b10c8adbd9383b6f1ce7`)  
QEMU run record: [`logs/stage-6-2-qemu-run.log`](logs/stage-6-2-qemu-run.log)  
QEMU stderr: [`logs/stage-6-2-qemu-stderr.log`](logs/stage-6-2-qemu-stderr.log)

### Remaining nonfatal emulator/kernel messages

The serial log still contains two `GIC CPU mask not found - kernel will fail to boot.` messages, two device-link/deferred-probe failures, a VExpress USB-controller scratch-test failure, and a CLCD initialization failure for one emulated display node. Despite these unrelated warnings, the kernel continued to init, all device checks passed, the MEILIS marker appeared and getty displayed its prompt. No `/dev` open errors or initramfs mount failure marker appeared.

## Artifact hashes

| New Stage 6.2 input | SHA-256 |
|---|---|
| `stage-6-2/qemu-input/rootfs.cpio.gz` (1,751,654 bytes) | `4af2669498ed110ea23593b6fb122b3195d11411808e142ce1e67d9ae59e1d32` |
| `stage-6-2/artifacts/rootfs.cpio` (uncompressed Buildroot output) | `37fc754d5431ffa0e9ab93272c71ba8de0ca6d645e4de86f426c266677df5cb1` |
| `stage-6-2/qemu-input/zImage` (unchanged) | `f493aa7da7e530ec19a538afead539acc9e10016d1871805b17615bea9ee684d` |
| `stage-6-2/qemu-input/vexpress-v2p-ca9.dtb` (unchanged) | `cb35d197143510bcdadf022f925c23735c4e453f4aa7a207cfbc2b6fb99cb24d` |

Before the build, all six Stage 5.9 image-directory files were copied intact to [`stage-6-2/prebuild-stage-5-9-images/`](stage-6-2/prebuild-stage-5-9-images/). The original Stage 6.0 QEMU input copies and logs remain unchanged.

## Rollback

- To reproduce the Stage 6.0 behavior, restore the runner argument to `rdinit=/sbin/init`; this deliberately bypasses Buildroot's pre-init and is not the recommended operating mode.
- To restore the original Stage 5.9 rootfs artifacts, copy `rootfs.cpio` and `rootfs.cpio.gz` from `stage-6-2/prebuild-stage-5-9-images/` back to the corresponding `/work/output/images/` paths. The original Stage 5.9 `zImage` and DTB are also preserved there. The exact Stage 6.0 boot set remains in `stage-6-0/qemu-input/`.
- To revert the source fix, remove the newly added overlay `buildroot-external/board/vexpress-a9/rootfs-overlay/init` and restore the old runner argument; regenerate the CPIO only if a rebuilt rootfs is desired. No rollback was performed.

## Final status

**BUILD SUCCESS** for the incremental rootfs CPIO build. **QEMU BOOT SUCCESS** under the specified criteria, including devtmpfs, `/dev/null`, `/dev/console`, `/dev/ttyAMA0`, BusyBox init, MEILIS marker, and serial login prompt. No full system rebuild, `.config` change, download, repeated QEMU run, device flashing, Docker/macOS setting change, or Real Dreams access occurred.
