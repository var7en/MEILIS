#include "early.h"

/* Modern virtio-mmio, split queue, fixed QEMU virt-11.1 transport window. */
enum {
    MMIO_BASE = 0x0a000000,
    MMIO_STRIDE = 0x200,
    MMIO_SLOTS = 32,
    MAGIC_VALUE = 0x74726976,
    DEVICE_BLOCK = 2,
    FEATURE_RO = 1u << 5,
    FEATURE_FLUSH = 1u << 9,
    FEATURE_VERSION_1_HIGH = 1,
    ACKNOWLEDGE = 1,
    DRIVER = 2,
    DRIVER_OK = 4,
    FEATURES_OK = 8,
    NEEDS_RESET = 64,
    FAILED = 128,
    QUEUE_SIZE = 8,
    DESC_NEXT = 1,
    DESC_WRITE = 2,
    NO_INTERRUPT = 1,
    REQUEST_IN = 0,
    REQUEST_OUT = 1,
    REQUEST_FLUSH = 4,
};

enum mmio_register {
    REG_MAGIC = 0x00, REG_VERSION = 0x04, REG_DEVICE = 0x08,
    REG_FEATURES = 0x10, REG_FEATURES_SEL = 0x14,
    REG_DRIVER_FEATURES = 0x20, REG_DRIVER_FEATURES_SEL = 0x24,
    REG_QUEUE_SEL = 0x30, REG_QUEUE_MAX = 0x34, REG_QUEUE_NUM = 0x38,
    REG_QUEUE_READY = 0x44, REG_NOTIFY = 0x50,
    REG_INTERRUPT = 0x60, REG_INTERRUPT_ACK = 0x64, REG_STATUS = 0x70,
    REG_DESC = 0x80, REG_AVAIL = 0x90, REG_USED = 0xa0,
    REG_GENERATION = 0xfc, REG_CAPACITY = 0x100,
};

struct descriptor {
    uint64_t address;
    uint32_t length;
    uint16_t flags, next;
};

struct available_ring {
    uint16_t flags, index, slot[QUEUE_SIZE];
};

struct used_element {
    uint32_t id, length;
};

struct used_ring {
    uint16_t flags, index;
    struct used_element slot[QUEUE_SIZE];
};

struct read_header {
    uint32_t type, reserved;
    uint64_t sector;
};

_Static_assert(sizeof(struct descriptor) == 16, "virtio descriptor layout");
_Static_assert(sizeof(struct read_header) == 16, "virtio-blk header layout");
_Static_assert(sizeof(struct used_element) == 8, "virtio used element layout");

/* All DMA addresses are private, static guest RAM. In the kernel console the
   MMU and caches are off and the emulated transport is coherent. */
static _Alignas(16) volatile struct descriptor descriptors[QUEUE_SIZE];
static _Alignas(2) volatile struct available_ring available;
static _Alignas(4) volatile struct used_ring used;
static volatile struct read_header request;
static _Alignas(16) volatile uint8_t data[BLOCK_SECTOR_SIZE];
static volatile uint8_t status;
static uintptr_t device;
static uint16_t used_index;
static bool probed;
static const char *failure = "no virtio-blk device";

static uint32_t read_reg(uintptr_t base, enum mmio_register reg)
{
    return *(volatile uint32_t *)(base + reg);
}

static void write_reg(enum mmio_register reg, uint32_t value)
{
    *(volatile uint32_t *)(device + reg) = value;
}

static void barrier(void)
{
    __asm__ volatile("dsb sy" ::: "memory");
}

static void set_address(enum mmio_register reg, const volatile void *address)
{
    write_reg(reg, (uintptr_t)address);
    write_reg(reg + 4, 0); /* 32-bit guest physical address */
}

static bool fail(const char *reason)
{
    /* Never reuse the DMA buffers after a protocol error or timeout. */
    write_reg(REG_STATUS, read_reg(device, REG_STATUS) | FAILED);
    barrier();
    failure = reason;
    return false;
}

static bool probe(void)
{
    if (probed)
        return failure == 0;
    probed = true;
    for (unsigned i = 0; i < MMIO_SLOTS; ++i) {
        const uintptr_t base = MMIO_BASE + MMIO_STRIDE * i;
        if (read_reg(base, REG_MAGIC) == MAGIC_VALUE && read_reg(base, REG_DEVICE) == DEVICE_BLOCK) {
            device = base;
            break;
        }
    }
    if (!device)
        return false;
    if (read_reg(device, REG_VERSION) != 2) {
        failure = "unsupported virtio-mmio version";
        return false;
    }

    write_reg(REG_STATUS, 0);
    const uint64_t start = timer_ticks();
    while (read_reg(device, REG_STATUS) != 0) {
        if (timer_ticks() - start >= timer_frequency() / 4) {
            failure = "reset timeout";
            return false;
        }
    }
    write_reg(REG_STATUS, ACKNOWLEDGE);
    write_reg(REG_STATUS, ACKNOWLEDGE | DRIVER);
    write_reg(REG_FEATURES_SEL, 0);
    const uint32_t features = read_reg(device, REG_FEATURES);
#if defined(MEILIS_PERSIST_EXPERIMENT)||defined(MEILIS_SCREEN_VOLUME)
    if (features & FEATURE_RO)
        return fail("experiment needs a writable scratch device");
    if (!(features & FEATURE_FLUSH))
        return fail("experiment needs explicit virtio-blk FLUSH");
    const uint32_t selected = FEATURE_FLUSH;
#else
    if (!(features & FEATURE_RO))
        return fail("device is not read-only");
    const uint32_t selected = FEATURE_RO;
#endif
    write_reg(REG_FEATURES_SEL, 1);
    if (!(read_reg(device, REG_FEATURES) & FEATURE_VERSION_1_HIGH))
        return fail("missing modern virtio feature");
    write_reg(REG_DRIVER_FEATURES_SEL, 0);
    write_reg(REG_DRIVER_FEATURES, selected);
    write_reg(REG_DRIVER_FEATURES_SEL, 1);
    write_reg(REG_DRIVER_FEATURES, FEATURE_VERSION_1_HIGH);
    const uint32_t negotiated = ACKNOWLEDGE | DRIVER | FEATURES_OK;
    write_reg(REG_STATUS, negotiated);
    if (!(read_reg(device, REG_STATUS) & FEATURES_OK))
        return fail("features rejected");
    write_reg(REG_QUEUE_SEL, 0);
    if (read_reg(device, REG_QUEUE_READY) || read_reg(device, REG_QUEUE_MAX) < QUEUE_SIZE)
        return fail("no usable request queue");

    available.flags = NO_INTERRUPT;
    write_reg(REG_QUEUE_NUM, QUEUE_SIZE);
    set_address(REG_DESC, descriptors);
    set_address(REG_AVAIL, &available);
    set_address(REG_USED, &used);
    barrier();
    write_reg(REG_QUEUE_READY, 1);
    write_reg(REG_STATUS, negotiated | DRIVER_OK);
    const uint32_t state = read_reg(device, REG_STATUS);
    if (!(state & DRIVER_OK) || (state & (FAILED | NEEDS_RESET)))
        return fail("device did not become ready");
    failure = 0;
    return true;
}

bool block_capacity(uint32_t *sectors)
{
    if (!probe())
        return false;
    if (read_reg(device, REG_STATUS) & NEEDS_RESET)
        return fail("device needs reset");
    for (unsigned attempt = 0; attempt < 8; ++attempt) {
        const uint32_t generation = read_reg(device, REG_GENERATION);
        barrier();
        const uint32_t low = read_reg(device, REG_CAPACITY);
        const uint32_t high = read_reg(device, REG_CAPACITY + 4);
        barrier();
        if (generation == read_reg(device, REG_GENERATION)) {
            if (!low || high)
                return fail("unsupported capacity");
            *sectors = low;
            return true;
        }
    }
    return fail("capacity changed during read");
}

static bool transfer(uint32_t type, uint32_t sector)
{
    const bool reading = type == REQUEST_IN;
    const bool flushing = type == REQUEST_FLUSH;
    request.type = type;
    request.reserved = 0;
    request.sector = sector;
    status = 0xff;
    descriptors[0] = (struct descriptor){(uintptr_t)&request, sizeof(request), DESC_NEXT, flushing ? 2 : 1};
    descriptors[1] = (struct descriptor){(uintptr_t)data, BLOCK_SECTOR_SIZE,
                                         DESC_NEXT | (reading ? DESC_WRITE : 0), 2};
    descriptors[2] = (struct descriptor){(uintptr_t)&status, 1, DESC_WRITE, 0};
    const uint16_t index = available.index;
    available.slot[index % QUEUE_SIZE] = 0;
    barrier();
    available.index = index + 1;
    barrier();
    write_reg(REG_NOTIFY, 0);

    const uint64_t start = timer_ticks();
    while (used.index == used_index) {
        if ((read_reg(device, REG_STATUS) & NEEDS_RESET) ||
            timer_ticks() - start >= timer_frequency() / 2)
            return fail(reading ? "read did not complete" : "write or flush did not complete");
    }
    barrier();
    if (used.index != (uint16_t)(used_index + 1) ||
        used.slot[used_index % QUEUE_SIZE].id != 0)
        return fail("invalid queue completion");
    if (status != 0)
        return fail(reading ? "device returned a read error" : "device returned a write or flush error");
    if (used.slot[used_index % QUEUE_SIZE].length != (reading ? BLOCK_SECTOR_SIZE + 1 : 1))
        return fail(reading ? "incomplete sector read" : "invalid write or flush completion");
    ++used_index;
    write_reg(REG_INTERRUPT_ACK, read_reg(device, REG_INTERRUPT) & 3u);
    return true;
}

enum block_result block_read_sector(uint32_t sector, uint8_t output[static BLOCK_SECTOR_SIZE])
{
    uint32_t sectors;
    if (!block_capacity(&sectors))
        return BLOCK_UNAVAILABLE;
    if (sector >= sectors)
        return BLOCK_OUT_OF_RANGE;
    if (!transfer(REQUEST_IN, sector))
        return BLOCK_UNAVAILABLE;
    for (unsigned i = 0; i < BLOCK_SECTOR_SIZE; ++i)
        output[i] = data[i];
    return BLOCK_OK;
}

#ifdef MEILIS_PERSIST_EXPERIMENT
enum block_result block_experiment_write(uint32_t sector, const uint8_t input[static BLOCK_SECTOR_SIZE])
{
    uint32_t sectors;
    if (!block_capacity(&sectors))
        return BLOCK_UNAVAILABLE;
    if ((sectors != 3 && sectors != NAMESPACE_SCRATCH_SECTORS) ||
        (sectors == 3 && sector < 1) || sector >= sectors)
        return BLOCK_OUT_OF_RANGE;
    for (unsigned i = 0; i < BLOCK_SECTOR_SIZE; ++i)
        data[i] = input[i];
    return transfer(REQUEST_OUT, sector) ? BLOCK_OK : BLOCK_UNAVAILABLE;
}

enum block_result block_experiment_flush(void)
{
    uint32_t sectors;
    if (!block_capacity(&sectors))
        return BLOCK_UNAVAILABLE;
    if (sectors != 3 && sectors != NAMESPACE_SCRATCH_SECTORS)
        return BLOCK_OUT_OF_RANGE;
    return transfer(REQUEST_FLUSH, 0) ? BLOCK_OK : BLOCK_UNAVAILABLE;
}
#endif

void block_report(enum block_result result)
{
    if (result == BLOCK_UNAVAILABLE) {
        console_write("disk: unavailable: ");
        console_line(failure);
    } else if (result == BLOCK_OUT_OF_RANGE) {
        console_line("disk: sector out of range");
    }
}

void disk_info(void)
{
    uint32_t sectors;
    if (!block_capacity(&sectors)) {
        block_report(BLOCK_UNAVAILABLE);
        return;
    }
#if defined(MEILIS_PERSIST_EXPERIMENT)||defined(MEILIS_SCREEN_VOLUME)
    console_write("disk: virtio-blk scratch FLUSH sectors=");
#else
    console_write("disk: virtio-blk read-only sectors=");
#endif
    console_decimal(sectors);
    console_line(" sector_bytes=512");
}

void disk_read(uint32_t sector)
{
    uint8_t record[BLOCK_SECTOR_SIZE];
    const enum block_result result = block_read_sector(sector, record);
    if (result != BLOCK_OK) {
        block_report(result);
        return;
    }

    /* Console demonstration record: MEILDAT1, LE uint16 length, ASCII text.
       Check the complete record before printing any byte of its payload. */
    static const char magic[] = "MEILDAT1";
    const unsigned header = sizeof(magic) - 1 + 2;
    for (unsigned i = 0; i < sizeof(magic) - 1; ++i) {
        if (record[i] != (uint8_t)magic[i]) {
            console_line("disk: invalid record");
            return;
        }
    }
    const uint32_t length = record[header - 2] | (uint32_t)record[header - 1] << 8;
    if (!length || length > BLOCK_SECTOR_SIZE - header) {
        console_line("disk: incomplete record");
        return;
    }
    for (uint32_t i = 0; i < length; ++i) {
        const uint8_t ch = record[header + i];
        if (ch != '\n' && (ch < 32 || ch > 126)) {
            console_line("disk: invalid record");
            return;
        }
    }
    for (uint32_t i = 0; i < length; ++i) {
        const uint8_t ch = record[header + i];
        if (ch == '\n')
            console_putc('\r');
        console_putc((char)ch);
    }
    if (record[header + length - 1] != '\n')
        console_line("");
}

#ifdef MEILIS_SCREEN_VOLUME
bool block_layout_write(uint32_t sector,const uint8_t input[static 512])
{
    uint32_t size;
    if(!block_capacity(&size)||size!=11||!sector||sector>10)return false;
    for(unsigned i=0;i<512;i++)data[i]=input[i];
    return transfer(REQUEST_OUT,sector);
}
bool block_layout_flush(void){return transfer(REQUEST_FLUSH,0);}
#endif
