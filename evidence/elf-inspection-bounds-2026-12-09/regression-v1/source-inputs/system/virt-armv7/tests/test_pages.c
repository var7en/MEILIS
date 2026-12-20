#define _DARWIN_C_SOURCE
#include "early.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

enum { MAX_MAPPING = 16 * PAGE_SIZE };
static uint8_t expected[MAX_MAPPING], saved[MAX_MAPPING];
static uint8_t *mapping;
static size_t mapping_bytes, pool_offset;
static uint32_t owners[POOL_PAGES], mask;
static struct page_pool pool;
static struct boot_record record;

static void verify(void)
{
    assert(pool.reserved_mask == mask);
    assert(!memcmp(pool.owner, owners, sizeof owners));
    assert(!memcmp(mapping, expected, mapping_bytes));
    struct page_stats stats = pages_stats(&pool);
    unsigned free_pages = 0, used = 0, reserved = 0;
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if (mask & (1u << i)) ++reserved;
        else if (owners[i]) ++used;
        else ++free_pages;
    }
    assert(stats.free == free_pages && stats.used == used && stats.reserved == reserved);
    if (mask & 2u) assert(pages_invariants(&pool, &record));
}

static void reset(unsigned reserved)
{
    mask = reserved;
    memset(&record, 0, sizeof record);
    record.ram = (struct range){RAM_BASE, RAM_END - RAM_BASE};
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if (mask & (1u << i))
            record.reserved[record.count++] = (struct range){EARLY_POOL_BASE + i * PAGE_SIZE, PAGE_SIZE};
    }
    for (size_t i = 0; i < mapping_bytes; ++i)
        mapping[i] = expected[i] = (uint8_t)(0xa5u ^ (i * 17u + i / 251u));
    uint32_t guard = EARLY_POOL_GUARD;
    memcpy(mapping + pool_offset + PAGE_SIZE, &guard, sizeof guard);
    memcpy(expected + pool_offset + PAGE_SIZE, &guard, sizeof guard);
    memset(owners, 0, sizeof owners);
    memset(&pool, 0xa7, sizeof pool);
    pages_init(&pool, &record);
    verify();
}

static void dirty(unsigned index, unsigned salt)
{
    assert(owners[index] && !(mask & (1u << index)));
    for (unsigned i = 0; i < PAGE_SIZE; ++i) {
        uint8_t value = (uint8_t)(1u + (i * 29u + salt) % 255u);
        mapping[pool_offset + index * PAGE_SIZE + i] = value;
        expected[pool_offset + index * PAGE_SIZE + i] = value;
    }
}

static uintptr_t acquire(uint32_t owner)
{
    uintptr_t want = 0;
    if (owner) {
        for (unsigned i = 0; i < POOL_PAGES; ++i) {
            if (!(mask & (1u << i)) && !owners[i]) {
                want = EARLY_POOL_BASE + i * PAGE_SIZE;
                owners[i] = owner;
                memset(expected + pool_offset + i * PAGE_SIZE, 0, PAGE_SIZE);
                break;
            }
        }
    }
    uintptr_t got = pages_acquire(&pool, owner);
    assert(got == want);
    verify();
    return got;
}

static bool release(uint32_t owner, uintptr_t base)
{
    bool want = false;
    if (owner && base >= EARLY_POOL_BASE && base < EARLY_POOL_END && !(base % PAGE_SIZE)) {
        unsigned index = (unsigned)((base - EARLY_POOL_BASE) / PAGE_SIZE);
        if (!(mask & (1u << index)) && owners[index] == owner) {
            want = true;
            owners[index] = 0;
            memset(expected + pool_offset + index * PAGE_SIZE, 0, PAGE_SIZE);
        }
    }
    bool got = pages_release(&pool, owner, base);
    assert(got == want);
    verify();
    return got;
}

static void deny(uint32_t owner, uintptr_t base)
{
    struct page_pool before = pool;
    memcpy(saved, mapping, mapping_bytes);
    assert(!pages_release(&pool, owner, base));
    assert(!memcmp(&pool, &before, sizeof pool));
    assert(!memcmp(mapping, saved, mapping_bytes));
    verify();
}

static void directed(void)
{
    const uintptr_t bad[] = {0, EARLY_POOL_BASE - 1u, EARLY_POOL_BASE - PAGE_SIZE,
        EARLY_POOL_END, EARLY_POOL_END + PAGE_SIZE, UINTPTR_MAX,
        UINTPTR_MAX & ~(uintptr_t)(PAGE_SIZE - 1u)};
    for (unsigned reserved = 0; reserved < 16; ++reserved) {
        reset(reserved);
        assert(!acquire(0));
        for (unsigned i = 0; i < POOL_PAGES; ++i) {
            if (!(mask & (1u << i))) {
                assert(acquire(i + 1));
                dirty(i, i + reserved);
            }
        }
        assert(!acquire(UINT32_MAX));
        for (unsigned i = 0; i < sizeof bad / sizeof *bad; ++i) deny(1, bad[i]);
        for (unsigned i = 0; i < POOL_PAGES; ++i) {
            uintptr_t base = EARLY_POOL_BASE + i * PAGE_SIZE;
            deny(0, base);
            deny(UINT32_MAX, base);
            deny(i + 1, base + 1);
            deny(i + 1, base + PAGE_SIZE - 1);
            if (mask & (1u << i)) {
                deny(i + 1, base);
                pool.owner[i] = i + 1;
                struct page_pool before = pool;
                memcpy(saved, mapping, mapping_bytes);
                assert(!pages_release(&pool, i + 1, base));
                assert(!memcmp(&pool, &before, sizeof pool));
                assert(!memcmp(mapping, saved, mapping_bytes));
                pool.owner[i] = 0;
                verify();
            } else {
                deny(i + 2, base);
                assert(release(i + 1, base));
                deny(i + 1, base);
            }
        }
        for (unsigned i = 0; i < POOL_PAGES; ++i) {
            if (!(mask & (1u << i))) {
                assert(acquire(UINT32_MAX) == EARLY_POOL_BASE + i * PAGE_SIZE);
                dirty(i, reserved + 700);
            }
        }
        for (unsigned i = 0; i < POOL_PAGES; ++i) {
            if (!(mask & (1u << i))) assert(release(UINT32_MAX, EARLY_POOL_BASE + i * PAGE_SIZE));
        }
    }
    reset(2);
    assert(acquire(1) == EARLY_POOL_BASE);
    dirty(0, 123);
    for (unsigned offset = 1; offset < PAGE_SIZE; ++offset) deny(1, EARLY_POOL_BASE + offset);
    assert(release(1, EARLY_POOL_BASE));
    puts("directed 16 reservation masks full-page acquire/release wipe reuse owners double-free all 4095 offsets denials canaries PASS");
}

static uint32_t random_word(uint32_t *state)
{
    *state ^= *state << 13;
    *state ^= *state >> 17;
    *state ^= *state << 5;
    return *state;
}

static void corpus(uint32_t seed)
{
    uint32_t state = seed;
    unsigned accepted = 0, denied = 0, dirtied = 0;
    reset(2);
    for (unsigned step = 0; step < 100000; ++step) {
        uint32_t value = random_word(&state);
        unsigned index = (value >> 12) % POOL_PAGES;
        uint32_t owner = (value >> 20) % 6;
        uintptr_t base = EARLY_POOL_BASE + index * PAGE_SIZE;
        if (step && step % 997 == 0) reset((random_word(&state) & 15u) | 2u);
        switch (value % 5u) {
        case 0:
            if (acquire(owner)) ++accepted; else ++denied;
            break;
        case 1:
            if (release(owner, base)) ++accepted; else ++denied;
            break;
        case 2:
            if (owners[index]) {
                dirty(index, value);
                ++dirtied;
            }
            verify();
            break;
        case 3:
            deny(owner, base + 1u + (value >> 4) % (PAGE_SIZE - 1u));
            ++denied;
            break;
        default:
            if (release(owners[index], base)) ++accepted; else ++denied;
            break;
        }
    }
    assert(accepted > 1000 && denied > 1000 && dirtied > 1000);
    printf("corpus seed=%u steps=100000 accepted=%u denied=%u dirtied=%u full-state-byte-compare PASS\n", seed, accepted, denied, dirtied);
}

int main(void)
{
    long host_page = sysconf(_SC_PAGESIZE);
    assert(host_page >= PAGE_SIZE && host_page <= 4 * PAGE_SIZE);
    assert(EARLY_POOL_BASE % (uintptr_t)host_page == 0);
    pool_offset = (size_t)host_page;
    mapping_bytes = POOL_PAGES * PAGE_SIZE + 2 * pool_offset;
    assert(mapping_bytes <= MAX_MAPPING);
    void *hint = (void *)(uintptr_t)(EARLY_POOL_BASE - pool_offset);
    mapping = mmap(hint, mapping_bytes, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE, -1, 0);
    if (mapping == MAP_FAILED || mapping != hint) {
        if (mapping != MAP_FAILED) assert(!munmap(mapping, mapping_bytes));
        fputs("fixture mapping unavailable; no MAP_FIXED fallback\n", stderr);
        return 2;
    }
    assert((uintptr_t)mapping + pool_offset == EARLY_POOL_BASE);
    directed();
    reset(2);
    assert(pages_self_check(&pool));
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if (!(mask & (1u << i))) memset(expected + pool_offset + i * PAGE_SIZE, 0, PAGE_SIZE);
    }
    verify();
    puts("exact boot pages_self_check reserved and adjacent canaries PASS");
    corpus(0x50414731u);
    corpus(0x50414732u);
    assert(!munmap(mapping, mapping_bytes));
    puts("EARLY PAGES host PASS");
    return 0;
}
