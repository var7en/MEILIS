#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EXT="$ROOT/buildroot-external"
BUILDROOT_SRC="${BUILDROOT_SRC:-}"
BUILDROOT_OUT="${BUILDROOT_OUT:-$ROOT/output}"

if [[ -z "$BUILDROOT_SRC" || ! -f "$BUILDROOT_SRC/Makefile" ]]; then
	echo "Set BUILDROOT_SRC to an already available Buildroot source tree." >&2
	echo "This script does not download Buildroot." >&2
	exit 2
fi

if [[ -e "$BUILDROOT_OUT/.config" ]]; then
	echo "Refusing to overwrite existing Buildroot config: $BUILDROOT_OUT/.config" >&2
	echo "Choose a new BUILDROOT_OUT or back up the config yourself." >&2
	exit 2
fi

mkdir -p "$BUILDROOT_OUT"
make -C "$BUILDROOT_SRC" O="$BUILDROOT_OUT" BR2_EXTERNAL="$EXT" \
	qemu_arm_vexpress_defconfig
python3 "$ROOT/scripts/set-buildroot-options.py" \
	"$BUILDROOT_OUT/.config" "$ROOT"
make -C "$BUILDROOT_SRC" O="$BUILDROOT_OUT" BR2_EXTERNAL="$EXT" olddefconfig

echo "Configuration prepared at $BUILDROOT_OUT/.config"
echo "No source download or Buildroot image build was performed by this script."
