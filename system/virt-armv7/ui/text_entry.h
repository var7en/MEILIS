#ifndef MEILIS_PRIVATE_TEXT_ENTRY_H
#define MEILIS_PRIVATE_TEXT_ENTRY_H

#include "../experiments/organizer/text_keyboard.h"

enum { TE_NUMBER = 1, TE_MESSAGE, TE_NOTE, TE_KEYS = 128 };
struct te_editor {
    struct ti_field field;
    uint64_t token, owner[TE_KEYS];
    bool down[TE_KEYS], upper;
    enum ti_layout layout;
};

static inline void te_blur(struct te_editor *e)
{
    if (e->token) ti_blur(&e->field, e->token);
    e->token = 0;
    for (unsigned i = 0; i < TE_KEYS; ++i) e->owner[i] = 0;
}

static inline bool te_focus(struct te_editor *e, unsigned id, char *data, size_t capacity, size_t length)
{
    if (e->token && e->field.id == id && e->field.data == data)
        return ti_active(&e->field, e->token);
    te_blur(e);
    if (id) e->token = ti_focus(&e->field, id, data, capacity, length, false, false);
    return e->token != 0;
}

static inline bool te_insert(struct te_editor *e, const char *text, size_t length)
{
    struct ti_field *f = &e->field;
    if (!e->token || !ti_active(f, e->token)) return false;
    if (f->id == TE_NUMBER) {
        size_t first = f->anchor < f->cursor ? f->anchor : f->cursor;
        size_t last = f->anchor > f->cursor ? f->anchor : f->cursor;
        if (length > 20) return false;
        size_t total = f->length - (last - first) + length;
        if (total > 20) return false;
        for (size_t i = 0; i < total; ++i) {
            char c = i < first ? f->data[i] : i < first + length ? text[i-first] : f->data[last+i-first-length];
            if (!(c >= '0' && c <= '9') && !(i == 0 && c == '+')) return false;
        }
    }
    return ti_insert(f, e->token, text, length);
}

static inline bool te_shift(const struct te_editor *e)
{
    return e->down[42] || e->down[54];
}

/* Key ownership prevents held/repeating keys from crossing a focus generation. */
static inline bool te_event(struct te_editor *e, unsigned code, unsigned value)
{
    if (code >= TE_KEYS || value > 2) return false;
    if (!value) { e->down[code] = false; e->owner[code] = 0; return false; }
    if (value == 1) {
        if (e->down[code]) return false;
        e->down[code] = true;
        e->owner[code] = e->token;
    } else if (!e->down[code] || !e->token || e->owner[code] != e->token) return false;
    if (!e->token || !ti_active(&e->field, e->token)) return false;
    const unsigned modifiers[] = {29,42,54,56,97,100,125,126};
    for (unsigned i = 0; i < sizeof modifiers / sizeof *modifiers; ++i)
        if (e->down[modifiers[i]] && e->owner[modifiers[i]] != e->token) return false;
    if (code == 58) { if (value == 1) e->upper = !e->upper; return value == 1; }
    if (e->down[29] || e->down[97]) {
        if (code == 57 && value == 1) { e->layout = e->layout == TI_QWERTY ? TI_JCUKEN : TI_QWERTY; e->upper = false; return true; }
        if (code == 30) return ti_select(&e->field, e->token, 0, e->field.length);
        return false;
    }
    if (e->down[56] || e->down[100] || e->down[125] || e->down[126]) return false;
    bool shift = te_shift(e);
    switch (code) {
        case 14: return ti_delete(&e->field, e->token, false);
        case 111: return ti_delete(&e->field, e->token, true);
        case 105: return ti_move(&e->field, e->token, false, shift);
        case 106: return ti_move(&e->field, e->token, true, shift);
        case 102: return ti_select(&e->field, e->token, shift ? e->field.anchor : 0, 0);
        case 107: return ti_select(&e->field, e->token, shift ? e->field.anchor : e->field.length, e->field.length);
        default: {
            char text[5];
            size_t n = ti_keymap(e->layout, false, code, text);
            bool letter = n && ((text[0] >= 'a' && text[0] <= 'z') || (unsigned char)text[0] >= 0xc0);
            n = ti_keymap(e->layout, shift != (letter && e->upper), code, text);
            return n && te_insert(e, text, n);
        }
    }
}

#endif
