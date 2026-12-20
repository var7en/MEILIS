#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

"$HOME/.cargo/bin/cargo" build --release --locked --offline

APP="$ROOT/MEILIS.app"
mkdir -p "$APP/Contents/MacOS"
cp "$ROOT/target/release/meilis" "$APP/Contents/MacOS/meilis"
cp "$ROOT/macos/Info.plist" "$APP/Contents/Info.plist"
chmod +x "$APP/Contents/MacOS/meilis"

printf 'Created %s\n' "$APP"
