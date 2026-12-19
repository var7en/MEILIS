#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "text_keyboard.h"

static unsigned rng = 0x6d65696c;
static unsigned random_value(void) { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }

static void basics(void)
{
    char buffer[17] = "";
    struct ti_field f = {0};
    assert(!ti_focus(NULL, 1, buffer, sizeof buffer, 0, false, false));
    assert(!ti_focus(&f, 0, buffer, sizeof buffer, 0, false, false));
    uint64_t token = ti_focus(&f, 7, buffer, sizeof buffer, 0, false, false);
    assert(token && !ti_focus(&f, 8, buffer, sizeof buffer, 0, false, false));
    assert(ti_insert(&f, token, "Aя🙂Z", 8));
    assert(f.length == 8 && f.cursor == 8 && !strcmp(buffer, "Aя🙂Z"));
    assert(!ti_select(&f, token, 2, 8));
    assert(ti_select(&f, token, 1, 7));
    char copy[16] = "unchanged";
    assert(!ti_copy_selection(&f, token, copy, 6) && !strcmp(copy, "unchanged"));
    assert(ti_copy_selection(&f, token, copy, sizeof copy) && !strcmp(copy, "я🙂"));
    assert(!ti_copy_selection(&f, token, buffer + 1, 8));
    assert(ti_insert(&f, token, "Й", 2) && !strcmp(buffer, "AЙZ"));
    assert(ti_move(&f, token, false, false) && f.cursor == 1);
    assert(ti_delete(&f, token, true) && !strcmp(buffer, "AZ"));
    assert(ti_delete(&f, token, false) && !strcmp(buffer, "Z"));
    assert(ti_delete(&f, token, false) && !strcmp(buffer, "Z"));
    assert(ti_select(&f, token, f.length, f.length));
    assert(ti_insert(&f, token, "123456789012345", 15) && f.length == 16);
    struct ti_field old = f; char before[17]; memcpy(before, buffer, sizeof before);
    assert(!ti_insert(&f, token, "X", 1));
    assert(!memcmp(&f, &old, sizeof f) && !memcmp(buffer, before, sizeof buffer));
    assert(!ti_insert(&f, token, buffer, 1));
    assert(!ti_insert(&f, token, "\xc0\x80", 2));
    assert(!ti_insert(&f, token, "\n", 1));
    assert(ti_blur(&f, token));
    uint64_t second = ti_focus(&f, 7, buffer, sizeof buffer, 16, false, false);
    assert(second > token && !ti_insert(&f, token, "X", 1) && !ti_blur(&f, token));
    assert(ti_blur(&f, second));
    f.generation = UINT64_MAX;
    assert(!ti_focus(&f, 7, buffer, sizeof buffer, 16, false, false));

    struct ti_field secret = {0}; char password[32] = "SyntheticOnly";
    token = ti_focus(&secret, 10, password, sizeof password, 13, true, false);
    assert(token && ti_select(&secret, token, 0, secret.length));
    assert(!ti_copy_selection(&secret, token, copy, sizeof copy));
    assert(ti_insert(&secret, token, "Q", 1));
    for (unsigned i = 1; i < sizeof password; ++i) assert(!password[i]);
    assert(ti_blur(&secret, token));
    for (unsigned i = 0; i < sizeof password; ++i) assert(!password[i]);
}

static void mapping(void)
{
    char key[5];
    assert(ti_keymap(TI_QWERTY, false, 16, key) == 1 && !strcmp(key, "q"));
    assert(ti_keymap(TI_JCUKEN, false, 16, key) == 2 && !strcmp(key, "й"));
    assert(ti_keymap(TI_JCUKEN, true, 41, key) == 2 && !strcmp(key, "Ё"));
    assert(ti_keymap(TI_JCUKEN, true, 4, key) == 3 && !strcmp(key, "№"));
    assert(!ti_keymap((enum ti_layout)8, false, 16, key));
    for (unsigned layout = 0; layout < 2; ++layout) for (unsigned shift = 0; shift < 2; ++shift) {
        for (unsigned code = 0; code < 1024; ++code) {
            size_t n = ti_keymap((enum ti_layout)layout, shift, code, key);
            assert(n <= 4 && (!n || (!key[n] && ti_utf8(key, n, false))));
        }
    }
    char text[64] = ""; struct ti_field f = {0};
    uint64_t token = ti_focus(&f, 1, text, sizeof text, 0, false, true);
    assert(ti_key(&f, token, TI_QWERTY, false, 16));
    assert(ti_key(&f, token, TI_JCUKEN, false, 16));
    assert(ti_key(&f, token, TI_JCUKEN, false, 28));
    assert(ti_key(&f, token, TI_JCUKEN, false, 15));
    assert(!strcmp(text, "qй\n\t"));
    assert(ti_key(&f, token, TI_QWERTY, true, 102) && f.cursor == 0 && f.anchor == f.length);
    assert(ti_key(&f, token, TI_QWERTY, false, 111) && !text[0]);
    assert(!ti_key(&f, token, TI_QWERTY, false, 999));
}

static void randomized(void)
{
    const char *pieces[] = {"a", "Я", "🙂", "\n", "\t", "\xf4\x8f\xbf\xbf", "\xed\xa0\x80", "\x80", "\xc0\x80"};
    char text[65] = ""; struct ti_field f = {0};
    uint64_t token = ti_focus(&f, 1, text, sizeof text, 0, false, true);
    for (unsigned i = 0; i < 100000; ++i) {
        struct ti_field before = f; char bytes[65]; memcpy(bytes, text, sizeof bytes);
        bool ok;
        switch (random_value() % 6) {
            case 0: { const char *p = pieces[random_value() % 9]; ok = ti_insert(&f, token, p, strlen(p)); break; }
            case 1: ok = ti_move(&f, token, random_value() & 1, random_value() & 1); break;
            case 2: ok = ti_delete(&f, token, random_value() & 1); break;
            case 3: ok = ti_select(&f, token, random_value() % 67, random_value() % 67); break;
            case 4: ok = ti_insert(&f, token + 1, "stale", 5); break;
            default: ok = ti_key(&f, token, (enum ti_layout)(random_value() & 1), random_value() & 1, random_value() % 128); break;
        }
        if (!ok) assert(!memcmp(&before, &f, sizeof f) && !memcmp(bytes, text, sizeof text));
        assert(ti_active(&f, token));
        for (size_t j = f.length; j < sizeof text; ++j) assert(!text[j]);
    }
}

static void utf8_corpus(const char *path)
{
    FILE *file = fopen(path, "rb"); assert(file);
    unsigned char record[7]; size_t n = 0;
    while (fread(record, 1, sizeof record, file) == sizeof record) {
        assert(record[0] <= 4);
        assert(ti_utf8((const char *)record + 3, record[0], false) == (bool)record[1]);
        assert(ti_utf8((const char *)record + 3, record[0], true) == (bool)record[2]);
        ++n;
    }
    assert(feof(file) && n > 100000); fclose(file);
    printf("PASS UTF-8 differential corpus: %zu Python-reference records\n", n);
}

static uint32_t little32(const unsigned char *p)
{
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static void edit_corpus(const char *path)
{
    FILE *file = fopen(path, "rb"); assert(file);
    unsigned char record[113]; char text[65] = ""; struct ti_field f = {0};
    uint64_t token = ti_focus(&f, 1, text, sizeof text, 0, false, true);
    unsigned count = 0;
    while (fread(record, 1, sizeof record, file) == sizeof record) {
        unsigned op = little32(record), a = little32(record + 4), b = little32(record + 8), n = little32(record + 12);
        assert(n <= 16);
        bool ok;
        switch (op) {
            case 0: ok = ti_move(&f, token, a, b); break;
            case 1: ok = ti_select(&f, token, a, b); break;
            case 2: ok = ti_insert(&f, token, (const char *)record + 32, n); break;
            case 3: ok = ti_delete(&f, token, a); break;
            case 4: ok = ti_insert(&f, token + 1, (const char *)record + 32, n); break;
            default: assert(0); return;
        }
        assert(ok == (bool)little32(record + 16));
        assert(f.length == little32(record + 20) && f.cursor == little32(record + 24) && f.anchor == little32(record + 28));
        assert(!memcmp(text, record + 48, sizeof text));
        ++count;
    }
    assert(feof(file) && count == 30000); fclose(file);
    printf("PASS edit differential corpus: %u Python string-reference transitions\n", count);
}

int main(int argc, char **argv)
{
    assert(argc == 3); basics(); mapping(); randomized(); utf8_corpus(argv[1]); edit_corpus(argv[2]);
    puts("PASS text input: boundaries/selection/delete/focus/stale/quotas/secret wipe/keymaps/100000 random transitions");
}
