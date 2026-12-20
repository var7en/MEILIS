#ifndef MEILIS_EXPERIMENT_IPC_H
#define MEILIS_EXPERIMENT_IPC_H

#include "../authority/authority.h"

enum { IM_ENDPOINTS = 4, IM_REQUESTS = 16, IM_BYTES = 64, IM_SENDER_LIMIT = 4, IM_VERSION = 1 };
enum im_state { IM_FREE, IM_QUEUED, IM_INFLIGHT, IM_REPLIED,
                IM_CANCELLED, IM_TIMEOUT, IM_REVOKED, IM_GONE };
struct im_endpoint {
    uint32_t generation, limit;
    bool live;
    struct am_key owner, root;
    uint64_t sequence;
};
struct im_request {
    uint32_t generation, state, request_size, reply_size;
    struct am_key sender, endpoint, grant;
    uint64_t sequence, deadline;
    uint8_t request[IM_BYTES], reply[IM_BYTES];
};
struct im_model {
    struct am_model authority;
    struct im_endpoint endpoints[IM_ENDPOINTS];
    struct im_request requests[IM_REQUESTS];
    uint64_t now;
};
struct im_message {
    struct am_key request, sender;
    uint32_t size;
    uint8_t bytes[IM_BYTES];
};
struct im_result {
    uint32_t state, size;
    uint8_t bytes[IM_BYTES];
};

static bool im_active(uint32_t state)
{
    return state >= IM_QUEUED && state <= IM_REPLIED;
}

static bool im_endpoint_live(const struct im_model *m, struct am_key k)
{
    return k.slot && k.slot <= IM_ENDPOINTS && k.generation &&
        m->endpoints[k.slot - 1].live && m->endpoints[k.slot - 1].generation == k.generation;
}

static bool im_request_live(const struct im_model *m, struct am_key k)
{
    return k.slot && k.slot <= IM_REQUESTS && k.generation &&
        m->requests[k.slot - 1].state != IM_FREE && m->requests[k.slot - 1].generation == k.generation;
}

static void im_wipe_request(struct im_request *r)
{
    const uint32_t generation = r->generation;
    am_zero(r, sizeof(*r));
    r->generation = generation;
}

static void im_wipe_endpoint(struct im_endpoint *e)
{
    const uint32_t generation = e->generation;
    am_zero(e, sizeof(*e));
    e->generation = generation;
}

static void im_fail_request(struct im_request *r, uint32_t state)
{
    const struct am_key sender = r->sender;
    im_wipe_request(r);
    r->sender = sender;
    r->state = state;
}

static unsigned im_sender_used(const struct im_model *m, struct am_key sender)
{
    unsigned used = 0;
    for (unsigned i = 0; i < IM_REQUESTS; ++i)
        used += m->requests[i].state != IM_FREE && am_same(m->requests[i].sender, sender);
    return used;
}

static unsigned im_endpoint_used(const struct im_model *m, struct am_key endpoint)
{
    unsigned used = 0;
    for (unsigned i = 0; i < IM_REQUESTS; ++i)
        used += im_active(m->requests[i].state) && am_same(m->requests[i].endpoint, endpoint);
    return used;
}

static void im_reconcile(struct im_model *m)
{
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i) {
        struct im_endpoint *e = &m->endpoints[i];
        if (e->live && !am_access(&m->authority, e->owner, e->root, AM_ALL)) im_wipe_endpoint(e);
    }
    for (unsigned i = 0; i < IM_REQUESTS; ++i) {
        struct im_request *r = &m->requests[i];
        if (r->state == IM_FREE) continue;
        if (!am_domain_live(&m->authority, r->sender)) {
            im_wipe_request(r);
        } else if (im_active(r->state)) {
            if (!im_endpoint_live(m, r->endpoint)) im_fail_request(r, IM_GONE);
            else if (!am_access(&m->authority, r->sender, r->grant, AM_WRITE)) im_fail_request(r, IM_REVOKED);
            else if (r->deadline <= m->now) im_fail_request(r, IM_TIMEOUT);
        }
    }
}

static bool im_domain_close(struct im_model *m, struct am_key owner)
{
    if (!am_domain_close(&m->authority, owner)) return false;
    im_reconcile(m);
    return true;
}

static bool im_revoke(struct im_model *m, struct am_key owner, struct am_key grant)
{
    if (!am_revoke(&m->authority, owner, grant)) return false;
    im_reconcile(m);
    return true;
}

static bool im_advance(struct im_model *m, uint64_t now)
{
    if (now < m->now) return false;
    m->now = now;
    im_reconcile(m);
    return true;
}

static struct am_key im_endpoint_open(struct im_model *m, struct am_key service,
                                       struct am_key root, unsigned limit)
{
    const struct am_grant *g = am_access(&m->authority, service, root, AM_ALL);
    if (!g || g->parent.slot || !limit || limit > IM_REQUESTS) return (struct am_key){0, 0};
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i)
        if (m->endpoints[i].live && am_same(m->endpoints[i].root, root)) return (struct am_key){0, 0};
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i) {
        struct im_endpoint *e = &m->endpoints[i];
        if (!e->live && e->generation != UINT32_MAX) {
            ++e->generation;
            e->owner = service;
            e->root = root;
            e->limit = limit;
            e->live = true;
            return (struct am_key){i + 1, e->generation};
        }
    }
    return (struct am_key){0, 0};
}

static bool im_endpoint_close(struct im_model *m, struct am_key service, struct am_key endpoint)
{
    if (!am_domain_live(&m->authority, service) || !im_endpoint_live(m, endpoint) ||
        !am_same(m->endpoints[endpoint.slot - 1].owner, service)) return false;
    im_wipe_endpoint(&m->endpoints[endpoint.slot - 1]);
    im_reconcile(m);
    return true;
}

static struct am_key im_send(struct im_model *m, struct am_key sender, struct am_key grant,
                              struct am_key endpoint, uint32_t version, const uint8_t *data,
                              uint32_t size, uint64_t deadline)
{
    const struct am_grant *g = am_access(&m->authority, sender, grant, AM_WRITE);
    if (!g || !im_endpoint_live(m, endpoint) || version != IM_VERSION || size > IM_BYTES ||
        (!data && size) || deadline <= m->now || im_sender_used(m, sender) >= IM_SENDER_LIMIT)
        return (struct am_key){0, 0};
    struct im_endpoint *e = &m->endpoints[endpoint.slot - 1];
    if (!am_same(g->object, m->authority.grants[e->root.slot - 1].object) ||
        im_endpoint_used(m, endpoint) >= e->limit || e->sequence == UINT64_MAX)
        return (struct am_key){0, 0};
    for (unsigned i = 0; i < IM_REQUESTS; ++i) {
        struct im_request *r = &m->requests[i];
        if (r->state == IM_FREE && r->generation != UINT32_MAX) {
            ++r->generation;
            r->state = IM_QUEUED;
            r->sender = sender;
            r->grant = grant;
            r->endpoint = endpoint;
            r->deadline = deadline;
            r->sequence = ++e->sequence;
            r->request_size = size;
            for (uint32_t j = 0; j < size; ++j) r->request[j] = data[j];
            return (struct am_key){i + 1, r->generation};
        }
    }
    return (struct am_key){0, 0};
}

static bool im_receive(struct im_model *m, struct am_key service, struct am_key endpoint,
                       struct im_message *out)
{
    if (!out || !am_domain_live(&m->authority, service) || !im_endpoint_live(m, endpoint) ||
        !am_same(m->endpoints[endpoint.slot - 1].owner, service)) return false;
    unsigned selected = IM_REQUESTS;
    for (unsigned i = 0; i < IM_REQUESTS; ++i) {
        const struct im_request *r = &m->requests[i];
        if (r->state == IM_QUEUED && am_same(r->endpoint, endpoint) &&
            (selected == IM_REQUESTS || r->sequence < m->requests[selected].sequence)) selected = i;
    }
    if (selected == IM_REQUESTS) return false;
    struct im_request *r = &m->requests[selected];
    am_zero(out, sizeof(*out));
    out->request = (struct am_key){selected + 1, r->generation};
    out->sender = r->sender;
    out->size = r->request_size;
    for (uint32_t i = 0; i < out->size; ++i) out->bytes[i] = r->request[i];
    am_zero(r->request, sizeof(r->request));
    r->request_size = 0;
    r->state = IM_INFLIGHT;
    return true;
}

static bool im_reply(struct im_model *m, struct am_key service, struct am_key endpoint,
                     struct am_key request, const uint8_t *data, uint32_t size)
{
    if (!am_domain_live(&m->authority, service) || !im_endpoint_live(m, endpoint) ||
        !am_same(m->endpoints[endpoint.slot - 1].owner, service) || !im_request_live(m, request) ||
        size > IM_BYTES || (!data && size)) return false;
    struct im_request *r = &m->requests[request.slot - 1];
    if (r->state != IM_INFLIGHT || !am_same(r->endpoint, endpoint)) return false;
    for (uint32_t i = 0; i < size; ++i) r->reply[i] = data[i];
    r->reply_size = size;
    r->state = IM_REPLIED;
    return true;
}

static bool im_cancel(struct im_model *m, struct am_key sender, struct am_key request)
{
    if (!am_domain_live(&m->authority, sender) || !im_request_live(m, request)) return false;
    struct im_request *r = &m->requests[request.slot - 1];
    if (!am_same(r->sender, sender) || !im_active(r->state)) return false;
    im_fail_request(r, IM_CANCELLED);
    return true;
}

static bool im_take(struct im_model *m, struct am_key sender, struct am_key request,
                    struct im_result *out)
{
    if (!out || !am_domain_live(&m->authority, sender) || !im_request_live(m, request)) return false;
    struct im_request *r = &m->requests[request.slot - 1];
    if (!am_same(r->sender, sender) || r->state < IM_REPLIED) return false;
    am_zero(out, sizeof(*out));
    out->state = r->state;
    out->size = r->reply_size;
    for (uint32_t i = 0; i < out->size; ++i) out->bytes[i] = r->reply[i];
    im_wipe_request(r);
    return true;
}

static bool im_invariants(const struct im_model *m)
{
    if (!am_invariants(&m->authority)) return false;
    for (unsigned i = 0; i < IM_ENDPOINTS; ++i) {
        const struct im_endpoint *e = &m->endpoints[i];
        const struct am_key k = {i + 1, e->generation};
        if (!e->live) {
            if (e->owner.slot || e->owner.generation || e->root.slot || e->root.generation ||
                e->sequence || e->limit) return false;
        } else {
            const struct am_grant *g = am_access(&m->authority, e->owner, e->root, AM_ALL);
            if (!e->generation || !g || g->parent.slot || !e->limit || e->limit > IM_REQUESTS ||
                im_endpoint_used(m, k) > e->limit) return false;
            for (unsigned j = 0; j < i; ++j)
                if (m->endpoints[j].live && am_same(m->endpoints[j].root, e->root)) return false;
        }
    }
    for (unsigned i = 0; i < IM_REQUESTS; ++i) {
        const struct im_request *r = &m->requests[i];
        if (r->state > IM_GONE || r->request_size > IM_BYTES || r->reply_size > IM_BYTES) return false;
        if (r->state == IM_FREE) {
            if (r->sender.slot || r->sender.generation) return false;
        } else if (!r->generation || !am_domain_live(&m->authority, r->sender) ||
                   im_sender_used(m, r->sender) > IM_SENDER_LIMIT) return false;
        if (im_active(r->state)) {
            if (!im_endpoint_live(m, r->endpoint) || !r->sequence || r->deadline <= m->now) return false;
            const struct im_endpoint *e = &m->endpoints[r->endpoint.slot - 1];
            const struct am_grant *g = am_access(&m->authority, r->sender, r->grant, AM_WRITE);
            if (!g || !am_same(g->object, m->authority.grants[e->root.slot - 1].object) ||
                r->sequence > e->sequence) return false;
            for (unsigned j = 0; j < i; ++j)
                if (im_active(m->requests[j].state) && am_same(m->requests[j].endpoint, r->endpoint) &&
                    m->requests[j].sequence == r->sequence) return false;
        } else if (r->endpoint.slot || r->endpoint.generation || r->grant.slot || r->grant.generation ||
                   r->sequence || r->deadline) return false;
        if (r->state != IM_QUEUED && r->request_size) return false;
        if (r->state != IM_REPLIED && r->reply_size) return false;
        for (unsigned j = r->request_size; j < IM_BYTES; ++j) if (r->request[j]) return false;
        for (unsigned j = r->reply_size; j < IM_BYTES; ++j) if (r->reply[j]) return false;
    }
    return true;
}

#endif
