# MEILIS OS · Clean checkout / Сборка из GitHub

Use a fresh directory. The published development branch is `meilis-os`.
Для проверки не нужны локальные проекты, сохранённый Docker.raw или установленный Builder.

```sh
git clone --depth 1 --branch meilis-os https://github.com/var7en/MEILIS.git
cd MEILIS
```

## ARMv7 console / Своя система

On Linux put Python 3, clang, ld.lld and qemu-system-arm on PATH. With Debian's versioned LLVM 19 packages use `export PATH="/usr/lib/llvm-19/bin:$PATH"` if needed. On Apple Silicon the existing build path uses xcrun and rustup's rust-lld. The commands below use the tested QEMU 10 machine. For the original QEMU 11.1 profile omit the export in a fresh shell.

```sh
(
  set -eu
  cd system/virt-armv7
  out=$(mktemp -d)
  export MEILIS_QEMU_MACHINE=virt-10.0
  python3 -B image.py build --out "$out"
  MEILIS_TEST_ELF="$out/meilis.elf" python3 -B -m unittest test_binary_packers test_image_inspect
  python3 -B image.py console-test --out "$out"
  echo "$out/meilis.elf"
)
```

Ожидается `MEILIS VIRTUAL BOOT OK`, затем `meilis>`. Последняя проверка сама отправляет команды и завершает эмулятор. Для интерактивного запуска из каталога system/virt-armv7 используйте `MEILIS_QEMU_MACHINE=virt-10.0 python3 image.py run --out /path/to/output`. Для выхода нажмите Ctrl+C. Образ хранится во временной папке. Прошивка телефона не требуется.

## Builder 0.3.2

Use Node.js and npm. Rebuild the entire frontend before use. The historical dist snapshot alone lacks its JavaScript bundle.

```sh
(
  set -eu
  cd OS-BUILDER
  npm ci --ignore-scripts --no-audit --no-fund
  npm run build
)
```

Сборка создаёт dist и проверяет локализации и TypeScript. Интерфейс использует Tauri. Для отдельной проверки нативной сборки на Mac с Rust и инструментами Xcode запустите `npm run tauri:build` из OS-BUILDER на копии проекта при достаточном свободном месте. Не заменяйте установленное приложение.

## Historical Linux experiment / Docker

The independent ARMv7 console above runs without Buildroot. For the historical tools image, inspect [the original Dockerfile](../experiments/linux-boot/docker/Dockerfile). From the repository root on a Docker host with ample disk space:

```sh
docker build --platform linux/arm64 -t meilis-tools:restore-test experiments/linux-boot/docker
```

This creates a separate tools image only. The [reference directory](../docker/meilis-buildroot-reference/) contains the external tree, executable overlay init, Buildroot configuration and kernel settings. A historical rebuild also needs verified Buildroot 2026.08.2 sources, a separate writable output, the unprivileged builder and external sources at /work/buildroot-external. Use rdinit=/init. No VM disk, private logs or credentials are required for the native console test.

## Verification record · 2026-12-20

Base dafba302916103425f0ac5b95f5bdc8114d80ca7 plus Linux tool lookup, machine selection and explicit ELF test input in this change. Linux x86-64, Clang/LLD 19.1.7, QEMU 10.0.13, Cortex-A15, 512 MiB. ARM ELF entry 0x40200000, SHA-256 `871edfde26dcbe224d04a0cb8b4cfab009b552b1a62e7c3f0b191e91a3c8cd32`. The initial inspection suite lacked build/meilis.elf. With the new disposable ELF, 40 tests passed. The exact boot transcript and console test passed, including FIFO and page cleanup. Builder frontend built with Node 24.24.0 and Vite 6.4.6. Both locales had 289 keys. All 57 build.rs guest inputs were present. Desktop bundle, Docker rebuild, physical phone and full backup restoration remain unverified.

## Display capture on QEMU 10

With the same out directory and the QEMU ramfb ROM (vgabios-ramfb.bin) on the emulator firmware search path, run from system/virt-armv7:

```sh
MEILIS_QEMU_MACHINE=virt-10.0 python3 -B image.py screen-test --out "$out" --capture-dir "$out/captures"
```

Use a new capture directory. On Debian the ROM was supplied by seabios. For an unpacked toolchain we passed its directory via QEMU -L. The first attempt rejected monitor-qmp on QEMU 10, and the second lacked the ROM. The version-specific control monitor plus ROM produced boot.ppm and after-timeout.ppm and passed the display and timeout checks. The README shows a lossless PNG of boot.ppm. This check does not exercise touch input.
