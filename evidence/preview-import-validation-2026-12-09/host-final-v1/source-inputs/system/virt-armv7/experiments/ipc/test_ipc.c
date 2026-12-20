#include "ipc.h"
#ifdef IM_GUEST
#include "guest_support.h"
#else
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#endif

static const struct am_key zero = {0, 0};
static const uint8_t payload[IM_BYTES] = {0x4d, 0x45, 0x49, 0x4c, 0x49, 0x53, 0xff};

struct fixture {
    struct im_model m;
    struct am_key service, sender, other, root, grant, endpoint;
};

static void setup(struct fixture *f, unsigned limit)
{
    memset(f, 0, sizeof(*f));
    f->service = am_domain_create(&f->m.authority, 16, 32);
    f->sender = am_domain_create(&f->m.authority, 16, 32);
    f->other = am_domain_create(&f->m.authority, 16, 32);
    f->root = am_page_create(&f->m.authority, f->service, AM_ALL);
    f->grant = am_delegate(&f->m.authority, f->service, f->root, f->sender, AM_WRITE | AM_DELEGATE);
    f->endpoint = im_endpoint_open(&f->m, f->service, f->root, limit);
    assert(f->endpoint.slot && im_invariants(&f->m));
}

static struct am_key send_one(struct fixture *f)
{
    struct am_key r = im_send(&f->m, f->sender, f->grant, f->endpoint, IM_VERSION,
                               payload, IM_BYTES, 100);
    assert(r.slot && im_invariants(&f->m));
    return r;
}

static void at_state(struct fixture *f, struct am_key r, unsigned state)
{
    struct im_message message;
    if (state >= IM_INFLIGHT) {
        assert(im_receive(&f->m, f->service, f->endpoint, &message));
        assert(am_same(message.request, r) && am_same(message.sender, f->sender));
        assert(message.size == IM_BYTES && !memcmp(message.bytes, payload, IM_BYTES));
        assert(!memcmp(f->m.requests[r.slot - 1].request, (uint8_t[IM_BYTES]){0}, IM_BYTES));
    }
    if (state >= IM_REPLIED)
        assert(im_reply(&f->m, f->service, f->endpoint, r, payload, IM_BYTES));
    assert(im_invariants(&f->m));
}

static void expect_terminal(struct fixture *f, struct am_key r, unsigned state)
{
    struct im_result result;
    assert(im_invariants(&f->m));
    assert(f->m.requests[r.slot - 1].state == state);
    assert(!im_reply(&f->m, f->service, f->endpoint, r, payload, 1));
    assert(im_take(&f->m, f->sender, r, &result));
    assert(result.state == state && !result.size);
    assert(!memcmp(result.bytes, (uint8_t[IM_BYTES]){0}, IM_BYTES));
    assert(!im_request_live(&f->m, r) && im_invariants(&f->m));
}

static void directed_lifetimes(void)
{
    for (unsigned state = IM_QUEUED; state <= IM_REPLIED; ++state) {
        for (unsigned event = 0; event < 6; ++event) {
            struct fixture f;
            setup(&f, 16);
            struct am_key r = send_one(&f);
            at_state(&f, r, state);
            unsigned terminal = IM_FREE;
            if (event == 0) { assert(im_cancel(&f.m, f.sender, r)); terminal = IM_CANCELLED; }
            if (event == 1) { assert(im_advance(&f.m, 99)); assert(f.m.requests[r.slot - 1].state == state);
                             assert(im_advance(&f.m, 100)); terminal = IM_TIMEOUT; }
            if (event == 2) { assert(im_revoke(&f.m, f.sender, f.grant)); terminal = IM_REVOKED; }
            if (event == 3) { assert(im_endpoint_close(&f.m, f.service, f.endpoint)); terminal = IM_GONE; }
            if (event == 4) { assert(im_domain_close(&f.m, f.service)); terminal = IM_GONE; }
            if (event == 5) {
                assert(im_domain_close(&f.m, f.sender));
                assert(!im_request_live(&f.m, r));
                struct am_key restarted = am_domain_create(&f.m.authority, 16, 32);
                assert(restarted.slot == f.sender.slot && restarted.generation != f.sender.generation);
                assert(!im_cancel(&f.m, restarted, r));
                assert(im_invariants(&f.m));
            } else {
                expect_terminal(&f, r, terminal);
            }
        }
    }
    struct fixture f;
    setup(&f, 16);
    struct am_key child = am_delegate(&f.m.authority, f.sender, f.grant, f.other, AM_WRITE);
    struct am_key sibling = am_delegate(&f.m.authority, f.service, f.root, f.other, AM_WRITE);
    struct am_key a = im_send(&f.m, f.other, child, f.endpoint, 1, payload, 7, 100);
    struct am_key b = im_send(&f.m, f.other, sibling, f.endpoint, 1, payload, 7, 100);
    assert(a.slot && b.slot && im_revoke(&f.m, f.sender, f.grant));
    assert(f.m.requests[a.slot - 1].state == IM_REVOKED);
    assert(f.m.requests[b.slot - 1].state == IM_QUEUED);
    assert(im_revoke(&f.m, f.service, f.root));
    assert(f.m.requests[b.slot - 1].state == IM_GONE && !im_endpoint_live(&f.m, f.endpoint));
    assert(im_invariants(&f.m));
    puts("directed lifecycle Q/I/R x cancel/expiry/revoke/endpoint/service/sender-close PASS");
}

static void directed_fifo_quotas(void)
{
    struct fixture f;
    struct im_message msg;
    struct im_result result;
    setup(&f, 3);
    struct am_key a = send_one(&f), b = send_one(&f), c = send_one(&f);
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, 1, 100).slot);
    assert(im_receive(&f.m, f.service, f.endpoint, &msg) && am_same(msg.request, a));
    assert(im_reply(&f.m, f.service, f.endpoint, a, payload, 7));
    assert(!im_reply(&f.m, f.service, f.endpoint, a, payload, 7));
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, 1, 100).slot);
    assert(im_take(&f.m, f.sender, a, &result) && result.state == IM_REPLIED && result.size == 7);
    assert(!memcmp(result.bytes, payload, 7));
    struct am_key d = send_one(&f);
    assert(d.slot == a.slot && d.generation != a.generation);
    assert(!im_reply(&f.m, f.service, f.endpoint, a, payload, 1));
    assert(im_receive(&f.m, f.service, f.endpoint, &msg) && am_same(msg.request, b));
    assert(im_cancel(&f.m, f.sender, b));
    assert(im_receive(&f.m, f.service, f.endpoint, &msg) && am_same(msg.request, c));
    assert(im_receive(&f.m, f.service, f.endpoint, &msg) && am_same(msg.request, d));
    assert(!im_receive(&f.m, f.service, f.endpoint, &msg));
    assert(im_cancel(&f.m, f.sender, c) && im_cancel(&f.m, f.sender, d));
    a = send_one(&f);
    assert(im_cancel(&f.m, f.sender, a));
    assert(im_sender_used(&f.m, f.sender) == 4 && !im_endpoint_used(&f.m, f.endpoint));
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, 1, 100).slot);
    assert(im_invariants(&f.m));

    setup(&f, 16);
    struct am_key senders[4] = {f.sender, f.other, zero, zero};
    senders[2] = am_domain_create(&f.m.authority, 16, 32);
    senders[3] = am_domain_create(&f.m.authority, 16, 32);
    for (unsigned i = 0; i < 4; ++i) {
        struct am_key grant = am_delegate(&f.m.authority, f.service, f.root, senders[i], AM_WRITE);
        assert(grant.slot);
        for (unsigned j = 0; j < 4; ++j)
            assert(im_send(&f.m, senders[i], grant, f.endpoint, 1, payload, 1, 100).slot);
    }
    assert(im_endpoint_used(&f.m, f.endpoint) == 16);
    struct am_key outsider = am_domain_create(&f.m.authority, 16, 32);
    struct am_key grant = am_delegate(&f.m.authority, f.service, f.root, outsider, AM_WRITE);
    struct am_key root2 = am_page_create(&f.m.authority, f.service, AM_ALL);
    struct am_key ep2 = im_endpoint_open(&f.m, f.service, root2, 16);
    struct am_key grant2 = am_delegate(&f.m.authority, f.service, root2, outsider, AM_WRITE);
    struct im_model before = f.m;
    assert(!im_send(&f.m, outsider, grant2, ep2, 1, payload, 1, 100).slot);
    assert(!memcmp(&before, &f.m, sizeof(before)));
    assert(im_domain_close(&f.m, senders[0]));
    assert(im_send(&f.m, outsider, grant2, ep2, 1, payload, 1, 100).slot);
    assert(im_send(&f.m, outsider, grant, f.endpoint, 1, payload, 1, 100).slot);
    assert(im_receive(&f.m, f.service, ep2, &msg));
    assert(!im_reply(&f.m, f.service, f.endpoint, msg.request, payload, 1));
    assert(im_invariants(&f.m));
    puts("directed FIFO reused slot / independent endpoint / sender-endpoint-global backpressure PASS");
}

static void directed_validation(void)
{
    struct fixture f;
    setup(&f, 16);
    struct am_key r = send_one(&f);
    struct im_model before = f.m;
    struct im_message message, saved_message;
    struct im_result result, saved_result;
    memset(&message, 0xa5, sizeof(message)); saved_message = message;
    memset(&result, 0xa5, sizeof(result)); saved_result = result;
    assert(!im_receive(&f.m, f.sender, f.endpoint, &message));
    assert(!memcmp(&message, &saved_message, sizeof(message)));
    assert(!im_take(&f.m, f.other, r, &result));
    assert(!im_take(&f.m, f.sender, r, &result));
    assert(!memcmp(&result, &saved_result, sizeof(result)));
    assert(!im_receive(&f.m, f.service, f.endpoint, NULL));
    assert(!im_reply(&f.m, f.sender, f.endpoint, r, payload, 1));
    assert(!im_cancel(&f.m, f.other, r));
    assert(!im_endpoint_close(&f.m, f.sender, f.endpoint));
    assert(!im_endpoint_open(&f.m, f.service, f.root, 1).slot);
    assert(!memcmp(&before, &f.m, sizeof(before)));
    for (unsigned i = 0; i < 8; ++i) {
        struct am_key g = am_delegate(&f.m.authority, f.service, f.root, f.other, i ? i : 1);
        if (i && (i & AM_WRITE)) {
            assert(im_send(&f.m, f.other, g, f.endpoint, 1, NULL, 0, 100).slot);
        } else {
            assert(!im_send(&f.m, f.other, g, f.endpoint, 1, NULL, 0, 100).slot);
        }
    }
    before = f.m;
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 0, payload, 1, 100).slot);
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 2, payload, 1, 100).slot);
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, NULL, 1, 100).slot);
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, UINT32_MAX, 100).slot);
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, 65, 100).slot);
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, 1, 0).slot);
    assert(!im_send(&f.m, f.other, f.grant, f.endpoint, 1, payload, 1, 100).slot);
    assert(!memcmp(&before, &f.m, sizeof(before)));
    assert(im_receive(&f.m, f.service, f.endpoint, &message));
    before = f.m;
    assert(!im_reply(&f.m, f.service, f.endpoint, r, NULL, 1));
    assert(!im_reply(&f.m, f.service, f.endpoint, r, payload, 65));
    assert(!memcmp(&before, &f.m, sizeof(before)));
    assert(im_reply(&f.m, f.service, f.endpoint, r, NULL, 0));
    assert(!im_take(&f.m, f.sender, r, NULL));
    assert(im_take(&f.m, f.sender, r, &result) && result.state == IM_REPLIED && !result.size);
    struct am_key unrelated = am_page_create(&f.m.authority, f.sender, AM_ALL);
    assert(!im_send(&f.m, f.sender, unrelated, f.endpoint, 1, NULL, 0, 100).slot);
    assert(!im_endpoint_open(&f.m, f.sender, f.grant, 1).slot);
    uint8_t byte = 9;
    assert(am_write(&f.m.authority, f.sender, unrelated, 0, &byte, 1));
    assert(am_read(&f.m.authority, f.sender, unrelated, 0, &byte, 1) && byte == 9);
    assert(im_invariants(&f.m));
    puts("directed owner/object/rights/version/size/null/output preservation PASS");
}

static void directed_exhaustion(void)
{
    struct fixture f;
    struct im_message msg;
    setup(&f, 16);
    f.m.requests[0].generation = UINT32_MAX - 1;
    struct am_key r = send_one(&f);
    assert(r.slot == 1 && r.generation == UINT32_MAX);
    assert(im_cancel(&f.m, f.sender, r));
    expect_terminal(&f, r, IM_CANCELLED);
    r = send_one(&f);
    assert(r.slot == 2);
    assert(im_endpoint_close(&f.m, f.service, f.endpoint));
    f.m.endpoints[0].generation = UINT32_MAX - 1;
    f.endpoint = im_endpoint_open(&f.m, f.service, f.root, 16);
    assert(f.endpoint.slot == 1 && f.endpoint.generation == UINT32_MAX);
    assert(im_endpoint_close(&f.m, f.service, f.endpoint));
    f.endpoint = im_endpoint_open(&f.m, f.service, f.root, 16);
    assert(f.endpoint.slot == 2);
    for (unsigned i = 0; i < IM_REQUESTS; ++i)
        if (f.m.requests[i].state == IM_FREE) f.m.requests[i].generation = UINT32_MAX;
    struct im_model before = f.m;
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, payload, 1, 100).slot);
    assert(!memcmp(&before, &f.m, sizeof(before)));
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i)
        if (!f.m.endpoints[i].live) f.m.endpoints[i].generation = UINT32_MAX;
    struct am_key root2 = am_page_create(&f.m.authority, f.service, AM_ALL);
    assert(!im_endpoint_open(&f.m, f.service, root2, 1).slot);
    assert(im_invariants(&f.m));

    setup(&f, 16);
    f.m.endpoints[0].sequence = UINT64_MAX - 1;
    r = send_one(&f);
    assert(f.m.requests[r.slot - 1].sequence == UINT64_MAX);
    before = f.m;
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, NULL, 0, 100).slot);
    assert(!memcmp(&before, &f.m, sizeof(before)));
    assert(im_receive(&f.m, f.service, f.endpoint, &msg));
    assert(im_endpoint_close(&f.m, f.service, f.endpoint));
    struct am_key old = f.endpoint;
    f.endpoint = im_endpoint_open(&f.m, f.service, f.root, 16);
    assert(!am_same(old, f.endpoint));
    assert(!im_reply(&f.m, f.service, old, r, payload, 1));
    assert(im_advance(&f.m, UINT64_MAX - 1));
    r = im_send(&f.m, f.sender, f.grant, f.endpoint, 1, NULL, 0, UINT64_MAX);
    assert(r.slot);
    assert(im_advance(&f.m, UINT64_MAX));
    expect_terminal(&f, r, IM_TIMEOUT);
    before = f.m;
    assert(!im_advance(&f.m, 0));
    assert(!im_send(&f.m, f.sender, f.grant, f.endpoint, 1, NULL, 0, UINT64_MAX).slot);
    assert(!memcmp(&before, &f.m, sizeof(before)));
    assert(im_invariants(&f.m));
    puts("directed generation retirement / order and time UINT64_MAX / endpoint restart PASS");
}

static void directed_copy_and_terminal(void)
{
    for (uint32_t size = 0; size <= IM_BYTES; ++size) {
        struct fixture f;
        struct im_message msg;
        struct im_result result;
        uint8_t input[IM_BYTES], expected[IM_BYTES];
        for (unsigned i = 0; i < IM_BYTES; ++i) input[i] = expected[i] = (uint8_t)(i + size + 1);
        setup(&f, 16);
        struct am_key r = im_send(&f.m, f.sender, f.grant, f.endpoint, 1, input, size, 100);
        assert(r.slot);
        memset(input, 0xaa, sizeof(input));
        assert(im_receive(&f.m, f.service, f.endpoint, &msg));
        assert(msg.size == size && !memcmp(msg.bytes, expected, size));
        for (unsigned i = size; i < IM_BYTES; ++i) assert(!msg.bytes[i]);
        assert(im_reply(&f.m, f.service, f.endpoint, r, expected, size));
        memset(expected, 0xbb, sizeof(expected));
        assert(im_take(&f.m, f.sender, r, &result));
        assert(result.state == IM_REPLIED && result.size == size);
        for (unsigned i = 0; i < size; ++i) assert(result.bytes[i] == (uint8_t)(i + size + 1));
        for (unsigned i = size; i < IM_BYTES; ++i) assert(!result.bytes[i]);
        assert(im_invariants(&f.m));
    }
    struct fixture f;
    setup(&f, 16);
    struct am_key r = send_one(&f);
    assert(im_cancel(&f.m, f.sender, r));
    assert(!im_cancel(&f.m, f.sender, r));
    assert(im_revoke(&f.m, f.sender, f.grant));
    assert(im_endpoint_close(&f.m, f.service, f.endpoint));
    assert(im_advance(&f.m, 100));
    expect_terminal(&f, r, IM_CANCELLED);
    assert(im_invariants(&f.m));
    setup(&f, 16);
    struct am_key child = am_delegate(&f.m.authority, f.sender, f.grant, f.other, AM_WRITE);
    struct am_key sibling = am_delegate(&f.m.authority, f.service, f.root, f.other, AM_WRITE);
    r = im_send(&f.m, f.other, child, f.endpoint, 1, payload, 7, 100);
    struct am_key s = im_send(&f.m, f.other, sibling, f.endpoint, 1, payload, 7, 100);
    assert(r.slot && s.slot && im_domain_close(&f.m, f.sender));
    assert(f.m.requests[r.slot - 1].state == IM_REVOKED);
    assert(f.m.requests[s.slot - 1].state == IM_QUEUED);
    assert(im_invariants(&f.m));
    puts("directed all lengths copy independence / sanitized tails / terminal stability / intermediate close PASS");
}

#ifndef IM_GUEST
static void print_key(struct am_key k) { printf(",%" PRIu32 ",%" PRIu32, k.slot, k.generation); }
static void print_bytes(const uint8_t *p, unsigned count)
{
    for (unsigned i = 0; i < count; ++i) printf("%02x", p[i]);
}

static void snapshot(const struct im_model *m)
{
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
    putchar('\n');
}

static void corpus(void)
{
    struct im_model m = {0};
    unsigned op;
    struct am_key a, b, c;
    uint64_t x, y, z, step = 0;
    while (scanf("%u %" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu32 " %" SCNu32
                 " %" SCNu64 " %" SCNu64 " %" SCNu64,
                 &op, &a.slot, &a.generation, &b.slot, &b.generation, &c.slot, &c.generation, &x, &y, &z) == 10) {
        struct im_model before = m;
        struct im_message message, saved_message;
        struct im_result result, saved_result;
        memset(&message, 0xa5, sizeof(message)); saved_message = message;
        memset(&result, 0xa5, sizeof(result)); saved_result = result;
        uint8_t data[IM_BYTES];
        for (unsigned i = 0; i < IM_BYTES; ++i) data[i] = (uint8_t)(i * 17 + step);
        struct am_key key = zero;
        bool ok = false;
        switch (op) {
        case 0: key = am_domain_create(&m.authority, (unsigned)x, (unsigned)y); ok = key.slot != 0; break;
        case 1: key = am_page_create(&m.authority, a, (unsigned)x); ok = key.slot != 0; break;
        case 2: key = am_delegate(&m.authority, a, b, c, (unsigned)x); ok = key.slot != 0; break;
        case 3: key = im_endpoint_open(&m, a, b, (unsigned)x); ok = key.slot != 0; break;
        case 4: key = im_send(&m, a, b, c, (uint32_t)z, data, (uint32_t)x, y); ok = key.slot != 0; break;
        case 5: ok = im_receive(&m, a, b, &message); break;
        case 6: ok = im_reply(&m, a, b, c, data, (uint32_t)x); break;
        case 7: ok = im_cancel(&m, a, b); break;
        case 8: ok = im_take(&m, a, b, &result); break;
        case 9: ok = im_endpoint_close(&m, a, b); break;
        case 10: ok = im_domain_close(&m, a); break;
        case 11: ok = im_revoke(&m, a, b); break;
        case 12: ok = im_advance(&m, x); break;
        default: assert(false);
        }
        if (!ok) {
            assert(!memcmp(&before, &m, sizeof(m)));
            assert(!memcmp(&message, &saved_message, sizeof(message)));
            assert(!memcmp(&result, &saved_result, sizeof(result)));
        }
        assert(im_invariants(&m));
        unsigned state = 0, size = 0;
        struct am_key sender = zero;
        const uint8_t *bytes = NULL;
        if (ok && op == 5) { key = message.request; sender = message.sender; size = message.size; bytes = message.bytes; }
        if (ok && op == 8) { state = result.state; size = result.size; bytes = result.bytes; }
        printf("%u %" PRIu32 " %" PRIu32 " %" PRIu32 " %" PRIu32 " %u %u ", ok, key.slot, key.generation,
               sender.slot, sender.generation, state, size);
        if (bytes) print_bytes(bytes, IM_BYTES); else putchar('-');
        putchar('\n');
        if (++step % 257 == 0) snapshot(&m);
    }
    assert(feof(stdin));
    snapshot(&m);
    for (unsigned i = 0; i < AM_DOMAINS; ++i)
        if (m.authority.domains[i].live)
            assert(im_domain_close(&m, (struct am_key){i + 1, m.authority.domains[i].generation}));
    assert(im_invariants(&m));
    for (unsigned i = 0; i < IM_REQUESTS; ++i) assert(m.requests[i].state == IM_FREE);
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i) assert(!m.endpoints[i].live);
}

#endif

#ifdef IM_GUEST
void guest_main(void);
void guest_main(void)
#else
int main(int argc, char **argv)
#endif
{
#ifndef IM_GUEST
    if (argc == 2 && !strcmp(argv[1], "corpus")) { corpus(); return 0; }
    assert(argc == 1);
#endif
    directed_lifetimes(); directed_fifo_quotas(); directed_validation(); directed_exhaustion();
    directed_copy_and_terminal();
    puts("IPC directed PASS");
#ifdef IM_GUEST
    guest_exit(0);
#else
    return 0;
#endif
}
