#include "early.h"
#include "task_defs.h"

#ifdef MEILIS_SUPERVISOR_SLICE

enum {
    CONTROL_VERSION = 1, CONTROL_BYTES = 16,
    CONTROL_BOOTSTRAP = 1, CONTROL_READY = 2, CONTROL_FAULT = 3, CONTROL_ADVANCE = 4,
    OUT_OK = 0, OUT_DENIED = 1, OUT_INVALID = 2, OUT_REVOKED = 3,
    TOKEN_ONE = 0x00010001u, TOKEN_TWO = 0x00010002u,
};

enum { STOPPED, STARTING, RUNNING, BACKOFF, FAILED };
static uint32_t state;
static uint32_t attempts;
static bool first_live;
static bool second_live;

static uint64_t reply(uint32_t status, uint32_t value)
{
    return (uint64_t)status | ((uint64_t)value << 32);
}

uint64_t supervisor_svc(uintptr_t request, uint32_t length)
{
    volatile uint32_t *user;
    uint32_t version, opcode, token;
    if (length != CONTROL_BYTES || request < TASK_CODE_VA + PAGE_SIZE ||
        request > TASK_STACK_TOP - CONTROL_BYTES) return reply(OUT_INVALID, 0);
    user = (volatile uint32_t *)request;
    version = user[0]; opcode = user[1]; token = user[2];
    if (version != CONTROL_VERSION) return reply(OUT_INVALID, 0);
    if (opcode == CONTROL_BOOTSTRAP) {
        if (state != STOPPED || token) return reply(OUT_DENIED, 0);
        state = STARTING; attempts = 1; first_live = true; user[3] = TOKEN_ONE;
        return reply(OUT_OK, user[3]);
    }
    if (opcode == CONTROL_READY) {
        if ((!first_live || token != TOKEN_ONE) && (!second_live || token != TOKEN_TWO))
            return reply(OUT_REVOKED, 0);
        if (state != STARTING && state != RUNNING) return reply(OUT_DENIED, 0);
        state = RUNNING;
        return reply(OUT_OK, 0);
    }
    if (opcode == CONTROL_FAULT) {
        if ((!first_live || token != TOKEN_ONE) && (!second_live || token != TOKEN_TWO))
            return reply(OUT_REVOKED, 0);
        if (state != STARTING && state != RUNNING) return reply(OUT_DENIED, 0);
        first_live = false; second_live = false;
        state = attempts < 2 ? BACKOFF : FAILED;
        return reply(OUT_OK, 0);
    }
    if (opcode != CONTROL_ADVANCE) return reply(OUT_INVALID, 0);
    if (state != BACKOFF) return reply(OUT_DENIED, 0);
    ++attempts; state = STARTING; second_live = true; user[3] = TOKEN_TWO;
    return reply(OUT_OK, user[3]);
}

static bool run_case(struct page_pool *pool, uint32_t argument, uint32_t expected_status,
                     uint32_t expected_value)
{
    uint32_t status = 0;
    uint64_t raw;
    if (!task_run_supervisor(pool, argument, &raw)) return false;
    status = (uint32_t)raw;
    return status == expected_status && (uint32_t)(raw >> 32) == expected_value;
}

bool supervisor_slice_run(struct page_pool *pool)
{
    state = STOPPED; attempts = 0; first_live = false; second_live = false;
    if (!run_case(pool, 0, OUT_REVOKED, 0)) { console_line("MEILIS STAGE07 FAIL before"); return false; }
    if (!run_case(pool, 1, OUT_INVALID, 0)) { console_line("MEILIS STAGE07 FAIL version"); return false; }
    if (!run_case(pool, 2, OUT_INVALID, 0)) { console_line("MEILIS STAGE07 FAIL opcode"); return false; }
    if (!run_case(pool, 3, OUT_INVALID, 0)) { console_line("MEILIS STAGE07 FAIL length"); return false; }
    if (!run_case(pool, 4, OUT_INVALID, 0)) { console_line("MEILIS STAGE07 FAIL pointer"); return false; }
    if (!run_case(pool, 5, OUT_OK, TOKEN_ONE)) { console_line("MEILIS STAGE07 FAIL boot"); return false; }
    if (!run_case(pool, 6, OUT_OK, 0)) { console_line("MEILIS STAGE07 FAIL ready-one"); return false; }
    if (!run_case(pool, 7, OUT_OK, 0)) { console_line("MEILIS STAGE07 FAIL fault-one"); return false; }
    if (!run_case(pool, 8, OUT_DENIED, 0)) { console_line("MEILIS STAGE07 FAIL early"); return false; }
    if (!run_case(pool, 9, OUT_OK, TOKEN_TWO)) { console_line("MEILIS STAGE07 FAIL restart"); return false; }
    if (!run_case(pool, 10, OUT_REVOKED, 0)) { console_line("MEILIS STAGE07 FAIL stale-ready"); return false; }
    if (!run_case(pool, 11, OUT_OK, 0)) { console_line("MEILIS STAGE07 FAIL ready-two"); return false; }
    if (!run_case(pool, 12, OUT_OK, 0)) { console_line("MEILIS STAGE07 FAIL fault-two"); return false; }
    if (!run_case(pool, 13, OUT_DENIED, 0)) { console_line("MEILIS STAGE07 FAIL exhausted"); return false; }
    if (!run_case(pool, 14, OUT_REVOKED, 0)) { console_line("MEILIS STAGE07 FAIL stale-fault"); return false; }
    if (!task_run(pool, true)) { console_line("MEILIS STAGE07 FAIL protections"); return false; }
    console_line("MEILIS STAGE07 SUPERVISOR SLICE PASS");
    return true;
}

#endif
