#include "early.h"

enum {
    PROBE_SECTION = 0x40500000,
    UART_SECTION = 0x09000000,
    SECTION_DESCRIPTOR = 2,
    PRIVILEGED_RW = 1u << 10,
    READ_ONLY = 1u << 15,
    NORMAL_UNCACHED = 1u << 12,
    DEVICE = 1u << 2,
    SHAREABLE = 1u << 16,
    EXECUTE_NEVER = 1u << 4,
};

static _Alignas(16384) uint32_t table[MMU_L1_ENTRIES];
extern unsigned probe_translation(uintptr_t address);
extern unsigned probe_write_permission(uintptr_t address, uint32_t value);

static void write_sctlr(uint32_t control)
{
    __asm__ volatile("dsb sy\nmcr p15, 0, %0, c1, c0, 0\nisb" :: "r"(control) : "memory");
}

void mmu_enter(const uint32_t *root, struct mmu_context *previous)
{
    const uint32_t zero = 0, client_domain_zero = 1;
    __asm__ volatile(
        "mrc p15, 0, %0, c2, c0, 2\n"
        "mrc p15, 0, %1, c2, c0, 0\n"
        "mrc p15, 0, %2, c3, c0, 0\n"
        "mrc p15, 0, %3, c1, c0, 0"
        : "=r"(previous->ttbcr), "=r"(previous->ttbr0),
          "=r"(previous->dacr), "=r"(previous->sctlr));
    __asm__ volatile(
        "dsb sy\n"
        "mcr p15, 0, %0, c2, c0, 2\n"
        "mcr p15, 0, %1, c2, c0, 0\n"
        "mcr p15, 0, %2, c3, c0, 0\n"
        "mcr p15, 0, %0, c8, c7, 0\n"
        "dsb sy\nisb"
        :: "r"(zero), "r"(root), "r"(client_domain_zero) : "memory");
    write_sctlr((previous->sctlr & ~((1u << 28) | (1u << 29))) | (1u << 23) | 1u);
}

void mmu_leave(const struct mmu_context *previous)
{
    const uint32_t zero = 0;
    write_sctlr(previous->sctlr);
    __asm__ volatile(
        "mcr p15, 0, %0, c2, c0, 2\n"
        "mcr p15, 0, %1, c2, c0, 0\n"
        "mcr p15, 0, %2, c3, c0, 0\n"
        "mcr p15, 0, %3, c8, c7, 0\n"
        "dsb sy\nisb"
        :: "r"(previous->ttbcr), "r"(previous->ttbr0), "r"(previous->dacr), "r"(zero) : "memory");
}

enum translation_result translation_self_check(const volatile struct boot_record *record)
{
    /* Private short-descriptor experiment under masked IRQs, with caches off.
       The linked image (including stacks, vectors and the L1 table) is kept
       in a single identity section until the MMU is switched off again. */
    table[MMU_IMAGE_SECTION >> MMU_SECTION_SHIFT] = MMU_IMAGE_SECTION | MMU_KERNEL_SECTION;
    table[UART_SECTION >> MMU_SECTION_SHIFT] =
        UART_SECTION | SECTION_DESCRIPTOR | PRIVILEGED_RW | DEVICE | SHAREABLE | EXECUTE_NEVER;
    /* Test a private copy of the validated map. Reserve its backing page in
       the handoff; the one-MiB mapping itself exists only during this probe. */
    volatile struct boot_record *copy = (volatile struct boot_record *)(uintptr_t)MAP_PROBE_BASE;
    volatile uint8_t *target = (volatile uint8_t *)copy;
    const volatile uint8_t *source = (const volatile uint8_t *)record;
    for (unsigned i = 0; i < sizeof(*record); ++i)
        target[i] = source[i];
    uint32_t map_flags = SECTION_DESCRIPTOR | PRIVILEGED_RW | NORMAL_UNCACHED | EXECUTE_NEVER;
#ifndef TEST_MMU_MAP_WRITABLE
    map_flags |= READ_ONLY;
#endif
    table[MAP_PROBE_BASE >> MMU_SECTION_SHIFT] = MAP_PROBE_BASE | map_flags;
#ifdef TEST_MMU_MAPPED
    table[PROBE_SECTION >> MMU_SECTION_SHIFT] =
        PROBE_SECTION | SECTION_DESCRIPTOR | PRIVILEGED_RW | NORMAL_UNCACHED | EXECUTE_NEVER;
#endif
    struct mmu_context previous;
    mmu_enter(table, &previous);
    const volatile uint32_t *live_table = table;
    const bool live = live_table[MMU_IMAGE_SECTION >> MMU_SECTION_SHIFT] ==
        (MMU_IMAGE_SECTION | MMU_KERNEL_SECTION);
    const bool fault = probe_translation(PROBE_SECTION) == 1;
    const bool map_readable = copy->magic == record->magic &&
        copy->ram.base == record->ram.base && copy->count == record->count;
    const bool write_rejected = probe_write_permission(MAP_PROBE_BASE, 0) == 1;
    const bool map_unchanged = copy->magic == record->magic;
    mmu_leave(&previous);
    if (!live || !fault)
        return TRANSLATION_FAILED;
    return map_readable && write_rejected && map_unchanged ? TRANSLATION_OK : MAP_PROTECTION_FAILED;
}
