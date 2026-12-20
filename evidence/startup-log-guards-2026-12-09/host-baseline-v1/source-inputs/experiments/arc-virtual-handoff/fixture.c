/* QEMU virt-11.1 experiment only; these fields and addresses are fixture-local. */
#include <stdint.h>

enum {
    SLOT_BASE = 0x40211100,
    SLOT_END = 0x40211180,
    UART_BASE = 0x09000000,
    RAM_BASE = 0x40000000,
    RAM_END = 0x60000000,
    MAGIC = 0x30464341,
    PROFILE = 1,
    HEADER_WORDS = 7,
    MAX_RESERVES = 8,
};

struct range {
    uint32_t start;
    uint32_t end;
};

/* The low RAM reservation is fixture policy, not an OEM or DTB contract. */
static const struct range required[] = {
    {0x40000000, 0x40200000},
    {0x40200000, 0x40210000},
    {0x40210000, 0x40211000},
    {0x40211000, 0x40212000},
};

static const char *validate(uint32_t address)
{
    if (address < SLOT_BASE || address >= SLOT_END || address % sizeof(uint32_t))
        return "BAD_POINTER";
    if (SLOT_END - address < HEADER_WORDS * sizeof(uint32_t))
        return "SHORT_HEADER";

    /* No guest record loads before the bounds check above. */
    const volatile uint32_t *record = (const volatile uint32_t *)(uintptr_t)address;
    const uint32_t length = record[2];
    const uint32_t count = record[6];
    if (record[0] != MAGIC)
        return "BAD_MAGIC";
    if (record[1] != 0)
        return "BAD_VERSION";
    if (count > MAX_RESERVES ||
        length != (HEADER_WORDS + 2 * count) * sizeof(uint32_t) ||
        length > SLOT_END - address)
        return "BAD_LENGTH";
    if (record[3] != PROFILE)
        return "BAD_PROFILE";

    const uint32_t ram = record[4];
    const uint32_t size = record[5];
    if (size == 0 || size > UINT32_MAX - ram || ram != RAM_BASE || ram + size != RAM_END)
        return "BAD_RAM";

    struct range seen[MAX_RESERVES];
    for (uint32_t i = 0; i < count; ++i) {
        const uint32_t base = record[HEADER_WORDS + 2 * i];
        const uint32_t size = record[HEADER_WORDS + 2 * i + 1];
        if (size == 0 || size > UINT32_MAX - base)
            return "BAD_RANGE";
        const uint32_t end = base + size;
        if (base < RAM_BASE || end > RAM_END)
            return "OUTSIDE_RAM";
        for (uint32_t j = 0; j < i; ++j) {
            if (base < seen[j].end && seen[j].start < end)
                return "OVERLAP";
        }
        seen[i].start = base;
        seen[i].end = end;
    }

    for (unsigned i = 0; i < sizeof(required) / sizeof(required[0]); ++i) {
        unsigned j = 0;
        while (j < count &&
               (seen[j].start > required[i].start || seen[j].end < required[i].end))
            ++j;
        if (j == count)
            return "MISSING_RESERVE";
    }
    return "OK";
}

static void uart_write(unsigned offset, uint32_t value)
{
    *(volatile uint32_t *)(uintptr_t)(UART_BASE + offset) = value;
}

static void uart_print(const char *message)
{
    const volatile uint32_t *flags = (const volatile uint32_t *)(UART_BASE + 0x18);
    for (; *message; ++message) {
        while (*flags & (1u << 5)) { /* TX FIFO full */ }
        uart_write(0x00, (unsigned char)*message);
    }
}

void fixture_entry(uint32_t address)
{
    const char *result = validate(address);
    uart_write(0x30, 0);     /* CR: disable while configuring */
    uart_write(0x24, 13);    /* IBRD */
    uart_write(0x28, 1);     /* FBRD */
    uart_write(0x2c, 0x60);  /* LCRH: 8-bit data */
    uart_write(0x30, 0x301); /* CR: UARTEN, TXE, RXE */
    uart_print("ARC_HANDOFF_V0 ");
    uart_print(result);
    uart_print("\n");
}
