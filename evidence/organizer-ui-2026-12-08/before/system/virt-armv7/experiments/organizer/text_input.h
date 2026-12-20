#ifndef MEILIS_EXPERIMENT_TEXT_INPUT_H
#define MEILIS_EXPERIMENT_TEXT_INPUT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Private bounded model; offsets are UTF-8 code-point boundaries, not grapheme clusters. */
struct ti_field {
    char *data;
    size_t capacity, length, cursor, anchor;
    uint64_t generation;
    uint32_t id;
    bool secret, multiline;
};

static inline void ti_wipe(char *data, size_t length)
{
    volatile char *p = data;
    while (length--) *p++ = 0;
}

static inline bool ti_utf8(const char *text, size_t length, bool multiline)
{
    if (!text && length) return false;
    for (size_t i = 0; i < length;) {
        uint32_t c = (unsigned char)text[i++], code, minimum;
        unsigned extra;
        if (c < 128) {
            if (c < 32 && !(multiline && (c == '\n' || c == '\t'))) return false;
            if (c == 127) return false;
            continue;
        }
        if (c >= 0xc2 && c <= 0xdf) { extra = 1; code = c & 31; minimum = 0x80; }
        else if (c >= 0xe0 && c <= 0xef) { extra = 2; code = c & 15; minimum = 0x800; }
        else if (c >= 0xf0 && c <= 0xf4) { extra = 3; code = c & 7; minimum = 0x10000; }
        else return false;
        if (extra > length - i) return false;
        while (extra--) {
            c = (unsigned char)text[i++];
            if ((c & 0xc0) != 0x80) return false;
            code = (code << 6) | (c & 63);
        }
        if (code < minimum || code > 0x10ffff || (code >= 0xd800 && code <= 0xdfff)) return false;
    }
    return true;
}

static inline bool ti_boundary(const struct ti_field *f, size_t at)
{
    return at <= f->length && (at == f->length || ((unsigned char)f->data[at] & 0xc0) != 0x80);
}

static inline bool ti_active(const struct ti_field *f, uint64_t token)
{
    return f && f->data && f->id && f->generation == token && f->capacity &&
        f->length < f->capacity && !f->data[f->length] &&
        ti_utf8(f->data, f->length, f->multiline) &&
        ti_boundary(f, f->cursor) && ti_boundary(f, f->anchor);
}

static inline uint64_t ti_focus(struct ti_field *f, uint32_t id, char *data,
    size_t capacity, size_t length, bool secret, bool multiline)
{
    if (!f || f->data || !id || !data || !capacity || length >= capacity ||
        data[length] || f->generation == UINT64_MAX || !ti_utf8(data, length, multiline)) return 0;
    ++f->generation;
    f->data = data; f->capacity = capacity; f->length = f->cursor = f->anchor = length;
    f->id = id; f->secret = secret; f->multiline = multiline;
    if (secret) ti_wipe(data + length, capacity - length);
    return f->generation;
}

static inline bool ti_blur(struct ti_field *f, uint64_t token)
{
    if (!ti_active(f, token)) return false;
    if (f->secret) ti_wipe(f->data, f->capacity);
    f->data = NULL; f->id = 0; f->length = f->cursor = f->anchor = f->capacity = 0;
    f->secret = f->multiline = false;
    return true;
}

static inline bool ti_select(struct ti_field *f, uint64_t token, size_t anchor, size_t cursor)
{
    if (!ti_active(f, token) || !ti_boundary(f, anchor) || !ti_boundary(f, cursor)) return false;
    f->anchor = anchor; f->cursor = cursor;
    return true;
}

static inline bool ti_insert(struct ti_field *f, uint64_t token, const char *text, size_t length)
{
    if (!ti_active(f, token) || !ti_utf8(text, length, f->multiline)) return false;
    size_t first = f->anchor < f->cursor ? f->anchor : f->cursor;
    size_t last = f->anchor > f->cursor ? f->anchor : f->cursor;
    size_t remaining = f->length - (last - first);
    if (length > f->capacity - 1 - remaining) return false;
    /* Reject aliased insertion before moving any bytes; no temporary plaintext copy. */
    if (length) {
        uintptr_t src = (uintptr_t)text, dst = (uintptr_t)f->data;
        if (src >= dst ? src - dst < f->capacity : dst - src < length) return false;
    }
    size_t tail = f->length - last;
    if (length > last - first) {
        for (size_t i = tail + 1; i; --i) f->data[first + length + i - 1] = f->data[last + i - 1];
    } else {
        for (size_t i = 0; i <= tail; ++i) f->data[first + length + i] = f->data[last + i];
    }
    for (size_t i = 0; i < length; ++i) f->data[first + i] = text[i];
    f->length = remaining + length; f->cursor = f->anchor = first + length;
    ti_wipe(f->data + f->length, f->capacity - f->length);
    return true;
}

static inline bool ti_move(struct ti_field *f, uint64_t token, bool right, bool extend)
{
    if (!ti_active(f, token)) return false;
    size_t at = f->cursor;
    if (!extend && f->cursor != f->anchor) {
        at = right ? (at > f->anchor ? at : f->anchor) : (at < f->anchor ? at : f->anchor);
    } else if (right && at < f->length) {
        do { ++at; } while (!ti_boundary(f, at));
    } else if (!right && at) {
        do { --at; } while (!ti_boundary(f, at));
    }
    f->cursor = at;
    if (!extend) f->anchor = at;
    return true;
}

static inline bool ti_delete(struct ti_field *f, uint64_t token, bool forward)
{
    if (!ti_active(f, token)) return false;
    if (f->cursor == f->anchor) {
        if (!ti_move(f, token, forward, true)) return false;
    }
    return ti_insert(f, token, NULL, 0);
}

static inline bool ti_copy_selection(const struct ti_field *f, uint64_t token, char *out, size_t capacity)
{
    if (!ti_active(f, token) || f->secret || !out) return false;
    size_t first = f->anchor < f->cursor ? f->anchor : f->cursor;
    size_t last = f->anchor > f->cursor ? f->anchor : f->cursor;
    if (last - first >= capacity) return false;
    uintptr_t dst = (uintptr_t)out, src = (uintptr_t)f->data;
    if (dst >= src ? dst - src < f->capacity : src - dst < capacity) return false;
    for (size_t i = first; i < last; ++i) out[i - first] = f->data[i];
    out[last - first] = 0;
    return true;
}

#endif
