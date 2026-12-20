#include "early.h"

static uint32_t reserved_mask(const volatile struct boot_record *record)
{
    uint32_t mask = 0;
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        const uintptr_t base = EARLY_POOL_BASE + i * PAGE_SIZE;
        for (uint32_t j = 0; j < record->count; ++j) {
            const volatile struct range *range = &record->reserved[j];
            if (base < range->base + range->size && range->base < base + PAGE_SIZE)
                mask |= 1u << i;
        }
    }
    return mask;
}

void pages_init(struct page_pool *pool, const volatile struct boot_record *record)
{
    pool->reserved_mask = reserved_mask(record);
    for (unsigned i = 0; i < POOL_PAGES; ++i)
        pool->owner[i] = 0;
}

struct page_stats pages_stats(const struct page_pool *pool)
{
    struct page_stats counts = {0, 0, 0};
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if (pool->reserved_mask & (1u << i))
            ++counts.reserved;
        else if (pool->owner[i])
            ++counts.used;
        else
            ++counts.free;
    }
    return counts;
}

bool pages_invariants(const struct page_pool *pool, const volatile struct boot_record *record)
{
    if (pool->reserved_mask != reserved_mask(record))
        return false;
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if ((pool->reserved_mask & (1u << i)) && pool->owner[i])
            return false;
    }
    return *(volatile uint32_t *)(uintptr_t)EARLY_POOL_RESERVED == EARLY_POOL_GUARD;
}

uintptr_t pages_acquire(struct page_pool *pool, uint32_t owner)
{
    if (!owner)
        return 0;
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if (!pool->owner[i] && !(pool->reserved_mask & (1u << i))) {
            const uintptr_t base = EARLY_POOL_BASE + i * PAGE_SIZE;
            volatile uint32_t *data = (volatile uint32_t *)base;
            for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word)
                data[word] = 0;
            pool->owner[i] = owner;
            return base;
        }
    }
    return 0;
}

bool pages_release(struct page_pool *pool, uint32_t owner, uintptr_t base)
{
    if (!owner || base < EARLY_POOL_BASE || base >= EARLY_POOL_END || base % PAGE_SIZE)
        return false;
    const unsigned index = (base - EARLY_POOL_BASE) / PAGE_SIZE;
    if ((pool->reserved_mask & (1u << index)) || pool->owner[index] != owner)
        return false;
    volatile uint32_t *data = (volatile uint32_t *)base;
    for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word)
        data[word] = 0;
    pool->owner[index] = owner;
    return true;
}

bool pages_self_check(struct page_pool *pool)
{
    const uintptr_t expected[] = {
        EARLY_POOL_BASE, EARLY_POOL_BASE + 2 * PAGE_SIZE, EARLY_POOL_BASE + 3 * PAGE_SIZE,
    };
    if (pages_acquire(pool, 0) || !(pool->reserved_mask & (1u << 1)))
        return false;
    for (unsigned i = 0; i < sizeof(expected) / sizeof(expected[0]); ++i) {
        const uintptr_t page = pages_acquire(pool, 1);
        if (page != expected[i])
            return false;
        volatile uint32_t *data = (volatile uint32_t *)page;
        for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word)
            data[word] = 0x4d450000u + i + word;
    }
    for (unsigned i = 0; i < sizeof(expected) / sizeof(expected[0]); ++i) {
        const volatile uint32_t *data = (const volatile uint32_t *)expected[i];
        for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word) {
            if (data[word] != 0x4d450000u + i + word)
                return false;
        }
    }
    const uintptr_t first = expected[0];
    if (pages_acquire(pool, 2) || pages_release(pool, 2, first) ||
        pages_release(pool, 1, first + 1) || pages_release(pool, 1, EARLY_POOL_END) ||
        pages_release(pool, 1, EARLY_POOL_RESERVED) || !pages_release(pool, 1, first) ||
        pages_release(pool, 1, first))
        return false;
    const volatile uint32_t *data = (const volatile uint32_t *)first;
    for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word) {
        if (data[word] != 0)
            return false;
    }
    if (pages_acquire(pool, 2) != first || pages_release(pool, 1, first))
        return false;
    for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word) {
        if (data[word] != 0)
            return false;
    }
    if (!pages_release(pool, 2, first) || !pages_release(pool, 1, expected[1]) ||
        !pages_release(pool, 1, expected[2]))
        return false;
    for (unsigned i = 0; i < sizeof(expected) / sizeof(expected[0]); ++i) {
        data = (const volatile uint32_t *)expected[i];
        for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word) {
            if (data[word] != 0)
                return false;
        }
    }
    return true;
}
