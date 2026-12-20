#include "early.h"

_Static_assert(sizeof(struct boot_record) <= 256, "record exceeds the private linker slot");

static _Noreturn void fail(const char *message)
{
    console_line(message);
    stop();
}

static bool covers(const volatile struct range *range, uintptr_t start, uintptr_t end)
{
    return range->base <= start && range->base + range->size >= end;
}

static const volatile struct boot_record *validate(uintptr_t address)
{
    const uintptr_t limit = (uintptr_t)handoff_end;
    if (address < (uintptr_t)handoff_start || address >= limit ||
        address % _Alignof(struct boot_record) || limit - address < sizeof(struct boot_record))
        fail("MEILIS ERROR HANDOFF_POINTER");
    const volatile struct boot_record *record = (const volatile struct boot_record *)address;
    if (record->magic != BOOT_MAGIC || record->version != 0 ||
        record->length != sizeof(*record) || record->profile != VIRT_PROFILE ||
        record->count > MAX_RESERVES || record->ram.base != RAM_BASE ||
        record->ram.size != RAM_END - RAM_BASE)
        fail("MEILIS ERROR HANDOFF_HEADER");

    bool platform_covered = false, image_covered = false, map_probe_covered = false;
    bool display_covered = false;
    for (uint32_t i = 0; i < record->count; ++i) {
        const volatile struct range *range = &record->reserved[i];
        const uint32_t start = range->base, size = range->size;
        if (!size || start < RAM_BASE || start >= RAM_END || size > RAM_END - start)
            fail("MEILIS ERROR HANDOFF_RANGE");
        const uint32_t end = start + size;
        for (uint32_t j = 0; j < i; ++j) {
            const volatile struct range *prior = &record->reserved[j];
            if (start < prior->base + prior->size && prior->base < end)
                fail("MEILIS ERROR HANDOFF_OVERLAP");
        }
        platform_covered |= covers(range, RAM_BASE, (uintptr_t)image_start);
        image_covered |= covers(range, (uintptr_t)image_start, (uintptr_t)image_end);
        map_probe_covered |= covers(range, MAP_PROBE_BASE, MAP_PROBE_BASE + PAGE_SIZE);
        display_covered |= covers(range, FRAMEBUFFER_BASE, FRAMEBUFFER_BASE + FRAMEBUFFER_BYTES);
    }
    if (!platform_covered || !image_covered || !map_probe_covered || !display_covered)
        fail("MEILIS ERROR HANDOFF_COVERAGE");
    return record;
}

_Noreturn void kernel_entry(uintptr_t address)
{
    const uint64_t boot_ticks = timer_ticks();
    const volatile struct boot_record *record = validate(address);
    console_line("MEILIS HANDOFF OK");
    if (probe_undefined() != 1)
        fail("MEILIS ERROR VECTOR");
    console_line("MEILIS VECTOR OK");
    struct page_pool pool;
    pages_init(&pool, record);
    if (!pages_self_check(&pool) || !pages_invariants(&pool, record))
        fail("MEILIS ERROR PAGES");
    console_line("MEILIS PAGES OK");
    if (!timer_self_check())
        fail("MEILIS ERROR TIMER");
    console_line("MEILIS TIMER IRQ OK");
    const enum translation_result translation = translation_self_check(record);
    if (translation == TRANSLATION_FAILED)
        fail("MEILIS ERROR MMU");
    if (translation == MAP_PROTECTION_FAILED)
        fail("MEILIS ERROR MAP_PROTECTION");
    console_line("MEILIS MMU FAULT OK");
    console_line("MEILIS MEMORY MAP RO OK");
    if (!supervisor_slice_run(&pool))
        fail("MEILIS ERROR STAGE07_SUPERVISOR");
    if (!init_image_validate())
        fail("MEILIS ERROR INIT_IMAGE");
    console_line("MEILIS INIT IMAGE OK");
    screen_init(&pool);
    console_line("MEILIS VIRTUAL BOOT OK");
    console_run(record, &pool, boot_ticks);
}
