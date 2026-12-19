# MEILIS Stage 5.8 — Final preflight

Date: 2026-11-30. This was a read-only audit. No Buildroot target, compilation, source download, or QEMU run was performed.

## 1. Container and isolation

- Container ID: `ec0370bf381c9e89187725fd2d072b84bae14f9440bbc15f5dbfd5e74a59bec5`
- Name: `meilis-buildroot-builder-2026.08.2`
- Final state: **exited/stopped**, configured user `1000:1000`.
- Runtime verification while started: PID 1 and `builder` exec both ran with UID:GID `1000:1000`.
- Entrypoint/cmd: `sleep infinity`.
- `Privileged=false`; network mode `bridge`; no published ports.
- Mounts: only Docker local volume `meilis-linux-boot-2026.08.2` at `/work`. `Binds=null`; no host paths, old workspace, or Docker socket are mounted.
- Volume filesystem: ext4.

Docker events show the idle container received SIGTERM followed by SIGKILL when stopped; `OOMKilled=false`. This is not a Buildroot failure. Avoid stopping the container while a future build is running; inspect the saved log/status first.

## 2. Workspace and Buildroot configuration

| Path | Read-only check |
|---|---|
| `/work/buildroot` | Source exists; Makefile reports `2026.08.2`. |
| `/work/buildroot-external` | External tree exists; 7 files. |
| `/work/output` | Contains only `.config`; no `build/` or `images/`. |
| `/work/dl` | Contains 15 checked archives. |
| `/work/logs` | Contains provenance directory. |
| `/work/config` | Contains provenance directory. |

`.config` SHA-256: `71eeccda638305fb2131002edfb5b8553f010a9853950a5b9b19fba34815f505`. Required settings were rechecked: ARMv7, Cortex-A9, EABIhf, Linux 6.18.7, DTB `arm/vexpress-v2p-ca9`, gzip CPIO initramfs, and the MEILIS test package. The configuration was not changed.

## 3. `BR2_DL_DIR` warning

The configured download location does not match the prepared cache:

- `/work/output/.config:488` contains `BR2_DL_DIR="$(TOPDIR)/dl"`.
- `/work/buildroot/Makefile:109` sets `TOPDIR := $(CURDIR)`. With the source at `/work/buildroot`, the configured location resolves to **`/work/buildroot/dl`**.
- `/work/buildroot/Makefile:203–204` assigns `DL_DIR := $(BR2_DL_DIR)` when set; `package/Makefile.in` propagates it to packages.
- `/work/buildroot/dl` is absent/empty. The 15 checked archives are in **`/work/dl`**, so without an override they would not be reused.

I did not edit `.config`. Recommended invocation-time override, pending your approval:

```text
BR2_DL_DIR=/work/dl
```

### Remaining archives — HEAD-only estimates, not downloaded

The manifest has summary footer rows; the count below uses only rows with HTTP status 200, a filename, and a numeric size. It contains **41 unique archives**: 15 cached and **26 remaining**. Estimated remaining download size is **129,992,457 bytes (~123.97 MiB)**; total manifest estimate is 431,768,689 bytes. These are HTTP HEAD sizes, not guaranteed final transfer sizes.

| Estimated bytes | Archive | Package |
|---:|---|---|
| 24,240,392 | `Python-3.14.10.tar.xz` | host-python3 |
| 677,768 | `autoconf-archive-2024.10.16.tar.xz` | host-autoconf-archive |
| 48,544 | `build-1.3.0.tar.gz` | host-python-pypa-build |
| 2,697,523 | `busybox-1.38.0.tar.bz2` | busybox |
| 13,275,398 | `cmake-4.4.0.tar.gz` | host-cmake |
| 7,337,236 | `e2fsprogs-1.47.4.tar.xz` | host-e2fsprogs |
| 543,404 | `expat-2.10.0.tar.xz` | host-expat |
| 1,419,096 | `flex-2.6.4.tar.gz` | host-flex |
| 53,690 | `flit_core-3.12.0.tar.gz` | host-python-flit-core |
| 10,255,384 | `gettext-0.22.4.tar.xz` | host-gettext-tiny |
| 296,129 | `gettext-tiny-0.3.3.tar.gz` | host-gettext-tiny |
| 41,528,183 | `glibc-2.44-57-g34106fee698c83eb0af71d4d0381e66b399be746-git4.tar.gz` | glibc |
| 462,685 | `installer-1.0.0.tar.gz` | host-python-installer |
| 443,748 | `kmod-34.2.tar.xz` | host-kmod |
| 6,735,604 | `libarchive-3.8.10.tar.xz` | host-libarchive |
| 1,581,626 | `libffi-3.8.0.tar.gz` | host-libffi |
| 5,190,321 | `meson-1.11.1.tar.gz` | host-meson |
| 292,385 | `ninja-1.13.2.tar.gz` | host-ninja |
| 228,134 | `packaging-26.2.tar.gz` | host-python-packaging |
| 172,499 | `patchelf-0.13.tar.bz2` | host-patchelf |
| 316,160 | `pkgconf-2.3.0.tar.xz` | host-pkgconf |
| 19,228 | `pyproject_hooks-1.2.0.tar.gz` | host-python-pyproject-hooks |
| 1,319,958 | `setuptools-80.9.0.tar.gz` | host-python-setuptools |
| 9,474,992 | `util-linux-2.41.5.tar.xz` | host-util-linux |
| 63,854 | `wheel-0.47.0.tar.gz` | host-python-wheel |
| 1,320,316 | `zlib-1.4.tar.xz` | host-libzlib |

## 4. Resources and tools

- Mac free space: **51.50 GiB** at audit start and **50.89 GiB** at final check. The required 35 GiB reserve remains intact.
- Workspace usage: about **392,384 KiB** by `du`; Docker reports **331.7 MB** for the volume. Both are below the 16 GiB budget.
- Docker’s ext4 VM filesystem reported about 426 GiB available; this virtual capacity is not the Mac host’s free space.
- Tool paths are available to `builder`: `/usr/bin/make`, `/usr/bin/gcc`, `/usr/bin/python3`, `/usr/bin/tar`, `/usr/bin/xz`. Versions checked in Stage 5.7 were GNU Make 4.4.1, GCC 14.2.0-19, Python 3.13.5, GNU tar 1.35, and XZ Utils 5.8.1. In this stage, `make` was not invoked.

## 5. Proposed logging and resource guard

The proposed build command below is **not executed**. Use `docker exec` so the prepared container and volume remain available after an error. The script writes full merged stdout/stderr, UTC timestamps, and exact Make/tee exit codes to `/work/logs`. A host-side supervisor should sample Mac free space and `/work` size every 10–15 seconds, writing samples to a uniquely named `.resources.log`. To leave margin for measurement/stop latency, use conservative stop points of 36 GiB host free or 15 GiB workspace usage. If either is reached, the monitor records the reason, sends SIGTERM to the Make PID in `/work/logs/.stage-5-9-active.pid`, and lets the wrapper capture the exit code and stop reason. Keep the container and partial output for analysis; do not remove the container.

```bash
docker start meilis-buildroot-builder-2026.08.2

docker exec --user builder --workdir /work/buildroot \
  meilis-buildroot-builder-2026.08.2 \
  bash -lc '
stamp=$(date -u +%Y%m%dT%H%M%SZ)
log="/work/logs/stage-5-9-${stamp}.log"
status="/work/logs/stage-5-9-${stamp}.status"
pidfile="/work/logs/.stage-5-9-active.pid"
rcfile="/work/logs/.stage-5-9-make-rc"
reasonfile="/work/logs/.stage-5-9-stop-reason"
start=$(date -u +%FT%TZ)
printf "UTC_START=%s\nCOMMAND=make O=/work/output BR2_EXTERNAL=/work/buildroot-external BR2_DL_DIR=/work/dl\nUID:GID=%s:%s\n" \
  "$start" "$(id -u)" "$(id -g)" | tee "$log"

(
  make O=/work/output BR2_EXTERNAL=/work/buildroot-external BR2_DL_DIR=/work/dl &
  make_pid=$!
  printf "%s\n" "$make_pid" > "$pidfile"
  wait "$make_pid"
  make_rc=$?
  printf "%s\n" "$make_rc" > "$rcfile"
  exit "$make_rc"
) 2>&1 | tee -a "$log"
codes=("${PIPESTATUS[@]}")
make_rc=$(cat "$rcfile" 2>/dev/null || printf "%s" "${codes[0]}")
tee_rc=${codes[1]}

end=$(date -u +%FT%TZ)
resource_reason=none
if [ -f "$reasonfile" ]; then resource_reason=$(cat "$reasonfile"); fi
printf "UTC_END=%s\nMAKE_EXIT_CODE=%s\nTEE_EXIT_CODE=%s\nRESOURCE_GUARD=%s\n" \
  "$end" "$make_rc" "$tee_rc" "$resource_reason" | tee -a "$log"
printf "UTC_START=%s\nUTC_END=%s\nMAKE_EXIT_CODE=%s\nTEE_EXIT_CODE=%s\nRESOURCE_GUARD=%s\n" \
  "$start" "$end" "$make_rc" "$tee_rc" "$resource_reason" > "$status"
rm -f "$pidfile" "$rcfile"
exit "$make_rc"
'
```

## 6. Warnings and status

- A preliminary manifest parser included a summary footer row; the corrected parse filters to HTTP 200 rows with a filename and numeric size.
- One diagnostic shell wrapper had a quoting error after starting the existing container; it was corrected. No project data was changed.
- The container is stopped after audit. Docker reports exit 137 and `OOMKilled=false` after SIGTERM/SIGKILL of the idle `sleep infinity` PID 1. This did not involve Buildroot.
- No source archive was downloaded. No `.config`, permissions, Docker limits/settings, or old workspace file was changed during this audit.

## Status

**READY WITH WARNINGS.** The workspace is otherwise prepared. Confirm the proposed `BR2_DL_DIR=/work/dl` command-line override so the 15 cached archives are reused rather than ignored. **No build was started; awaiting confirmation.**
