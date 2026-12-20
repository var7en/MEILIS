#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "authority.h"

static void clean(const struct am_model *m)
{
    assert(am_invariants(m));
    for (unsigned i = 0; i < AM_OBJECTS; ++i) assert(!m->objects[i].live);
    for (unsigned i = 0; i < AM_GRANTS; ++i) assert(!m->grants[i].live);
}

static void directed(void)
{
    for (unsigned source_rights = 1; source_rights <= AM_ALL; ++source_rights) {
        for (unsigned child_rights = 0; child_rights <= 15; ++child_rights) {
            struct am_model m = {0}, before;
            struct am_key a = am_domain_create(&m, 2, 4), b = am_domain_create(&m, 2, 4);
            struct am_key h = am_page_create(&m, a, source_rights);
            before = m;
            struct am_key child = am_delegate(&m, a, h, b, child_rights);
            const bool allowed = (source_rights & AM_DELEGATE) && child_rights &&
                                 !(child_rights & ~source_rights);
            assert(!!child.slot == allowed);
            if (!allowed) assert(!memcmp(&before, &m, sizeof(m)));
            uint8_t byte = 0x55, out = 0x99;
            before = m;
            assert(!am_write(&m, b, h, 0, &byte, 1));
            assert(!memcmp(&before, &m, sizeof(m)));
            if (child.slot) {
                bool written = am_write(&m, b, child, 0, &byte, 1);
                assert(written == !!(child_rights & AM_WRITE));
                bool read = am_read(&m, b, child, 0, &out, 1);
                assert(read == !!(child_rights & AM_READ));
                assert(out == (read ? (written ? byte : 0) : 0x99));
            }
            assert(am_invariants(&m));
            assert(am_domain_close(&m, a));
            assert(am_domain_close(&m, b));
            clean(&m);
        }
    }
    struct am_model m = {0}, before;
    struct am_key a = am_domain_create(&m, AM_OBJECTS, AM_GRANTS);
    struct am_key b = am_domain_create(&m, 1, AM_GRANTS);
    struct am_key c = am_domain_create(&m, 1, AM_GRANTS);
    struct am_key root = am_page_create(&m, a, AM_ALL);
    struct am_key branch = am_delegate(&m, a, root, b, AM_READ | AM_DELEGATE);
    struct am_key leaf = am_delegate(&m, b, branch, c, AM_READ);
    struct am_key sibling = am_delegate(&m, a, root, c, AM_WRITE);
    assert(am_objects_used(&m, a) == 1 && !am_objects_used(&m, b));
    assert(am_revoke(&m, b, branch));
    assert(!am_grant_live(&m, leaf) && am_grant_live(&m, sibling));
    struct am_key replacement = am_delegate(&m, a, root, b, AM_READ);
    assert(replacement.slot == branch.slot && replacement.generation > branch.generation);
    before = m;
    assert(!am_revoke(&m, b, branch) && !am_domain_close(&m, (struct am_key){a.slot, 0}));
    assert(!memcmp(&before, &m, sizeof(m)));
    uint8_t in[AM_BYTES], out[AM_BYTES];
    memset(in, 0xab, sizeof(in));
    assert(am_write(&m, a, root, 0, in, AM_BYTES));
    assert(am_read(&m, a, root, 0, out, AM_BYTES) && !memcmp(in, out, AM_BYTES));
    const uint32_t bad[][2] = {{0, AM_BYTES+1}, {AM_BYTES, 1}, {UINT32_MAX, 1}, {1, UINT32_MAX}};
    for (unsigned i = 0; i < sizeof(bad) / sizeof(bad[0]); ++i) {
        before = m;
        memset(out, 0x77, sizeof(out));
        assert(!am_write(&m, a, root, bad[i][0], in, bad[i][1]));
        assert(!am_read(&m, a, root, bad[i][0], out, bad[i][1]));
        assert(!memcmp(&before, &m, sizeof(m)));
        for (unsigned j = 0; j < AM_BYTES; ++j) assert(out[j] == 0x77);
    }
    assert(am_read(&m, a, root, AM_BYTES, NULL, 0));
    assert(am_write(&m, a, root, AM_BYTES, NULL, 0));
    assert(!am_read(&m, a, root, 0, NULL, 1));
    assert(!am_write(&m, a, root, 0, NULL, 1));
    assert(am_domain_close(&m, a));
    clean(&m);
    struct am_key new_a = am_domain_create(&m, AM_OBJECTS, AM_GRANTS);
    assert(new_a.slot == a.slot && new_a.generation > a.generation);
    struct am_key new_root = am_page_create(&m, new_a, AM_ALL);
    assert(new_root.slot == root.slot && new_root.generation > root.generation);
    assert(am_read(&m, new_a, new_root, 0, out, AM_BYTES));
    for (unsigned j = 0; j < AM_BYTES; ++j) assert(out[j] == 0);
    assert(!am_access(&m, a, new_root, 0) && !am_access(&m, new_a, root, 0));
    assert(am_domain_close(&m, new_a));
    assert(am_domain_close(&m, b));
    assert(am_domain_close(&m, c));
    clean(&m);

    am_zero(&m, sizeof(m));
    a = am_domain_create(&m, 1, 1);
    root = am_page_create(&m, a, AM_ALL);
    before = m;
    assert(!am_page_create(&m, a, AM_ALL).slot);
    assert(!am_delegate(&m, a, root, a, AM_READ).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    assert(am_revoke(&m, a, root));
    root = am_page_create(&m, a, AM_ALL);
    assert(root.slot);
    assert(am_domain_close(&m, a));
    clean(&m);

    am_zero(&m, sizeof(m));
    for (unsigned i = 0; i < AM_DOMAINS; ++i) assert(am_domain_create(&m, 1, 1).slot);
    before = m;
    assert(!am_domain_create(&m, 1, 1).slot && !am_domain_create(&m, 0, 1).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    for (unsigned i = 0; i < AM_DOMAINS; ++i)
        assert(am_domain_close(&m, (struct am_key){i + 1, m.domains[i].generation}));
    clean(&m);

    am_zero(&m, sizeof(m));
    a = am_domain_create(&m, AM_OBJECTS, AM_GRANTS);
    for (unsigned i = 0; i < AM_OBJECTS; ++i) assert(am_page_create(&m, a, AM_ALL).slot);
    before = m;
    assert(!am_page_create(&m, a, AM_ALL).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    assert(am_domain_close(&m, a));
    clean(&m);

    am_zero(&m, sizeof(m));
    a = am_domain_create(&m, AM_OBJECTS, AM_GRANTS);
    root = am_page_create(&m, a, AM_ALL);
    for (unsigned i = 1; i < AM_GRANTS; ++i) assert(am_delegate(&m, a, root, a, AM_ALL).slot);
    before = m;
    assert(!am_page_create(&m, a, AM_ALL).slot);
    assert(!am_delegate(&m, a, root, a, AM_READ).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    assert(am_revoke(&m, a, root));
    clean(&m);

    am_zero(&m, sizeof(m));
    for (unsigned i = 0; i < AM_DOMAINS; ++i) m.domains[i].generation = UINT32_MAX;
    before = m;
    assert(!am_domain_create(&m, 1, 1).slot && !memcmp(&before, &m, sizeof(m)));
    m.domains[AM_DOMAINS-1].generation = UINT32_MAX-1;
    a = am_domain_create(&m, 1, 1);
    assert(a.generation == UINT32_MAX);
    for (unsigned i = 0; i < AM_OBJECTS; ++i) m.objects[i].generation = UINT32_MAX;
    before = m;
    assert(!am_page_create(&m, a, AM_ALL).slot && !memcmp(&before, &m, sizeof(m)));
    m.objects[0].generation = UINT32_MAX-1;
    for (unsigned i = 0; i < AM_GRANTS; ++i) m.grants[i].generation = UINT32_MAX;
    before = m;
    assert(!am_page_create(&m, a, AM_ALL).slot && !memcmp(&before, &m, sizeof(m)));
    m.grants[0].generation = UINT32_MAX-1;
    root = am_page_create(&m, a, AM_ALL);
    assert(root.generation == UINT32_MAX && m.objects[0].generation == UINT32_MAX);
    assert(am_domain_close(&m, a));
    before = m;
    assert(!am_domain_create(&m, 1, 1).slot && !memcmp(&before, &m, sizeof(m)));
    clean(&m);
    puts("PASS directed rights/owners/ranges/quotas/revocation/wipe/reuse/exhaustion");
}

static void edge_cases(void)
{
    struct am_model m = {0}, before;
    struct am_key a = am_domain_create(&m, 2, AM_GRANTS);
    struct am_key filler = am_page_create(&m, a, AM_ALL);
    struct am_key padding[AM_GRANTS - 1];
    for (unsigned i = 0; i < AM_GRANTS - 2; ++i)
        padding[i] = am_delegate(&m, a, filler, a, AM_ALL);
    struct am_key root = am_page_create(&m, a, AM_ALL), cursor = root;
    assert(root.slot == AM_GRANTS);
    for (unsigned i = AM_GRANTS - 2; i > 0; --i) {
        assert(am_revoke(&m, a, padding[i - 1]));
        cursor = am_delegate(&m, a, cursor, a, AM_ALL);
        assert(cursor.slot == i + 1);
        assert(am_invariants(&m));
    }
    assert(am_revoke(&m, a, filler));
    cursor = am_delegate(&m, a, cursor, a, AM_ALL);
    assert(cursor.slot == 1 && am_grants_used(&m, a) == AM_GRANTS);
    assert(am_objects_used(&m, a) == 1 && am_invariants(&m));
    assert(am_revoke(&m, a, root));
    clean(&m);
    assert(am_domain_close(&m, a));

    am_zero(&m, sizeof(m));
    a = am_domain_create(&m, 1, AM_GRANTS);
    struct am_key b = am_domain_create(&m, 1, 2);
    struct am_key c = am_domain_create(&m, 1, 2);
    root = am_page_create(&m, a, AM_ALL);
    struct am_key branch = am_delegate(&m, a, root, b, AM_ALL);
    struct am_key leaf = am_delegate(&m, b, branch, c, AM_READ);
    struct am_key sibling = am_delegate(&m, a, root, c, AM_READ);
    assert(am_domain_close(&m, b));
    assert(!am_grant_live(&m, leaf) && am_grant_live(&m, sibling));
    assert(am_grant_live(&m, root) && am_invariants(&m));
    before = m;
    assert(!am_page_create(&m, a, AM_ALL).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    struct am_key own_c = am_page_create(&m, c, AM_ALL);
    assert(own_c.slot);
    before = m;
    assert(!am_delegate(&m, a, root, c, AM_READ).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    assert(am_objects_used(&m, a) == 1 && am_objects_used(&m, c) == 1);
    assert(am_domain_close(&m, a));
    assert(am_grant_live(&m, own_c) && !am_grant_live(&m, sibling));
    assert(am_domain_close(&m, c));
    clean(&m);

    am_zero(&m, sizeof(m));
    a = am_domain_create(&m, 2, AM_GRANTS);
    root = am_page_create(&m, a, AM_ALL);
    for (unsigned i = 1; i < AM_GRANTS; ++i) m.grants[i].generation = UINT32_MAX;
    before = m;
    assert(!am_delegate(&m, a, root, a, AM_ALL).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    m.grants[AM_GRANTS - 1].generation = UINT32_MAX - 1;
    cursor = am_delegate(&m, a, root, a, AM_READ);
    assert(cursor.slot == AM_GRANTS && cursor.generation == UINT32_MAX);
    assert(am_revoke(&m, a, cursor));
    before = m;
    assert(!am_delegate(&m, a, root, a, AM_READ).slot);
    assert(!memcmp(&before, &m, sizeof(m)));
    assert(am_domain_close(&m, a));
    clean(&m);
    m.domains[0].generation = UINT32_MAX;
    m.objects[0].generation = UINT32_MAX;
    a = am_domain_create(&m, 2, AM_GRANTS);
    root = am_page_create(&m, a, AM_ALL);
    assert(a.slot == 2 && root.slot == 1 && m.grants[0].object.slot == 2);
    assert(am_domain_close(&m, a));
    clean(&m);
    puts("PASS reverse-depth-32/intermediate-close/independent-quotas/retired-slots");
}

static void snapshot(const struct am_model *m)
{
    printf("S");
    for (unsigned i = 0; i < AM_DOMAINS; ++i) {
        const struct am_domain *d = &m->domains[i];
        printf(" D%u,%u,%u,%u", d->generation, (unsigned)d->live, d->object_limit, d->grant_limit);
    }
    for (unsigned i = 0; i < AM_OBJECTS; ++i) {
        const struct am_object *o = &m->objects[i];
        printf(" O%u,%u,%u,%u:", o->generation, (unsigned)o->live, o->creator.slot, o->creator.generation);
        for (unsigned j = 0; j < AM_BYTES; ++j) printf("%02x", (unsigned)o->bytes[j]);
    }
    for (unsigned i = 0; i < AM_GRANTS; ++i) {
        const struct am_grant *g = &m->grants[i];
        printf(" G%u,%u,%u,%u,%u,%u,%u,%u,%u", g->generation, (unsigned)g->live,
               g->rights, g->owner.slot, g->owner.generation, g->object.slot,
               g->object.generation, g->parent.slot, g->parent.generation);
    }
    putchar('\n');
}

static void corpus(const char *path)
{
    FILE *f = fopen(path, "r");
    assert(f);
    struct am_model m = {0};
    unsigned op, as, ag, hs, hg, bs, bg, arg, offset;
    unsigned long count = 0;
    while (fscanf(f, "%u %u %u %u %u %u %u %u %u", &op,&as,&ag,&hs,&hg,&bs,&bg,&arg,&offset) == 9) {
        const struct am_model before = m;
        struct am_key a = {as,ag}, h = {hs,hg}, b = {bs,bg}, result = {0,0};
        bool ok = false;
        uint8_t value = 0xd3, input = arg & 255;
        switch (op) {
        case 0: result = am_domain_create(&m, arg, offset); ok = !!result.slot; break;
        case 1: result = am_page_create(&m, a, arg); ok = !!result.slot; break;
        case 2: result = am_delegate(&m, a, h, b, arg); ok = !!result.slot; break;
        case 3: ok = am_revoke(&m, a, h); break;
        case 4: ok = am_domain_close(&m, a); break;
        case 5: ok = am_read(&m, a, h, offset, &value, 1); break;
        case 6: ok = am_write(&m, a, h, offset, &input, 1); break;
        default: assert(false);
        }
        if (!ok) {
            assert(!memcmp(&before, &m, sizeof(m)));
            assert(value == 0xd3);
        }
        assert(am_invariants(&m));
        uint32_t domains = 0, objects = 0, grants = 0;
        for (unsigned i = 0; i < AM_DOMAINS; ++i) if (m.domains[i].live) domains |= UINT32_C(1) << i;
        for (unsigned i = 0; i < AM_OBJECTS; ++i) if (m.objects[i].live) objects |= UINT32_C(1) << i;
        for (unsigned i = 0; i < AM_GRANTS; ++i) if (m.grants[i].live) grants |= UINT32_C(1) << i;
        printf("%u %u %u %u %u %u %u\n", ok, result.slot, result.generation, value, domains, objects, grants);
        ++count;
        if (count % 257 == 0) snapshot(&m);
    }
    assert(feof(f));
    fclose(f);
    snapshot(&m);
    for (unsigned i = 0; i < AM_DOMAINS; ++i)
        if (m.domains[i].live) assert(am_domain_close(&m, (struct am_key){i+1,m.domains[i].generation}));
    clean(&m);
    fprintf(stderr, "PASS %lu differential transitions; final close/wipe\n", count);
}

int main(int argc, char **argv)
{
    if (argc == 2) corpus(argv[1]);
    else { assert(argc == 1); directed(); edge_cases(); }
    return 0;
}
