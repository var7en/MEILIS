#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "organizer.h"

static struct org_content content(enum org_kind kind)
{
    return (struct org_content){.kind=kind,.title="План",.title_bytes=8,.body="Текст\nЗадача",.body_bytes=23,
        .enabled=kind==ORG_EVENT||kind==ORG_ALARM,.has_due=kind==ORG_EVENT||kind==ORG_ALARM,.due_utc=0};
}

static void crud(void)
{
    struct org_store s = org_empty();
    struct org_content c = content(ORG_NOTE);
    struct org_change first = org_save(&s, 0, 0, &c);
    assert(first.result == ORG_OK && first.id == 1 && first.revision == 1);
    const struct org_item *item = org_find(&s, first.id);
    assert(item && !strcmp(item->title, "План") && !strcmp(item->body, "Текст\nЗадача"));
    struct org_store snapshot = s;
    assert(org_save(&s, first.id, 0, &c).result == ORG_CONFLICT);
    assert(!memcmp(&snapshot, &s, sizeof s));
    c.body = "X"; c.body_bytes = 1;
    struct org_change second = org_save(&s, first.id, first.revision, &c);
    assert(second.result == ORG_OK && second.id == first.id && second.revision == 2);
    item = org_find(&s, first.id);
    for (unsigned i = 1; i < sizeof item->body; ++i) assert(!item->body[i]);
    assert(org_remove(&s, first.id, first.revision).result == ORG_CONFLICT);
    assert(org_remove(&s, first.id, second.revision).result == ORG_OK);
    assert(!org_find(&s, first.id));
    struct org_item empty = {0}; assert(!memcmp(&s.items[0], &empty, sizeof empty));
    struct org_change third = org_save(&s, 0, 0, &c);
    assert(third.result == ORG_OK && third.id > first.id);
    assert(org_remove(&s, first.id, first.revision).result == ORG_NOT_FOUND);
    assert(org_save(&s, first.id, first.revision, &c).result == ORG_NOT_FOUND);
    c = content(ORG_TASK);
    c.has_due = c.enabled = true; c.due_utc = 3600;
    struct org_change task = org_save(&s, 0, 0, &c); assert(task.result == ORG_OK);
    uint64_t ids[ORG_ITEMS] = {0};
    assert(org_due(&s, 3599, ids, ORG_ITEMS) == 0);
    assert(org_due(&s, 3600, ids, ORG_ITEMS) == 1 && ids[0] == task.id);
    c.completed = true; c.enabled = false;
    assert(org_save(&s, task.id, task.revision, &c).result == ORG_OK);
    assert(!org_due(&s, 3600, ids, ORG_ITEMS));
}

static void rejection_and_limits(void)
{
    struct org_store s = org_empty(), before;
    struct org_content good = content(ORG_NOTE), c;
    struct org_change n = org_save(&s, 0, 0, &good); assert(n.result == ORG_OK);
    for (unsigned test = 0; test < 15; ++test) {
        c = good;
        switch (test) {
            case 0: c.title = NULL; break;
            case 1: c.title_bytes = 0; break;
            case 2: c.title = " "; c.title_bytes = 1; break;
            case 3: c.title = "\n"; c.title_bytes = 1; break;
            case 4: c.title = "\xed\xa0\x80"; c.title_bytes = 3; break;
            case 5: c.body = "\xf4\x90\x80\x80"; c.body_bytes = 4; break;
            case 6: c.body = NULL; break;
            case 7: c.body_bytes = ORG_BODY_BYTES + 1; break;
            case 8: c.title_bytes = ORG_TITLE_BYTES + 1; break;
            case 9: c.kind = (enum org_kind)-1; break;
            case 10: c.completed = true; break;
            case 11: c.enabled = true; break;
            case 12: c.has_due = true; break;
            case 13: c.due_utc = 1; break;
            default: c.kind = ORG_ALARM; break;
        }
        before = s;
        assert(org_save(&s, 0, 0, &c).result == ORG_INVALID);
        assert(org_save(&s, n.id, n.revision, &c).result == ORG_INVALID);
        assert(!memcmp(&s, &before, sizeof s));
    }
    s = org_empty();
    c = content(ORG_ALARM);
    for (unsigned i = 0; i < 8; ++i) {
        c.due_utc = 100 + i;
        assert(org_save(&s, 0, 0, &c).result == ORG_OK);
    }
    before = s; assert(org_save(&s, 0, 0, &c).result == ORG_FULL);
    assert(!memcmp(&s, &before, sizeof s));
    uint64_t ids[2] = {999,999}; assert(org_due(&s, 200, ids, 2) == 8 && ids[0] == 1 && ids[1] == 2);
    assert(org_due(&s, 200, NULL, 0) == 8);
    assert(!org_due(&s, ORG_END_UTC, ids, 2));
    c = content(ORG_EVENT);
    for (unsigned i = 0; i < 8; ++i) assert(org_save(&s, 0, 0, &c).result == ORG_OK);
    c = content(ORG_TASK);
    for (unsigned i = 0; i < 16; ++i) assert(org_save(&s, 0, 0, &c).result == ORG_OK);
    before = s; c = content(ORG_NOTE);
    assert(org_save(&s, 0, 0, &c).result == ORG_FULL && !memcmp(&s, &before, sizeof s));
    assert(org_remove(&s, 10, 1).result == ORG_OK);
    struct org_change next = org_save(&s, 0, 0, &c); assert(next.result == ORG_OK && next.id == 33);
    c = content(ORG_NOTE); s = org_empty(); s.next_id = UINT64_MAX;
    before = s;
    assert(org_save(&s, 0, 0, &c).result == ORG_EXHAUSTED && !memcmp(&s, &before, sizeof s));
    s = org_empty(); assert(org_save(&s, 0, 0, &c).result == ORG_OK);
    s.items[0].revision = UINT64_MAX; before = s;
    assert(org_save(&s, 1, UINT64_MAX, &c).result == ORG_EXHAUSTED && !memcmp(&s, &before, sizeof s));
    c.kind = ORG_TASK;
    assert(org_save(&s, 1, UINT64_MAX, &c).result == ORG_CONFLICT);
    c = content(ORG_EVENT); c.due_utc = ORG_END_UTC;
    assert(org_save(&s, 0, 0, &c).result == ORG_INVALID);
    c.due_utc = ORG_END_UTC - 1;
    assert(org_save(&s, 0, 0, &c).result == ORG_OK);
}

static unsigned rng = 0x6f726761;
static unsigned random_value(void) { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }
static void randomized(void)
{
    struct org_store s = org_empty();
    for (unsigned step = 0; step < 50000; ++step) {
        unsigned slot = random_value() % ORG_ITEMS;
        struct org_item item = s.items[slot];
        struct org_store before = s;
        struct org_content c = content((enum org_kind)(random_value() % ORG_KINDS));
        struct org_change change;
        switch (random_value() % 4) {
            case 0: change = org_remove(&s, item.id, item.revision); break;
            case 1: change = org_save(&s, item.id, item.revision, &c); break;
            case 2: c.title = "\xc0\x80"; c.title_bytes = 2; change = org_save(&s, 0, 0, &c); break;
            default: change = org_save(&s, 0, 0, &c); break;
        }
        if (change.result != ORG_OK) assert(!memcmp(&s, &before, sizeof s));
        assert(s.next_id >= before.next_id);
        for (unsigned i = 0; i < ORG_ITEMS; ++i) {
            const struct org_item *p = &s.items[i]; if (!p->id) continue;
            assert(p->id < s.next_id && p->revision && p->kind < ORG_KINDS);
            assert(ti_utf8(p->title, strlen(p->title), false) && ti_utf8(p->body, strlen(p->body), true));
            unsigned count = 0;
            for (unsigned j = 0; j < ORG_ITEMS; ++j) {
                if (j != i) assert(s.items[j].id != p->id);
                if (s.items[j].id && s.items[j].kind == p->kind) ++count;
            }
            assert(count <= (p->kind == ORG_NOTE || p->kind == ORG_TASK ? 16 : 8));
        }
    }
}

static void dates(const char *path)
{
    uint64_t output = 123;
    assert(!org_utc((struct org_date){2100,2,29,0,0,0}, &output) && output == 123);
    assert(!org_utc((struct org_date){1969,12,31,0,0,0}, &output));
    assert(!org_utc((struct org_date){2106,1,1,0,0,0}, &output));
    assert(!org_utc((struct org_date){2026,0,1,0,0,0}, &output));
    assert(!org_utc((struct org_date){2026,1,0,0,0,0}, &output));
    assert(!org_utc((struct org_date){2026,1,1,24,0,0}, &output));
    assert(!org_utc((struct org_date){2026,1,1,0,60,0}, &output));
    assert(!org_utc((struct org_date){2026,1,1,0,0,60}, &output));
    struct record { uint32_t y,m,d,h,min,s; uint64_t epoch; } record;
    _Static_assert(sizeof record == 32, "date corpus layout");
    FILE *file = fopen(path, "rb"); assert(file); unsigned count = 0;
    while (fread(&record, 1, sizeof record, file) == sizeof record) {
        assert(org_utc((struct org_date){record.y,record.m,record.d,record.h,record.min,record.s}, &output));
        assert(output == record.epoch); ++count;
    }
    assert(feof(file) && count == 49673); fclose(file);
    printf("PASS UTC corpus: %u Python datetime reference days, 1970..2105\n", count);
}

int main(int argc, char **argv)
{
    assert(argc == 2); crud(); rejection_and_limits(); randomized(); dates(argv[1]);
    printf("PASS organizer: CRUD/IDs/revisions/quotas/8 alarms/8 events/50000 transitions; store=%zu bytes\n", sizeof(struct org_store));
}
