#ifndef MEILIS_PRIVATE_NOTE_STORE_H
#define MEILIS_PRIVATE_NOTE_STORE_H

#include "../organizer/text_input.h"

enum { N_SECTOR = 512, N_BANK = 1536, N_CAPACITY = 262, N_HEADER = 48,
       N_TITLE = 64, N_BODY = 256, N_PAYLOAD = 368 };
struct n_document {
    uint64_t id, revision, next_id;
    uint32_t title_length, body_length;
    char title[N_TITLE + 1], body[N_BODY + 1];
};
struct n_io {
    void *context;
    bool (*ready)(void *);
    bool (*read)(void *, uint32_t, uint8_t *);
    bool (*write)(void *, uint32_t, const uint8_t *);
    bool (*flush)(void *);
};
struct n_state {
    struct n_document document, draft;
    uint32_t session, generation, slot;
    bool active, dirty, read_only, uncertain;
};
enum n_outcome { N_REJECTED, N_ACKNOWLEDGED, N_UNCONFIRMED };

static inline void n_copy(void *out, const void *in, size_t length)
{
    uint8_t *a = out; const uint8_t *b = in;
    for (size_t i = 0; i < length; ++i) a[i] = b[i];
}
static inline bool n_same(const void *a, const void *b, size_t length)
{
    const uint8_t *x = a, *y = b;
    for (size_t i = 0; i < length; ++i) if (x[i] != y[i]) return false;
    return true;
}
static inline bool n_zero(const void *p, size_t length)
{
    const uint8_t *b = p;
    for (size_t i = 0; i < length; ++i) if (b[i]) return false;
    return true;
}
static inline void n_wipe(void *p, size_t length) { ti_wipe(p, length); }
static inline uint32_t n_get32(const uint8_t *p)
{
    return p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}
static inline void n_put32(uint8_t *p, uint32_t v)
{
    for (unsigned i = 0; i < 4; ++i) p[i] = (uint8_t)(v >> (8 * i));
}
static inline uint64_t n_get64(const uint8_t *p)
{
    return n_get32(p) | (uint64_t)n_get32(p + 4) << 32;
}
static inline void n_put64(uint8_t *p, uint64_t v)
{
    n_put32(p, (uint32_t)v); n_put32(p + 4, (uint32_t)(v >> 32));
}
static inline uint32_t n_crc(const uint8_t *p, size_t length)
{
    uint32_t crc = UINT32_MAX;
    for (size_t i = 0; i < length; ++i) {
        crc ^= p[i];
        for (unsigned bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0);
    }
    return ~crc;
}
static inline bool n_valid(const struct n_document *d)
{
    if (d->title_length > N_TITLE || d->body_length > N_BODY ||
        d->title[d->title_length] || d->body[d->body_length] ||
        !ti_utf8(d->title, d->title_length, false) ||
        !ti_utf8(d->body, d->body_length, true)) return false;
    if (!d->id) return !d->revision && d->next_id == 1 &&
        !d->title_length && !d->body_length;
    return d->id == 1 && d->next_id == 2 && d->revision && d->title_length;
}
static inline unsigned n_encode(uint8_t out[static N_PAYLOAD], const struct n_document *d)
{
    if (!n_valid(d)) return 0;
    n_wipe(out, N_PAYLOAD); n_copy(out, "MEILNT01", 8);
    n_put32(out + 8, 1); n_put32(out + 12, d->id != 0);
    n_put64(out + 16, d->id); n_put64(out + 24, d->revision);
    n_put64(out + 32, d->next_id);
    n_put32(out + 40, d->title_length); n_put32(out + 44, d->body_length);
    n_copy(out + N_HEADER, d->title, d->title_length);
    n_copy(out + N_HEADER + d->title_length, d->body, d->body_length);
    return N_HEADER + d->title_length + d->body_length;
}
static inline bool n_decode(struct n_document *out, const uint8_t *p, unsigned length)
{
    n_wipe(out, sizeof *out);
    if (length < N_HEADER || length > N_PAYLOAD || !n_same(p, "MEILNT01", 8) ||
        n_get32(p + 8) != 1 || n_get32(p + 12) > 1) return false;
    unsigned title = n_get32(p + 40), body = n_get32(p + 44);
    if (title > N_TITLE || body > N_BODY || length != N_HEADER + title + body) return false;
    struct n_document d;
    n_wipe(&d, sizeof d);
    d.id = n_get64(p + 16); d.revision = n_get64(p + 24); d.next_id = n_get64(p + 32);
    d.title_length = title; d.body_length = body;
    n_copy(d.title, p + N_HEADER, title); n_copy(d.body, p + N_HEADER + title, body);
    bool valid = (d.id != 0) == (n_get32(p + 12) != 0) && n_valid(&d);
    if (valid) n_copy(out, &d, sizeof d);
    n_wipe(&d, sizeof d);
    return valid;
}
static inline bool n_bank(uint8_t out[static N_BANK], const struct n_document *d)
{
    uint8_t payload[N_PAYLOAD]; unsigned length = n_encode(payload, d);
    if (!length) return false;
    n_wipe(out, N_BANK); n_copy(out, "MEILFS01", 8);
    n_put32(out + 12, 1); n_put32(out + 16, 3);
    uint8_t *entry = out + N_SECTOR;
    n_copy(entry, "note.bin", 8); n_put32(entry + 16, 2); n_put32(entry + 20, length);
    n_put32(entry + 24, n_crc(payload, length));
    n_copy(out + 2 * N_SECTOR, payload, length);
    n_put32(out + 20, n_crc(entry, N_SECTOR)); n_put32(out + 24, n_crc(out, 24));
    n_wipe(payload, sizeof payload);
    return true;
}
static inline bool n_bank_valid(const uint8_t bank[static N_BANK])
{
    const uint8_t *entry = bank + N_SECTOR, *payload = bank + 2 * N_SECTOR;
    unsigned length = n_get32(entry + 20);
    return n_same(bank, "MEILFS01", 8) && !n_get32(bank + 8) && n_get32(bank + 12) == 1 &&
        n_get32(bank + 16) == 3 && n_get32(bank + 24) == n_crc(bank, 24) &&
        n_zero(bank + 28, N_SECTOR - 28) && n_get32(bank + 20) == n_crc(entry, N_SECTOR) &&
        n_same(entry, "note.bin", 8) && n_zero(entry + 8, 8) && n_get32(entry + 16) == 2 &&
        length && length <= N_SECTOR && !n_get32(entry + 28) &&
        n_zero(entry + 32, N_SECTOR - 32) && n_get32(entry + 24) == n_crc(payload, length) &&
        n_zero(payload + length, N_SECTOR - length);
}
static inline void n_descriptor(uint8_t out[static N_SECTOR], uint32_t generation,
                                const uint8_t bank[static N_BANK])
{
    n_wipe(out, N_SECTOR); n_copy(out, "MEILTX01", 8); n_put32(out + 8, generation);
    n_put32(out + 16, N_BANK); n_put32(out + 20, n_crc(bank, N_BANK));
    n_put32(out + 24, n_crc(out, 24));
}
static inline uint32_t n_start(unsigned slot) { return 2 + slot * 130; }

/* No recovery writes. A transport-valid unknown app payload blocks both banks. */
static inline bool n_recover(struct n_state *s, const struct n_io *io)
{
    uint8_t bank[N_BANK], record[N_SECTOR], canonical[N_SECTOR];
    struct n_document documents[2]; uint32_t generations[2] = {0};
    n_wipe(documents, sizeof documents);
    bool damaged = false, ok = false;
    if (!io->ready(io->context)) goto done;
    for (unsigned slot = 0; slot < 2; ++slot) {
        if (!io->read(io->context, slot, record)) goto done;
        if (n_zero(record, N_SECTOR)) continue;
        uint32_t generation = n_get32(record + 8);
        if (!generation || n_get32(record + 12) || n_get32(record + 16) != N_BANK) {
            damaged = true; continue;
        }
        for (unsigned i = 0; i < 3; ++i)
            if (!io->read(io->context, n_start(slot) + i, bank + i * N_SECTOR)) goto done;
        n_descriptor(canonical, generation, bank);
        if (!n_same(record, canonical, N_SECTOR) || !n_bank_valid(bank)) {
            damaged = true; continue;
        }
        if (!n_decode(&documents[slot], bank + 2 * N_SECTOR,
                      n_get32(bank + N_SECTOR + 20))) goto done;
        generations[slot] = generation;
    }
    if (generations[0] == generations[1]) goto done;
    s->slot = generations[1] > generations[0]; s->generation = generations[s->slot];
    n_copy(&s->document, &documents[s->slot], sizeof s->document);
    n_copy(&s->draft, &s->document, sizeof s->draft);
    s->read_only = damaged; ok = true;
done:
    n_wipe(bank, sizeof bank); n_wipe(record, sizeof record);
    n_wipe(canonical, sizeof canonical); n_wipe(documents, sizeof documents);
    return ok;
}
static inline bool n_active(const struct n_state *s, uint32_t token)
{
    return s->active && token && token == s->session;
}
static inline bool n_open(struct n_state *s, const struct n_io *io)
{
    if (s->active || s->uncertain || s->session == UINT32_MAX) return false;
    if (!n_recover(s, io)) return false;
    ++s->session; s->active = true; s->dirty = false;
    return true;
}
static inline bool n_edit(struct n_state *s, uint32_t token, bool body, const char *text, unsigned length)
{
    if (!n_active(s, token) || length > (body ? N_BODY : N_TITLE) ||
        !ti_utf8(text, length, body)) return false;
    char *target = body ? s->draft.body : s->draft.title;
    n_wipe(target, body ? N_BODY + 1 : N_TITLE + 1); n_copy(target, text, length);
    if (body) s->draft.body_length = length; else s->draft.title_length = length;
    s->dirty = true;
    return true;
}
static inline bool n_close(struct n_state *s, uint32_t token, bool discard)
{
    if (!n_active(s, token) || (s->dirty && !discard)) return false;
    n_wipe(&s->document, sizeof s->document); n_wipe(&s->draft, sizeof s->draft);
    s->generation = s->slot = 0;
    s->active = s->dirty = s->read_only = false;
    return true;
}
static inline enum n_outcome n_save(struct n_state *s, const struct n_io *io,
                                   uint32_t token, uint64_t expected)
{
    if (!n_active(s, token) || s->uncertain || s->read_only || !s->dirty ||
        expected != s->document.revision || s->generation == UINT32_MAX ||
        s->document.revision == UINT64_MAX || !s->draft.title_length ||
        !io->ready(io->context)) return N_REJECTED;
    struct n_document candidate;
    uint8_t bank[N_BANK], record[N_SECTOR], verify[N_SECTOR];
    n_copy(&candidate, &s->draft, sizeof candidate);
    candidate.id = 1; candidate.next_id = 2; candidate.revision = s->document.revision + 1;
    enum n_outcome outcome = N_REJECTED;
    if (!n_bank(bank, &candidate)) goto done;
    uint32_t target = 1 - s->slot, generation = s->generation + 1;
    n_descriptor(record, generation, bank);
    outcome = N_UNCONFIRMED;
    for (unsigned i = 0; i < 3; ++i)
        if (!io->write(io->context, n_start(target) + i, bank + i * N_SECTOR)) goto done;
    if (!io->flush(io->context) || !io->write(io->context, target, record) ||
        !io->flush(io->context) || !io->read(io->context, target, verify) ||
        !n_same(record, verify, N_SECTOR)) goto done;
    for (unsigned i = 0; i < 3; ++i)
        if (!io->read(io->context, n_start(target) + i, verify) ||
            !n_same(bank + i * N_SECTOR, verify, N_SECTOR)) goto done;
    n_copy(&s->document, &candidate, sizeof candidate); n_copy(&s->draft, &candidate, sizeof candidate);
    s->slot = target; s->generation = generation; s->dirty = false;
    outcome = N_ACKNOWLEDGED;
done:
    if (outcome == N_UNCONFIRMED) s->uncertain = true;
    n_wipe(&candidate, sizeof candidate); n_wipe(bank, sizeof bank);
    n_wipe(record, sizeof record); n_wipe(verify, sizeof verify);
    return outcome;
}

#endif
