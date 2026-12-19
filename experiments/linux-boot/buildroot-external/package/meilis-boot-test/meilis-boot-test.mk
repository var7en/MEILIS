MEILIS_BOOT_TEST_VERSION = 1.0
MEILIS_BOOT_TEST_SITE = $(BR2_EXTERNAL_MEILIS_PATH)/package/meilis-boot-test/src
MEILIS_BOOT_TEST_SITE_METHOD = local

define MEILIS_BOOT_TEST_BUILD_CMDS
	$(TARGET_CC) $(TARGET_CFLAGS) $(TARGET_LDFLAGS) -Wall -Wextra \
		-o $(@D)/meilis-boot-test $(@D)/main.c
endef

define MEILIS_BOOT_TEST_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/meilis-boot-test \
		$(TARGET_DIR)/usr/bin/meilis-boot-test
endef

$(eval $(generic-package))
