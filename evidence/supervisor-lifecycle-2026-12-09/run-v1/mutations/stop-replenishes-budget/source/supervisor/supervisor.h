#ifndef MEILIS_EXPERIMENT_SUPERVISOR_H
#define MEILIS_EXPERIMENT_SUPERVISOR_H

#include "../ipc/ipc.h"

enum { SM_SERVICES = 4, SM_MAX_ATTEMPTS = 4 };
enum sm_state { SM_EMPTY, SM_STOPPED, SM_STARTING, SM_RUNNING, SM_BACKOFF, SM_FAILED };
enum sm_reason { SM_NONE, SM_CRASH, SM_WATCHDOG, SM_RESOURCE, SM_CLOCK };
struct sm_service {
    uint32_t generation, state, attempts, limit, reason;
    uint64_t delay, ttl, deadline, retry;
    struct am_key domain, root, endpoint;
};
struct sm_model {
    struct im_model ipc;
    struct am_key controller;
    struct sm_service services[SM_SERVICES];
};

static bool sm_active(const struct sm_service *s)
{
    return s->state == SM_STARTING || s->state == SM_RUNNING;
}

static bool sm_control(const struct sm_model *m, struct am_key controller)
{
    return am_same(controller, m->controller) && am_domain_live(&m->ipc.authority, controller);
}

static struct sm_service *sm_lookup(struct sm_model *m, struct am_key key)
{
    if (!key.slot || key.slot > SM_SERVICES || !key.generation) return NULL;
    struct sm_service *s = &m->services[key.slot - 1];
    return s->state != SM_EMPTY && s->generation == key.generation ? s : NULL;
}

static struct am_key sm_boot(struct sm_model *m)
{
    if (m->controller.slot) return (struct am_key){0, 0};
    m->controller = am_domain_create(&m->ipc.authority, AM_OBJECTS, AM_GRANTS);
    return m->controller;
}

static struct am_key sm_register(struct sm_model *m, struct am_key controller,
                                  unsigned limit, uint64_t delay, uint64_t ttl)
{
    if (!sm_control(m, controller) || !limit || limit > SM_MAX_ATTEMPTS || !delay || !ttl)
        return (struct am_key){0, 0};
    for (unsigned i = 0; i < SM_SERVICES; ++i) {
        struct sm_service *s = &m->services[i];
        if (s->state == SM_EMPTY && s->generation != UINT32_MAX) {
            ++s->generation;
            s->state = SM_STOPPED;
            s->limit = limit;
            s->delay = delay;
            s->ttl = ttl;
            return (struct am_key){i + 1, s->generation};
        }
    }
    return (struct am_key){0, 0};
}

static void sm_release(struct sm_model *m, struct sm_service *s)
{
    if (s->domain.slot) (void)im_domain_close(&m->ipc, s->domain);
    s->domain = s->root = s->endpoint = (struct am_key){0, 0};
    s->deadline = s->retry = 0;
}

static void sm_failure(struct sm_model *m, struct sm_service *s, uint32_t reason)
{
    sm_release(m, s);
    s->reason = reason;
    s->state = SM_FAILED;
    if (s->attempts < s->limit) {
        if (s->delay > UINT64_MAX - m->ipc.now) s->reason = SM_CLOCK;
        else {
            s->retry = m->ipc.now + s->delay;
            s->state = SM_BACKOFF;
        }
    }
}

static void sm_attempt(struct sm_model *m, struct sm_service *s)
{
    ++s->attempts;
    s->retry = 0;
    s->reason = SM_NONE;
    if (s->ttl > UINT64_MAX - m->ipc.now) {
        s->state = SM_FAILED;
        s->reason = SM_CLOCK;
        return;
    }
    s->domain = am_domain_create(&m->ipc.authority, AM_OBJECTS, AM_GRANTS);
    if (s->domain.slot) {
        s->root = am_page_create(&m->ipc.authority, s->domain, AM_ALL);
        if (s->root.slot) s->endpoint = im_endpoint_open(&m->ipc, s->domain, s->root, 4);
    }
    if (!s->endpoint.slot) {
        sm_failure(m, s, SM_RESOURCE);
        return;
    }
    s->deadline = m->ipc.now + s->ttl;
    s->state = SM_STARTING;
}

static bool sm_start(struct sm_model *m, struct am_key controller, struct am_key key)
{
    struct sm_service *s = sm_lookup(m, key);
    if (!sm_control(m, controller) || !s || s->state != SM_STOPPED || s->attempts >= s->limit)
        return false;
    sm_attempt(m, s);
    return true;
}

static bool sm_report(struct sm_model *m, struct am_key key, struct am_key domain, bool ready)
{
    struct sm_service *s = sm_lookup(m, key);
    if (!s || !sm_active(s) || !am_same(s->domain, domain) ||
        !am_domain_live(&m->ipc.authority, domain) ||
        s->state != (ready ? SM_STARTING : SM_RUNNING) ||
        s->ttl > UINT64_MAX - m->ipc.now) return false;
    s->state = SM_RUNNING;
    s->deadline = m->ipc.now + s->ttl;
    return true;
}

static bool sm_crash(struct sm_model *m, struct am_key key, struct am_key domain)
{
    struct sm_service *s = sm_lookup(m, key);
    if (!s || !sm_active(s) || !am_same(s->domain, domain) ||
        !am_domain_live(&m->ipc.authority, domain)) return false;
    sm_failure(m, s, SM_CRASH);
    return true;
}

static bool sm_stop(struct sm_model *m, struct am_key controller, struct am_key key)
{
    struct sm_service *s = sm_lookup(m, key);
    if (!sm_control(m, controller) || !s ||
        (s->state != SM_STARTING && s->state != SM_RUNNING && s->state != SM_BACKOFF)) return false;
    sm_release(m, s);
    s->state = SM_STOPPED;
    s->attempts = 0;
    s->reason = SM_NONE;
    return true;
}

static bool sm_recover(struct sm_model *m, struct am_key controller, struct am_key key)
{
    struct sm_service *s = sm_lookup(m, key);
    if (!sm_control(m, controller) || !s || (s->state != SM_STOPPED && s->state != SM_FAILED)) return false;
    s->attempts = 0;
    s->state = SM_STOPPED;
    s->reason = SM_NONE;
    return true;
}

static bool sm_remove(struct sm_model *m, struct am_key controller, struct am_key key)
{
    struct sm_service *s = sm_lookup(m, key);
    if (!sm_control(m, controller) || !s) return false;
    sm_release(m, s);
    const uint32_t generation = s->generation;
    am_zero(s, sizeof(*s));
    s->generation = generation;
    return true;
}

static bool sm_advance(struct sm_model *m, struct am_key controller, uint64_t now)
{
    if (!sm_control(m, controller) || now < m->ipc.now) return false;
    (void)im_advance(&m->ipc, now);
    for (unsigned i = 0; i < SM_SERVICES; ++i) {
        struct sm_service *s = &m->services[i];
        if (sm_active(s) && s->deadline <= now) sm_failure(m, s, SM_WATCHDOG);
    }
    for (unsigned i = 0; i < SM_SERVICES; ++i) {
        struct sm_service *s = &m->services[i];
        if (s->state == SM_BACKOFF && s->retry <= now) sm_attempt(m, s);
    }
    return true;
}

static bool sm_invariants(const struct sm_model *m)
{
    if (!sm_control(m, m->controller) || !im_invariants(&m->ipc)) return false;
    for (unsigned i = 0; i < SM_SERVICES; ++i) {
        const struct sm_service *s = &m->services[i];
        if (s->state > SM_FAILED || s->reason > SM_CLOCK) return false;
        if (s->state == SM_EMPTY) {
            struct sm_service empty = {0};
            empty.generation = s->generation;
            if (s->state != empty.state || s->attempts || s->limit || s->reason ||
                s->delay || s->ttl || s->deadline || s->retry || s->domain.slot ||
                s->domain.generation || s->root.slot || s->root.generation ||
                s->endpoint.slot || s->endpoint.generation) return false;
            continue;
        }
        if (!s->generation || !s->limit || s->limit > SM_MAX_ATTEMPTS ||
            s->attempts > s->limit || !s->delay || !s->ttl) return false;
        if (sm_active(s)) {
            if (!s->attempts || s->reason || s->retry || s->deadline <= m->ipc.now ||
                !am_domain_live(&m->ipc.authority, s->domain) || am_same(s->domain, m->controller) ||
                !am_access(&m->ipc.authority, s->domain, s->root, AM_ALL) ||
                !im_endpoint_live(&m->ipc, s->endpoint)) return false;
            const struct im_endpoint *e = &m->ipc.endpoints[s->endpoint.slot - 1];
            if (!am_same(e->owner, s->domain) || !am_same(e->root, s->root) || e->limit != 4) return false;
            for (unsigned j = 0; j < i; ++j)
                if (sm_active(&m->services[j]) && am_same(s->domain, m->services[j].domain)) return false;
        } else {
            if (s->domain.slot || s->domain.generation || s->root.slot || s->root.generation ||
                s->endpoint.slot || s->endpoint.generation || s->deadline) return false;
            if (s->state == SM_BACKOFF) {
                if (!s->attempts || s->attempts >= s->limit || !s->reason || s->retry <= m->ipc.now) return false;
            } else if (s->retry) return false;
            if (s->state == SM_FAILED && (!s->attempts || !s->reason)) return false;
            if (s->state == SM_STOPPED && s->reason) return false;
        }
    }
    return true;
}

#endif
