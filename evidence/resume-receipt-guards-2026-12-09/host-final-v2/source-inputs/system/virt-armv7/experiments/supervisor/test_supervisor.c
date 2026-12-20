#include "supervisor.h"
#include "../ipc/compile_probe.c"
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

static const struct am_key zero = {0, 0};
static const uint8_t data[IM_BYTES] = {0x4d, 0x45, 0x49, 0x4c, 0x49, 0x53, 0xff};

static struct am_key setup(struct sm_model *m, unsigned limit, uint64_t delay, uint64_t ttl)
{
    memset(m, 0, sizeof(*m));
    assert(sm_boot(m).slot);
    struct am_key k = sm_register(m, m->controller, limit, delay, ttl);
    assert(k.slot && sm_invariants(m));
    return k;
}

static void denied(struct sm_model *m, struct sm_model *before, bool result)
{
    assert(!result && !memcmp(m, before, sizeof(*m)) && sm_invariants(m));
}

static void directed_budget(void)
{
    struct sm_model m;
    struct am_key k = setup(&m, 3, 5, 10);
    struct sm_service *s = sm_lookup(&m, k);
    assert(sm_start(&m, m.controller, k) && s->attempts == 1);
    struct am_key old = s->domain;
    struct sm_model before = m;
    denied(&m, &before, sm_report(&m, k, old, false));
    assert(sm_report(&m, k, old, true));
    assert(sm_advance(&m, m.controller, 9));
    assert(sm_report(&m, k, old, false) && s->deadline == 19 && s->attempts == 1);
    assert(sm_crash(&m, k, old) && s->state == SM_BACKOFF && s->retry == 14);
    assert(sm_advance(&m, m.controller, 13) && s->attempts == 1);
    assert(sm_advance(&m, m.controller, 1000) && s->state == SM_STARTING && s->attempts == 2);
    assert(s->deadline == 1010 && !am_same(old, s->domain));
    before = m; denied(&m, &before, sm_report(&m, k, old, true));
    before = m; denied(&m, &before, sm_crash(&m, k, old));
    assert(sm_report(&m, k, s->domain, true));
    assert(sm_stop(&m, m.controller, k) && s->attempts == 2);
    assert(sm_start(&m, m.controller, k) && s->attempts == 3);
    assert(sm_advance(&m, m.controller, 1010) && s->state == SM_FAILED && s->reason == SM_WATCHDOG);
    assert(sm_advance(&m, m.controller, 1000000) && s->attempts == 3);
    before = m; denied(&m, &before, sm_start(&m, m.controller, k));
    assert(sm_recover(&m, m.controller, k) && s->attempts == 0 && s->state == SM_STOPPED);
    assert(!s->domain.slot && sm_start(&m, m.controller, k));
    assert(sm_stop(&m, m.controller, k) && sm_start(&m, m.controller, k));
    assert(sm_stop(&m, m.controller, k) && sm_start(&m, m.controller, k));
    assert(sm_stop(&m, m.controller, k) && s->attempts == 3);
    before = m; denied(&m, &before, sm_start(&m, m.controller, k));
    assert(sm_invariants(&m));
    puts("directed budgets readiness heartbeat stop large-jump manual-recovery stale-run PASS");
}

static void directed_cleanup(void)
{
    for (unsigned state = IM_QUEUED; state <= IM_REPLIED; ++state) {
        for (unsigned event = 0; event < 4; ++event) {
            struct sm_model m;
            struct am_key k = setup(&m, 2, 5, 10);
            struct am_key client = am_domain_create(&m.ipc.authority, 16, 32);
            struct am_key client_root = am_page_create(&m.ipc.authority, client, AM_ALL);
            struct am_key client_ep = im_endpoint_open(&m.ipc, client, client_root, 4);
            assert(client_ep.slot && sm_start(&m, m.controller, k));
            struct sm_service *s = sm_lookup(&m, k);
            struct am_key domain = s->domain, endpoint = s->endpoint, root = s->root;
            struct am_key object = m.ipc.authority.grants[root.slot - 1].object;
            assert(sm_report(&m, k, domain, true));
            struct am_key grant = am_delegate(&m.ipc.authority, domain, root, client, AM_WRITE);
            struct am_key outgoing = am_delegate(&m.ipc.authority, client, client_root, domain, AM_WRITE);
            assert(am_write(&m.ipc.authority, domain, root, 0, data, IM_BYTES));
            struct am_key r = im_send(&m.ipc, client, grant, endpoint, 1, data, IM_BYTES, 100);
            struct am_key sent = im_send(&m.ipc, domain, outgoing, client_ep, 1, data, IM_BYTES, 100);
            assert(r.slot && sent.slot);
            struct im_message msg;
            if (state >= IM_INFLIGHT) assert(im_receive(&m.ipc, domain, endpoint, &msg));
            if (state >= IM_REPLIED) assert(im_reply(&m.ipc, domain, endpoint, r, data, IM_BYTES));
            if (event == 0) assert(sm_stop(&m, m.controller, k));
            if (event == 1) assert(sm_crash(&m, k, domain));
            if (event == 2) assert(sm_advance(&m, m.controller, 10));
            if (event == 3) assert(sm_remove(&m, m.controller, k));
            assert(!am_domain_live(&m.ipc.authority, domain));
            assert(!am_object_live(&m.ipc.authority, object));
            assert(!am_grant_live(&m.ipc.authority, grant));
            assert(!im_endpoint_live(&m.ipc, endpoint));
            assert(!im_request_live(&m.ipc, sent));
            assert(!memcmp(m.ipc.authority.objects[object.slot - 1].bytes, (uint8_t[AM_BYTES]){0}, AM_BYTES));
            assert(m.ipc.requests[r.slot - 1].state == IM_GONE && sm_invariants(&m));
            if (event == 1 || event == 2) {
                assert(sm_advance(&m, m.controller, m.ipc.now + 5));
                assert(s->state == SM_STARTING && !am_same(domain, s->domain));
                assert(!am_access(&m.ipc.authority, client, grant, AM_WRITE));
                assert(!im_send(&m.ipc, client, grant, s->endpoint, 1, data, 1, 100).slot);
                assert(!im_receive(&m.ipc, s->domain, s->endpoint, &msg));
                assert(m.ipc.requests[r.slot - 1].state == IM_GONE);
            }
            struct im_result result;
            assert(im_take(&m.ipc, client, r, &result) && result.state == IM_GONE && !result.size);
            assert(!memcmp(result.bytes, (uint8_t[IM_BYTES]){0}, IM_BYTES));
            assert(sm_invariants(&m));
        }
    }
    struct sm_model m;
    struct am_key k = setup(&m, 2, 5, 10);
    assert(sm_start(&m, m.controller, k));
    struct sm_service *s = sm_lookup(&m, k);
    struct am_key c = am_domain_create(&m.ipc.authority, 16, 32);
    struct am_key g = am_delegate(&m.ipc.authority, s->domain, s->root, c, AM_WRITE);
    struct am_key r = im_send(&m.ipc, c, g, s->endpoint, 1, data, 1, 10);
    assert(r.slot && sm_advance(&m, m.controller, 10));
    assert(m.ipc.requests[r.slot - 1].state == IM_TIMEOUT && sm_invariants(&m));
    puts("directed Q/I/R x stop/crash/watchdog/remove wipe GONE no-replay expiry-before-close PASS");
}

static unsigned live_domains(const struct sm_model *m)
{
    unsigned count = 0;
    for (unsigned i = 0; i < AM_DOMAINS; ++i) count += m->ipc.authority.domains[i].live;
    return count;
}

static void directed_resource_failures(void)
{
    for (unsigned stage = 0; stage < 4; ++stage) {
        struct sm_model m;
        struct am_key k = setup(&m, 2, 5, 10);
        struct am_key blocker = m.controller;
        if (stage == 0) {
            for (unsigned i = 1; i < AM_DOMAINS; ++i)
                assert(am_domain_create(&m.ipc.authority, 16, 32).slot);
        } else if (stage == 1) {
            for (unsigned i = 0; i < AM_OBJECTS; ++i)
                assert(am_page_create(&m.ipc.authority, blocker, AM_ALL).slot);
        } else if (stage == 2) {
            struct am_key root = am_page_create(&m.ipc.authority, blocker, AM_ALL);
            for (unsigned i = 1; i < AM_GRANTS; ++i)
                assert(am_delegate(&m.ipc.authority, blocker, root, blocker, AM_ALL).slot);
        } else {
            for (unsigned i = 0; i < IM_ENDPOINTS; ++i) {
                struct am_key root = am_page_create(&m.ipc.authority, blocker, AM_ALL);
                assert(im_endpoint_open(&m.ipc, blocker, root, 4).slot);
            }
        }
        unsigned count = live_domains(&m);
        assert(sm_start(&m, m.controller, k));
        struct sm_service *s = sm_lookup(&m, k);
        assert(s->state == SM_BACKOFF && s->reason == SM_RESOURCE && s->attempts == 1);
        assert(!s->domain.slot && !s->root.slot && !s->endpoint.slot);
        assert(live_domains(&m) == count && sm_invariants(&m));
        if (stage == 3) {
            const struct am_object *o = &m.ipc.authority.objects[IM_ENDPOINTS];
            assert(o->generation == 1 && !o->live);
            assert(!memcmp(o->bytes, (uint8_t[AM_BYTES]){0}, AM_BYTES));
        }
        assert(sm_advance(&m, m.controller, 1000000));
        assert(s->state == SM_FAILED && s->attempts == 2 && live_domains(&m) == count);
        assert(sm_advance(&m, m.controller, 1000001) && s->attempts == 2 && sm_invariants(&m));
    }
    puts("directed domain/object/grant/endpoint exhaustion partial-cleanup bounded-attempts PASS");
}

static void directed_recovery_and_order(void)
{
    struct sm_model m;
    struct am_key k = setup(&m, 3, 5, 10);
    struct am_key roots[IM_ENDPOINTS], endpoints[IM_ENDPOINTS];
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i) {
        roots[i] = am_page_create(&m.ipc.authority, m.controller, AM_ALL);
        endpoints[i] = im_endpoint_open(&m.ipc, m.controller, roots[i], 4);
        assert(endpoints[i].slot);
    }
    assert(sm_start(&m, m.controller, k));
    struct sm_service *s = sm_lookup(&m, k);
    assert(s->state == SM_BACKOFF && s->attempts == 1);
    struct sm_model before = m;
    denied(&m, &before, sm_recover(&m, m.controller, k));
    before = m; denied(&m, &before, sm_crash(&m, k, zero));
    assert(im_endpoint_close(&m.ipc, m.controller, endpoints[0]));
    assert(im_revoke(&m.ipc, m.controller, roots[0]));
    assert(sm_advance(&m, m.controller, 5) && s->state == SM_STARTING && s->attempts == 2);
    uint8_t bytes[AM_BYTES];
    assert(am_read(&m.ipc.authority, s->domain, s->root, 0, bytes, AM_BYTES));
    assert(!memcmp(bytes, (uint8_t[AM_BYTES]){0}, AM_BYTES));
    assert(sm_invariants(&m));
    k = setup(&m, 2, 5, 10);
    struct am_key other = sm_register(&m, m.controller, 2, 5, 10);
    assert(sm_start(&m, m.controller, k) && sm_start(&m, m.controller, other));
    struct sm_service *a = sm_lookup(&m, k), *b = sm_lookup(&m, other);
    struct am_key old_a = a->domain, old_b = b->domain;
    assert(sm_advance(&m, m.controller, 10));
    assert(a->state == SM_BACKOFF && b->state == SM_BACKOFF && live_domains(&m) == 1);
    assert(sm_advance(&m, m.controller, 15));
    assert(a->state == SM_STARTING && b->state == SM_STARTING && a->attempts == 2 && b->attempts == 2);
    assert(!am_same(old_a, a->domain) && !am_same(old_b, b->domain));
    assert(sm_advance(&m, m.controller, 1000000));
    assert(a->state == SM_FAILED && b->state == SM_FAILED && sm_invariants(&m));
    k = setup(&m, 2, 5, 10);
    for (unsigned i = 1; i < AM_DOMAINS; ++i) m.ipc.authority.domains[i].generation = UINT32_MAX;
    assert(sm_start(&m, m.controller, k));
    s = sm_lookup(&m, k);
    assert(s->state == SM_BACKOFF && s->reason == SM_RESOURCE && live_domains(&m) == 1);
    assert(sm_advance(&m, m.controller, 5) && s->state == SM_FAILED && sm_invariants(&m));
    puts("directed resource-recovery zeroed-root simultaneous-leases lifetime-retirement PASS");
}

static void directed_limits(void)
{
    struct sm_model m;
    struct am_key k = setup(&m, 2, 5, 10);
    struct sm_model before = m;
    assert(!sm_boot(&m).slot && !memcmp(&before, &m, sizeof(m)));
    for (unsigned limit = 0; limit <= 5; limit += 5) {
        before = m;
        assert(!sm_register(&m, m.controller, limit, 5, 10).slot && !memcmp(&before, &m, sizeof(m)));
    }
    before = m; assert(!sm_register(&m, m.controller, 2, 0, 10).slot && !memcmp(&before, &m, sizeof(m)));
    before = m; assert(!sm_register(&m, m.controller, 2, 5, 0).slot && !memcmp(&before, &m, sizeof(m)));
    before = m; denied(&m, &before, sm_start(&m, zero, k));
    struct am_key impostor = am_domain_create(&m.ipc.authority, 16, 32);
    assert(impostor.slot);
    before = m; denied(&m, &before, sm_start(&m, impostor, k));
    before = m; denied(&m, &before, sm_remove(&m, impostor, k));
    before = m; denied(&m, &before, sm_recover(&m, impostor, k));
    before = m; denied(&m, &before, sm_advance(&m, impostor, 5));
    before = m; assert(!sm_register(&m, impostor, 2, 5, 10).slot && !memcmp(&before, &m, sizeof(m)));
    before = m; denied(&m, &before, sm_advance(&m, zero, 5));
    before = m; denied(&m, &before, sm_stop(&m, m.controller, k));
    before = m; denied(&m, &before, sm_report(&m, k, zero, true));
    before = m; denied(&m, &before, sm_crash(&m, k, zero));
    for (unsigned i = 1; i < SM_SERVICES; ++i) assert(sm_register(&m, m.controller, 2, 5, 10).slot);
    before = m; assert(!sm_register(&m, m.controller, 2, 5, 10).slot && !memcmp(&before, &m, sizeof(m)));
    assert(sm_start(&m, m.controller, k));
    before = m; denied(&m, &before, sm_recover(&m, m.controller, k));
    assert(sm_remove(&m, m.controller, k));
    struct am_key next = sm_register(&m, m.controller, 2, 5, 10);
    assert(next.slot == k.slot && next.generation != k.generation);
    before = m; denied(&m, &before, sm_start(&m, m.controller, k));
    before = m; denied(&m, &before, sm_remove(&m, m.controller, k));
    assert(sm_remove(&m, m.controller, next));
    m.services[next.slot - 1].generation = UINT32_MAX;
    before = m; assert(!sm_register(&m, m.controller, 2, 5, 10).slot && !memcmp(&before, &m, sizeof(m)));
    k = setup(&m, 2, 5, 10);
    assert(sm_advance(&m, m.controller, UINT64_MAX - 9));
    assert(sm_start(&m, m.controller, k));
    struct sm_service *s = sm_lookup(&m, k);
    assert(s->state == SM_FAILED && s->reason == SM_CLOCK && s->attempts == 1);
    assert(sm_recover(&m, m.controller, k));
    assert(sm_advance(&m, m.controller, UINT64_MAX) && sm_start(&m, m.controller, k));
    assert(s->state == SM_FAILED && s->reason == SM_CLOCK && sm_invariants(&m));
    k = setup(&m, 2, 5, 10); s = sm_lookup(&m, k);
    assert(sm_advance(&m, m.controller, UINT64_MAX - 10) && sm_start(&m, m.controller, k));
    assert(s->deadline == UINT64_MAX && sm_report(&m, k, s->domain, true));
    assert(sm_advance(&m, m.controller, UINT64_MAX - 9));
    before = m; denied(&m, &before, sm_report(&m, k, s->domain, false));
    before = m; denied(&m, &before, sm_advance(&m, m.controller, UINT64_MAX - 10));
    assert(sm_advance(&m, m.controller, UINT64_MAX));
    assert(s->state == SM_FAILED && s->reason == SM_CLOCK && sm_invariants(&m));
    k = setup(&m, 2, 5, 1); s = sm_lookup(&m, k);
    assert(sm_advance(&m, m.controller, UINT64_MAX - 2) && sm_start(&m, m.controller, k));
    assert(sm_crash(&m, k, s->domain));
    assert(s->state == SM_FAILED && s->reason == SM_CLOCK && sm_invariants(&m));
    puts("directed denial capacity generation-retirement uint64-boundary-clock PASS");
}

static void print_key(struct am_key k) { printf(",%" PRIu32 ",%" PRIu32, k.slot, k.generation); }
static void print_bytes(const uint8_t *p, unsigned count)
{
    for (unsigned i = 0; i < count; ++i) printf("%02x", p[i]);
}

static void snapshot(const struct sm_model *sm)
{
    const struct im_model *m = &sm->ipc;
    printf("S %" PRIu64, m->now);
    for (unsigned i = 0; i < AM_DOMAINS; ++i) {
        const struct am_domain *d = &m->authority.domains[i];
        printf(" D%" PRIu32 ",%u,%" PRIu32 ",%" PRIu32, d->generation, d->live, d->object_limit, d->grant_limit);
    }
    for (unsigned i = 0; i < AM_OBJECTS; ++i) {
        const struct am_object *o = &m->authority.objects[i];
        printf(" O%" PRIu32 ",%u", o->generation, o->live); print_key(o->creator);
        printf(":"); print_bytes(o->bytes, AM_BYTES);
    }
    for (unsigned i = 0; i < AM_GRANTS; ++i) {
        const struct am_grant *g = &m->authority.grants[i];
        printf(" G%" PRIu32 ",%u,%" PRIu32, g->generation, g->live, g->rights);
        print_key(g->owner); print_key(g->object); print_key(g->parent);
    }
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i) {
        const struct im_endpoint *e = &m->endpoints[i];
        printf(" E%" PRIu32 ",%u,%" PRIu32, e->generation, e->live, e->limit);
        print_key(e->owner); print_key(e->root); printf(",%" PRIu64, e->sequence);
    }
    for (unsigned i = 0; i < IM_REQUESTS; ++i) {
        const struct im_request *r = &m->requests[i];
        printf(" R%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu32, r->generation, r->state, r->request_size, r->reply_size);
        print_key(r->sender); print_key(r->endpoint); print_key(r->grant);
        printf(",%" PRIu64 ",%" PRIu64 ":", r->sequence, r->deadline);
        print_bytes(r->request, IM_BYTES); printf(":"); print_bytes(r->reply, IM_BYTES);
    }
    printf(" C"); print_key(sm->controller);
    for (unsigned i = 0; i < SM_SERVICES; ++i) {
        const struct sm_service *s = &sm->services[i];
        printf(" V%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64,
               s->generation, s->state, s->attempts, s->limit, s->reason, s->delay, s->ttl, s->deadline, s->retry);
        print_key(s->domain); print_key(s->root); print_key(s->endpoint);
    }
    putchar('\n');
}

static void corpus(void)
{
    struct sm_model m = {0};
    assert(sm_boot(&m).slot);
    unsigned op;
    struct am_key a, b;
    uint64_t x, y, z, step = 0;
    while (scanf("%u %" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu64 " %" SCNu64 " %" SCNu64,
                 &op, &a.slot, &a.generation, &b.slot, &b.generation, &x, &y, &z) == 8) {
        struct sm_model before = m;
        struct am_key key = zero;
        bool ok = false;
        switch (op) {
        case 0: key = sm_register(&m, a, (unsigned)x, y, z); ok = key.slot != 0; break;
        case 1: ok = sm_start(&m, a, b); break;
        case 2: ok = sm_report(&m, a, b, true); break;
        case 3: ok = sm_report(&m, a, b, false); break;
        case 4: ok = sm_crash(&m, a, b); break;
        case 5: ok = sm_stop(&m, a, b); break;
        case 6: ok = sm_recover(&m, a, b); break;
        case 7: ok = sm_remove(&m, a, b); break;
        case 8: ok = sm_advance(&m, a, x); break;
        default: assert(false);
        }
        if (!ok) assert(!memcmp(&before, &m, sizeof(m)));
        assert(sm_invariants(&m));
        printf("%u %" PRIu32 " %" PRIu32 "\n", ok, key.slot, key.generation);
        if (++step % 257 == 0) snapshot(&m);
    }
    assert(feof(stdin)); snapshot(&m);
    for (unsigned i = 0; i < SM_SERVICES; ++i)
        if (m.services[i].state != SM_EMPTY)
            assert(sm_remove(&m, m.controller, (struct am_key){i + 1, m.services[i].generation}));
    assert(live_domains(&m) == 1 && sm_invariants(&m));
}

int main(int argc, char **argv)
{
    if (argc == 2 && !strcmp(argv[1], "corpus")) { corpus(); return 0; }
    assert(argc == 1 && im_compile_probe());
    directed_budget(); directed_cleanup(); directed_resource_failures(); directed_recovery_and_order(); directed_limits();
    puts("SUPERVISOR directed PASS");
    return 0;
}
