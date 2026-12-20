#include "early.h"

/* Virtio 1.3: MMIO transport, split virtqueues, input device (ID 18). */
enum {
    MMIO_BASE = 0x0a000000, MMIO_STRIDE = 0x200, MMIO_SLOTS = 32,
    MAGIC = 0x74726976, INPUT_ID = 18, MODERN_MMIO = 2,
    ACKNOWLEDGE = 1, DRIVER = 2, DRIVER_OK = 4, FEATURES_OK = 8,
    NEEDS_RESET = 64, FAILED = 128, VERSION_1_HIGH = 1,
    EVENT_QUEUE = 0, STATUS_QUEUE = 1, QUEUE_SIZE = KEYBOARD_BATCH,
    DESC_WRITE = 2, NO_INTERRUPT = 1, CFG_EV_BITS = 0x11,
    EV_SYN = 0, EV_KEY = 1, EV_ABS = 3, ABS_X = 0, ABS_Y = 1, BTN_LEFT = 272,
};

static const struct {
    uint16_t code;
    enum keyboard_action action;
} keys[] = {
    {2, KEYBOARD_OVERVIEW}, {3, KEYBOARD_DIAGNOSTICS}, {4, KEYBOARD_LAUNCHER},
    {5, KEYBOARD_FILES},
    {103, KEYBOARD_PREVIOUS}, {108, KEYBOARD_NEXT}, {28, KEYBOARD_RUN},
};

enum {
    REG_MAGIC = 0, REG_VERSION = 4, REG_DEVICE = 8,
    REG_FEATURES = 0x10, REG_FEATURES_SEL = 0x14,
    REG_DRIVER_FEATURES = 0x20, REG_DRIVER_FEATURES_SEL = 0x24,
    REG_QUEUE_SEL = 0x30, REG_QUEUE_MAX = 0x34, REG_QUEUE_NUM = 0x38,
    REG_QUEUE_READY = 0x44, REG_NOTIFY = 0x50,
    REG_INTERRUPT = 0x60, REG_INTERRUPT_ACK = 0x64, REG_STATUS = 0x70,
    REG_DESC = 0x80, REG_AVAIL = 0x90, REG_USED = 0xa0,
    REG_GENERATION = 0xfc, REG_CONFIG = 0x100,
};

struct input_event {
    uint16_t type, code;
    uint32_t value;
};

struct descriptor {
    uint64_t address;
    uint32_t length;
    uint16_t flags, next;
};

struct queue {
    _Alignas(16) struct descriptor desc[QUEUE_SIZE];
    struct {
        uint16_t flags, index, slot[QUEUE_SIZE];
    } avail;
    struct {
        uint16_t flags, index;
        struct { uint32_t id, length; } slot[QUEUE_SIZE];
    } used;
};

_Static_assert(QUEUE_SIZE <= 32, "virtio descriptor duplicate bitmap");

_Static_assert(sizeof(struct input_event) == 8, "virtio input event layout");
_Static_assert(sizeof(struct descriptor) == 16, "virtio descriptor layout");

/* Each input device owns independent queues and DMA buffers. */
struct input_port {
    volatile struct queue events, status;
    volatile struct input_event buffers[QUEUE_SIZE];
    uintptr_t device;
    uint16_t consumed;
};

static struct input_port keyboard, tablet;
static struct pointer_tap position;
static bool have_x, have_y, held, pending_down, pending_up;

static uint32_t read_reg(uintptr_t base, unsigned offset)
{
    return *(volatile uint32_t *)(base + offset);
}

static void write_reg(const struct input_port *port, unsigned offset, uint32_t value)
{
    *(volatile uint32_t *)(port->device + offset) = value;
}

static void barrier(void)
{
    __asm__ volatile("dsb sy" ::: "memory");
}

static void address(const struct input_port *port, unsigned reg, const volatile void *pointer)
{
    write_reg(port, reg, (uintptr_t)pointer);
    write_reg(port, reg + 4, 0);
}

static bool fail(const struct input_port *port)
{
    write_reg(port, REG_STATUS, read_reg(port->device, REG_STATUS) | FAILED);
    barrier();
    return false;
}

static bool setup_queue(const struct input_port *port, unsigned index, volatile struct queue *queue)
{
    write_reg(port, REG_QUEUE_SEL, index);
    if (read_reg(port->device, REG_QUEUE_READY) || read_reg(port->device, REG_QUEUE_MAX) < QUEUE_SIZE)
        return false;
    queue->avail.flags = NO_INTERRUPT;
    write_reg(port, REG_QUEUE_NUM, QUEUE_SIZE);
    address(port, REG_DESC, queue->desc);
    address(port, REG_AVAIL, &queue->avail);
    address(port, REG_USED, &queue->used);
    barrier();
    write_reg(port, REG_QUEUE_READY, 1);
    return true;
}

static bool has_events(uintptr_t device, unsigned type, const unsigned *codes, unsigned count)
{
    volatile uint8_t *config = (volatile uint8_t *)(device + REG_CONFIG);
    config[0] = CFG_EV_BITS;
    config[1] = type;
    barrier();
    const uint32_t generation = read_reg(device, REG_GENERATION);
    const uint8_t size = config[2];
    if (size > 128)
        return false;
    for (unsigned i = 0; i < count; ++i) {
        const unsigned code = codes[i];
        if (code / 8 >= size || !(config[8 + code / 8] & (1u << (code % 8))))
            return false;
    }
    barrier();
    return generation == read_reg(device, REG_GENERATION);
}

static bool has_menu_keys(uintptr_t device)
{
    unsigned codes[sizeof(keys) / sizeof(*keys)];
    for (unsigned i = 0; i < sizeof(codes) / sizeof(*codes); ++i)
        codes[i] = keys[i].code;
    return has_events(device, EV_KEY, codes, sizeof(codes) / sizeof(*codes));
}

static bool has_pointer(uintptr_t device)
{
    static const unsigned axes[] = {ABS_X, ABS_Y};
    static const unsigned button[] = {BTN_LEFT};
    return has_events(device, EV_ABS, axes, 2) && has_events(device, EV_KEY, button, 1);
}

static bool initialize(struct input_port *port, bool (*supports)(uintptr_t))
{
    for (unsigned i = 0; i < MMIO_SLOTS; ++i) {
        const uintptr_t base = MMIO_BASE + MMIO_STRIDE * i;
        if (read_reg(base, REG_MAGIC) == MAGIC && read_reg(base, REG_DEVICE) == INPUT_ID &&
            read_reg(base, REG_VERSION) == MODERN_MMIO && supports(base)) {
            port->device = base;
            break;
        }
    }
    if (!port->device)
        return false;
    write_reg(port, REG_STATUS, 0);
    const uint64_t start = timer_ticks();
    while (read_reg(port->device, REG_STATUS) != 0) {
        if (timer_ticks() - start >= timer_frequency() / 4)
            return false;
    }
    write_reg(port, REG_STATUS, ACKNOWLEDGE);
    write_reg(port, REG_STATUS, ACKNOWLEDGE | DRIVER);
    write_reg(port, REG_FEATURES_SEL, 1);
    if (!(read_reg(port->device, REG_FEATURES) & VERSION_1_HIGH))
        return fail(port);
    write_reg(port, REG_DRIVER_FEATURES_SEL, 0);
    write_reg(port, REG_DRIVER_FEATURES, 0);
    write_reg(port, REG_DRIVER_FEATURES_SEL, 1);
    write_reg(port, REG_DRIVER_FEATURES, VERSION_1_HIGH);
    const uint32_t negotiated = ACKNOWLEDGE | DRIVER | FEATURES_OK;
    write_reg(port, REG_STATUS, negotiated);
    if (!(read_reg(port->device, REG_STATUS) & FEATURES_OK))
        return fail(port);

    for (unsigned i = 0; i < QUEUE_SIZE; ++i) {
        port->events.desc[i] = (struct descriptor){
            (uintptr_t)&port->buffers[i], sizeof(port->buffers[i]), DESC_WRITE, 0
        };
        port->events.avail.slot[i] = i;
    }
    port->events.avail.index = QUEUE_SIZE;
    if (!setup_queue(port, EVENT_QUEUE, &port->events) || !setup_queue(port, STATUS_QUEUE, &port->status))
        return fail(port);
    write_reg(port, REG_STATUS, negotiated | DRIVER_OK);
    const uint32_t state = read_reg(port->device, REG_STATUS);
    if (!(state & DRIVER_OK) || (state & (FAILED | NEEDS_RESET)))
        return fail(port);
    write_reg(port, REG_NOTIFY, EVENT_QUEUE);
    return true;
}

bool keyboard_init(void)
{
    return initialize(&keyboard, has_menu_keys);
}

bool pointer_init(void)
{
    return initialize(&tablet, has_pointer);
}

static int events_poll(struct input_port *port, struct input_event result[static QUEUE_SIZE])
{
    if (read_reg(port->device, REG_STATUS) & (FAILED | NEEDS_RESET))
        goto invalid;
    const uint16_t pending = (uint16_t)(port->events.used.index - port->consumed);
    if (!pending)
        return 0;
    if (pending > QUEUE_SIZE)
        goto invalid;
    barrier();
    unsigned seen = 0;
    for (unsigned i = 0; i < pending; ++i) {
        const unsigned slot = (port->consumed + i) % QUEUE_SIZE;
        const uint32_t id = port->events.used.slot[slot].id;
        if (id >= QUEUE_SIZE || (seen & (1u << id)) ||
            port->events.used.slot[slot].length != sizeof(port->buffers[id]))
            goto invalid;
        seen |= 1u << id;
        result[i] = port->buffers[id];
        port->events.avail.slot[slot] = id;
    }
    port->consumed += pending;
    barrier();
    port->events.avail.index = port->consumed + QUEUE_SIZE;
    barrier();
    write_reg(port, REG_INTERRUPT_ACK, read_reg(port->device, REG_INTERRUPT) & 3u);
    write_reg(port, REG_NOTIFY, EVENT_QUEUE);
    return pending;

invalid:
    fail(port);
    return -1;
}

bool keyboard_navigation(uint16_t code, enum keyboard_action *action)
{
    for (unsigned i = 0; i < sizeof(keys) / sizeof(*keys); ++i)
        if (code == keys[i].code) { *action = keys[i].action; return true; }
    return false;
}

unsigned keyboard_raw_poll(struct keyboard_event result[static KEYBOARD_BATCH])
{
    struct input_event events[QUEUE_SIZE];
    const int pending = events_poll(&keyboard, events);
    if (pending < 0) {
        result[0] = (struct keyboard_event){.failed = true};
        return 1;
    }
    unsigned count = 0;
    for (int i = 0; i < pending; ++i) {
        if (events[i].type == EV_SYN && events[i].code == 3) {
            fail(&keyboard);
            result[0] = (struct keyboard_event){.failed = true};
            return 1;
        }
        if (events[i].type != EV_KEY || events[i].value > 2)
            continue;
        result[count++] = (struct keyboard_event){events[i].code, events[i].value, false};
    }
    return count;
}

unsigned keyboard_poll(enum keyboard_action actions[static KEYBOARD_BATCH])
{
    struct keyboard_event events[KEYBOARD_BATCH];
    unsigned pending = keyboard_raw_poll(events), count = 0;
    for (unsigned i = 0; i < pending; ++i) {
        if (events[i].failed) actions[count++] = KEYBOARD_FAILED;
        else if (events[i].value == 1 && keyboard_navigation(events[i].code, &actions[count])) ++count;
    }
    return count;
}

unsigned pointer_poll(struct pointer_tap taps[static KEYBOARD_BATCH], bool *active)
{
    struct input_event events[QUEUE_SIZE];
    const int pending = events_poll(&tablet, events);
    if (pending < 0) {
        *active = false;
        return 0;
    }
    unsigned count = 0;
    for (int i = 0; i < pending; ++i) {
        const struct input_event *event = &events[i];
        if (event->type == EV_ABS && event->code == ABS_X) {
            have_x = event->value <= POINTER_RANGE;
            position.x = event->value;
        } else if (event->type == EV_ABS && event->code == ABS_Y) {
            have_y = event->value <= POINTER_RANGE;
            position.y = event->value;
        } else if (event->type == EV_KEY && event->code == BTN_LEFT) {
            if (event->value==1) pending_down=true;
            if (event->value==0) pending_up=true;
        } else if (event->type == EV_SYN && event->code == 0) {
            if (pending_down) {
                held=have_x && have_y;
                position.from_x=position.x;
                position.from_y=position.y;
            }
            if (pending_up) {
                if (held && have_x && have_y && count<KEYBOARD_BATCH)
                    taps[count++]=position;
                held=false;
            }
            pending_down=pending_up=false;
        }
    }
    return count;
}
