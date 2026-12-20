#ifndef MEILIS_PRIVATE_ORGANIZER_STATE_H
#define MEILIS_PRIVATE_ORGANIZER_STATE_H

#include "../experiments/organizer/organizer.h"

enum { OU_PAGE = 5, TE_ORG_TITLE = 4, TE_ORG_BODY = 5 };
struct ou_state {
    struct org_store store;
    struct org_item draft;
    enum org_kind kind;
    enum org_result result;
    unsigned page, field;
    bool active, composing, deleting;
};

static inline void ou_cancel(struct ou_state *s)
{
    ti_wipe((char *)&s->draft, sizeof s->draft);
    s->composing = s->deleting = false;
    s->field = 0;
    s->result = ORG_OK;
}
static inline void ou_open(struct ou_state *s, enum org_kind kind)
{
    ou_cancel(s);
    s->active = true; s->kind = kind; s->page = 0;
    if (!s->store.next_id) {
        ti_wipe((char *)&s->store, sizeof s->store);
        s->store.next_id = 1;
    }
}
static inline void ou_close(struct ou_state *s)
{
    ti_wipe((char *)s, sizeof *s);
}
static inline unsigned ou_count(const struct ou_state *s)
{
    unsigned n = 0;
    for (unsigned i = 0; i < ORG_ITEMS; ++i)
        if (s->store.items[i].id && s->store.items[i].kind == s->kind) ++n;
    return n;
}
static inline const struct org_item *ou_row(const struct ou_state *s, unsigned row)
{
    if (row >= OU_PAGE) return NULL;
    unsigned n = s->page * OU_PAGE + row;
    for (unsigned i = 0; i < ORG_ITEMS; ++i) {
        const struct org_item *item = &s->store.items[i];
        if (item->id && item->kind == s->kind) {
            if (!n) return item;
            --n;
        }
    }
    return NULL;
}
static inline bool ou_begin(struct ou_state *s, uint64_t id, uint64_t utc)
{
    const struct org_item *item = id ? org_find(&s->store, id) : NULL;
    if (!s->active || (id && (!item || item->kind != s->kind))) return false;
    ou_cancel(s);
    if (item) org_copy(&s->draft, item, sizeof s->draft);
    else {
        s->draft.kind = s->kind;
        s->draft.has_due = s->kind == ORG_EVENT || s->kind == ORG_ALARM;
        if (s->draft.has_due) s->draft.due_utc = utc < ORG_END_UTC ? (uint32_t)utc / 60 * 60 : 0;
    }
    s->composing = true;
    return true;
}
static inline void ou_shift(struct ou_state *s, int seconds)
{
    if (!s->composing || !s->draft.has_due) return;
    uint64_t old = s->draft.due_utc;
    if (old >= ORG_END_UTC) return;
    if (seconds < 0) {
        uint64_t amount = (uint64_t)-(int64_t)seconds;
        if (old >= amount) s->draft.due_utc -= amount;
    } else if ((unsigned)seconds < ORG_END_UTC - old) s->draft.due_utc += (unsigned)seconds;
}
static inline enum org_result ou_save(struct ou_state *s)
{
    if (!s->composing) return ORG_INVALID;
    struct org_item *d = &s->draft;
    size_t title = 0, body = 0;
    while (title < sizeof d->title && d->title[title]) ++title;
    while (body < sizeof d->body && d->body[body]) ++body;
    struct org_content c = {d->kind,d->title,d->body,title,body,d->completed,false,d->has_due,d->due_utc};
    struct org_change change = org_save(&s->store,d->id,d->revision,&c);
    s->result = change.result;
    if (change.result == ORG_OK) ou_cancel(s);
    return change.result;
}
static inline enum org_result ou_delete(struct ou_state *s)
{
    if (!s->composing || !s->draft.id || !s->deleting) return ORG_INVALID;
    struct org_change change = org_remove(&s->store,s->draft.id,s->draft.revision);
    s->result = change.result;
    if (change.result == ORG_OK) {
        ou_cancel(s);
        while (s->page && s->page * OU_PAGE >= ou_count(s)) --s->page;
    }
    return change.result;
}

#endif
