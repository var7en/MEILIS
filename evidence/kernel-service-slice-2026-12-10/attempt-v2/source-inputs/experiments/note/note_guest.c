#include "../../early.h"
#include "note_store.h"

static struct n_state note;
static unsigned fault_at, operation;
static bool ready(void *context)
{
    (void)context; uint32_t capacity;
    return block_capacity(&capacity) && capacity == N_CAPACITY;
}
static bool read_sector(void *context, uint32_t sector, uint8_t *out)
{
    (void)context;
    bool ok = block_read_sector(sector, out) == BLOCK_OK;
    return ok && ++operation != fault_at;
}
static bool write_sector(void *context, uint32_t sector, const uint8_t *in)
{
    (void)context;
    bool ok = block_experiment_write(sector, in) == BLOCK_OK;
    return ok && ++operation != fault_at;
}
static bool flush_device(void *context)
{
    (void)context;
    bool ok = block_experiment_flush() == BLOCK_OK;
    return ok && ++operation != fault_at;
}
static const struct n_io io = {0, ready, read_sector, write_sector, flush_device};

static bool word(const char **p, const char *text)
{
    const char *a = *p, *b = text;
    while (*b && *a == *b) { ++a; ++b; }
    if (*b || (*a && *a != ' ')) return false;
    while (*a == ' ') ++a;
    *p = a; return true;
}
static bool number(const char **p, uint64_t *out)
{
    const char *a = *p; uint64_t v = 0;
    if (*a < '0' || *a > '9') return false;
    while (*a >= '0' && *a <= '9') {
        unsigned digit = *a++ - '0';
        /* Avoid freestanding 64-bit division helpers. */
        if (v > UINT64_C(1844674407370955161) ||
            (v == UINT64_C(1844674407370955161) && digit > 5)) return false;
        v = v * 10 + digit;
    }
    if (*a && *a != ' ') return false;
    while (*a == ' ') ++a;
    *p = a; *out = v; return true;
}
static int nibble(char ch)
{
    if (ch >= '0' && ch <= '9') return ch - '0';
    if (ch >= 'a' && ch <= 'f') return ch - 'a' + 10;
    return -1;
}
static void hex(const uint8_t *p, unsigned length)
{
    const char *digits = "0123456789abcdef";
    for (unsigned i = 0; i < length; ++i) {
        console_putc(digits[p[i] >> 4]); console_putc(digits[p[i] & 15]);
    }
}
static void hex64(uint64_t value)
{
    uint8_t bytes[8]; n_put64(bytes, value); hex(bytes, 8);
}
void note_command(const char *arguments)
{
    const char *p = arguments; uint64_t value, expected;
    if (word(&p, "open") && !*p) {
        fault_at = operation = 0;
        if (!n_open(&note, &io)) { console_line("note: OPEN_REFUSED"); return; }
        console_write("note: OPEN token="); console_decimal(note.session);
        console_line(note.read_only ? " RECOVERED_READ_ONLY" : " VALID_SNAPSHOT"); return;
    }
    p = arguments;
    if (word(&p, "fault") && number(&p, &value) && !*p && value <= 10 && note.active) {
        fault_at = (unsigned)value; operation = 0;
        console_line("note: SYNTHETIC_AFTER_IO_FAULT_ARMED"); return;
    }
    p = arguments; unsigned command;
    if (word(&p, "title")) command = 1;
    else if (word(&p, "body")) command = 2;
    else if (word(&p, "save")) command = 3;
    else if (word(&p, "show")) command = 4;
    else if (word(&p, "home")) command = 5;
    else if (word(&p, "close")) command = 6;
    else if (word(&p, "discard")) command = 7;
    else { console_line("note: INVALID_COMMAND"); return; }
    if (!number(&p, &value) || value > UINT32_MAX || !n_active(&note, (uint32_t)value)) {
        console_line("note: REJECTED_BEFORE_IO session"); return;
    }
    uint32_t token = (uint32_t)value;
    if (command <= 2) {
        char buffer[N_BODY + 1]; unsigned used = 0; bool valid = true;
        while (*p) {
            int hi = nibble(*p++), lo = *p ? nibble(*p++) : -1;
            if (hi < 0 || lo < 0 || used == N_BODY) { valid = false; break; }
            buffer[used++] = (char)(hi * 16 + lo);
        }
        valid = valid && n_edit(&note, token, command == 2, buffer, used);
        n_wipe(buffer, sizeof buffer);
        console_line(valid ? "note: DRAFT_ONLY" : "note: REJECTED_BEFORE_IO text");
    } else if (command == 3) {
        if (!number(&p, &expected) || *p) { console_line("note: INVALID_REVISION"); return; }
        operation = 0;
        enum n_outcome result = n_save(&note, &io, token, expected);
        console_line(result == N_ACKNOWLEDGED ? "note: ACKNOWLEDGED" :
                     result == N_UNCONFIRMED ? "note: UNCONFIRMED" : "note: REJECTED_BEFORE_IO save");
    } else if (*p) console_line("note: INVALID_ARGUMENTS");
    else if (command == 4) {
        console_write("note: id_le="); hex64(note.document.id);
        console_write(" revision_le="); hex64(note.document.revision);
        console_write(" dirty="); console_decimal(note.dirty);
        console_write(" uncertain="); console_decimal(note.uncertain);
        console_write(" title="); hex((const uint8_t *)note.draft.title, note.draft.title_length);
        console_write(" body="); hex((const uint8_t *)note.draft.body, note.draft.body_length);
        console_line("");
    } else if (command == 5) console_line("note: HOME_DRAFT_RETAINED_NO_IO");
    else console_line(n_close(&note, token, command == 7) ? "note: CLOSED_SESSION_WIPED" :
                      "note: DIRTY_CLOSE_REFUSED choose discard or return");
}
