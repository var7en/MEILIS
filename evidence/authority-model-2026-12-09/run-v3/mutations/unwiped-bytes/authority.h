#ifndef MEILIS_EXPERIMENT_AUTHORITY_H
#define MEILIS_EXPERIMENT_AUTHORITY_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum { AM_DOMAINS = 8, AM_OBJECTS = 16, AM_GRANTS = 32, AM_BYTES = 256 };
enum { AM_READ = 1, AM_WRITE = 2, AM_DELEGATE = 4, AM_ALL = 7 };

struct am_key { uint32_t slot, generation; };
struct am_domain {
    uint32_t generation, object_limit, grant_limit;
    bool live;
};
struct am_object {
    uint32_t generation;
    bool live;
    struct am_key creator;
    uint8_t bytes[AM_BYTES];
};
struct am_grant {
    uint32_t generation, rights;
    bool live;
    struct am_key owner, object, parent;
};
struct am_model {
    struct am_domain domains[AM_DOMAINS];
    struct am_object objects[AM_OBJECTS];
    struct am_grant grants[AM_GRANTS];
};

static bool am_same(struct am_key a, struct am_key b)
{
    return a.slot == b.slot && a.generation == b.generation;
}

static void am_zero(void *memory, size_t size)
{
    volatile uint8_t *p = memory;
    while (size--) *p++ = 0;
}

static bool am_domain_live(const struct am_model *m, struct am_key key)
{
    return key.slot && key.slot <= AM_DOMAINS && key.generation &&
        m->domains[key.slot - 1].live &&
        m->domains[key.slot - 1].generation == key.generation;
}

static bool am_object_live(const struct am_model *m, struct am_key key)
{
    return key.slot && key.slot <= AM_OBJECTS && key.generation &&
        m->objects[key.slot - 1].live &&
        m->objects[key.slot - 1].generation == key.generation;
}

static bool am_grant_live(const struct am_model *m, struct am_key key)
{
    return key.slot && key.slot <= AM_GRANTS && key.generation &&
        m->grants[key.slot - 1].live &&
        m->grants[key.slot - 1].generation == key.generation;
}

static unsigned am_objects_used(const struct am_model *m, struct am_key owner)
{
    unsigned count = 0;
    for (unsigned i = 0; i < AM_OBJECTS; ++i)
        count += m->objects[i].live && am_same(m->objects[i].creator, owner);
    return count;
}

static unsigned am_grants_used(const struct am_model *m, struct am_key owner)
{
    unsigned count = 0;
    for (unsigned i = 0; i < AM_GRANTS; ++i)
        count += m->grants[i].live && am_same(m->grants[i].owner, owner);
    return count;
}

static struct am_key am_domain_create(struct am_model *m, unsigned objects, unsigned grants)
{
    if (!objects || objects > AM_OBJECTS || !grants || grants > AM_GRANTS)
        return (struct am_key){0, 0};
    for (unsigned i = 0; i < AM_DOMAINS; ++i) {
        struct am_domain *d = &m->domains[i];
        if (!d->live && d->generation != UINT32_MAX) {
            ++d->generation;
            d->object_limit = objects;
            d->grant_limit = grants;
            d->live = true;
            return (struct am_key){i + 1, d->generation};
        }
    }
    return (struct am_key){0, 0};
}

static struct am_key am_page_create(struct am_model *m, struct am_key owner, unsigned rights)
{
    if (!am_domain_live(m, owner) || !rights || (rights & ~AM_ALL))
        return (struct am_key){0, 0};
    const struct am_domain *d = &m->domains[owner.slot - 1];
    if (am_objects_used(m, owner) >= d->object_limit ||
        am_grants_used(m, owner) >= d->grant_limit)
        return (struct am_key){0, 0};
    unsigned object = AM_OBJECTS, grant = AM_GRANTS;
    for (unsigned i = 0; i < AM_OBJECTS; ++i)
        if (!m->objects[i].live && m->objects[i].generation != UINT32_MAX) { object = i; break; }
    for (unsigned i = 0; i < AM_GRANTS; ++i)
        if (!m->grants[i].live && m->grants[i].generation != UINT32_MAX) { grant = i; break; }
    if (object == AM_OBJECTS || grant == AM_GRANTS)
        return (struct am_key){0, 0};
    struct am_object *o = &m->objects[object];
    ++o->generation;
    o->creator = owner;
    am_zero(o->bytes, sizeof(o->bytes));
    o->live = true;
    struct am_grant *g = &m->grants[grant];
    ++g->generation;
    g->owner = owner;
    g->object = (struct am_key){object + 1, o->generation};
    g->parent = (struct am_key){0, 0};
    g->rights = rights;
    g->live = true;
    return (struct am_key){grant + 1, g->generation};
}

static const struct am_grant *am_access(const struct am_model *m, struct am_key owner,
                                        struct am_key handle, unsigned rights)
{
    if (!am_domain_live(m, owner) || !am_grant_live(m, handle)) return NULL;
    const struct am_grant *g = &m->grants[handle.slot - 1];
    if (!am_same(g->owner, owner) || (g->rights & rights) != rights ||
        !am_object_live(m, g->object)) return NULL;
    return g;
}

static struct am_key am_delegate(struct am_model *m, struct am_key owner,
                                  struct am_key handle, struct am_key recipient, unsigned rights)
{
    const struct am_grant *source = am_access(m, owner, handle, AM_DELEGATE);
    if (!source || !am_domain_live(m, recipient) || !rights || (rights & ~source->rights) ||
        am_grants_used(m, recipient) >= m->domains[recipient.slot - 1].grant_limit)
        return (struct am_key){0, 0};
    for (unsigned i = 0; i < AM_GRANTS; ++i) {
        struct am_grant *g = &m->grants[i];
        if (!g->live && g->generation != UINT32_MAX) {
            ++g->generation;
            g->owner = recipient;
            g->object = source->object;
            g->parent = handle;
            g->rights = rights;
            g->live = true;
            return (struct am_key){i + 1, g->generation};
        }
    }
    return (struct am_key){0, 0};
}

static bool am_read(const struct am_model *m, struct am_key owner, struct am_key handle,
                    uint32_t offset, uint8_t *out, uint32_t size)
{
    const struct am_grant *g = am_access(m, owner, handle, AM_READ);
    if (!g || offset > AM_BYTES || size > AM_BYTES - offset || (!out && size)) return false;
    for (uint32_t i = 0; i < size; ++i) out[i] = m->objects[g->object.slot - 1].bytes[offset + i];
    return true;
}

static bool am_write(struct am_model *m, struct am_key owner, struct am_key handle,
                     uint32_t offset, const uint8_t *in, uint32_t size)
{
    const struct am_grant *g = am_access(m, owner, handle, AM_WRITE);
    if (!g || offset > AM_BYTES || size > AM_BYTES - offset || (!in && size)) return false;
    for (uint32_t i = 0; i < size; ++i) m->objects[g->object.slot - 1].bytes[offset + i] = in[i];
    return true;
}

static void am_collect(struct am_model *m)
{
    for (unsigned pass = 0; pass < AM_GRANTS; ++pass) {
        for (unsigned i = 0; i < AM_GRANTS; ++i) {
            struct am_grant *g = &m->grants[i];
            if (g->live && (!am_domain_live(m, g->owner) ||
                (g->parent.slot && !am_grant_live(m, g->parent)))) g->live = false;
        }
    }
    for (unsigned i = 0; i < AM_GRANTS; ++i) {
        struct am_grant *g = &m->grants[i];
        if (!g->live) {
            const uint32_t generation = g->generation;
            am_zero(g, sizeof(*g));
            g->generation = generation;
        }
    }
    for (unsigned i = 0; i < AM_OBJECTS; ++i) {
        struct am_object *o = &m->objects[i];
        bool referenced = false;
        for (unsigned j = 0; j < AM_GRANTS; ++j)
            if (m->grants[j].live && am_same(m->grants[j].object,
                (struct am_key){i + 1, o->generation})) referenced = true;
        if (!referenced) {
            const uint32_t generation = o->generation;
            o->live = false; o->creator = (struct am_key){0, 0};
            o->generation = generation;
        }
    }
}

static bool am_revoke(struct am_model *m, struct am_key owner, struct am_key handle)
{
    if (!am_access(m, owner, handle, 0)) return false;
    m->grants[handle.slot - 1].live = false;
    am_collect(m);
    return true;
}

static bool am_domain_close(struct am_model *m, struct am_key owner)
{
    if (!am_domain_live(m, owner)) return false;
    struct am_domain *d = &m->domains[owner.slot - 1];
    d->live = false;
    d->object_limit = d->grant_limit = 0;
    am_collect(m);
    return true;
}

static bool am_invariants(const struct am_model *m)
{
    for (unsigned i = 0; i < AM_DOMAINS; ++i) {
        const struct am_domain *d = &m->domains[i];
        if (!d->live) {
            if (d->object_limit || d->grant_limit) return false;
        } else if (!d->generation || !d->object_limit || d->object_limit > AM_OBJECTS ||
                   !d->grant_limit || d->grant_limit > AM_GRANTS ||
                   am_objects_used(m, (struct am_key){i + 1, d->generation}) > d->object_limit ||
                   am_grants_used(m, (struct am_key){i + 1, d->generation}) > d->grant_limit) return false;
    }
    for (unsigned i = 0; i < AM_GRANTS; ++i) {
        const struct am_grant *g = &m->grants[i];
        if (!g->live) {
            if (g->rights || g->owner.slot || g->owner.generation || g->object.slot ||
                g->object.generation || g->parent.slot || g->parent.generation) return false;
            continue;
        }
        if (!g->generation || !g->rights || (g->rights & ~AM_ALL) ||
            !am_domain_live(m, g->owner) || !am_object_live(m, g->object)) return false;
        struct am_key cursor = {i + 1, g->generation};
        unsigned depth;
        for (depth = 0; depth < AM_GRANTS; ++depth) {
            const struct am_grant *p = &m->grants[cursor.slot - 1];
            if (!p->parent.slot) {
                if (p->parent.generation || !am_same(p->owner, m->objects[p->object.slot - 1].creator))
                    return false;
                break;
            }
            if (!am_grant_live(m, p->parent)) return false;
            const struct am_grant *parent = &m->grants[p->parent.slot - 1];
            if (!(parent->rights & AM_DELEGATE) || (p->rights & ~parent->rights) ||
                !am_same(p->object, parent->object)) return false;
            cursor = p->parent;
        }
        if (depth == AM_GRANTS) return false;
    }
    for (unsigned i = 0; i < AM_OBJECTS; ++i) {
        const struct am_object *o = &m->objects[i];
        bool referenced = false;
        for (unsigned j = 0; j < AM_GRANTS; ++j)
            if (m->grants[j].live && am_same(m->grants[j].object,
                (struct am_key){i + 1, o->generation})) referenced = true;
        if (o->live) {
            if (!o->generation || !referenced || !am_domain_live(m, o->creator)) return false;
        } else {
            if (referenced || o->creator.slot || o->creator.generation) return false;
            for (unsigned j = 0; j < AM_BYTES; ++j) if (o->bytes[j]) return false;
        }
    }
    return true;
}

#endif
