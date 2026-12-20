#ifndef MEILIS_EXPERIMENT_SPIC_H1_H
#define MEILIS_EXPERIMENT_SPIC_H1_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* H1 fixture bounds, not a production ABI or resource policy. */
enum { H1_VERSION = 1, H1_SERVICES = 2, H1_SENDERS = 2, H1_REQUESTS = 4,
       H1_BYTES = 64, H1_TOTAL_BYTES = 256, H1_DIAGNOSTICS = 16, H1_GRANTS = 4 };
enum h1_service_id { H1_SENSITIVE, H1_SAFE_RECOVERY };
enum h1_lifecycle { H1_CREATED, H1_STARTING, H1_ACTIVE, H1_STOPPING,
                    H1_EXITED, H1_FAULTED, H1_BACKOFF, H1_FAILED, H1_REAPED };
enum h1_status { H1_OK, H1_DENIED, H1_BAD_VERSION, H1_BAD_OPCODE, H1_BAD_SIZE,
                 H1_BAD_DEADLINE, H1_QUOTA, H1_CANCELLED, H1_TIMEOUT, H1_REVOKED,
                 H1_STALE, H1_GONE, H1_NOT_READY, H1_STORAGE_COMMITTED,
                 H1_STORAGE_NOT_COMMITTED, H1_STORAGE_UNCERTAIN, H1_STORAGE_READ_ONLY };
enum h1_request_state { H1_FREE, H1_QUEUED, H1_INFLIGHT, H1_REPLIED,
                        H1_TERMINAL };
struct h1_key { uint32_t slot, generation; };
struct h1_service {
    uint32_t generation, state, attempts;
    bool route_live;
    uint64_t retry_at;
};
struct h1_request {
    uint32_t generation, state, terminal, sender, size, reply_size;
    struct h1_key route;
    uint64_t deadline;
    uint8_t request[H1_BYTES], reply[H1_BYTES];
};
struct h1_diag {
    uint64_t time;
    uint32_t code, service, generation, status;
};
struct h1_grant {
    uint32_t generation, rights, byte_limit;
    struct h1_key route, parent;
    bool live;
};
struct h1_model {
    uint64_t now;
    bool security_ready;
    uint32_t payload_bytes, reply_bytes;
    struct h1_service services[H1_SERVICES];
    struct h1_request requests[H1_REQUESTS];
    struct h1_grant grants[H1_GRANTS];
    struct h1_diag diagnostics[H1_DIAGNOSTICS];
    uint32_t diagnostic_count;
};

static bool h1_same(struct h1_key a, struct h1_key b) {
    return a.slot == b.slot && a.generation == b.generation;
}
static void h1_zero(void *p, size_t n) {
    uint8_t *q = p;
    while (n--) *q++ = 0;
}
static void h1_note(struct h1_model *m, uint32_t code, uint32_t service,
                    uint32_t generation, uint32_t status) {
    if (m->diagnostic_count < H1_DIAGNOSTICS)
        m->diagnostics[m->diagnostic_count++] =
            (struct h1_diag){m->now, code, service, generation, status};
}
static void h1_init(struct h1_model *m) {
    h1_zero(m, sizeof(*m));
    m->services[H1_SENSITIVE].state = H1_CREATED;
    m->services[H1_SAFE_RECOVERY].state = H1_CREATED;
}
static struct h1_key h1_current(const struct h1_model *m, unsigned id) {
    if (id >= H1_SERVICES || !m->services[id].generation)
        return (struct h1_key){0, 0};
    return (struct h1_key){id + 1, m->services[id].generation};
}
static bool h1_route_known(const struct h1_model *m, struct h1_key route) {
    return route.slot && route.slot <= H1_SERVICES && route.generation &&
           m->services[route.slot - 1].generation == route.generation;
}
static bool h1_route_live(const struct h1_model *m, struct h1_key route) {
    return h1_route_known(m, route) && m->services[route.slot - 1].route_live;
}
static struct h1_grant *h1_grant_lookup(struct h1_model *m, struct h1_key key) {
    struct h1_grant *g;
    if (!key.slot || key.slot > H1_GRANTS || !key.generation) return NULL;
    g = &m->grants[key.slot - 1];
    return g->live && g->generation == key.generation ? g : NULL;
}
static struct h1_key h1_grant_allocate(struct h1_model *m, struct h1_key route,
                                       struct h1_key parent, uint32_t rights,
                                       uint32_t bytes) {
    unsigned i;
    for (i = 0; i < H1_GRANTS; ++i) {
        struct h1_grant *g = &m->grants[i];
        if (g->live || g->generation == UINT32_MAX) continue;
        ++g->generation;
        g->rights = rights;
        g->byte_limit = bytes;
        g->route = route;
        g->parent = parent;
        g->live = true;
        return (struct h1_key){i + 1, g->generation};
    }
    return (struct h1_key){0, 0};
}
static struct h1_key h1_grant_mint(struct h1_model *m, struct h1_key route,
                                   uint32_t rights, uint32_t bytes) {
    if (!h1_route_live(m, route) || !rights || !bytes) return (struct h1_key){0, 0};
    return h1_grant_allocate(m, route, (struct h1_key){0, 0}, rights, bytes);
}
static struct h1_key h1_grant_delegate(struct h1_model *m, struct h1_key parent,
                                       uint32_t rights, uint32_t bytes) {
    struct h1_grant *p = h1_grant_lookup(m, parent);
    if (!p || !h1_route_live(m, p->route) || !rights || !bytes ||
        (rights & ~p->rights) || bytes > p->byte_limit)
        return (struct h1_key){0, 0};
    return h1_grant_allocate(m, p->route, parent, rights, bytes);
}
static bool h1_grant_revoke(struct h1_model *m, struct h1_key key) {
    struct h1_grant *g = h1_grant_lookup(m, key);
    unsigned i;
    if (!g) return false;
    g->live = false;
    for (i = 0; i < H1_GRANTS; ++i)
        if (m->grants[i].live && h1_same(m->grants[i].parent, key))
            m->grants[i].live = false;
    return true;
}
static void h1_revoke_route_grants(struct h1_model *m, struct h1_key route) {
    unsigned i;
    for (i = 0; i < H1_GRANTS; ++i)
        if (m->grants[i].live && h1_same(m->grants[i].route, route))
            m->grants[i].live = false;
}
static unsigned h1_sender_used(const struct h1_model *m, unsigned sender) {
    unsigned i, count = 0;
    for (i = 0; i < H1_REQUESTS; ++i)
        count += m->requests[i].state != H1_FREE && m->requests[i].sender == sender;
    return count;
}
static unsigned h1_route_used(const struct h1_model *m, struct h1_key route) {
    unsigned i, count = 0;
    for (i = 0; i < H1_REQUESTS; ++i)
        count += m->requests[i].state != H1_FREE && h1_same(m->requests[i].route, route);
    return count;
}
static void h1_finish(struct h1_model *m, struct h1_request *r, uint32_t status) {
    if (r->state == H1_FREE || r->state == H1_TERMINAL) return;
    if (m->payload_bytes >= r->size) m->payload_bytes -= r->size;
    if (r->state == H1_REPLIED && m->reply_bytes >= r->reply_size)
        m->reply_bytes -= r->reply_size;
    r->size = 0;
    r->reply_size = 0;
    h1_zero(r->request, H1_BYTES);
    h1_zero(r->reply, H1_BYTES);
    r->state = H1_TERMINAL;
    r->terminal = status;
}
static void h1_close_route(struct h1_model *m, struct h1_key route, uint32_t why) {
    unsigned i;
    for (i = 0; i < H1_REQUESTS; ++i)
        if (m->requests[i].state != H1_FREE && h1_same(m->requests[i].route, route))
            h1_finish(m, &m->requests[i], why);
}
static uint32_t h1_start(struct h1_model *m, unsigned id) {
    struct h1_service *s;
    if (id >= H1_SERVICES) return H1_BAD_OPCODE;
    s = &m->services[id];
    if (id == H1_SENSITIVE && !m->security_ready) return H1_DENIED;
    if (s->state != H1_CREATED && s->state != H1_BACKOFF) return H1_NOT_READY;
    if (s->generation == UINT32_MAX) return H1_GONE;
    ++s->generation;
    ++s->attempts;
    s->state = H1_STARTING;
    s->route_live = true;
    s->retry_at = 0;
    h1_note(m, 1, id, s->generation, H1_OK);
    return H1_OK;
}
static uint32_t h1_ready(struct h1_model *m, struct h1_key key) {
    struct h1_service *s;
    if (!h1_route_known(m, key)) return H1_STALE;
    s = &m->services[key.slot - 1];
    if (!s->route_live || s->state != H1_STARTING) return H1_NOT_READY;
    s->state = H1_ACTIVE;
    h1_note(m, 2, key.slot - 1, key.generation, H1_OK);
    return H1_OK;
}
static uint32_t h1_submit(struct h1_model *m, unsigned sender, struct h1_key route,
                          uint32_t version, uint32_t opcode, const uint8_t *data,
                          uint32_t size, uint64_t deadline, struct h1_key *out) {
    unsigned i;
    if (out) *out = (struct h1_key){0, 0};
    if (version != H1_VERSION) return H1_BAD_VERSION;
    if (opcode != 1) return H1_BAD_OPCODE;
    if (sender >= H1_SENDERS || size > H1_BYTES || (!data && size)) return H1_BAD_SIZE;
    if (deadline <= m->now) return H1_BAD_DEADLINE;
    if (!h1_route_known(m, route)) return H1_STALE;
    if (!h1_route_live(m, route)) return H1_REVOKED;
    if (m->services[route.slot - 1].state != H1_ACTIVE) return H1_NOT_READY;
    if (h1_sender_used(m, sender) >= 2 || h1_route_used(m, route) >= 2 ||
        m->payload_bytes > H1_TOTAL_BYTES - size) return H1_QUOTA;
    for (i = 0; i < H1_REQUESTS; ++i) {
        struct h1_request *r = &m->requests[i];
        uint32_t j;
        if (r->state != H1_FREE || r->generation == UINT32_MAX) continue;
        ++r->generation;
        r->state = H1_QUEUED;
        r->terminal = H1_OK;
        r->sender = sender;
        r->size = size;
        r->deadline = deadline;
        r->route = route;
        for (j = 0; j < size; ++j) r->request[j] = data[j];
        m->payload_bytes += size;
        if (out) *out = (struct h1_key){i + 1, r->generation};
        return H1_OK;
    }
    return H1_QUOTA;
}
static uint32_t h1_submit_granted(struct h1_model *m, unsigned sender,
                                  struct h1_key grant, uint32_t version,
                                  uint32_t opcode, const uint8_t *data,
                                  uint32_t size, uint64_t deadline,
                                  struct h1_key *out) {
    struct h1_grant *g;
    if (version != H1_VERSION || opcode != 1 || size > H1_BYTES || (!data && size))
        return h1_submit(m, sender, (struct h1_key){0, 0}, version, opcode, data,
                         size, deadline, out);
    g = h1_grant_lookup(m, grant);
    if (!g) return H1_REVOKED;
    if (!(g->rights & 1U) || size > g->byte_limit) return H1_DENIED;
    return h1_submit(m, sender, g->route, version, opcode, data, size, deadline, out);
}
static struct h1_request *h1_request(struct h1_model *m, struct h1_key key) {
    struct h1_request *r;
    if (!key.slot || key.slot > H1_REQUESTS || !key.generation) return NULL;
    r = &m->requests[key.slot - 1];
    return r->state != H1_FREE && r->generation == key.generation ? r : NULL;
}
static uint32_t h1_receive(struct h1_model *m, struct h1_key route,
                           struct h1_key *out, uint8_t *data, uint32_t *size) {
    unsigned i;
    if (out) *out = (struct h1_key){0, 0};
    if (size) *size = 0;
    if (!h1_route_known(m, route)) return H1_STALE;
    if (!h1_route_live(m, route)) return H1_REVOKED;
    for (i = 0; i < H1_REQUESTS; ++i) {
        struct h1_request *r = &m->requests[i];
        uint32_t j;
        if (r->state != H1_QUEUED || !h1_same(r->route, route)) continue;
        if (data) for (j = 0; j < r->size; ++j) data[j] = r->request[j];
        if (size) *size = r->size;
        if (out) *out = (struct h1_key){i + 1, r->generation};
        r->state = H1_INFLIGHT;
        return H1_OK;
    }
    return H1_NOT_READY;
}
static uint32_t h1_reply(struct h1_model *m, struct h1_key route, struct h1_key key,
                         const uint8_t *data, uint32_t size) {
    struct h1_request *r = h1_request(m, key);
    uint32_t j;
    if (!h1_route_known(m, route) || !h1_route_live(m, route) || !r ||
        !h1_same(r->route, route)) return H1_REVOKED;
    if (r->state != H1_INFLIGHT)
        return r->state == H1_TERMINAL ? r->terminal : H1_NOT_READY;
    if (size > H1_BYTES || (!data && size)) return H1_BAD_SIZE;
    if (m->reply_bytes > H1_TOTAL_BYTES - size) return H1_QUOTA;
    for (j = 0; j < size; ++j) r->reply[j] = data[j];
    r->reply_size = size;
    m->reply_bytes += size;
    h1_finish(m, r, H1_OK);
    r->reply_size = size;
    for (j = 0; j < size; ++j) r->reply[j] = data[j];
    r->state = H1_REPLIED;
    return H1_OK;
}
static uint32_t h1_cancel(struct h1_model *m, unsigned sender, struct h1_key key) {
    struct h1_request *r = h1_request(m, key);
    if (!r || r->sender != sender) return H1_GONE;
    h1_finish(m, r, H1_CANCELLED);
    h1_note(m, 4, r->route.slot - 1, r->route.generation, H1_CANCELLED);
    return H1_CANCELLED;
}
static uint32_t h1_take(struct h1_model *m, unsigned sender, struct h1_key key,
                        uint8_t *out, uint32_t *size) {
    struct h1_request *r = h1_request(m, key);
    uint32_t status, generation, j;
    if (size) *size = 0;
    if (!r || r->sender != sender) return H1_GONE;
    status = r->state == H1_REPLIED ? H1_OK : r->terminal;
    if (r->state == H1_REPLIED) {
        if (out) for (j = 0; j < r->reply_size; ++j) out[j] = r->reply[j];
        if (size) *size = r->reply_size;
        if (m->reply_bytes >= r->reply_size) m->reply_bytes -= r->reply_size;
    }
    generation = r->generation;
    h1_zero(r, sizeof(*r));
    r->generation = generation;
    return status;
}
static uint32_t h1_stop(struct h1_model *m, struct h1_key key) {
    struct h1_service *s;
    if (!h1_route_known(m, key)) return H1_STALE;
    s = &m->services[key.slot - 1];
    if (!s->route_live || (s->state != H1_STARTING && s->state != H1_ACTIVE))
        return H1_NOT_READY;
    s->state = H1_STOPPING;
    s->route_live = false;
    h1_close_route(m, key, H1_REVOKED);
    h1_revoke_route_grants(m, key);
    s->state = H1_EXITED;
    h1_note(m, 5, key.slot - 1, key.generation, H1_OK);
    return H1_OK;
}
static uint32_t h1_reap(struct h1_model *m, struct h1_key key) {
    struct h1_service *s;
    if (!h1_route_known(m, key)) return H1_STALE;
    s = &m->services[key.slot - 1];
    if (s->state != H1_EXITED && s->state != H1_FAILED) return H1_NOT_READY;
    s->route_live = false;
    h1_revoke_route_grants(m, key);
    s->state = H1_REAPED;
    h1_note(m, 6, key.slot - 1, key.generation, H1_OK);
    return H1_OK;
}
static uint32_t h1_fault(struct h1_model *m, struct h1_key key) {
    struct h1_service *s;
    if (!h1_route_known(m, key)) return H1_STALE;
    s = &m->services[key.slot - 1];
    if (!s->route_live || (s->state != H1_STARTING && s->state != H1_ACTIVE &&
                           s->state != H1_STOPPING)) return H1_NOT_READY;
    s->route_live = false;
    h1_close_route(m, key, H1_REVOKED);
    h1_revoke_route_grants(m, key);
    s->state = H1_FAULTED;
    if (s->attempts < 2) {
        s->state = H1_BACKOFF;
        s->retry_at = m->now + 1;
    } else {
        s->state = H1_FAILED;
    }
    h1_note(m, 3, key.slot - 1, key.generation, H1_OK);
    return H1_OK;
}
static uint32_t h1_advance(struct h1_model *m, uint64_t now) {
    unsigned i;
    if (now < m->now) return H1_BAD_DEADLINE;
    m->now = now;
    for (i = 0; i < H1_REQUESTS; ++i)
        if (m->requests[i].state != H1_FREE && m->requests[i].state != H1_TERMINAL &&
            m->requests[i].deadline <= now)
            h1_finish(m, &m->requests[i], H1_TIMEOUT);
    for (i = 0; i < H1_SERVICES; ++i)
        if (m->services[i].state == H1_BACKOFF && m->services[i].retry_at <= now)
            (void)h1_start(m, i);
    return H1_OK;
}
static bool h1_storage_saved_success(uint32_t status) {
    return status == H1_STORAGE_COMMITTED;
}
static bool h1_invariants(const struct h1_model *m) {
    unsigned i;
    if (m->payload_bytes > H1_TOTAL_BYTES || m->reply_bytes > H1_TOTAL_BYTES ||
        m->diagnostic_count > H1_DIAGNOSTICS) return false;
    for (i = 0; i < H1_SERVICES; ++i) {
        const struct h1_service *s = &m->services[i];
        if (s->route_live && s->state != H1_STARTING && s->state != H1_ACTIVE &&
            s->state != H1_STOPPING) return false;
    }
    return true;
}
#endif
