#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "note_store.h"

static uint8_t disk[N_CAPACITY * N_SECTOR];
static unsigned calls, fail_at, writes;
static bool available = true;
static bool ready(void *ctx) { (void)ctx; return available; }
static bool read_disk(void *ctx, uint32_t sector, uint8_t *out)
{
    (void)ctx; assert(sector < N_CAPACITY);
    memcpy(out, disk + sector * N_SECTOR, N_SECTOR);
    return ++calls != fail_at;
}
static bool write_disk(void *ctx, uint32_t sector, const uint8_t *in)
{
    (void)ctx; assert(sector < N_CAPACITY); ++writes;
    memcpy(disk + sector * N_SECTOR, in, N_SECTOR);
    return ++calls != fail_at;
}
static bool flush_disk(void *ctx) { (void)ctx; return ++calls != fail_at; }
static const struct n_io io = {NULL, ready, read_disk, write_disk, flush_disk};
static void seed(void)
{
    struct n_document d = {0}; d.next_id = 1;
    memset(disk, 0, sizeof disk);
    assert(n_bank(disk + n_start(0) * N_SECTOR, &d));
    n_descriptor(disk, 1, disk + n_start(0) * N_SECTOR);
    calls = writes = fail_at = 0; available = true;
}
static void edit(struct n_state *s)
{
    assert(n_edit(s, s->session, false, "Заметка", 14));
    assert(n_edit(s, s->session, true, "Первая\nВторая", 25));
}
static void codec(void)
{
    struct n_document d = {0}, decoded; uint8_t payload[N_PAYLOAD], bank[N_BANK];
    d.next_id = 1;
    assert(n_encode(payload, &d) == 48); assert(n_decode(&decoded, payload, 48));
    d.id = d.revision = 1; d.next_id = 2; d.title_length = 2; memcpy(d.title, "Я", 2);
    d.body_length = 3; memcpy(d.body, "x\ny", 3);
    assert(n_encode(payload, &d) == 53);
    assert(n_decode(&decoded, payload, 53)); assert(!memcmp(&d, &decoded, sizeof d));
    assert(!n_decode(&decoded, payload, 54)); assert(n_zero(&decoded, sizeof decoded));
    for (unsigned offset = 0; offset < 48; ++offset) {
        uint8_t old = payload[offset]; payload[offset] ^= 0x80;
        bool valid = n_decode(&decoded, payload, 53);
        if (offset < 24 || (offset >= 32 && offset < 48)) assert(!valid);
        payload[offset] = old;
    }
    payload[48] = 0xc0; assert(!n_decode(&decoded, payload, 53));
    d.title_length = 64; memset(d.title, 'a', 64); d.title[64] = 0;
    d.body_length = 256; memset(d.body, 'b', 256); d.body[256] = 0;
    assert(n_encode(payload, &d) == 368); assert(n_decode(&decoded, payload, 368));
    assert(n_bank(bank, &d)); assert(n_bank_valid(bank));
    for (unsigned i = 0; i < N_BANK; ++i) {
        bank[i] ^= 1; assert(!n_bank_valid(bank)); bank[i] ^= 1;
    }
    puts("codec: explicit LE, bounds, UTF-8, all 1536 bank bytes guarded");
}
static void lifecycle(void)
{
    seed(); struct n_state s = {0}; assert(n_open(&s, &io)); edit(&s);
    unsigned before = calls;
    assert(!n_close(&s, 1, false)); assert(s.dirty);
    assert(n_save(&s, &io, 0, 0) == N_REJECTED);
    assert(n_save(&s, &io, 1, 1) == N_REJECTED);
    assert(calls == before && !writes);
    assert(!n_edit(&s, 1, false, "\n", 1));
    assert(!n_edit(&s, 1, true, "\xc0\x80", 2));
    assert(n_save(&s, &io, 1, 0) == N_ACKNOWLEDGED);
    assert(s.document.id == 1 && s.document.revision == 1 && !s.dirty);
    assert(n_close(&s, 1, false)); assert(n_zero(&s.draft, sizeof s.draft));
    assert(n_zero(&s.document, sizeof s.document));
    assert(n_open(&s, &io) && s.session == 2 && s.document.revision == 1);
    before = calls; assert(n_save(&s, &io, 1, 1) == N_REJECTED); assert(calls == before);
    assert(n_edit(&s, 2, true, "changed", 7));
    assert(n_save(&s, &io, 2, 1) == N_ACKNOWLEDGED); assert(s.document.revision == 2);
    assert(n_close(&s, 2, false)); s.session = UINT32_MAX; assert(!n_open(&s, &io));
    puts("lifecycle: explicit commit, conflict/stale preflight, draft retention, close wipe, reopen");
}
static void faults(void)
{
    for (unsigned failure = 1; failure <= 10; ++failure) {
        seed(); struct n_state s = {0}; assert(n_open(&s, &io)); edit(&s);
        calls = 0; fail_at = failure;
        assert(n_save(&s, &io, 1, 0) == N_UNCONFIRMED);
        assert(s.dirty && s.uncertain && s.document.revision == 0);
        unsigned before = calls; assert(n_save(&s, &io, 1, 0) == N_REJECTED); assert(calls == before);
        assert(n_close(&s, 1, true)); assert(s.uncertain); assert(!n_open(&s, &io));
        fail_at = 0; struct n_state cold = {0}; assert(n_open(&cold, &io));
        assert(cold.document.revision == (failure >= 5 ? 1 : 0));
        if (failure >= 5) assert(!strcmp(cold.document.title, "Заметка"));
    }
    seed(); struct n_state s = {0}; assert(n_open(&s, &io)); edit(&s);
    available = false; unsigned before = writes;
    assert(n_save(&s, &io, 1, 0) == N_REJECTED && writes == before);
    available = true; s.generation = UINT32_MAX;
    assert(n_save(&s, &io, 1, 0) == N_REJECTED && writes == before);
    s.generation = 1; s.document.revision = UINT64_MAX;
    assert(n_save(&s, &io, 1, UINT64_MAX) == N_REJECTED && writes == before);
    puts("faults: all ten mutating/readback phases unconfirmed, no retry, cold old/new, counters");
}
static void recovery(void)
{
    seed(); struct n_state s = {0}; assert(n_open(&s, &io)); edit(&s);
    assert(n_save(&s, &io, 1, 0) == N_ACKNOWLEDGED);
    uint8_t saved[N_BANK]; memcpy(saved, disk + n_start(1) * N_SECTOR, N_BANK);
    disk[n_start(1) * N_SECTOR + 1100] ^= 1;
    struct n_state recovered = {0}; assert(n_open(&recovered, &io));
    assert(recovered.read_only && recovered.document.revision == 0);
    edit(&recovered); unsigned before = writes;
    assert(n_save(&recovered, &io, 1, 0) == N_REJECTED && writes == before);
    memcpy(disk + n_start(1) * N_SECTOR, saved, N_BANK);
    uint8_t *bank = disk + n_start(1) * N_SECTOR;
    n_put32(bank + 2 * N_SECTOR + 8, 2);
    n_put32(bank + N_SECTOR + 24, n_crc(bank + 2 * N_SECTOR, n_get32(bank + N_SECTOR + 20)));
    n_put32(bank + 20, n_crc(bank + N_SECTOR, N_SECTOR)); n_put32(bank + 24, n_crc(bank, 24));
    n_descriptor(disk + N_SECTOR, 2, bank);
    struct n_state unknown = {0}; assert(!n_open(&unknown, &io)); assert(writes == before);
    /* Unknown version in the older bank must also block an older writer. */
    n_descriptor(disk + N_SECTOR, 1, bank); n_descriptor(disk, 2, disk + n_start(0) * N_SECTOR);
    assert(!n_open(&unknown, &io));
    seed(); n_copy(disk + N_SECTOR, disk, N_SECTOR);
    n_copy(disk + n_start(1) * N_SECTOR, disk + n_start(0) * N_SECTOR, N_BANK);
    assert(!n_open(&unknown, &io));
    seed(); disk[0] ^= 1; assert(!n_open(&unknown, &io));
    puts("recovery: damaged fallback read-only; unknown old/new payload and equal generations refuse");
}
int main(void)
{
    codec(); lifecycle(); faults(); recovery();
    puts("PASS private N-01a adapter (not kernel isolation/physical durability/UI acceptance)");
}
