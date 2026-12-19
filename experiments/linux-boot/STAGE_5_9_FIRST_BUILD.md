# MEILIS Stage 5.9 — First full Buildroot build

## Result

**BUILD SUCCESS.** Buildroot 2026.08.2 completed for ARMv7 Cortex-A9 / EABIhf. No QEMU boot was run.

- UTC start: `2026-12-01T13:41:31Z`
- UTC end: `2026-12-01T14:05:28Z`
- Duration: **23m 57s**
- Command: `make O=/work/output BR2_EXTERNAL=/work/buildroot-external BR2_DL_DIR=/work/dl`
- Build user: `builder`, UID:GID `1000:1000`
- `MAKE_EXIT_CODE=0`
- `TEE_EXIT_CODE=0`
- `RESOURCE_GUARD=none`
- `.config` SHA-256 remained `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505`.

The explicit `BR2_DL_DIR=/work/dl` override was used only on the command line; `.config` was not changed.

## Build artifacts

| Artifact | Size | Type / verification | SHA-256 |
|---|---:|---|---|
| `/work/output/images/zImage` | 6,202,776 bytes | Linux ARM boot executable, zImage | `f493aa7da7e530ec19a538afead539acc9e10016d1871805b17615bea9ee684d` |
| `/work/output/images/vexpress-v2p-ca9.dtb` | 14,329 bytes | Device Tree Blob v17 | `cb35d197143510bcdadf022f925c23735c4e453f4aa7a207cfbc2b6fb99cb24d` |
| `/work/output/images/rootfs.cpio.gz` | 1,751,501 bytes | gzip integrity check **PASS**; CPIO listing includes the MEILIS test and init script | `db5a2dc972ac861e729941dde18cd099ef246da5c2ab09a7c7d5395d6227909c` |

Additional images present: `rootfs.cpio` (3,604,992 bytes), `rootfs.ext2` (67,108,864 bytes), and `start-qemu.sh` (770 bytes).

The installed test program is a non-empty 32-bit ARM EABI5 ELF using `/lib/ld-linux-armhf.so.3`; `S99meilis-test` is executable. QEMU was not run and no boot-success marker is claimed.

## Archives and downloads

The final `/work/dl` contains **41 archives**. The 15 previously verified archives were reused. **26 missing archives were downloaded**, totaling **129,992,457 bytes** (matching the manifest’s HEAD estimate). Buildroot’s forced hash checks were enabled, and a post-build comparison against the Buildroot 2026.08.2 hash manifests found **41/41 matches**, including the SHA-512 entries for binutils and gcc.

Newly downloaded archives:

| Archive | Bytes |
|---|---:|
| `autoconf-archive/autoconf-archive-2024.10.16.tar.xz` | 677,768 |
| `busybox/busybox-1.38.0.tar.bz2` | 2,697,523 |
| `cmake/cmake-4.4.0.tar.gz` | 13,275,398 |
| `e2fsprogs/e2fsprogs-1.47.4.tar.xz` | 7,337,236 |
| `expat/expat-2.10.0.tar.xz` | 543,404 |
| `flex/flex-2.6.4.tar.gz` | 1,419,096 |
| `python-flit-core/flit_core-3.12.0.tar.gz` | 53,690 |
| `gettext-tiny/gettext-0.22.4.tar.xz` | 10,255,384 |
| `gettext-tiny/gettext-tiny-0.3.3.tar.gz` | 296,129 |
| `glibc/glibc-2.44-57-g34106fee698c83eb0af71d4d0381e66b399be746-git4.tar.gz` | 41,528,183 |
| `python-installer/installer-1.0.0.tar.gz` | 462,685 |
| `kmod/kmod-34.2.tar.xz` | 443,748 |
| `libarchive/libarchive-3.8.10.tar.xz` | 6,735,604 |
| `libffi/libffi-3.8.0.tar.gz` | 1,581,626 |
| `meson/meson-1.11.1.tar.gz` | 5,190,321 |
| `ninja/ninja-1.13.2.tar.gz` | 292,385 |
| `python-packaging/packaging-26.2.tar.gz` | 228,134 |
| `patchelf/patchelf-0.13.tar.bz2` | 172,499 |
| `pkgconf/pkgconf-2.3.0.tar.xz` | 316,160 |
| `python-pyproject-hooks/pyproject_hooks-1.2.0.tar.gz` | 19,228 |
| `python-setuptools/setuptools-80.9.0.tar.gz` | 1,319,958 |
| `util-linux/util-linux-2.41.5.tar.xz` | 9,474,992 |
| `python-wheel/wheel-0.47.0.tar.gz` | 63,854 |
| `libzlib/zlib-1.4.tar.xz` | 1,320,316 |
| `python3/Python-3.14.10.tar.xz` | 24,240,392 |
| `python-pypa-build/build-1.3.0.tar.gz` | 48,544 |

No archives were downloaded again if already present in the cache.

## Logs and exit status

- Full stdout/stderr: `/work/logs/stage-5-9-20261201T134131Z.log` (28,142,148 bytes)  
  SHA-256: `b83bd40a8194d8beb1c37ccabd5f5dd1f040e218b68994425db732f74ebab1d6`
- Status: `/work/logs/stage-5-9-20261201T134131Z.status`  
  SHA-256: `0308078d3fdaf769de72ebe882adeecd1bd0d0501e5566a0d08d15a00db20649`
- Resource samples: `/work/logs/stage-5-9-20261201T134131Z.resources.log`  
  SHA-256: `4dc7710eecb3e82521e28b6f1a7eceed7ca7c8792673e18d541b40efc5105541`

The status file records the exact command, UTC start/end, UID:GID, Make exit code, TEE exit code, and `RESOURCE_GUARD=none`.

## Resources

- Host free space before build: **50.55 GiB**.
- Lowest monitor sample: **38.37 GiB**; final measurement: **38.34 GiB**. The 35 GiB reserve was maintained.
- Peak workspace sample: **12,764,756 KiB (~12.18 GiB)**; final `du`: **12,784,284 KiB (~12.19 GiB)**, below the 16 GiB budget.
- No resource guard threshold was reached.

## Errors and warnings

- Build exited successfully; no `make: ***`, fatal-error, or failed download marker was found.
- A text scan found **473 `warning:` occurrences**, including unrecognized generic configure options, obsolete Autoconf macros, glibc recipe-override notices, and compiler warnings. These were non-fatal; the completed build and required images were verified.
- Two `error:` text matches were literal `ERROR:` guard strings in shell commands, not reported build failures.
- The host-side supervisor shell reached its 120-second tool timeout and exited 143, but the in-container `make` continued. The separate monitor reattached without rerunning the build; the in-container status records `MAKE_EXIT_CODE=0`, `TEE_EXIT_CODE=0`. No second build was launched.
- The prepared builder container remains running idle with UID:GID `1000:1000`, `Privileged=false`, and only the main named volume mounted. It was not deleted or recreated.
- The Buildroot release signer trust caveat recorded in provenance remains; this build does not resolve it.

No QEMU was run, no automatic fixes were applied, and no next stage was started.
