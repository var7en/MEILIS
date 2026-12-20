#include "early.h"
#include "task_defs.h"

enum {
    L2_ENTRIES = 256,
    L1_COARSE = 1,
    L2_SMALL = 2,
    L2_XN = 1,
    L2_NORMAL_UNCACHED = 1u << 6,
    L2_USER_RO = (1u << 9) | (2u << 4),
    L2_USER_RW = 3u << 4,
};

static _Alignas(16384) uint32_t task_root[MMU_L1_ENTRIES];
static _Alignas(1024) uint32_t task_pages[L2_ENTRIES];
extern char user_image_start[], user_demo[], user_bad_call[], user_guard_read[],
            user_code_write[], user_kernel_read[], user_service[];
extern uint64_t enter_user_task(uintptr_t entry, uintptr_t stack, uint32_t argument);

struct task_case {
    const char *entry;
    uint32_t argument, expected_status, expected_value;
    const char *success;
};

static const struct task_case demos[] = {
    {user_demo, 10, TASK_OK, 17, "task: user exit result=17 stack=released"},
    {user_demo, 20, TASK_OK, 27, "task: user exit result=27 stack=released"},
};

static const struct task_case checks[] = {
    {user_bad_call, 0, TASK_BAD_CALL, 0, "task check: unsupported call rejected"},
    {user_guard_read, 0, TASK_UNMAPPED_READ, TASK_GUARD_VA, "task check: unmapped read rejected"},
    {user_code_write, 0, TASK_EXECUTABLE_WRITE, TASK_CODE_VA, "task check: RX write rejected"},
    {user_kernel_read, 0, TASK_KERNEL_READ, MMU_IMAGE_SECTION, "task check: kernel read rejected"},
};

static void map_task(uintptr_t code, uintptr_t stack, struct mmu_context *previous)
{
    const unsigned slot = TASK_CODE_VA >> MMU_SECTION_SHIFT;
    task_root[MMU_IMAGE_SECTION >> MMU_SECTION_SHIFT] = MMU_IMAGE_SECTION | MMU_KERNEL_SECTION;
    task_root[GIC_BASE >> MMU_SECTION_SHIFT] = GIC_BASE | MMU_KERNEL_DEVICE;
    task_root[slot] = (uintptr_t)task_pages | L1_COARSE;
    task_pages[0] = code | L2_SMALL | L2_NORMAL_UNCACHED | L2_USER_RO;
    task_pages[1] = stack | L2_SMALL | L2_NORMAL_UNCACHED | L2_USER_RW | L2_XN;
    mmu_enter(task_root, previous);
}

static void unmap_task(const struct mmu_context *previous)
{
    mmu_leave(previous);
    task_root[TASK_CODE_VA >> MMU_SECTION_SHIFT] = 0;
    task_pages[0] = 0;
    task_pages[1] = 0;
}

static bool run_mapped(struct page_pool *pool, uintptr_t code, uintptr_t offset, uint32_t argument,
                       unsigned owner, uint64_t *result)
{
    if (code % PAGE_SIZE || offset >= PAGE_SIZE || offset % 4)
        return false;

    const struct page_stats before = pages_stats(pool);
    const uintptr_t stack = pages_acquire(pool, owner);
    if (!stack)
        return false;

    struct mmu_context previous;
    map_task(code, stack, &previous);
    task_timer_start(timer_frequency() >> 3, true);
    *result = enter_user_task(TASK_CODE_VA + offset, TASK_STACK_TOP, argument);
    if (task_timer_finish())
        *result = TASK_TIMEOUT;
    unmap_task(&previous);

    const bool released = pages_release(pool, owner, stack);
    const struct page_stats after = pages_stats(pool);
    const bool accounted = before.free == after.free && before.used == after.used &&
                           before.reserved == after.reserved;
    return released && accounted;
}

bool task_run(struct page_pool *pool, bool check)
{
    const struct task_case *cases = check ? checks : demos;
    const unsigned count = check ? sizeof(checks) / sizeof(checks[0]) : sizeof(demos) / sizeof(demos[0]);
    for (unsigned i = 0; i < count; ++i) {
        const uintptr_t code = (uintptr_t)user_image_start;
        uint64_t result;
        if (!run_mapped(pool, code, (uintptr_t)cases[i].entry - code, cases[i].argument, 3 + i, &result) ||
            (uint32_t)result != cases[i].expected_status ||
            (uint32_t)(result >> 32) != cases[i].expected_value)
            return false;
        console_line(cases[i].success);
    }
    return true;
}

bool task_run_service(struct page_pool *pool, uint32_t argument, uint32_t *result)
{
    const uintptr_t code = (uintptr_t)user_image_start;
    uint64_t raw;
    if (!run_mapped(pool, code, (uintptr_t)user_service - code, argument,
                    20 + argument, &raw) || (uint32_t)raw != TASK_OK)
        return false;
    *result = (uint32_t)(raw >> 32);
    if (argument == 6 && *result != 0x534c4943u)
        return false;
    *result = (uint32_t)raw;
    return true;
}

enum image_result task_run_image(struct page_pool *pool, const uint8_t *bytes, uint32_t length,
                                 uint32_t *exit_code)
{
    const unsigned owner = 8; /* private synchronous init-image launch */
    if (!length || length > PAGE_SIZE || length % 4)
        return IMAGE_FAILED;
    const uintptr_t code = pages_acquire(pool, owner);
    if (!code)
        return IMAGE_FAILED;
    uint8_t *page = (uint8_t *)code;
    for (uint32_t i = 0; i < length; ++i)
        page[i] = bytes[i];

    uint64_t result;
    const bool ran = run_mapped(pool, code, 0, 0, owner, &result);
    const bool released = pages_release(pool, owner, code);
    if (!ran || !released)
        return IMAGE_FAILED;
    if ((uint32_t)result == TASK_TIMEOUT)
        return IMAGE_TIMED_OUT;
    if ((uint32_t)result != TASK_OK)
        return IMAGE_FAILED;
    *exit_code = result >> 32;
    return IMAGE_EXITED;
}

enum { LAUNCH_OWNER = 9 };
uint32_t launcher_context[17]; /* shared with task_entry.S */
extern uint64_t resume_user_task(void);

static uintptr_t launch_page, launch_stack;
static uint32_t launch_budget;
static bool launch_paused;

bool task_launch_active(void)
{
    return launch_page != 0;
}

bool task_launch_begin(struct page_pool *pool, const uint8_t *bytes, uint32_t length)
{
    if (task_launch_active() || !length || length > PAGE_SIZE || length % 4)
        return false;
    const uintptr_t code = pages_acquire(pool, LAUNCH_OWNER);
    if (!code)
        return false;
    launch_stack = pages_acquire(pool, LAUNCH_OWNER);
    if (!launch_stack) {
        pages_release(pool, LAUNCH_OWNER, code);
        return false;
    }
    for (uint32_t i = 0; i < length; ++i)
        ((uint8_t *)code)[i] = bytes[i];

    launch_page = code;
    launch_budget = timer_frequency() >> 3;
    launch_paused = false;
    return true;
}

enum image_result task_launch_step(struct page_pool *pool, uint32_t *exit_code)
{
    if (!task_launch_active())
        return IMAGE_FAILED;
    const uint32_t quantum = timer_frequency() >> 10;
    const bool final = launch_budget <= quantum;
    const uint32_t interval = final ? launch_budget : quantum;
    struct mmu_context previous;
    map_task(launch_page, launch_stack, &previous);
    task_timer_start(interval, final);
    const uint64_t result = launch_paused ? resume_user_task() :
                                          enter_user_task(TASK_CODE_VA, TASK_STACK_TOP, 0);
    const bool expired = task_timer_finish();
    unmap_task(&previous);

    const uint32_t status = expired ? TASK_TIMEOUT : (uint32_t)result;
    if (status == TASK_PAUSED) {
        launch_budget -= interval;
        launch_paused = true;
        return IMAGE_RUNNING;
    }

    if (!task_launch_close(pool))return IMAGE_FAILED;
    if (status == TASK_TIMEOUT)
        return IMAGE_TIMED_OUT;
    if (status != TASK_OK)
        return IMAGE_FAILED;
    *exit_code = result >> 32;
    return IMAGE_EXITED;
}

// Only called between User-mode intervals when the kernel mapping is restored.
bool task_launch_close(struct page_pool *pool)
{
    if(!task_launch_active())return false;
    bool stack=pages_release(pool,LAUNCH_OWNER,launch_stack);
    bool code=pages_release(pool,LAUNCH_OWNER,launch_page);
    launch_stack=launch_page=launch_budget=0;launch_paused=false;
    for(unsigned i=0;i<17;i++)launcher_context[i]=0;
    return stack&&code;
}
