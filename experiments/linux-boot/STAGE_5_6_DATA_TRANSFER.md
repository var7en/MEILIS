# MEILIS Stage 5.6 — Verified data transfer

Date: 2026-11-30. This records the transfer into Docker local named volume `meilis-linux-boot-2026.08.2`.

## 1. Preflight and disk budget

The destination volume was inspected before transfer. It contained only the six empty Stage 5.5 directories; no files or symlinks were present. The old project was mounted read-only as a source. The destination was the named ext4 volume, not the old bind-mounted workspace.

| Measurement | Free space on Mac |
|---|---:|
| Before transfer preflight, 20:10:19 UTC | 52.06 GiB |
| Immediately before the successful transfer, 20:13:14 UTC | 52.02 GiB |
| Immediately after transfer, 20:13:19 UTC | 51.63 GiB |
| Final check, 20:14:56 UTC | 51.57 GiB |

The free-space reserve stayed above 35 GiB. Destination estimate before copying was **331,678,830 bytes**, including the extracted Buildroot source file payload; observed workspace size afterward was **392,384 KiB** by `du` and **331.7 MB** by Docker volume accounting. Both are well below the 16 GiB budget; these tools report usage differently. The Docker VM reported 447,287,212 KiB available on its ext4 filesystem, which is not the Mac host’s free-space figure.

## 2. Destination filesystem and layout

- Volume: `meilis-linux-boot-2026.08.2`, driver `local`.
- Mountpoint: `/var/lib/docker/volumes/meilis-linux-boot-2026.08.2/_data`.
- Mount in the ARM64 container: `/work`, backed by `/dev/vda1`, filesystem **ext4**.
- The volume retained the six required roots: `buildroot`, `buildroot-external`, `output`, `dl`, `logs`, `config`.
- Case-fold collision scan found **zero** case-distinct path groups in extracted Buildroot source and the external tree. Archive member paths matched the extracted Buildroot tree exactly.
- The copied Linux source archive remains compressed at `/work/dl/linux/linux-6.18.7.tar.xz`; no kernel source or `linux-headers-6.18.7` tree was extracted into `output`.

## 3. Transferred contents and structure

| Destination | Content / counts |
|---|---|
| `/work/buildroot` | Buildroot 2026.08.2 extracted from the verified release archive: **20,187 entries** — 15,064 regular files, 4,913 directories, 210 symlinks; no other entry types. Makefile confirms `2026.08.2`. |
| `/work/buildroot-external` | 7 files and 8 subdirectories; paths and hashes match the source external tree. |
| `/work/output` | Only `.config` (1 file). No old `output/`, `build/`, `images/`, `target/`, or partial `linux-headers` tree was transferred. |
| `/work/dl` | All **15** verified source archives, preserving their package subdirectories. |
| `/work/config/provenance` | Buildroot release tarball, `.sign` manifest, and `PROVENANCE.md` (3 files). |
| `/work/logs/provenance` | Download manifest, container package manifest, and Stage 5.5 preparation report (3 files). |

The future build must pass `BR2_DL_DIR=/work/dl`; otherwise Buildroot may use its default download directory under the source tree.

## 4. SHA-256 and source-hash verification

Each package archive was checked before copying against the corresponding hash record in Buildroot 2026.08.2, then checked again at its destination. Thirteen use a matching Buildroot SHA-256 entry; `binutils` and `gcc` use matching Buildroot SHA-512 entries. SHA-256 below is also recorded for each archive.

| Archive | Buildroot hash result | SHA-256 |
|---|---|---|
| `acl/acl-2.4.0.tar.xz` | SHA-256 match | `e661131456d2708a01c614a0f400e11d7d1bfaeb6f3e74b75bb980b72f0161a3` |
| `attr/attr-2.6.0.tar.xz` | SHA-256 match | `6c8a2148a7b85043b68492bce43316b0e2e214fc4e628c7ede078e76e216330b` |
| `autoconf/autoconf-2.73.tar.xz` | SHA-256 match | `9fd672b1c8425fac2fa67fa0477b990987268b90ff36d5f016dae57be0d6b52e` |
| `automake/automake-1.16.5.tar.xz` | SHA-256 match | `f01d58cd6d9d77fbdca9eb4bbd5ead1988228fdb73d6f7a201f5f8d6b118b469` |
| `binutils/binutils-2.45.1.tar.xz` | SHA-512 match | `5fe101e6fe9d18fdec95962d81ed670fdee5f37e3f48f0bef87bddf862513aa5` |
| `bison/bison-3.8.2.tar.xz` | SHA-256 match | `9bba0214ccf7f1079c5d59210045227bcf619519840ebfa80cd3849cff5a5bf2` |
| `fakeroot/fakeroot_1.37.2.orig.tar.gz` | SHA-256 match | `0eea60fbe89771b88fcf415c8f2f0a6ccfe9edebbcf3ba5dc0212718d98884db` |
| `gawk/gawk-5.4.0.tar.xz` | SHA-256 match | `3dd430f0cd3b4428c6c3f6afc021b9cd3c1f8c93f7a688dc268ca428a90b4ac1` |
| `gcc/gcc-15.3.0.tar.xz` | SHA-512 match | `fa59c1beef8995f27c4d71c1df227587189315d3e6faff1bb4306e61b0c530eb` |
| `gmp/gmp-6.3.0.tar.xz` | SHA-256 match | `a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898` |
| `libtool/libtool-2.5.4.tar.xz` | SHA-256 match | `f81f5860666b0bc7d84baddefa60d1cb9fa6fceb2398cc3baca6afaa60266675` |
| `linux/linux-6.18.7.tar.xz` | SHA-256 match | `b726a4d15cf9ae06219b56d87820776e34d89fbc137e55fb54a9b9c3015b8f1e` |
| `m4/m4-1.4.21.tar.xz` | SHA-256 match | `f25c6ab51548a73a75558742fb031e0625d6485fe5f9155949d6486a2408ab66` |
| `mpc/mpc-1.4.1.tar.xz` | SHA-256 match | `91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931` |
| `mpfr/mpfr-4.2.2.tar.xz` | SHA-256 match | `b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01` |

| Other transferred file | SHA-256 |
|---|---|
| Buildroot 2026.08.2 release archive | `bc9497c8e3a734c277e541e2f7fcf9a6275dc92f75bd2f753b05981c54be8705` |
| Buildroot `.sign` manifest | `d0ddeafae8be8496175301121f0d32d7b1f4dbf4df40aa6d45bc90ef7d44d56b` |
| `/work/output/.config` | `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505` |
| `PROVENANCE.md` | `13661aa432867dce860e4e331c2e50fe6b32de90f74fca119081e68b3e7a3a10` |
| Stage 5.5 workspace report | `fe2ae02980bd46a94db01e02c8270e76e1b88e87706c818cbf8f610ce9ff9e16` |
| `buildroot-download-manifest.tsv` | `0886211088b3acb467c4bff155f0f1cbfa122ba0937f6a1f27669a7fe37243df` |
| `container-packages.tsv` | `09c51a5344b5881e62438e386dcca7839f2b3dc418e02b756f5b0ff9f42f8b83` |

External-tree file hashes were checked before and after transfer:

| File | SHA-256 |
|---|---|
| `Config.in` | `e8eff7f60935eb2c587cca419195fcf6079c539f5d97d609be1a6554224c9fed` |
| `external.desc` | `aba65017fd935ca7ac3e6f515081c97a2563e65a2a713cb3c1b5b74ee0380ec0` |
| `external.mk` | `b8568670b9c5f8a898259d78f338113b4561c99391791014fe8450352a37802e` |
| `board/vexpress-a9/rootfs-overlay/etc/init.d/S99meilis-test` | `62a3594a269f3bc17b6b4d02ea5aba0976642366966626607e53534c7411c3ca` |
| `package/meilis-boot-test/Config.in` | `6ff0a31123357bd832520fd59854751a38c06b03fdb3d1b5e5a02689b3379504` |
| `package/meilis-boot-test/meilis-boot-test.mk` | `7ea3be4d81568798c883b038a1d23175b34ccb2e4c9e9ed38f131c2ff3bad1b8` |
| `package/meilis-boot-test/src/main.c` | `00bcaa120ba81f042194ad765098d731f5e67e1a0a5593cf93cbc80e17994294` |

No checksum mismatch was found. The prior PGP caveat remains: the signed digest matched, but independent signer trust was not established.

## 5. UID/GID analysis before choosing build mode

| Mode | Advantages | Risks / requirements |
|---|---|---|
| **A. Root inside the isolated container** | Matches the tools image default (`Config.User` is empty); volume paths are already writable as `root:root`. Simple operationally. | Buildroot’s manual recommends building as a normal user. Root increases the impact of a build script error within the writable volume and leaves root-owned output. |
| **B. Non-root container user** | Follows Buildroot’s recommended practice and reduces privilege. ext4 stores the selected UID/GID directly; there is no macOS bind-mount UID translation for the workspace. | Requires agreeing on a UID/GID, `HOME`, and ownership/permissions before building. Current directories and copied files are root-owned; no `chown` was performed. |

**Recommendation:** use a dedicated non-root UID/GID for the eventual build, after approval of the identity and ownership adjustment. Do not start a build until this is settled. No ownership was changed during this transfer.

## 6. Errors, warnings, and exclusions

- The first transfer-script attempt hit a Python quoting/syntax error before its copy phase. Its temporary container was removed; the volume remained empty.
- Two subsequent post-check command wrappers had quoting errors before completing checks; one read-only diagnostic container also exited on a Python quoting error. The corrected read-only post-check passed. These did not modify the workspace.
- The first transfer script’s count summary used overlapping `is_file()`/`is_symlink()` predicates. The final read-only audit recalculated mutually exclusive counts shown above; the exact archive path set still matched.
- No hash mismatch occurred.
- `configs/buildroot-additions.config` was not copied because it contains an unvalidated placeholder path.
- The old `output/` and `output/build/linux-headers-6.18.7` were not copied. The new `output/` contains only the approved `.config`.

## 7. Build status and changes

- **No `make`, Buildroot build, kernel compilation, or QEMU was run.**
- No package archives were downloaded again.
- The old `experiments/linux-boot/` workspace was mounted read-only as the source; it was not used as a destination. Its old output and partial headers remain in place.
- The new Docker volume contains the verified Buildroot source, external tree, config, 15 package archives and provenance records. The transfer container was removed; no containers remain active.
- No Docker Desktop limits/settings were changed; no old volumes were deleted.
- The only project file created by this stage is `STAGE_5_6_DATA_TRANSFER.md`.

**Stopping for your confirmation before any build-related action.**
