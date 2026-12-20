#include "early.h"

/* Image-local, ordered flat directory. Integers on disk are little-endian. */
enum {
    ENTRY_SIZE = 32,
    NAME_SIZE = 16,
    MAX_FILES = BLOCK_SECTOR_SIZE / ENTRY_SIZE,
    MAX_FILE = 4096,
    DATA_START = 2,
};

static uint8_t file_data[MAX_FILE];

static uint32_t le32(const uint8_t *bytes)
{
    return bytes[0] | (uint32_t)bytes[1] << 8 |
           (uint32_t)bytes[2] << 16 | (uint32_t)bytes[3] << 24;
}

uint32_t crc32_bytes(const uint8_t *bytes, uint32_t size)
{
    uint32_t crc = UINT32_MAX;
    for (uint32_t i = 0; i < size; ++i) {
        crc ^= bytes[i];
        for (unsigned bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0);
    }
    return ~crc;
}

static bool zeroes(const uint8_t *bytes, unsigned size)
{
    for (unsigned i = 0; i < size; ++i) {
        if (bytes[i])
            return false;
    }
    return true;
}

static bool name_atom(uint8_t ch)
{
    return (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9');
}

static bool valid_name(const uint8_t *bytes)
{
    if (!name_atom(bytes[0]))
        return false;
    unsigned i = 1;
    while (i < NAME_SIZE &&
           (name_atom(bytes[i]) || bytes[i] == '.' || bytes[i] == '_' || bytes[i] == '-'))
        ++i;
    return i < NAME_SIZE && zeroes(bytes + i, NAME_SIZE - i);
}

static int compare_names(const char *left, const char *right)
{
    while (*left && *left == *right) {
        ++left;
        ++right;
    }
    return (unsigned char)*left - (unsigned char)*right;
}

static unsigned sector_count(uint32_t size)
{
    return (size + BLOCK_SECTOR_SIZE - 1) / BLOCK_SECTOR_SIZE;
}

static bool read(uint32_t sector, uint8_t buffer[static BLOCK_SECTOR_SIZE])
{
    const enum block_result result = block_read_sector(sector, buffer);
    if (result == BLOCK_OK)
        return true;
    block_report(result);
    return false;
}

static bool validate_entries(const uint8_t *directory, uint32_t count, uint32_t capacity)
{
    uint32_t next = DATA_START;
    for (uint32_t i = 0; i < count; ++i) {
        const uint8_t *entry = directory + i * ENTRY_SIZE;
        if (!valid_name(entry) ||
            (i && compare_names((const char *)(entry - ENTRY_SIZE), (const char *)entry) >= 0) ||
            le32(entry + 28) != 0)
            return false;
        const uint32_t start = le32(entry + 16), size = le32(entry + 20);
        /* Canonical, packed extents reject overlap and references to metadata.
           Use subtraction only after next is known to be within capacity. */
        if (!size || size > MAX_FILE || start != next || sector_count(size) > capacity - next)
            return false;
        next += sector_count(size);
    }
    return next == capacity &&
           zeroes(directory + count * ENTRY_SIZE, BLOCK_SECTOR_SIZE - count * ENTRY_SIZE);
}

static unsigned load_directory(uint8_t directory[static BLOCK_SECTOR_SIZE])
{
    uint32_t capacity;
    if (!block_capacity(&capacity)) {
        block_report(BLOCK_UNAVAILABLE);
        return 0;
    }
    uint8_t header[BLOCK_SECTOR_SIZE];
    if (!read(0, header))
        return 0;
    const uint32_t count = le32(header + 12);
    if (le32(header) != 0x4c49454d || le32(header + 4) != 0x31305346 || /* MEILFS01 */
        le32(header + 8) != 0 || !count || count > MAX_FILES ||
        capacity <= DATA_START || capacity > DATA_START + MAX_FILES * (MAX_FILE / BLOCK_SECTOR_SIZE) ||
        le32(header + 16) != capacity || le32(header + 24) != crc32_bytes(header, 24) ||
        !zeroes(header + 28, BLOCK_SECTOR_SIZE - 28)) {
        console_line("disk fs: invalid header");
        return 0;
    }
    if (!read(1, directory))
        return 0;
    if (le32(header + 20) != crc32_bytes(directory, BLOCK_SECTOR_SIZE)) {
        console_line("disk fs: directory checksum failed");
        return 0;
    }
    if (!validate_entries(directory, count, capacity)) {
        console_line("disk fs: invalid directory");
        return 0;
    }
    return count;
}

void disk_list_files(void)
{
    uint8_t directory[BLOCK_SECTOR_SIZE];
    const unsigned count = load_directory(directory);
    for (unsigned i = 0; i < count; ++i) {
        const uint8_t *entry = directory + i * ENTRY_SIZE;
        console_write((const char *)entry);
        console_write(" bytes=");
        console_decimal(le32(entry + 20));
        console_line("");
    }
}

static void print_file(const uint8_t *entry)
{
    const uint32_t start = le32(entry + 16), size = le32(entry + 20);
    const unsigned sectors = sector_count(size);
    for (unsigned i = 0; i < sectors; ++i) {
        if (!read(start + i, file_data + i * BLOCK_SECTOR_SIZE))
            return;
    }
    if (crc32_bytes(file_data, size) != le32(entry + 24)) {
        console_line("disk fs: file checksum failed");
        return;
    }
    if (!zeroes(file_data + size, sectors * BLOCK_SECTOR_SIZE - size)) {
        console_line("disk fs: invalid padding");
        return;
    }
    for (uint32_t i = 0; i < size; ++i) {
        const uint8_t byte = file_data[i];
        if (byte != '\n' && (byte < 32 || byte > 126)) {
            console_line("disk fs: invalid text");
            return;
        }
    }
    for (uint32_t i = 0; i < size; ++i) {
        if (file_data[i] == '\n')
            console_putc('\r');
        console_putc((char)file_data[i]);
    }
    if (file_data[size - 1] != '\n')
        console_line("");
}

void disk_cat_file(const char *name)
{
    uint8_t directory[BLOCK_SECTOR_SIZE];
    const unsigned count = load_directory(directory);
    if (!count)
        return;
    for (unsigned i = 0; i < count; ++i) {
        const uint8_t *entry = directory + i * ENTRY_SIZE;
        if (compare_names((const char *)entry, name) == 0) {
            print_file(entry);
            return;
        }
    }
    console_line("disk fs: no such file");
}


#ifdef MEILIS_PERSIST_EXPERIMENT
bool disk_validate_snapshot(const uint8_t *image, uint32_t sectors)
{
    if (sectors <= DATA_START || sectors > NAMESPACE_BANK_SECTORS)
        return false;
    const uint8_t *directory = image + BLOCK_SECTOR_SIZE;
    const unsigned count = le32(image + 12);
    if (le32(image) != 0x4c49454d || le32(image + 4) != 0x31305346 ||
        le32(image + 8) || !count || count > MAX_FILES ||
        le32(image + 16) != sectors || le32(image + 24) != crc32_bytes(image, 24) ||
        !zeroes(image + 28, BLOCK_SECTOR_SIZE - 28) ||
        le32(image + 20) != crc32_bytes(directory, BLOCK_SECTOR_SIZE) ||
        !validate_entries(directory, count, sectors))
        return false;

    for (unsigned i = 0; i < count; ++i) {
        const uint8_t *entry = directory + i * ENTRY_SIZE;
        const unsigned size = le32(entry + 20);
        const uint8_t *data = image + le32(entry + 16) * BLOCK_SECTOR_SIZE;
        if (crc32_bytes(data, size) != le32(entry + 24) ||
            !zeroes(data + size, sector_count(size) * BLOCK_SECTOR_SIZE - size))
            return false;
        for (unsigned j = 0; j < size; ++j)
            if (data[j] != '\n' && (data[j] < 32 || data[j] > 126))
                return false;
    }
    return true;
}

bool disk_valid_file_name(const uint8_t name[static 16])
{
    return valid_name(name);
}
#endif
