#include "../early.h"

/* A disposable, three-sector log cell. This is not a MEILFS01 write path. */
enum { PAYLOAD_OFFSET = 12, CRC_OFFSET = BLOCK_SECTOR_SIZE - 4, MAX_VALUE = 48 };

struct medium {
    uint8_t slots[2][BLOCK_SECTOR_SIZE];
    uint32_t generation[2];
    int latest;
};

static uint32_t load_u32(const uint8_t *bytes)
{
    return bytes[0] | (uint32_t)bytes[1] << 8 |
           (uint32_t)bytes[2] << 16 | (uint32_t)bytes[3] << 24;
}

static void store_u32(uint8_t *bytes, uint32_t value)
{
    for (unsigned i = 0; i < 4; ++i)
        bytes[i] = (uint8_t)(value >> (8 * i));
}

static bool zero_tail(const uint8_t *bytes, unsigned length)
{
    for (unsigned i = 0; i < length; ++i) {
        if (bytes[i])
            return false;
    }
    return true;
}

static bool same_bytes(const uint8_t *left, const uint8_t *right, unsigned length)
{
    for (unsigned i = 0; i < length; ++i) {
        if (left[i] != right[i])
            return false;
    }
    return true;
}

static bool read(uint32_t sector, uint8_t buffer[static BLOCK_SECTOR_SIZE])
{
    const enum block_result result = block_read_sector(sector, buffer);
    if (result == BLOCK_OK)
        return true;
    block_report(result);
    return false;
}

static uint32_t valid_generation(const uint8_t *slot)
{
    const uint32_t length = load_u32(slot + 8);
    if (load_u32(slot) != 0x31544c53u || !length || length > MAX_VALUE || /* SLT1 */
        !zero_tail(slot + PAYLOAD_OFFSET + length, CRC_OFFSET - PAYLOAD_OFFSET - length) ||
        load_u32(slot + CRC_OFFSET) != crc32_bytes(slot, CRC_OFFSET))
        return 0;
    for (uint32_t i = 0; i < length; ++i) {
        const unsigned ch = slot[PAYLOAD_OFFSET + i];
        if (ch < 32 || ch > 126)
            return 0;
    }
    return load_u32(slot + 4);
}

static bool open_medium(struct medium *medium)
{
    uint32_t sectors;
    if (!block_capacity(&sectors)) {
        block_report(BLOCK_UNAVAILABLE);
        return false;
    }
    if (sectors != 3) {
        console_line("persist: refused scratch geometry");
        return false;
    }
    uint8_t header[BLOCK_SECTOR_SIZE];
    if (!read(0, header))
        return false;
    static const uint8_t magic[] = "MEILLOG1";
    if (!same_bytes(header, magic, sizeof(magic) - 1) ||
        !zero_tail(header + sizeof(magic) - 1, BLOCK_SECTOR_SIZE - sizeof(magic) + 1)) {
        console_line("persist: refused scratch signature");
        return false;
    }

    medium->latest = -1;
    for (unsigned i = 0; i < 2; ++i) {
        if (!read(1 + i, medium->slots[i]))
            return false;
        medium->generation[i] = valid_generation(medium->slots[i]);
        if (medium->generation[i] &&
            (medium->latest < 0 || medium->generation[i] > medium->generation[medium->latest]))
            medium->latest = i;
    }
    if (medium->generation[0] == medium->generation[1] &&
        (medium->latest >= 0 || !zero_tail(medium->slots[0], BLOCK_SECTOR_SIZE) ||
         !zero_tail(medium->slots[1], BLOCK_SECTOR_SIZE))) {
        console_line("persist: no unambiguous valid generation");
        return false;
    }
    return true;
}

void persist_get(void)
{
    struct medium medium;
    if (!open_medium(&medium))
        return;
    if (medium.latest < 0) {
        console_line("persist: empty");
        return;
    }
    const uint8_t *slot = medium.slots[medium.latest];
    console_write("persist: generation=");
    console_decimal(medium.generation[medium.latest]);
    console_write(" value=");
    const uint32_t length = load_u32(slot + 8);
    for (uint32_t i = 0; i < length; ++i)
        console_putc((char)slot[PAYLOAD_OFFSET + i]);
    console_line("");
}

void persist_set(const char *value)
{
    unsigned length = 0;
    while (length < MAX_VALUE && value[length])
        ++length;
    if (!length || value[length]) {
        console_line("usage: persist set TEXT (1..48 characters)");
        return;
    }
    struct medium medium;
    if (!open_medium(&medium))
        return;
    const uint32_t current = medium.latest < 0 ? 0 : medium.generation[medium.latest];
    if (current == UINT32_MAX) {
        console_line("persist: generation exhausted");
        return;
    }

    const unsigned target = medium.latest == 0 ? 1 : 0;
    uint8_t record[BLOCK_SECTOR_SIZE];
    for (unsigned i = 0; i < sizeof(record); ++i)
        record[i] = 0;
    store_u32(record, 0x31544c53u);
    store_u32(record + 4, current + 1);
    store_u32(record + 8, length);
    for (unsigned i = 0; i < length; ++i)
        record[PAYLOAD_OFFSET + i] = (uint8_t)value[i];
    store_u32(record + CRC_OFFSET, crc32_bytes(record, CRC_OFFSET));

    enum block_result result = block_experiment_write(1 + target, record);
    if (result == BLOCK_OK)
        result = block_experiment_flush();
    if (result != BLOCK_OK) {
        block_report(result);
        console_line("persist: commit not acknowledged");
        return;
    }
    if (!read(1 + target, medium.slots[target]) ||
        !same_bytes(record, medium.slots[target], sizeof(record))) {
        console_line("persist: verification failed; commit not acknowledged");
        return;
    }
    console_write("persist: committed generation=");
    console_decimal(current + 1);
    console_line(" flush=ok");
}
