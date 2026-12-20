#define _DARWIN_C_SOURCE
#include "early.h"
#include "task_defs.h"
#include <stddef.h>
#ifdef TASK_CLEANUP_GUEST
#include "experiments/ipc/guest_support.h"
#else
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#endif

#include "task.c"

_Alignas(PAGE_SIZE) char user_image_start[PAGE_SIZE];
char user_demo[4], user_bad_call[4], user_guard_read[4], user_code_write[4], user_kernel_read[4];
static struct page_pool pool;
static struct boot_record record;
static uint8_t *mapping;
static size_t mapping_bytes, pool_offset;
static uint8_t saved[16 * PAGE_SIZE];
static const uint32_t frequency = 8192, sentinel = 0xdeadbeef;
static unsigned maps, leaves, starts, finishes, entries, resumes;
static bool mapped, timer_on, mock_expired;
static uint32_t mock_status, mock_value, last_interval;
static bool last_final;
static uintptr_t mapped_stack;
static uint8_t image_bytes[PAGE_SIZE];

void console_line(const char *text) { (void)text; }
uint32_t timer_frequency(void) { return frequency; }

void mmu_enter(const uint32_t *root, struct mmu_context *previous)
{
    assert(!mapped && !timer_on && root == task_root);
    for (unsigned i = 0; i < MMU_L1_ENTRIES; ++i) {
        uint32_t want = 0;
        if (i == MMU_IMAGE_SECTION >> MMU_SECTION_SHIFT) want = MMU_IMAGE_SECTION | MMU_KERNEL_SECTION;
        if (i == GIC_BASE >> MMU_SECTION_SHIFT) want = GIC_BASE | MMU_KERNEL_DEVICE;
        if (i == TASK_CODE_VA >> MMU_SECTION_SHIFT) want = (uint32_t)(uintptr_t)task_pages | 1u;
        assert(root[i] == want);
    }
    assert((task_pages[0] & (PAGE_SIZE - 1u)) == (2u | (1u << 6) | (1u << 9) | (2u << 4)));
    assert((task_pages[1] & (PAGE_SIZE - 1u)) == (2u | (1u << 6) | (3u << 4) | 1u));
    for (unsigned i = 2; i < L2_ENTRIES; ++i) assert(!task_pages[i]);
    unsigned stack_index = POOL_PAGES;
    for (unsigned i = 0; i < POOL_PAGES; ++i) {
        if ((task_pages[1] & ~(PAGE_SIZE - 1u)) == (uint32_t)(EARLY_POOL_BASE + i * PAGE_SIZE)) stack_index = i;
    }
    assert(stack_index < POOL_PAGES && pool.owner[stack_index]);
    mapped_stack = EARLY_POOL_BASE + stack_index * PAGE_SIZE;
    *previous = (struct mmu_context){11, 22, 33, 44};
    mapped = true;
    ++maps;
}

void mmu_leave(const struct mmu_context *previous)
{
    assert(mapped && !timer_on);
    assert(previous->ttbcr == 11 && previous->ttbr0 == 22 && previous->dacr == 33 && previous->sctlr == 44);
    mapped = false;
    ++leaves;
}

void task_timer_start(uint32_t interval, bool final)
{
    assert(mapped && !timer_on && interval);
    timer_on = true;
    last_interval = interval;
    last_final = final;
    ++starts;
}

bool task_timer_finish(void)
{
    assert(mapped && timer_on);
    timer_on = false;
    ++finishes;
    return mock_expired;
}

static uint64_t execute(void)
{
    assert(mapped && timer_on);
    memset((void *)mapped_stack, 0xc7, PAGE_SIZE);
    if (task_launch_active() && mock_status == TASK_PAUSED && !mock_expired)
        for (unsigned i = 0; i < 17; ++i) launcher_context[i] = 0x5ec00000u + i;
    return ((uint64_t)mock_value << 32) | mock_status;
}

uint64_t enter_user_task(uintptr_t entry, uintptr_t stack, uint32_t argument)
{
    assert(entry == TASK_CODE_VA && stack == TASK_STACK_TOP && !argument);
    ++entries;
    return execute();
}

uint64_t resume_user_task(void)
{
    for (unsigned i = 0; i < 17; ++i) assert(launcher_context[i] == 0x5ec00000u + i);
    ++resumes;
    return execute();
}

static void zero_page(uintptr_t base)
{
    for (unsigned i = 0; i < PAGE_SIZE; ++i) assert(!((uint8_t *)base)[i]);
}

static void unmapped(void)
{
    assert(!mapped && !timer_on && maps == leaves && starts == finishes);
    assert(!task_root[TASK_CODE_VA >> MMU_SECTION_SHIFT]);
    for (unsigned i = 0; i < L2_ENTRIES; ++i) assert(!task_pages[i]);
}

static void inactive(void)
{
    assert(!task_launch_active() && !launch_page && !launch_stack && !launch_budget && !launch_paused);
    for (unsigned i = 0; i < 17; ++i) assert(!launcher_context[i]);
    unmapped();
}

static void canaries(void)
{
    for (size_t i = 0; i < pool_offset; ++i) {
        assert(mapping[i] == 0xa5);
        assert(mapping[pool_offset + POOL_PAGES * PAGE_SIZE + i] == 0xa5);
    }
    const uint8_t *reserved = (const uint8_t *)(uintptr_t)EARLY_POOL_RESERVED;
    uint32_t guard;
    memcpy(&guard, reserved, sizeof guard);
    assert(guard == EARLY_POOL_GUARD);
    for (unsigned i = sizeof guard; i < PAGE_SIZE; ++i) assert(reserved[i] == 0xa5);
    assert(pages_invariants(&pool, &record));
}

static void reset(unsigned busy)
{
    inactive();
    memset(mapping, 0xa5, mapping_bytes);
    uint32_t guard = EARLY_POOL_GUARD;
    memcpy((void *)(uintptr_t)EARLY_POOL_RESERVED, &guard, sizeof guard);
    memset(&record, 0, sizeof record);
    record.count = 1;
    record.reserved[0] = (struct range){EARLY_POOL_RESERVED, PAGE_SIZE};
    pages_init(&pool, &record);
    for (unsigned i = 0; i < busy; ++i) {
        uintptr_t page = pages_acquire(&pool, 77);
        assert(page);
        memset((void *)page, 0x77, PAGE_SIZE);
    }
    mock_status = TASK_OK;
    mock_value = 451;
    mock_expired = false;
    canaries();
}

static void stats(unsigned used)
{
    struct page_stats s = pages_stats(&pool);
    assert(s.used == used && s.free == 3 - used && s.reserved == 1);
    canaries();
}

static void check_released(uintptr_t code, uintptr_t stack, unsigned used)
{
    inactive();
    stats(used);
    zero_page(code);
    zero_page(stack);
}

static void directed(void)
{
    reset(0);
    uint32_t value = sentinel;
    for (uint32_t length = 0; length <= PAGE_SIZE + 4; ++length) {
        if (length && length <= PAGE_SIZE && !(length % 4)) continue;
        struct page_pool before = pool;
        memcpy(saved, mapping, mapping_bytes);
        assert(!task_launch_begin(&pool, image_bytes, length));
        assert(task_run_image(&pool, image_bytes, length, &value) == IMAGE_FAILED);
        assert(value == sentinel && !memcmp(&before, &pool, sizeof pool));
        assert(!memcmp(saved, mapping, mapping_bytes));
        inactive();
    }
    uint64_t result = UINT64_MAX;
    assert(!run_mapped(&pool, EARLY_POOL_BASE + 1, 0, 0, 8, &result));
    assert(!run_mapped(&pool, EARLY_POOL_BASE, PAGE_SIZE, 0, 8, &result));
    assert(!run_mapped(&pool, EARLY_POOL_BASE, 1, 0, 8, &result));
    assert(result == UINT64_MAX);
    for (unsigned busy = 2; busy <= 3; ++busy) {
        reset(busy);
        assert(!task_launch_begin(&pool, image_bytes, PAGE_SIZE));
        inactive();
        stats(busy);
        value = sentinel;
        assert(task_run_image(&pool, image_bytes, PAGE_SIZE, &value) == IMAGE_FAILED);
        assert(value == sentinel);
        stats(busy);
        for (unsigned i = 0; i < POOL_PAGES; ++i) {
            if (pool.owner[i] == 77) {
                for (unsigned j = 0; j < PAGE_SIZE; ++j) assert(((uint8_t *)(EARLY_POOL_BASE + i * PAGE_SIZE))[j] == 0x77);
            } else if (i != 1) zero_page(EARLY_POOL_BASE + i * PAGE_SIZE);
        }
    }
    for (unsigned length = 4; length <= PAGE_SIZE; length += 4) {
        reset(0);
        assert(task_launch_begin(&pool, image_bytes, length));
        uintptr_t code = launch_page, stack = launch_stack;
        stats(2);
        assert(!memcmp((void *)code, image_bytes, length));
        for (unsigned i = length; i < PAGE_SIZE; ++i) assert(!((uint8_t *)code)[i]);
        zero_page(stack);
        struct page_pool before = pool;
        memcpy(saved, mapping, mapping_bytes);
        uintptr_t saved_code = launch_page, saved_stack = launch_stack;
        uint32_t saved_budget = launch_budget;
        assert(!task_launch_begin(&pool, image_bytes, 4));
        assert(!memcmp(&before, &pool, sizeof pool) && !memcmp(saved, mapping, mapping_bytes));
        assert(launch_page == saved_code && launch_stack == saved_stack && launch_budget == saved_budget);
        memset((void *)stack, 0xc7, PAGE_SIZE);
        for (unsigned i = 0; i < 17; ++i) launcher_context[i] = 0x5ec00000u + i;
        assert(task_launch_close(&pool));
        check_released(code, stack, 0);
        memcpy(saved, mapping, mapping_bytes);
        assert(!task_launch_close(&pool));
        assert(!memcmp(saved, mapping, mapping_bytes));
    }
    for (unsigned status = TASK_OK; status <= TASK_TIMEOUT; ++status) {
        reset(0);
        assert(task_launch_begin(&pool, image_bytes, PAGE_SIZE));
        uintptr_t code = launch_page, stack = launch_stack;
        value = sentinel;
        mock_status = status;
        enum image_result want = status == TASK_OK ? IMAGE_EXITED : status == TASK_TIMEOUT ? IMAGE_TIMED_OUT : IMAGE_FAILED;
        assert(task_launch_step(&pool, &value) == want);
        assert(value == (status == TASK_OK ? mock_value : sentinel));
        check_released(code, stack, 0);
        assert(task_launch_begin(&pool, image_bytes, 4));
        assert(task_launch_close(&pool));
        inactive();
    }
    reset(0);
    assert(task_launch_begin(&pool, image_bytes, 4));
    uintptr_t code = launch_page, stack = launch_stack;
    unsigned entered = entries, resumed = resumes;
    mock_status = TASK_PAUSED;
    for (unsigned step = 0; step < 3; ++step) {
        uint32_t budget = launch_budget;
        value = sentinel;
        assert(task_launch_step(&pool, &value) == IMAGE_RUNNING && value == sentinel);
        assert(launch_budget == budget - frequency / 1024 && launch_paused && !last_final);
        assert(last_interval == frequency / 1024);
        assert(launch_page == code && launch_stack == stack);
        stats(2);
        unmapped();
        for (unsigned i = 0; i < PAGE_SIZE; ++i) assert(((uint8_t *)stack)[i] == 0xc7);
    }
    assert(!memcmp((void *)launch_page, image_bytes, 4));
    assert(pool.owner[(launch_page - EARLY_POOL_BASE) / PAGE_SIZE] == LAUNCH_OWNER);
    assert(pool.owner[(launch_stack - EARLY_POOL_BASE) / PAGE_SIZE] == LAUNCH_OWNER);
    mock_status = TASK_OK;
    assert(task_launch_step(&pool, &value) == IMAGE_EXITED && value == 451);
    assert(entries == entered + 1 && resumes == resumed + 3);
    check_released(code, stack, 0);
    reset(0);
    assert(task_launch_begin(&pool, image_bytes, 4));
    code = launch_page; stack = launch_stack;
    mock_status = TASK_PAUSED;
    value = sentinel;
    unsigned pauses = 0;
    while (launch_budget > frequency / 1024) {
        assert(task_launch_step(&pool, &value) == IMAGE_RUNNING);
        ++pauses;
    }
    assert(pauses == 127 && launch_budget == frequency / 1024);
    mock_expired = true;
    assert(task_launch_step(&pool, &value) == IMAGE_TIMED_OUT && last_final && value == sentinel);
    check_released(code, stack, 0);
    for (unsigned mode = 0; mode < 4; ++mode) {
        reset(1);
        assert(task_launch_begin(&pool, image_bytes, 4));
        code = launch_page; stack = launch_stack;
        mock_status = TASK_PAUSED;
        assert(task_launch_step(&pool, &value) == IMAGE_RUNNING);
        if (mode == 0) assert(task_launch_close(&pool));
        else {
            mock_status = mode == 1 ? TASK_BAD_CALL : mode == 2 ? TASK_OK : UINT32_MAX;
            mock_expired = mode == 2;
            value = sentinel;
            assert(task_launch_step(&pool, &value) == (mode == 2 ? IMAGE_TIMED_OUT : IMAGE_FAILED));
            assert(value == sentinel);
        }
        check_released(code, stack, 1);
        value = sentinel;
        unsigned before_maps = maps, before_starts = starts, before_entries = entries, before_resumes = resumes;
        struct page_pool before = pool;
        memcpy(saved, mapping, mapping_bytes);
        assert(task_launch_step(&pool, &value) == IMAGE_FAILED && value == sentinel);
        assert(maps == before_maps && starts == before_starts && entries == before_entries && resumes == before_resumes);
        assert(!memcmp(&pool, &before, sizeof pool) && !memcmp(saved, mapping, mapping_bytes));
    }
    for (unsigned status = TASK_OK; status <= TASK_TIMEOUT; ++status) {
        reset(0);
        mock_status = status;
        value = sentinel;
        enum image_result want = status == TASK_OK ? IMAGE_EXITED : status == TASK_TIMEOUT ? IMAGE_TIMED_OUT : IMAGE_FAILED;
        assert(task_run_image(&pool, image_bytes, PAGE_SIZE, &value) == want);
        assert(value == (status == TASK_OK ? 451 : sentinel));
        stats(0);
        zero_page(EARLY_POOL_BASE);
        zero_page(EARLY_POOL_BASE + 2 * PAGE_SIZE);
        unmapped();
        inactive();
    }
    puts("TASK cleanup directed lengths/alloc-rollback/wipe/close/exit/fault/pause/resume/budget/timeout/recovery PASS");
}

#ifdef TASK_CLEANUP_GUEST
void guest_main(void)
{
    pool_offset = 4 * PAGE_SIZE;
    mapping_bytes = POOL_PAGES * PAGE_SIZE + 2 * pool_offset;
    mapping = (uint8_t *)(EARLY_POOL_BASE - pool_offset);
    for (unsigned i = 0; i < PAGE_SIZE; ++i) image_bytes[i] = (uint8_t)(1 + i % 255);
    directed();
    reset(0);
    uint32_t value = sentinel;
    assert(task_launch_step(&pool, &value) == IMAGE_FAILED && value == sentinel);
    inactive();
    puts("TASK cleanup ARM control-plane PASS (mock MMU/timer/User entry)");
    guest_exit(0);
}
#else
int main(int argc, char **argv)
{
    long host_page = sysconf(_SC_PAGESIZE);
    assert(host_page >= PAGE_SIZE && host_page <= 4 * PAGE_SIZE);
    pool_offset = (size_t)host_page;
    mapping_bytes = POOL_PAGES * PAGE_SIZE + 2 * pool_offset;
    assert(mapping_bytes <= sizeof saved && !(EARLY_POOL_BASE % (uintptr_t)host_page));
    void *hint = (void *)(EARLY_POOL_BASE - pool_offset);
    mapping = mmap(hint, mapping_bytes, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE, -1, 0);
    if (mapping == MAP_FAILED || mapping != hint) {
        if (mapping != MAP_FAILED) assert(!munmap(mapping, mapping_bytes));
        fputs("fixture mapping unavailable; no MAP_FIXED fallback\n", stderr);
        return 2;
    }
    for (unsigned i = 0; i < PAGE_SIZE; ++i) image_bytes[i] = (uint8_t)(1 + i % 255);
    if (argc == 2 && !strcmp(argv[1], "inactive-step")) {
        reset(0);
        uint32_t value = sentinel;
        assert(task_launch_step(&pool, &value) == IMAGE_FAILED);
        assert(value == sentinel && !maps && !starts && !entries && !resumes);
        inactive();
        puts("inactive step rejected before MMU/timer/entry PASS");
    } else {
        assert(argc == 1);
        directed();
        puts("TASK cleanup host PASS (mock MMU/timer/User entry, not enforcement)");
    }
    assert(!munmap(mapping, mapping_bytes));
    return 0;
}
#endif
