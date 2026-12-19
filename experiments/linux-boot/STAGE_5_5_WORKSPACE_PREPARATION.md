# MEILIS Stage 5.5 — Clean Buildroot workspace preparation

Date: 2026-11-30. This report records preparation only. No Buildroot source was extracted, no package archive or project file was copied, and no build, `make`, or QEMU command was run.

## 1. Volume and filesystem validation

- Volume: `meilis-linux-boot-2026.08.2`
- Driver: Docker `local`
- Docker mountpoint: `/var/lib/docker/volumes/meilis-linux-boot-2026.08.2/_data`
- Diagnostic container image: `meilis/buildroot-tools:2026.08.2`, image ID `sha256:3766de2a17bc4efaf004f039c169c111f79361104212e68ba2632023c3c723a7`, guest architecture `aarch64`.
- In-container mount: `/dev/vda1[/docker/volumes/meilis-linux-boot-2026.08.2/_data]`, **ext4** according to `findmnt`, `df -T`, and `/proc/self/mountinfo`.
- GNU `stat -f` reported `ext2/ext3`; the other three mount reports identify the actual filesystem as ext4.
- Case-sensitivity: **PASS**. `CaseProbe` and `caseprobe` had different inodes (`65025:24659`, `65025:24667`), retained `UPPER`/`lower` independently, and writes to either did not change the other.
- Read/write: **PASS**. Symbolic-link creation and dereference: **PASS**.
- The volume was empty before preparation. It now contains only the requested directories; temporary probes were removed.
- Directory owner/mode: `root:root`, UID/GID `0:0`, mode `755`. Tests were run as the image’s default root user. No ownership changes were made. Before a future non-root Buildroot run, agree on a UID/GID and permissions.

## 2. Prepared directory structure

Created inside the volume:

```text
/work/buildroot
/work/buildroot-external
/work/output
/work/dl
/work/logs
/work/config
```

The existing config’s overlay path is `/work/buildroot-external/board/vexpress-a9/rootfs-overlay`; the chosen `/work` mount preserves that path. Future Buildroot invocation must explicitly direct downloads to the prepared cache, e.g. by setting `BR2_DL_DIR=/work/dl`; otherwise Buildroot may use its default `dl` location under the source tree.

## 3. Disk budget

Mac host free-space measurements:

| Check | Free space |
|---|---:|
| Before preparation, 20:05:38 UTC | 53.65 GiB |
| Immediately before volume creation, 20:06:57 UTC | 52.32 GiB |
| Immediately after preparation | 52.33 GiB |
| Later read-only check, 20:07:17 UTC | 52.47 GiB |

All measurements remained above the required 35 GiB reserve. The immediate before/after change was about 0.01 GiB; the volume contains no transferred archives or build output. `du` reported 40 KiB for the prepared tree while temporary probes still existed; Docker’s later volume accounting displayed 0 B. The 16 GiB workspace budget remains in force. Docker’s virtual filesystem availability is not a substitute for checking free space on the Mac.

Inside the Docker VM, `df` reported 447,679,548 KiB available on the ext4 volume filesystem after preparation (about 426.9 GiB). This is virtual-Docker-filesystem availability, not Mac host free space.

## 4. Buildroot configuration comparison

Buildroot source Makefile reports `2026.08.2`. Existing `output/.config` SHA-256:

`71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505`

The checked settings match the previously recorded Stage 4 baseline:

- ARMv7 / Cortex-A9 / EABIhf; Buildroot toolchain, GCC 15.3.0.
- Linux 6.18.7, `vexpress` defconfig and `arm/vexpress-v2p-ca9` DTB.
- CPIO + gzip initramfs; 64 MiB ext2 reference image; BusyBox init and getty on `ttyAMA0`.
- Local MEILIS boot-test package and rootfs overlay enabled.
- Primary source mirror `https://sources.buildroot.net`, `BR2_DOWNLOAD_FORCE_CHECK_HASHES=y`, `BR2_JLEVEL=2`.
- `BR2_REPRODUCIBLE` is not enabled; byte-for-byte reproducibility is not claimed.

No config was copied or changed. `configs/buildroot-additions.config` is explicitly a note, not a validated defconfig, and contains the placeholder `/path/to/MEILIS/...`; do not use it as the active config.

## 5. Source archive checksum results

All 15 archives in the existing Buildroot `dl` cache matched the hash entries in the pinned Buildroot 2026.08.2 source tree. Buildroot records SHA-256 for 13 and SHA-512 for `binutils` and `gcc`; the SHA-256 column below is the locally computed identity hash for every archive.

| Archive | Size (bytes) | Verified Buildroot record | SHA-256 |
|---|---:|---|---|
| `acl-2.4.0.tar.xz` | 384,828 | SHA-256 match | `e661131456d2708a01c614a0f400e11d7d1bfaeb6f3e74b75bb980b72f0161a3` |
| `attr-2.6.0.tar.xz` | 343,608 | SHA-256 match | `6c8a2148a7b85043b68492bce43316b0e2e214fc4e628c7ede078e76e216330b` |
| `autoconf-2.73.tar.xz` | 1,417,428 | SHA-256 match | `9fd672b1c8425fac2fa67fa0477b990987268b90ff36d5f016dae57be0d6b52e` |
| `automake-1.16.5.tar.xz` | 1,601,740 | SHA-256 match | `f01d58cd6d9d77fbdca9eb4bbd5ead1988228fdb73d6f7a201f5f8d6b118b469` |
| `binutils-2.45.1.tar.xz` | 27,962,312 | SHA-512 match | `5fe101e6fe9d18fdec95962d81ed670fdee5f37e3f48f0bef87bddf862513aa5` |
| `bison-3.8.2.tar.xz` | 2,817,324 | SHA-256 match | `9bba0214ccf7f1079c5d59210045227bcf619519840ebfa80cd3849cff5a5bf2` |
| `fakeroot_1.37.2.orig.tar.gz` | 595,964 | SHA-256 match | `0eea60fbe89771b88fcf415c8f2f0a6ccfe9edebbcf3ba5dc0212718d98884db` |
| `gawk-5.4.0.tar.xz` | 3,803,276 | SHA-256 match | `3dd430f0cd3b4428c6c3f6afc021b9cd3c1f8c93f7a688dc268ca428a90b4ac1` |
| `gcc-15.3.0.tar.xz` | 101,253,696 | SHA-512 match | `fa59c1beef8995f27c4d71c1df227587189315d3e6faff1bb4306e61b0c530eb` |
| `gmp-6.3.0.tar.xz` | 2,094,196 | SHA-256 match | `a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898` |
| `libtool-2.5.4.tar.xz` | 1,056,924 | SHA-256 match | `f81f5860666b0bc7d84baddefa60d1cb9fa6fceb2398cc3baca6afaa60266675` |
| `linux-6.18.7.tar.xz` | 154,327,332 | SHA-256 match in both QEMU Linux hash manifests | `b726a4d15cf9ae06219b56d87820776e34d89fbc137e55fb54a9b9c3015b8f1e` |
| `m4-1.4.21.tar.xz` | 2,080,016 | SHA-256 match | `f25c6ab51548a73a75558742fb031e0625d6485fe5f9155949d6486a2408ab66` |
| `mpc-1.4.1.tar.xz` | 531,992 | SHA-256 match | `91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931` |
| `mpfr-4.2.2.tar.xz` | 1,505,596 | SHA-256 match | `b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01` |

Buildroot release inputs, checked against recorded provenance:

| File | SHA-256 |
|---|---|
| `downloads/buildroot-2026.08.2.tar.xz` | `bc9497c8e3a734c277e541e2f7fcf9a6275dc92f75bd2f753b05981c54be8705` |
| `downloads/buildroot-2026.08.2.tar.xz.sign` | `d0ddeafae8be8496175301121f0d32d7b1f4dbf4df40aa6d45bc90ef7d44d56b` |
| `output/.config` | `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505` |

The prior provenance caveat still applies: the signature verified and the signed digest matched, but the signer’s independent trust chain was not established.

## 6. Files proposed for transfer — not transferred

After your confirmation, the clean workspace will need:

1. **Buildroot source:** the verified release archive and signature above; extract it inside `/work/buildroot` only after approval.
2. **External tree:** these seven files, preserving relative paths:
   - `buildroot-external/Config.in`
   - `buildroot-external/external.desc`
   - `buildroot-external/external.mk`
   - `buildroot-external/board/vexpress-a9/rootfs-overlay/etc/init.d/S99meilis-test`
   - `buildroot-external/package/meilis-boot-test/Config.in`
   - `buildroot-external/package/meilis-boot-test/meilis-boot-test.mk`
   - `buildroot-external/package/meilis-boot-test/src/main.c`
3. **Configuration:** `output/.config`, only after your review and approval; its `/work/...` paths match the proposed mount.
4. **Verified downloads:** the 15 `dl` archives in the table, copied individually after approval.
5. **Optional helpers/provenance:** `downloads/PROVENANCE.md`, `scripts/prepare-buildroot-config.sh`, and `scripts/set-buildroot-options.py`. The QEMU runner is only needed for a later, separately approved boot test.

Local SHA-256 values for the proposed external files, helpers and reference config:

| File | SHA-256 |
|---|---|
| `buildroot-external/Config.in` | `e8eff7f60935eb2c587cca419195fcf6079c539f5d97d609be1a6554224c9fed` |
| `buildroot-external/external.desc` | `aba65017fd935ca7ac3e6f515081c97a2563e65a2a713cb3c1b5b74ee0380ec0` |
| `buildroot-external/external.mk` | `b8568670b9c5f8a898259d78f338113b4561c99391791014fe8450352a37802e` |
| `buildroot-external/board/vexpress-a9/rootfs-overlay/etc/init.d/S99meilis-test` | `62a3594a269f3bc17b6b4d02ea5aba0976642366966626607e53534c7411c3ca` |
| `buildroot-external/package/meilis-boot-test/Config.in` | `6ff0a31123357bd832520fd59854751a38c06b03fdb3d1b5e5a02689b3379504` |
| `buildroot-external/package/meilis-boot-test/meilis-boot-test.mk` | `7ea3be4d81568798c883b038a1d23175b34ccb2e4c9e9ed38f131c2ff3bad1b8` |
| `buildroot-external/package/meilis-boot-test/src/main.c` | `00bcaa120ba81f042194ad765098d731f5e67e1a0a5593cf93cbc80e17994294` |
| `scripts/prepare-buildroot-config.sh` | `2dab04a9028576badbb9288576ea55f596a0042950ee5f46cd43301174e7ce5d` |
| `scripts/set-buildroot-options.py` | `3237b9ab287589f8523c14b2a715b3ccea47eed2117771dc6dd481b71abbcfbe` |
| `scripts/run-qemu-vexpress-a9.sh` | `f21fb1da04b797565e88f819088206f1c2aedb1bcb859aed24beef47c3d94412` |
| `scripts/estimate-source-downloads.py` | `71e7f00a391f8f98b0c61f9f4df626c1b13d512bed88cde8b9594c7a0c73b3c0` |
| `configs/buildroot-additions.config` | `3c7b744f0d375146884edbc87fd143c52b14babd7d05c1732c8f713b90aa9143` |
| `downloads/PROVENANCE.md` | `13661aa432867dce860e4e331c2e50fe6b32de90f74fca119081e68b3e7a3a10` |

`configs/buildroot-additions.config` is **not proposed as active config**: it is marked unvalidated and has a `/path/to/MEILIS/...` placeholder. The old `output/`, especially `output/build/linux-headers-6.18.7`, is excluded from transfer.

## 7. Transfer and build status

- All 15 cached package archives matched the corresponding Buildroot hash entry: 13 SHA-256 records and 2 SHA-512 records.
- No hash mismatch was found.
- **No project files, archives, configuration, or partially built components were transferred.**
- No Buildroot source was extracted; no `make`, build, or QEMU was run.
- No Docker limits or settings were changed.
- The only project file created by this stage is this report.

## 8. Exact changes and pending decision

Created the empty local Docker volume `meilis-linux-boot-2026.08.2` and the six empty directories listed above. Created and removed temporary diagnostic container `meilis-linux-boot-ws-prep-200657`; its temporary test files and symlink were removed. The main volume remains. The test volume `meilis-case-test` was not changed or removed.

The directories are currently `root:root`, mode `755`, because the diagnostic image runs as UID 0. Before a future build, decide which non-root UID/GID should own the workspace, or explicitly approve running Buildroot as root. I have not changed ownership.

**Stopping here for confirmation before any data is copied into the new volume.**
