#ifndef MEILIS_EXPERIMENT_ORGANIZER_H
#define MEILIS_EXPERIMENT_ORGANIZER_H

#include "text_input.h"

#define ORG_ITEMS 32
#define ORG_TITLE_BYTES 64
#define ORG_BODY_BYTES 256
#define ORG_END_UTC UINT64_C(4291747200)

enum org_kind { ORG_NOTE, ORG_TASK, ORG_EVENT, ORG_ALARM, ORG_KINDS };
enum org_result { ORG_OK, ORG_INVALID, ORG_NOT_FOUND, ORG_CONFLICT, ORG_FULL, ORG_EXHAUSTED };
struct org_date { unsigned year, month, day, hour, minute, second; };
struct org_content {
    enum org_kind kind;
    const char *title, *body;
    size_t title_bytes, body_bytes;
    bool completed, enabled, has_due;
    uint64_t due_utc;
};
struct org_item {
    uint64_t id, revision, due_utc;
    enum org_kind kind;
    bool completed, enabled, has_due;
    char title[ORG_TITLE_BYTES + 1], body[ORG_BODY_BYTES + 1];
};
struct org_store { uint64_t next_id; struct org_item items[ORG_ITEMS]; };
struct org_change { enum org_result result; uint64_t id, revision; };

static inline unsigned org_month_days(unsigned year, unsigned month)
{
    static const unsigned char days[] = {31,28,31,30,31,30,31,31,30,31,30,31};
    if (!month || month > 12) return 0;
    return days[month - 1] + (month == 2 && year % 4 == 0 && (year % 100 != 0 || year % 400 == 0));
}

/* Explicit UTC only. Time zones, DST and delivery policy are not inferred here. */
static inline bool org_utc(struct org_date d, uint64_t *seconds)
{
    if (!seconds || d.year < 1970 || d.year > 2105 || !d.month || d.month > 12 ||
        !d.day || d.day > org_month_days(d.year, d.month) || d.hour > 23 || d.minute > 59 || d.second > 59) return false;
    uint64_t days = d.day - 1;
    for (unsigned y = 1970; y < d.year; ++y) days += 337 + org_month_days(y, 2);
    for (unsigned m = 1; m < d.month; ++m) days += org_month_days(d.year, m);
    *seconds = ((days * 24 + d.hour) * 60 + d.minute) * 60 + d.second;
    return true;
}

static inline bool org_content_valid(const struct org_content *c)
{
    if (!c || (unsigned)c->kind >= ORG_KINDS || !c->title_bytes || c->title_bytes > ORG_TITLE_BYTES ||
        c->body_bytes > ORG_BODY_BYTES || !ti_utf8(c->title, c->title_bytes, false) ||
        !ti_utf8(c->body, c->body_bytes, true)) return false;
    bool visible = false;
    for (size_t i = 0; i < c->title_bytes; ++i) if ((unsigned char)c->title[i] > 32) visible = true;
    if (!visible || (c->completed && c->kind != ORG_TASK)) return false;
    if (c->has_due ? c->due_utc >= ORG_END_UTC : c->due_utc != 0) return false;
    if (c->kind == ORG_NOTE && (c->has_due || c->enabled)) return false;
    if ((c->kind == ORG_ALARM || c->kind == ORG_EVENT) && !c->has_due) return false;
    if (c->enabled && (!c->has_due || c->completed)) return false;
    return true;
}

static inline struct org_store org_empty(void)
{
    return (struct org_store){ .next_id = 1 };
}

static inline const struct org_item *org_find(const struct org_store *s, uint64_t id)
{
    if (!s || !id) return NULL;
    for (unsigned i = 0; i < ORG_ITEMS; ++i) if (s->items[i].id == id) return &s->items[i];
    return NULL;
}

static inline void org_copy(void *destination, const void *source, size_t length)
{
    volatile unsigned char *out = destination;
    const unsigned char *in = source;
    while (length--) *out++ = *in++;
}

static inline struct org_change org_save(struct org_store *s, uint64_t id, uint64_t revision,
    const struct org_content *c)
{
    struct org_change result = {ORG_INVALID, 0, 0};
    if (!s || !s->next_id || !org_content_valid(c) || (!id && revision)) return result;
    unsigned slot = ORG_ITEMS, count = 0;
    static const unsigned limits[] = {16,16,8,8};
    for (unsigned i = 0; i < ORG_ITEMS; ++i) {
        if (s->items[i].id && s->items[i].kind == c->kind) ++count;
        if ((id && s->items[i].id == id) || (!id && !s->items[i].id && slot == ORG_ITEMS)) slot = i;
    }
    if (id) {
        if (slot == ORG_ITEMS) { result.result = ORG_NOT_FOUND; return result; }
        if (s->items[slot].revision != revision || s->items[slot].kind != c->kind) {
            result.result = ORG_CONFLICT; return result;
        }
        if (revision == UINT64_MAX) { result.result = ORG_EXHAUSTED; return result; }
    } else {
        if (slot == ORG_ITEMS || count >= limits[c->kind]) { result.result = ORG_FULL; return result; }
        if (s->next_id == UINT64_MAX) { result.result = ORG_EXHAUSTED; return result; }
    }
    struct org_item item;
    ti_wipe((char *)&item, sizeof item);
    item.id = id ? id : s->next_id;
    item.revision = id ? revision + 1 : 1;
    item.kind = c->kind; item.completed = c->completed; item.enabled = c->enabled;
    item.has_due = c->has_due; item.due_utc = c->due_utc;
    for (size_t i = 0; i < c->title_bytes; ++i) item.title[i] = c->title[i];
    for (size_t i = 0; i < c->body_bytes; ++i) item.body[i] = c->body[i];
    org_copy(&s->items[slot], &item, sizeof item);
    if (!id) ++s->next_id;
    return (struct org_change){ORG_OK, item.id, item.revision};
}

static inline struct org_change org_remove(struct org_store *s, uint64_t id, uint64_t revision)
{
    if (!s || !id) return (struct org_change){ORG_INVALID,0,0};
    for (unsigned i = 0; i < ORG_ITEMS; ++i) {
        if (s->items[i].id != id) continue;
        if (s->items[i].revision != revision) return (struct org_change){ORG_CONFLICT,0,0};
        ti_wipe((char *)&s->items[i], sizeof s->items[i]);
        return (struct org_change){ORG_OK,id,revision};
    }
    return (struct org_change){ORG_NOT_FOUND,0,0};
}

/* Pure query, not a scheduler: it neither delivers nor acknowledges notifications. */
static inline size_t org_due(const struct org_store *s, uint64_t now, uint64_t *ids, size_t capacity)
{
    if (!s || (!ids && capacity) || now >= ORG_END_UTC) return 0;
    size_t count = 0;
    for (unsigned i = 0; i < ORG_ITEMS; ++i) {
        const struct org_item *item = &s->items[i];
        if (item->id && item->has_due && item->enabled && !item->completed && item->due_utc <= now) {
            if (count < capacity) ids[count] = item->id;
            ++count;
        }
    }
    return count;
}

#endif
