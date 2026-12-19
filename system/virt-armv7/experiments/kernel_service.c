#include "early.h"
#include "task_defs.h"

#ifdef MEILIS_SERVICE_SLICE

enum {
    CONTROL_VERSION = 1,
    CONTROL_BYTES = 16,
    CONTROL_BOOTSTRAP = 1,
    CONTROL_SENSITIVE = 2,
    CONTROL_OK = 0,
    CONTROL_DENIED = 1,
    CONTROL_INVALID = 2,
    CONTROL_REVOKED = 3,
    CONTROL_TOKEN = 0x00010001u,
};

static bool security_ready;
static bool token_live;

static uint64_t reply(uint32_t status, uint32_t value)
{
    return (uint64_t)status | ((uint64_t)value << 32);
}

uint64_t service_svc(uintptr_t request, uint32_t length)
{
    if (length != CONTROL_BYTES || request < TASK_CODE_VA + PAGE_SIZE ||
        request > TASK_STACK_TOP - CONTROL_BYTES)
        return reply(CONTROL_INVALID, 0);
    volatile uint32_t *user = (volatile uint32_t *)request;
    const uint32_t version = user[0];
    const uint32_t opcode = user[1];
    const uint32_t token = user[2];
    if (version != CONTROL_VERSION)
        return reply(CONTROL_INVALID, 0);
    if (opcode == CONTROL_BOOTSTRAP) {
        if (token != 0 || security_ready)
            return reply(CONTROL_DENIED, 0);
        security_ready = true;
        token_live = true;
        user[3] = CONTROL_TOKEN;
        return reply(CONTROL_OK, user[3]);
    }
    if (opcode != CONTROL_SENSITIVE)
        return reply(CONTROL_INVALID, 0);
    if (!security_ready)
        return reply(CONTROL_DENIED, 0);
    if (!token_live || token != CONTROL_TOKEN)
        return reply(CONTROL_REVOKED, 0);
    user[3] = 0x534c4943u;
    return reply(CONTROL_OK, user[3]);
}

static bool run_case(struct page_pool *pool, uint32_t argument, uint32_t expected)
{
    uint32_t value = 0;
    return task_run_service(pool, argument, &value) && value == expected;
}

bool service_slice_run(struct page_pool *pool)
{
    security_ready = false;
    token_live = false;
    if (!run_case(pool, 0, CONTROL_DENIED)) { console_line("MEILIS STAGE04 FAIL before"); return false; }
    if (!run_case(pool, 1, CONTROL_INVALID)) { console_line("MEILIS STAGE04 FAIL version"); return false; }
    if (!run_case(pool, 2, CONTROL_INVALID)) { console_line("MEILIS STAGE04 FAIL opcode"); return false; }
    if (!run_case(pool, 3, CONTROL_INVALID)) { console_line("MEILIS STAGE04 FAIL length"); return false; }
    if (!run_case(pool, 4, CONTROL_INVALID)) { console_line("MEILIS STAGE04 FAIL pointer"); return false; }
    if (!run_case(pool, 5, CONTROL_OK)) { console_line("MEILIS STAGE04 FAIL bootstrap"); return false; }
    if (!run_case(pool, 6, CONTROL_OK)) { console_line("MEILIS STAGE04 FAIL sensitive"); return false; }
    token_live = false;
    if (!run_case(pool, 7, CONTROL_REVOKED)) { console_line("MEILIS STAGE04 FAIL stale"); return false; }
    if (!task_run(pool, true)) { console_line("MEILIS STAGE04 FAIL protections"); return false; }
    console_line("MEILIS STAGE04 SERVICE SLICE PASS");
    return true;
}

#endif
