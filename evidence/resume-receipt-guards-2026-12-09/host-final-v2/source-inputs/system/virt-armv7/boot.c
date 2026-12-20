#include "early.h"

void boot_main(void)
{
    console_init();
    console_line("MEILIS BOOT");
    struct boot_record *record = (void *)handoff_start;
    record->magic = BOOT_MAGIC;
    record->version = 0;
    record->length = sizeof(*record);
    record->profile = VIRT_PROFILE;
    record->count = 5;
    record->ram = (struct range){RAM_BASE, RAM_END - RAM_BASE};
    /* Reserve the lower RAM window (including virtual platform data) and
       the complete linked image, including handoff, metadata and stacks. */
    record->reserved[0] = (struct range){RAM_BASE, (uintptr_t)image_start - RAM_BASE};
    record->reserved[1] = (struct range){(uintptr_t)image_start,
                                        (uintptr_t)image_end - (uintptr_t)image_start};
    record->reserved[2] = (struct range){EARLY_POOL_RESERVED, PAGE_SIZE};
    record->reserved[3] = (struct range){MAP_PROBE_BASE, PAGE_SIZE};
    record->reserved[4] = (struct range){FRAMEBUFFER_BASE, FRAMEBUFFER_BYTES};
    *(volatile uint32_t *)(uintptr_t)EARLY_POOL_RESERVED = EARLY_POOL_GUARD;

    uintptr_t address = (uintptr_t)record;
#ifdef TEST_BAD_VERSION
    record->version = 1;
#elif defined(TEST_OVERLAP)
    record->reserved[2].base = (uintptr_t)image_start;
#elif defined(TEST_BAD_POINTER)
    address = (uintptr_t)handoff_end;
#elif defined(TEST_TRUNCATED)
    record->length -= sizeof(uint32_t);
#elif defined(TEST_OVERFLOW)
    record->reserved[2].size = UINT32_MAX;
#elif defined(TEST_FRAMEBUFFER_MISSING)
    record->reserved[4].base += PAGE_SIZE;
    record->reserved[4].size -= PAGE_SIZE;
#elif defined(TEST_RESERVE_MISSING)
    record->reserved[2].base = EARLY_POOL_END;
#endif
    kernel_entry(address);
}
