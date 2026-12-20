# MEILIS Legacy First — ARMv7 system-emulation smoke test

This is an isolated bare-metal experiment, not a MEILIS kernel or OS. It checks that this Mac can compile one ARMv7-A program and execute it under QEMU **system emulation** on a virtual machine.

## Run

From this directory:

```sh
python3 run_experiment.py
```

The script uses the already-installed Apple Clang and `qemu-system-arm`. It writes build artifacts under `build/` and appends each run's host/guest transcript to `logs/experiment.log`. It installs no packages and downloads nothing.

## Experiment design

- Target: ARMv7-A, ARM state, assembled for Cortex-A9.
- Guest: one freestanding assembly program. It writes a marker through ARM semihosting and requests a clean semihosting exit.
- Machines: QEMU `virt` with Cortex-A15, and `vexpress-a9` with Cortex-A9; each is assigned 512 MiB guest RAM.
- QEMU mode: `qemu-system-arm` system emulation, not `qemu-arm` user-mode emulation.
- The test does not boot Linux, execute an init system, or emulate a GT-I9300 board.

The object is assembled with Clang's `armv7-none-eabi` target. Since no standalone ARM linker/objcopy was found in the initial inventory, a small included Python utility extracts the relocation-free `.text` section into a raw image; it rejects relocations against `.text` rather than silently producing a broken image.

## Host inventory at initial inspection

Observed in this session:

- `qemu-system-arm` and `qemu-system-aarch64`: present, QEMU 11.1.3.
- QEMU has `virt`, `vexpress-a9` and Cortex-A7/A9/A15 CPU models.
- Apple Clang: present; native host target is `arm64-apple-darwin`.
- `make`, `dtc`: present.
- Dedicated `arm-linux-gnueabihf-gcc`, `arm-linux-gnueabi-gcc`, `arm-none-eabi-gcc`, `ld.lld`, `llvm-objcopy`, `ninja`, `busybox`, and `qemu-arm`: not found on PATH.
- No local ARM Linux kernel or U-Boot image was found in the initial shallow search.

Apple Clang's cross-target capability and the actual QEMU guest execution are tested by this experiment. A full guest Linux system is not available from this inventory alone.

## Results

**Observed result:** both configured profiles printed `MEILIS_LEGACY_FIRST_ARMV7_OK` and exited QEMU with status 0. The log also retains an earlier intermediate run that printed the marker but exited with status 1; that was corrected by using the AArch32 `SYS_EXIT` reason argument. An even earlier loader/DTB overlap was observed before the log became append-only; it is recorded in `FOUNDATION_RESEARCH.md` rather than the run log.

## Boundaries

The run can establish basic ARMv7 instruction execution, semihosting, and a simple system-emulator boot/entry path with a 512 MiB RAM setting. It does not establish Linux boot, a MEILIS system interface, actual 512 MiB phone behavior, or any GT-I9300 compatibility.

QEMU does not faithfully test a physical Mali-400 GPU, AMOLED panel, touchscreen, eMMC, battery, thermal behavior, power/suspend, Wi-Fi, Bluetooth, modem, camera/ISP, or vendor firmware. Physical validation requires an exact GT-I9300 test device and a separately approved/researched recovery plan.
