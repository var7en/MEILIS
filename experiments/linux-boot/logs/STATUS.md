# Stage 4 status — Linux boot not run

Date: 2026-11-30.

## Completed

- Docker Desktop 4.101.0 (build 247714) installed at `/Applications/Docker.app`; `codesign`, Gatekeeper `spctl`, and `hdiutil verify` checks passed. No license acceptance, system permission, or password prompt appeared; no license was accepted and no Rosetta was installed.
- Docker Engine 29.10.1 is running on Linux/arm64. Buildx 0.39.0 works with builder `desktop-linux`; the separate `default` builder reports a missing Docker socket. Use the explicit desktop-linux builder/context.
- Official Debian 13 slim image pinned by digest and an ARM64 Buildroot tools image were prepared. The tools image includes GNU host dependencies and GnuPG; package versions are in `downloads/PROVENANCE.md`.
- Buildroot 2026.08.2 source archive and signed checksum manifest were downloaded, SHA-256 recorded, and source extracted to `buildroot-2026.08.2/`.
- GnuPG reports a **Good signature** for the clear-signed checksum manifest after importing the key with fingerprint `18C7 DF28 19C1 733D 822D 599E A500 D6EE 9CB0 E540`; the manifest SHA-256 matches the archive. GPG reports the key trust as `[unknown]`, and an independent official fingerprint pin was not found. Treat signer trust as **not fully established**, not as a fully trusted chain.
- Buildroot `qemu_arm_vexpress_defconfig` configuration was generated; ARMv7 EABIhf/Cortex-A9, GCC 15.3 target toolchain, Linux 6.18.7, CPIO+gzip initramfs, rootfs overlay, test package, `BR2_JLEVEL=2`, forced hash checks, and `sources.buildroot.net` as primary mirror are enabled. `make show-info` listed 59 package records.
- `logs/buildroot-download-manifest.tsv` records 41 unique remote source archives. HTTP HEAD checks returned sizes for all; total is **431,768,689 bytes (~431.8 MB decimal)**. No package archive bodies were downloaded.
- Docker container source access to the Buildroot archive endpoint was checked with `wget --spider`.
- Configuration uses ARMv7 EABIhf / Cortex-A9 / NEON+VFP, Buildroot GCC 15.3.0 target toolchain, Linux 6.18.7, `vexpress-v2p-ca9` DTB, BusyBox init/getty on `ttyAMA0`, CPIO+gzip and the `MEILIS_LINUX_BOOT_OK` test package. The 64 MiB ext2 reference output remains enabled.
- Container environment report is `logs/container-packages.tsv`; Docker and archive integrity details are in `downloads/PROVENANCE.md`.

## Not completed

- No full Buildroot `make` or package-source download was run. The downloaded 6.15-MB Buildroot release tarball was extracted; the package-source total above is HEAD-only size estimation.
- No `zImage`, `vexpress-v2p-ca9.dtb`, or `rootfs.cpio.gz` has been produced.
- No QEMU Linux boot was attempted. `MEILIS_LINUX_BOOT_OK` has **not** been observed.
- The QEMU runner guard alone was tested; it exited status 2 because `output/images/zImage` is absent and printed `No QEMU boot was attempted`.

## Resource note

Docker reports 12 CPUs, 8,319,172,608 bytes RAM, and a 452.08 GB virtual disk limit (about 1 GB used in the UI). The host had about 64 GiB free after setup. Docker resource settings were not changed. Before a full build, review the host free-space reserve; the VM's reported 452 GB is a virtual limit, not actual host free space.
