# Historical Linux research environment

Buildroot 2026.08.2, ARMv7 VExpress A9. The original local tools image was meilis/buildroot-tools:2026.08.2. This directory preserves selected configurations and external sources. It does not include Docker Desktop, image layers, logs, toolchains or a complete build volume. The image tag is not a download guarantee. For a fresh isolated Buildroot tree, use the external directory as BR2_EXTERNAL and the output configuration as a reference. No rebuild verified here.

- buildroot-external/Config.in
- buildroot-external/external.desc
- buildroot-external/external.mk
- buildroot-external/package/meilis-boot-test/Config.in
- buildroot-external/package/meilis-boot-test/meilis-boot-test.mk
- buildroot-external/package/meilis-boot-test/src/main.c
- output/.config
- output/build/linux-6.18.7/.config