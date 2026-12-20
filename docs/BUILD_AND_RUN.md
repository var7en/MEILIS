# Getting the source / Как открыть проект

[Clean checkout, tested commands and limitations](RESTORE.md)

```sh
git clone --branch meilis-os https://github.com/var7en/MEILIS.git
cd MEILIS
```

Open this directory in an editor. Start with the component README and its build manifest. Source paths are preserved. Generated outputs, raw evidence, private data and some resources are omitted. See RESTORE.md for verified components. Do not flash a phone.

## Entry points found in this snapshot
- "Cargo.lock"
- "Cargo.toml"
- "OS-BUILDER/README.md"
- "OS-BUILDER/docs/README.md"
- "OS-BUILDER/package-lock.json"
- "OS-BUILDER/package.json"
- "OS-BUILDER/src-tauri/Cargo.lock"
- "OS-BUILDER/src-tauri/Cargo.toml"
- "OS-BUILDER/src-tauri/tauri.conf.json"
- "experiments/arc-virtual-handoff/README.md"
- "experiments/legacy-first/README.md"
- "experiments/linux-boot/buildroot-2026.08.2/Makefile"
- "experiments/linux-boot/buildroot-2026.08.2/package/dhrystone/Makefile"
- "experiments/linux-boot/buildroot-2026.08.2/support/docker/Dockerfile"
- "experiments/linux-boot/buildroot-2026.08.2/support/kconfig/Makefile"
- "experiments/linux-boot/buildroot-2026.08.2/support/testing/tests/core/br2-external/flat-stacksize/package/flat-stacksize-test/Makefile"
- "experiments/linux-boot/buildroot-2026.08.2/support/testing/tests/package/test_make/rootfs-overlay/root/Makefile"
- "experiments/linux-boot/docker/Dockerfile"
- "system/virt-armv7/experiments/authority/README.md"
- "system/virt-armv7/experiments/common_contract/README.md"
- "system/virt-armv7/experiments/ipc/README.md"
- "system/virt-armv7/experiments/kernel_service/README.md"
- "system/virt-armv7/experiments/note/README.md"
- "system/virt-armv7/experiments/organizer/README.md"
- "system/virt-armv7/experiments/service_process/README.md"
- "system/virt-armv7/experiments/storage_service/README.md"
- "system/virt-armv7/experiments/supervisor/README.md"
- "system/virt-armv7/experiments/supervisor_service/README.md"