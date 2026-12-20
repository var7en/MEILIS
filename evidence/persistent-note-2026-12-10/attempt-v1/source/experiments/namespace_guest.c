#include "../early.h"

enum {
    SECTOR = BLOCK_SECTOR_SIZE, DIR_ENTRY = 32, NAME_BYTES = 16,
    MAX_FILES = SECTOR / DIR_ENTRY, BANK_BYTES = NAMESPACE_BANK_SECTORS * SECTOR
};
static uint8_t banks[2][BANK_BYTES];

struct snapshot {
    uint32_t generation, sectors;
};

static uint32_t load32(const uint8_t *p)
{
    return p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static void store32(uint8_t *p, uint32_t value)
{
    for (unsigned i = 0; i < 4; ++i)
        p[i] = (uint8_t)(value >> (8 * i));
}

static void copy(uint8_t *out, const uint8_t *in, unsigned length)
{
    for (unsigned i = 0; i < length; ++i)
        out[i] = in[i];
}

static bool same(const uint8_t *a, const uint8_t *b, unsigned length)
{
    for (unsigned i = 0; i < length; ++i)
        if (a[i] != b[i])
            return false;
    return true;
}

static int compare(const char *a, const char *b)
{
    while (*a && *a == *b) {
        ++a;
        ++b;
    }
    return (unsigned char)*a - (unsigned char)*b;
}

static unsigned bank_start(unsigned slot)
{
    return 2 + slot * NAMESPACE_BANK_SECTORS;
}

static void descriptor(uint8_t *record, uint32_t generation, const uint8_t *bank, unsigned sectors)
{
    for (unsigned i = 0; i < SECTOR; ++i)
        record[i] = 0;
    copy(record, (const uint8_t *)"MEILTX01", 8);
    store32(record + 8, generation);
    store32(record + 16, sectors * SECTOR);
    store32(record + 20, crc32_bytes(bank, sectors * SECTOR));
    store32(record + 24, crc32_bytes(record, 24));
}

static bool inspect(unsigned slot, struct snapshot *snapshot)
{
    uint8_t record[SECTOR], canonical[SECTOR];
    snapshot->generation = 0;
    if (block_read_sector(slot, record) != BLOCK_OK)
        return false;
    const unsigned size = load32(record + 16);
    const uint32_t generation = load32(record + 8);
    if (!same(record, (const uint8_t *)"MEILTX01", 8) || !generation ||
        size <= 2 * SECTOR || size > BANK_BYTES || size % SECTOR ||
        load32(record + 24) != crc32_bytes(record, 24))
        return true;
    const unsigned sectors = size / SECTOR;
    for (unsigned i = 0; i < sectors; ++i)
        if (block_read_sector(bank_start(slot) + i, banks[slot] + i * SECTOR) != BLOCK_OK)
            return false;
    descriptor(canonical, generation, banks[slot], sectors);
    if (same(record, canonical, SECTOR) && disk_validate_snapshot(banks[slot], sectors)) {
        snapshot->generation = generation;
        snapshot->sectors = sectors;
    }
    return true;
}

static int recover(struct snapshot snapshots[static 2])
{
    uint32_t sectors;
    if (!block_capacity(&sectors) || sectors != NAMESPACE_SCRATCH_SECTORS ||
        !inspect(0, &snapshots[0]) || !inspect(1, &snapshots[1]) ||
        snapshots[0].generation == snapshots[1].generation) {
        console_line("txn: no unambiguous valid scratch generation");
        return -1;
    }
    return snapshots[1].generation > snapshots[0].generation;
}

void namespace_get(void)
{
    struct snapshot snapshots[2];
    const int latest = recover(snapshots);
    if (latest < 0)
        return;
    console_write("txn: generation=");
    console_decimal(snapshots[latest].generation);
    console_write(" files=");
    console_decimal(load32(banks[latest] + 12));
    console_line("");
}

void namespace_cat(const char *name)
{
    struct snapshot snapshots[2];
    const int latest = recover(snapshots);
    if (latest < 0)
        return;
    const uint8_t *bank = banks[latest];
    for (unsigned i = 0; i < load32(bank + 12); ++i) {
        const uint8_t *entry = bank + SECTOR + i * DIR_ENTRY;
        if (compare(name, (const char *)entry))
            continue;
        const uint8_t *data = bank + load32(entry + 16) * SECTOR;
        const unsigned length = load32(entry + 20);
        for (unsigned j = 0; j < length; ++j) {
            if (data[j] == '\n')
                console_putc('\r');
            console_putc((char)data[j]);
        }
        if (data[length - 1] != '\n')
            console_line("");
        return;
    }
    console_line("txn: no such file");
}

static const uint8_t *entry_at(const uint8_t *bank, unsigned index)
{
    return bank + SECTOR + index * DIR_ENTRY;
}

static void append_file(uint8_t *bank, unsigned index, unsigned *sector,
                        const uint8_t *name, const uint8_t *data, unsigned length)
{
    uint8_t *entry = bank + SECTOR + index * DIR_ENTRY;
    copy(entry, name, NAME_BYTES);
    store32(entry + 16, *sector);
    store32(entry + 20, length);
    store32(entry + 24, crc32_bytes(data, length));
    copy(bank + *sector * SECTOR, data, length);
    *sector += (length + SECTOR - 1) / SECTOR;
}

static unsigned rebuild(uint8_t *next, const uint8_t *previous, const uint8_t *name,
                        const uint8_t *value, unsigned length)
{
    const unsigned count = load32(previous + 12);
    unsigned position = 0;
    while (position < count &&
           compare((const char *)entry_at(previous, position), (const char *)name) < 0)
        ++position;
    const bool replace = position < count &&
                         compare((const char *)entry_at(previous, position), (const char *)name) == 0;
    const unsigned total = count + !replace;
    if (total > MAX_FILES)
        return 0;

    for (unsigned i = 0; i < BANK_BYTES; ++i)
        next[i] = 0;
    unsigned sector = 2;
    unsigned source = 0;
    for (unsigned i = 0; i < total; ++i) {
        if (i == position) {
            append_file(next, i, &sector, name, value, length);
            source += replace;
        } else {
            const uint8_t *entry = entry_at(previous, source++);
            append_file(next, i, &sector, entry, previous + load32(entry + 16) * SECTOR,
                        load32(entry + 20));
        }
    }
    copy(next, (const uint8_t *)"MEILFS01", 8);
    store32(next + 12, total);
    store32(next + 16, sector);
    store32(next + 20, crc32_bytes(next + SECTOR, SECTOR));
    store32(next + 24, crc32_bytes(next, 24));
    return sector;
}

static bool commit(unsigned target, uint32_t generation, unsigned sectors)
{
    uint8_t record[SECTOR], verify[SECTOR];
    const uint8_t *bank = banks[target];
    descriptor(record, generation, bank, sectors);
    for (unsigned i = 0; i < sectors; ++i)
        if (block_experiment_write(bank_start(target) + i, bank + i * SECTOR) != BLOCK_OK)
            return false;
    if (block_experiment_flush() != BLOCK_OK ||
        block_experiment_write(target, record) != BLOCK_OK ||
        block_experiment_flush() != BLOCK_OK ||
        block_read_sector(target, verify) != BLOCK_OK || !same(record, verify, SECTOR))
        return false;
    for (unsigned i = 0; i < sectors; ++i)
        if (block_read_sector(bank_start(target) + i, verify) != BLOCK_OK ||
            !same(bank + i * SECTOR, verify, SECTOR))
            return false;
    return true;
}

void namespace_set(char *arguments)
{
    uint8_t name[NAME_BYTES] = {0};
    unsigned used = 0;
    while (*arguments && *arguments != ' ' && used < NAME_BYTES - 1)
        name[used++] = (uint8_t)*arguments++;
    if (*arguments != ' ' || !disk_valid_file_name(name)) {
        console_line("usage: txn set NAME TEXT");
        return;
    }
    while (*arguments == ' ')
        ++arguments;
    unsigned length = 0;
    while (arguments[length] >= 32 && arguments[length] <= 126)
        ++length;
    if (!length || arguments[length]) {
        console_line("usage: txn set NAME TEXT");
        return;
    }

    struct snapshot snapshots[2];
    const int latest = recover(snapshots);
    if (latest < 0)
        return;
    if (snapshots[latest].generation == UINT32_MAX) {
        console_line("txn: generation exhausted");
        return;
    }
    const unsigned target = 1 - latest;
    const unsigned sectors = rebuild(banks[target], banks[latest], name,
                                     (const uint8_t *)arguments, length);
    if (!sectors || !disk_validate_snapshot(banks[target], sectors)) {
        console_line("txn: cannot build valid namespace");
        return;
    }
    const uint32_t generation = snapshots[latest].generation + 1;
    if (!commit(target, generation, sectors)) {
        console_line("txn: commit not acknowledged");
        return;
    }
    console_write("txn: committed generation=");
    console_decimal(generation);
    console_line(" flushes=2");
}
