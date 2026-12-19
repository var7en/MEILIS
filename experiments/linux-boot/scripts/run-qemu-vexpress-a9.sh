#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${BUILDROOT_OUT:-$ROOT/output}"
QEMU="${QEMU:-qemu-system-arm}"
KERNEL="$OUT/images/zImage"
DTB="$OUT/images/vexpress-v2p-ca9.dtb"
INITRD="$OUT/images/rootfs.cpio.gz"
LOG="$ROOT/logs/vexpress-a9-$(date -u +%Y%m%dT%H%M%SZ).log"

if ! command -v "$QEMU" >/dev/null 2>&1; then
	echo "QEMU system ARM not found: $QEMU" >&2
	exit 2
fi

for image in "$KERNEL" "$DTB" "$INITRD"; do
	if [[ ! -f "$image" ]]; then
		echo "Required boot artifact is missing: $image" >&2
		echo "No QEMU boot was attempted." >&2
		exit 2
	fi
done

mkdir -p "$ROOT/logs"
printf 'UTC start: %s\n' "$(date -u +%FT%TZ)" | tee "$LOG"
printf 'QEMU: %s\n' "$("$QEMU" --version | head -n 1)" | tee -a "$LOG"

COMMAND=(
	"$QEMU"
	-M vexpress-a9
	-cpu cortex-a9
	-smp 1
	-m 512M
	-display none
	-serial stdio
	-monitor none
	-no-reboot
	-kernel "$KERNEL"
	-dtb "$DTB"
	-initrd "$INITRD"
	-append "console=ttyAMA0,115200 rdinit=/init"
)

printf 'Command:' | tee -a "$LOG"
printf ' %q' "${COMMAND[@]}" | tee -a "$LOG"
printf '\n\n' | tee -a "$LOG"

set +e
"${COMMAND[@]}" 2>&1 | tee -a "$LOG"
QEMU_STATUS=${PIPESTATUS[0]}
set -e

printf '\nQEMU exit status: %s\n' "$QEMU_STATUS" | tee -a "$LOG"
if grep -Fq 'MEILIS_LINUX_BOOT_OK' "$LOG"; then
	echo "Guest MEILIS marker observed." | tee -a "$LOG"
else
	echo "Guest marker not observed; this is not a successful Linux boot test." | tee -a "$LOG"
	exit 1
fi

for marker in MEILIS_DEVTMPFS_MOUNT_OK MEILIS_DEV_NODES_OK; do
	if ! grep -Fq "$marker" "$LOG"; then
		echo "Required device initialization marker missing: $marker" | tee -a "$LOG"
		exit 1
	fi
done

if grep -Eq "can't open /dev/(null|ttyAMA0)" "$LOG"; then
	echo "Device-open errors remain; this is not a successful console boot test." | tee -a "$LOG"
	exit 1
fi

if grep -Fq 'login:' "$LOG"; then
	echo "Serial login prompt observed." | tee -a "$LOG"
else
	echo "Serial login prompt not observed; review the log." | tee -a "$LOG"
	exit 1
fi

if [[ "$QEMU_STATUS" -eq 0 || "$QEMU_STATUS" -eq 130 ]]; then
	exit 0
fi
exit "$QEMU_STATUS"
