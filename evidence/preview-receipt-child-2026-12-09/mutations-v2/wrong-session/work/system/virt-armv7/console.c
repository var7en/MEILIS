#include "early.h"

enum { MAX_COMMAND = 63 };

static bool equal(const char *left, const char *right)
{
    while (*left && *left == *right) {
        ++left;
        ++right;
    }
    return *left == *right;
}

void console_decimal(uint32_t value)
{
    char digits[10];
    unsigned count = 0;
    do {
        digits[count++] = '0' + value % 10;
        value /= 10;
    } while (value);
    while (count)
        console_putc(digits[--count]);
}

static void hex_ticks(uint64_t value)
{
    static const char digits[] = "0123456789abcdef";
    for (unsigned i = 0; i < 16; ++i) {
        console_putc(digits[value >> 60]);
        value <<= 4;
    }
}

/* Binary division avoids adding a freestanding 64-bit runtime helper.
   The seconds field saturates; the counter field remains available. */
uint32_t elapsed_seconds(uint64_t ticks, uint32_t frequency)
{
    uint64_t remainder = 0;
    uint32_t seconds = 0;
    for (unsigned i = 0; i < 64; ++i) {
        remainder = (remainder << 1) | (ticks >> 63);
        ticks <<= 1;
        if (seconds > UINT32_MAX / 2)
            return UINT32_MAX;
        seconds <<= 1;
        if (remainder >= frequency) {
            remainder -= frequency;
            seconds |= 1;
        }
    }
    return seconds;
}

static void uptime(uint64_t boot_ticks)
{
    const uint32_t frequency = timer_frequency();
    const uint64_t elapsed = timer_ticks() - boot_ticks;
    console_write("uptime seconds=");
    console_decimal(elapsed_seconds(elapsed, frequency));
    console_write(" ticks=0x");
    hex_ticks(elapsed);
    console_write(" frequency_hz=");
    console_decimal(frequency);
    console_line("");
}

static void memory(const volatile struct boot_record *record, const struct page_pool *pool)
{
    const struct page_stats stats = pages_stats(pool);
    uint32_t reserved = 0;
    for (uint32_t i = 0; i < record->count; ++i)
        reserved += record->reserved[i].size;
    console_write("memory ram_kib=");
    console_decimal(record->ram.size / 1024);
    console_write(" reserved_kib=");
    console_decimal(reserved / 1024);
    console_write(" pool_pages=");
    console_decimal(POOL_PAGES);
    console_write(" free=");
    console_decimal(stats.free);
    console_write(" owned=");
    console_decimal(stats.used);
    console_write(" reserved=");
    console_decimal(stats.reserved);
    console_line("");
}

static char *operand(char *line, const char *verb)
{
    while (*verb && *line == *verb) {
        ++line;
        ++verb;
    }
    if (*verb || (*line && *line != ' '))
        return 0;
    while (*line == ' ')
        ++line;
    return line;
}

static void queue(struct page_pool *pool, char *first)
{
    char *separator = first;
    while (*separator && *separator != ' ')
        ++separator;
    if (separator == first || !*separator) {
        console_line("usage: queue FIRST SECOND");
        return;
    }
    *separator++ = '\0';
    while (*separator == ' ')
        ++separator;
    for (const char *ch = separator; *ch; ++ch) {
        if (*ch == ' ') {
            console_line("usage: queue FIRST SECOND");
            return;
        }
    }
    if (*separator)
        init_image_queue(pool, first, separator);
}

static void read_disk(const char *input)
{
    uint32_t sector = 0;
    if (*input) {
        while (*input) {
            const unsigned digit = (unsigned char)*input++ - (unsigned)'0';
            if (digit > 9 || sector > (UINT32_MAX - digit) / 10) {
                console_line("usage: disk read SECTOR");
                return;
            }
            sector = sector * 10 + digit;
        }
        disk_read(sector);
    } else {
        console_line("usage: disk read SECTOR");
    }
}

static void dispatch(char *command, const volatile struct boot_record *record,
                     struct page_pool *pool, uint64_t boot_ticks)
{
    char *name;
    if (equal(command, "help")) {
        console_line("commands: help status uptime memory diag task task check ls cat run queue disk screen");
#ifdef MEILIS_PERSIST_EXPERIMENT
        console_line("scratch experiments: persist get | persist set TEXT | txn get | txn cat NAME | txn set NAME TEXT");
#endif
    } else if (equal(command, "status")) {
        console_write("status: running virt-armv7 timer_test_irqs=");
        console_decimal(timer_irq_count());
        console_write(" task_timeout_irqs=");
        console_decimal(task_timeout_irq_count());
        console_line("");
    } else if (equal(command, "uptime")) {
        uptime(boot_ticks);
    } else if (equal(command, "memory")) {
        memory(record, pool);
    } else if (equal(command, "screen")) {
        screen_refresh(pool);
    } else if (equal(command, "adaptive")) {
        screen_adaptive_report();
    } else if (equal(command, "diag")) {
        const uint64_t start = timer_ticks();
        bool counter_moved = false;
        for (unsigned i = 0; i < 4096 && !counter_moved; ++i)
            counter_moved = timer_ticks() > start;
        const bool counter_ok = timer_frequency() >= 128 && counter_moved;
        const bool pages_ok = pages_invariants(pool, record);
        console_write("diag read-only: page_map=");
        console_write(pages_ok ? "ok" : "error");
        console_write(" counter=");
        console_line(counter_ok ? "ok" : "error");
    } else if (equal(command, "task") || equal(command, "task check")) {
        if (task_launch_active())
            console_line("error: launcher task active");
        else if (!task_run(pool, equal(command, "task check")) || !pages_invariants(pool, record))
            console_line("error: user task check failed");
    } else if (equal(command, "ls")) {
        init_image_list();
    } else if ((name = operand(command, "cat"))) {
        if (*name)
            init_image_cat(name);
        else
            console_line("usage: cat NAME");
    } else if ((name = operand(command, "run"))) {
        if (task_launch_active())
            console_line("error: launcher task active");
        else if (*name)
            init_image_run(pool, name);
        else
            console_line("usage: run NAME");
    } else if ((name = operand(command, "queue"))) {
        if (task_launch_active())
            console_line("error: launcher task active");
        else
            queue(pool, name);
    } else if (equal(command, "disk")) {
        disk_info();
    } else if (equal(command, "disk ls")) {
        disk_list_files();
    } else if ((name = operand(command, "disk cat"))) {
        if (*name)
            disk_cat_file(name);
        else
            console_line("usage: disk cat NAME");
    } else if ((name = operand(command, "disk read"))) {
        read_disk(name);
#ifdef MEILIS_PERSIST_EXPERIMENT
    } else if (equal(command, "txn get")) {
        namespace_get();
    } else if ((name = operand(command, "txn cat"))) {
        namespace_cat(name);
    } else if ((name = operand(command, "txn set"))) {
        namespace_set(name);
    } else if (equal(command, "persist get")) {
        persist_get();
    } else if ((name = operand(command, "persist set"))) {
        persist_set(name);
#endif
    } else if (*command) {
        console_line("error: unknown command; try help");
    }
}

_Noreturn void console_run(const volatile struct boot_record *record, struct page_pool *pool,
                           uint64_t boot_ticks)
{
    char line[MAX_COMMAND + 1];
    unsigned length = 0;
    bool discard = false, skip_lf = false;
    console_write("meilis> ");
    for (;;) {
        screen_step(pool);
        screen_poll(pool);
        const int byte = console_try_getc();
        if (byte == CONSOLE_NO_BYTE)
            continue;
        if (byte == '\n' && skip_lf) {
            skip_lf = false;
            continue;
        }
        skip_lf = byte == '\r';
        if (byte == '\r' || byte == '\n') {
            console_line("");
            if (discard) {
                console_line("error: invalid or too long input");
            } else {
                while (length && line[length - 1] == ' ')
                    --length;
                line[length] = '\0';
                char *trimmed = line;
                while (*trimmed == ' ')
                    ++trimmed;
                dispatch(trimmed, record, pool, boot_ticks);
            }
            length = 0;
            discard = false;
            console_write("meilis> ");
        } else if (!discard) {
            if (byte == '\b' || byte == 0x7f) {
                if (length) {
                    --length;
                    console_write("\b \b");
                }
            } else if (length == MAX_COMMAND || (byte != '\t' && (byte < 32 || byte > 126))) {
                discard = true;
            } else {
                line[length++] = byte == '\t' ? ' ' : byte;
                console_putc(line[length - 1]);
            }
        }
    }
}
