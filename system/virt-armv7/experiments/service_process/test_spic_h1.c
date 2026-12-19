#include "spic_h1.h"
#include <assert.h>
#include <string.h>

static struct h1_key start_ready(struct h1_model *m, unsigned id) {
    struct h1_key route;
    assert(h1_start(m, id) == H1_OK);
    route = h1_current(m, id);
    assert(h1_ready(m, route) == H1_OK);
    return route;
}

static void test_admission_security_and_copy(void) {
    struct h1_model m, before;
    struct h1_key route, request, delivered;
    uint8_t input[] = {1, 2, 3, 4}, received[H1_BYTES], reply[] = {9, 8}, output[H1_BYTES];
    uint32_t n;

    h1_init(&m);
    assert(h1_start(&m, H1_SENSITIVE) == H1_DENIED);
    route = start_ready(&m, H1_SAFE_RECOVERY);
    before = m;
    assert(h1_submit(&m, 0, route, 0, 1, input, 4, 4, &request) == H1_BAD_VERSION);
    assert(!memcmp(&m, &before, sizeof(m)));
    assert(h1_submit(&m, 0, route, 1, 2, input, 4, 4, &request) == H1_BAD_OPCODE);
    assert(h1_submit(&m, 0, route, 1, 1, input, 65, 4, &request) == H1_BAD_SIZE);
    assert(h1_submit(&m, 0, route, 1, 1, input, 4, 0, &request) == H1_BAD_DEADLINE);
    assert(h1_submit(&m, 0, route, 1, 1, input, 4, 4, &request) == H1_OK);
    input[0] = 99;
    assert(h1_receive(&m, route, &delivered, received, &n) == H1_OK);
    assert(h1_same(request, delivered) && n == 4 && received[0] == 1);
    assert(h1_reply(&m, route, request, reply, 2) == H1_OK);
    assert(h1_take(&m, 0, request, output, &n) == H1_OK && n == 2 && output[0] == 9);
    assert(h1_invariants(&m));
}

static void test_grants_stop_reap_and_precedence(void) {
    struct h1_model m;
    struct h1_key route, parent, child, request;
    uint8_t input[] = {4, 5, 6};

    h1_init(&m);
    m.security_ready = true;
    route = start_ready(&m, H1_SENSITIVE);
    parent = h1_grant_mint(&m, route, 3, 16);
    assert(parent.slot);
    child = h1_grant_delegate(&m, parent, 1, 3);
    assert(child.slot);
    assert(!h1_grant_delegate(&m, parent, 4, 3).slot);
    assert(!h1_grant_delegate(&m, parent, 1, 17).slot);
    assert(h1_submit_granted(&m, 0, child, 1, 1, input, 4, 8, &request) == H1_DENIED);
    assert(h1_submit_granted(&m, 0, child, 0, 1, input, 3, 8, &request) == H1_BAD_VERSION);
    assert(h1_submit_granted(&m, 0, child, 1, 1, input, 3, 8, &request) == H1_OK);
    assert(h1_grant_revoke(&m, parent));
    assert(h1_submit_granted(&m, 0, child, 1, 1, input, 3, 8, &request) == H1_REVOKED);
    assert(h1_stop(&m, route) == H1_OK);
    assert(m.services[H1_SENSITIVE].state == H1_EXITED);
    assert(h1_submit(&m, 0, route, 1, 1, input, 3, 8, &request) == H1_REVOKED);
    assert(h1_reap(&m, route) == H1_OK);
    assert(m.services[H1_SENSITIVE].state == H1_REAPED);
    assert(h1_ready(&m, route) == H1_NOT_READY);
    assert(h1_invariants(&m));
}

static void test_quotas_cancellation_and_reply_expiry(void) {
    struct h1_model m;
    struct h1_key safe, sensitive, requests[4], delivered;
    uint8_t data[64] = {0}, reply[64] = {1};
    uint32_t n;

    h1_init(&m);
    m.security_ready = true;
    safe = start_ready(&m, H1_SAFE_RECOVERY);
    sensitive = start_ready(&m, H1_SENSITIVE);
    assert(h1_submit(&m, 0, safe, 1, 1, data, 64, 8, &requests[0]) == H1_OK);
    assert(h1_submit(&m, 0, safe, 1, 1, data, 64, 8, &requests[1]) == H1_OK);
    assert(h1_submit(&m, 0, safe, 1, 1, data, 1, 8, &delivered) == H1_QUOTA);
    assert(h1_submit(&m, 1, sensitive, 1, 1, data, 64, 8, &requests[2]) == H1_OK);
    assert(h1_submit(&m, 1, sensitive, 1, 1, data, 64, 8, &requests[3]) == H1_OK);
    assert(m.payload_bytes == H1_TOTAL_BYTES);
    assert(h1_cancel(&m, 0, requests[0]) == H1_CANCELLED);
    assert(h1_take(&m, 0, requests[0], NULL, NULL) == H1_CANCELLED);
    assert(h1_submit(&m, 0, safe, 1, 1, data, 64, 8, &requests[0]) == H1_OK);
    assert(h1_receive(&m, safe, &delivered, data, &n) == H1_OK);
    assert(h1_reply(&m, safe, delivered, reply, 64) == H1_OK);
    assert(h1_receive(&m, safe, &delivered, data, &n) == H1_OK);
    assert(h1_reply(&m, safe, delivered, reply, 64) == H1_OK);
    assert(h1_receive(&m, sensitive, &delivered, data, &n) == H1_OK);
    assert(h1_reply(&m, sensitive, delivered, reply, 64) == H1_OK);
    assert(h1_receive(&m, sensitive, &delivered, data, &n) == H1_OK);
    assert(h1_reply(&m, sensitive, delivered, reply, 64) == H1_OK);
    assert(m.reply_bytes == H1_TOTAL_BYTES);
    assert(h1_advance(&m, 8) == H1_OK);
    assert(h1_take(&m, 0, requests[0], NULL, NULL) == H1_TIMEOUT);
    assert(h1_take(&m, 0, requests[1], NULL, NULL) == H1_TIMEOUT);
    assert(h1_take(&m, 1, requests[2], NULL, NULL) == H1_TIMEOUT);
    assert(h1_take(&m, 1, requests[3], NULL, NULL) == H1_TIMEOUT);
    assert(m.reply_bytes == 0 && h1_invariants(&m));
}

static void test_cancellation_after_dispatch_and_reply(void) {
    struct h1_model m;
    struct h1_key route, request, delivered;
    uint8_t data[] = {7}, reply[] = {8};

    h1_init(&m);
    route = start_ready(&m, H1_SAFE_RECOVERY);
    assert(h1_submit(&m, 0, route, 1, 1, data, 1, 8, &request) == H1_OK);
    assert(h1_receive(&m, route, &delivered, NULL, NULL) == H1_OK);
    assert(h1_cancel(&m, 0, request) == H1_CANCELLED);
    assert(h1_reply(&m, route, delivered, reply, 1) == H1_CANCELLED);
    assert(h1_take(&m, 0, request, NULL, NULL) == H1_CANCELLED);
    assert(h1_submit(&m, 0, route, 1, 1, data, 1, 8, &request) == H1_OK);
    assert(h1_receive(&m, route, &delivered, NULL, NULL) == H1_OK);
    assert(h1_reply(&m, route, delivered, reply, 1) == H1_OK);
    assert(h1_cancel(&m, 0, request) == H1_CANCELLED);
    assert(h1_take(&m, 0, request, NULL, NULL) == H1_CANCELLED);
    assert(m.reply_bytes == 0 && h1_invariants(&m));
}

static void test_fault_restart_diagnostics_and_storage(void) {
    struct h1_model m;
    struct h1_key old, next, request;
    uint8_t x = 3;
    uint32_t statuses[] = {H1_STORAGE_COMMITTED, H1_STORAGE_NOT_COMMITTED,
                           H1_STORAGE_UNCERTAIN, H1_STORAGE_READ_ONLY};
    unsigned i;

    h1_init(&m);
    m.security_ready = true;
    old = start_ready(&m, H1_SENSITIVE);
    assert(h1_submit(&m, 1, old, 1, 1, &x, 1, 8, &request) == H1_OK);
    assert(h1_fault(&m, old) == H1_OK);
    assert(h1_take(&m, 1, request, NULL, NULL) == H1_REVOKED);
    assert(h1_ready(&m, old) == H1_NOT_READY);
    assert(h1_advance(&m, 0) == H1_OK && m.services[H1_SENSITIVE].state == H1_BACKOFF);
    assert(h1_advance(&m, 1) == H1_OK);
    next = h1_current(&m, H1_SENSITIVE);
    assert(!h1_same(old, next) && h1_ready(&m, next) == H1_OK);
    assert(h1_fault(&m, next) == H1_OK && m.services[H1_SENSITIVE].state == H1_FAILED);
    assert(h1_reap(&m, next) == H1_OK);
    assert(sizeof(struct h1_diag) <= 32 && m.diagnostic_count);
    for (i = 0; i < 4; ++i) assert(h1_storage_saved_success(statuses[i]) == (i == 0));
    assert(h1_invariants(&m));
}

int main(void) {
    test_admission_security_and_copy();
    test_grants_stop_reap_and_precedence();
    test_quotas_cancellation_and_reply_expiry();
    test_cancellation_after_dispatch_and_reply();
    test_fault_restart_diagnostics_and_storage();
    return 0;
}
