#include "early.h"
#include "task_defs.h"

#ifdef MEILIS_STORAGE_SLICE

enum {
    CONTROL_VERSION = 1,
    CONTROL_BYTES = 16,
    CONTROL_BOOTSTRAP = 1,
    CONTROL_WRITE = 2,
    CONTROL_READ = 3,
    CONTROL_INJECT_UNCERTAIN = 4,
    OUT_COMMITTED = 0,
    OUT_DENIED = 1,
    OUT_INVALID = 2,
    OUT_REVOKED = 3,
    OUT_NOT_COMMITTED = 4,
    OUT_UNCERTAIN = 5,
    WRITE_TOKEN = 0x00010001u,
    READ_TOKEN = 0x00010002u,
    VALUE = 0x53544f52u,
};

static bool security_ready;
static bool write_token_live;
static bool read_only;
static bool retry_latched;
static uint32_t committed_value;

static uint64_t reply(uint32_t outcome, uint32_t value)
{
    return (uint64_t)outcome | ((uint64_t)value << 32);
}

uint64_t storage_svc(uintptr_t request, uint32_t length)
{
    volatile uint32_t *user;
    uint32_t version;
    uint32_t opcode;
    uint32_t token;

    if (length != CONTROL_BYTES || request < TASK_CODE_VA + PAGE_SIZE ||
        request > TASK_STACK_TOP - CONTROL_BYTES)
        return reply(OUT_INVALID, 0);
    user = (volatile uint32_t *)request;
    version = user[0];
    opcode = user[1];
    token = user[2];
    if (version != CONTROL_VERSION)
        return reply(OUT_INVALID, 0);
    if (opcode == CONTROL_BOOTSTRAP) {
        if (token != 0 || security_ready)
            return reply(OUT_DENIED, 0);
        security_ready = true;
        write_token_live = true;
        user[3] = WRITE_TOKEN;
        return reply(OUT_COMMITTED, user[3]);
    }
    if (opcode != CONTROL_WRITE && opcode != CONTROL_READ &&
        opcode != CONTROL_INJECT_UNCERTAIN)
        return reply(OUT_INVALID, 0);
    if (!security_ready)
        return reply(OUT_DENIED, 0);
    if (token == READ_TOKEN && opcode == CONTROL_WRITE)
        return reply(OUT_NOT_COMMITTED, 0);
    if (!write_token_live || token != WRITE_TOKEN)
        return reply(OUT_REVOKED, 0);
    if (opcode == CONTROL_READ) {
        user[3] = committed_value;
        return reply(OUT_COMMITTED, user[3]);
    }
    if (opcode == CONTROL_INJECT_UNCERTAIN) {
        retry_latched = true;
        return reply(OUT_UNCERTAIN, 0);
    }
    if (read_only || retry_latched)
        return reply(OUT_NOT_COMMITTED, 0);
    if (user[3] != VALUE)
        return reply(OUT_NOT_COMMITTED, 0);
    committed_value = user[3];
    return reply(OUT_COMMITTED, committed_value);
}

static void service_restart(void)
{
    security_ready = false;
    write_token_live = false;
    read_only = false;
    retry_latched = false;
}

static bool run_case(struct page_pool *pool, uint32_t argument, uint32_t expected)
{
    uint32_t value = 0;
    return task_run_storage(pool, argument, &value) && value == expected;
}

bool storage_slice_run(struct page_pool *pool)
{
    service_restart();
    committed_value = 0;
    if (!run_case(pool, 0, OUT_DENIED)) { console_line("MEILIS STAGE06 FAIL before"); return false; }
    if (!run_case(pool, 1, OUT_INVALID)) { console_line("MEILIS STAGE06 FAIL version"); return false; }
    if (!run_case(pool, 2, OUT_INVALID)) { console_line("MEILIS STAGE06 FAIL opcode"); return false; }
    if (!run_case(pool, 3, OUT_INVALID)) { console_line("MEILIS STAGE06 FAIL length"); return false; }
    if (!run_case(pool, 4, OUT_INVALID)) { console_line("MEILIS STAGE06 FAIL pointer"); return false; }
    if (!run_case(pool, 5, OUT_COMMITTED)) { console_line("MEILIS STAGE06 FAIL bootstrap"); return false; }
    if (!run_case(pool, 6, OUT_COMMITTED)) { console_line("MEILIS STAGE06 FAIL commit"); return false; }
    if (!run_case(pool, 8, OUT_NOT_COMMITTED)) { console_line("MEILIS STAGE06 FAIL attenuate"); return false; }
    service_restart();
    if (!run_case(pool, 5, OUT_COMMITTED)) { console_line("MEILIS STAGE06 FAIL restart-bootstrap"); return false; }
    if (!run_case(pool, 11, OUT_COMMITTED)) { console_line("MEILIS STAGE06 FAIL restart-read"); return false; }
    if (!run_case(pool, 9, OUT_UNCERTAIN)) { console_line("MEILIS STAGE06 FAIL uncertain"); return false; }
    if (!run_case(pool, 10, OUT_NOT_COMMITTED)) { console_line("MEILIS STAGE06 FAIL retry"); return false; }
    write_token_live = false;
    if (!run_case(pool, 7, OUT_REVOKED)) { console_line("MEILIS STAGE06 FAIL stale"); return false; }
    if (!task_run(pool, true)) { console_line("MEILIS STAGE06 FAIL protections"); return false; }
    console_line("MEILIS STAGE06 STORAGE SLICE PASS");
    return true;
}

#endif
