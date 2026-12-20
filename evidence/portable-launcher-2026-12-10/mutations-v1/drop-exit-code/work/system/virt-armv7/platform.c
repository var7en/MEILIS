#include "early.h"
#include "task_defs.h"

enum {
    UART = 0x09000000,
    GICD = GIC_BASE,
    GICC = GIC_BASE + 0x10000,
    VIRTUAL_TIMER_IRQ = 27,
};

static volatile uint32_t timer_deliveries;
static volatile uint32_t task_timeouts;
static volatile bool unexpected_irq;
static volatile bool task_budget_armed;
static bool task_final_interval;

static uint32_t read32(uintptr_t address)
{
    return *(volatile uint32_t *)address;
}

static void write32(uintptr_t address, uint32_t value)
{
    *(volatile uint32_t *)address = value;
}

void console_init(void)
{
    write32(UART + 0x30, 0);
    write32(UART + 0x24, 13);
    write32(UART + 0x28, 1);
    write32(UART + 0x2c, 0x70); /* 8-bit format, enable FIFOs for input bursts */
    write32(UART + 0x30, 0x301);
}

void console_putc(char byte)
{
    while (read32(UART + 0x18) & (1u << 5)) {}
    write32(UART, (unsigned char)byte);
}

void console_write(const char *text)
{
    while (*text)
        console_putc(*text++);
}

void console_line(const char *text)
{
    console_write(text);
    console_putc('\r');
    console_putc('\n');
}

int console_try_getc(void)
{
    if (read32(UART + 0x18) & (1u << 4))
        return CONSOLE_NO_BYTE;
    const uint32_t received = read32(UART);
    if (received & 0xf00) {
        write32(UART + 4, 0); /* clear receive error status */
        return -1;
    }
    return received & 0xff;
}

static void timer_control(uint32_t value)
{
    __asm__ volatile("mcr p15, 0, %0, c14, c3, 1\nisb" :: "r"(value) : "memory");
}

uint64_t timer_ticks(void)
{
    uint32_t low, high;
    __asm__ volatile("isb\nmrrc p15, 1, %0, %1, c14" : "=r"(low), "=r"(high) :: "memory");
    return ((uint64_t)high << 32) | low;
}

uint32_t timer_frequency(void)
{
    uint32_t frequency;
    __asm__ volatile("mrc p15, 0, %0, c14, c0, 0" : "=r"(frequency));
    return frequency;
}

uint32_t timer_irq_count(void)
{
    return timer_deliveries;
}

uint32_t task_timeout_irq_count(void)
{
    return task_timeouts;
}

/* A task timer selects pause or termination. Other IRQs return normally. */
unsigned platform_irq(void)
{
    const uint32_t token = read32(GICC + 0x0c);
    const uint32_t id = token & 0x3ff;
    if (id >= 1020)
        return false; /* reserved/spurious IDs must not be acknowledged */
    unsigned outcome = 0;
    if (id == VIRTUAL_TIMER_IRQ) {
        timer_control(0);
        if (task_budget_armed) {
            outcome = task_final_interval ? TASK_TIMEOUT : TASK_PAUSED;
            if (task_final_interval)
                ++task_timeouts;
        } else {
            ++timer_deliveries;
        }
        task_budget_armed = false;
    } else {
        unexpected_irq = true;
    }
    __asm__ volatile("dsb sy" ::: "memory");
    write32(GICC + 0x10, token);
    return outcome;
}

/* SVC enters and leaves these helpers with IRQ masked. The task alone runs
   with IRQ enabled. The interval is intentionally local to this VM image. */
void task_timer_start(uint32_t interval, bool final_interval)
{
    task_final_interval = final_interval;
    timer_control(0);
    write32(GICD + 0x280, 1u << VIRTUAL_TIMER_IRQ);
    write32(GICD + 0x100, 1u << VIRTUAL_TIMER_IRQ);
    task_budget_armed = true;
    __asm__ volatile("dsb sy\nmcr p15, 0, %0, c14, c3, 0" :: "r"(interval) : "memory");
    timer_control(1);
}

bool task_timer_finish(void)
{
    uint32_t control;
    __asm__ volatile("mrc p15, 0, %0, c14, c3, 1" : "=r"(control));
    /* An exit SVC can win exception arbitration after the deadline but
       before IRQ delivery. Treat a pending armed timer as expired too. */
    const bool expired = task_final_interval && task_budget_armed && (control & (1u << 2));
    timer_control(0);
    task_budget_armed = false;
    write32(GICD + 0x180, 1u << VIRTUAL_TIMER_IRQ);
    write32(GICD + 0x280, 1u << VIRTUAL_TIMER_IRQ);
    __asm__ volatile("dsb sy" ::: "memory");
    return expired;
}

bool timer_self_check(void)
{
    const uint32_t frequency = timer_frequency();
    if (frequency < 128)
        return false;

    timer_control(0);
    write32(GICD + 0x280, 1u << VIRTUAL_TIMER_IRQ); /* clear stale pending PPI */
    *(volatile uint8_t *)(GICD + 0x400 + VIRTUAL_TIMER_IRQ) = 0x80;
    write32(GICD + 0x100, 1u << VIRTUAL_TIMER_IRQ);
    write32(GICC + 0x04, 0xff);
    write32(GICC, 1);
    write32(GICD, 1);
    __asm__ volatile("dsb sy\ncpsie i\nisb" ::: "memory");

    for (uint32_t expected = 1; expected <= 2; ++expected) {
        const uint32_t interval = frequency >> 7;
        const uint64_t start = timer_ticks();
        __asm__ volatile("mcr p15, 0, %0, c14, c3, 0" :: "r"(interval) : "memory");
#ifndef TEST_TIMER_MASKED
        timer_control(1);
#endif
        while (timer_deliveries < expected && !unexpected_irq && timer_ticks() - start < frequency) {}
        if (unexpected_irq || timer_deliveries != expected)
            break;
    }

    __asm__ volatile("cpsid i" ::: "memory");
    timer_control(0);
    write32(GICD + 0x180, 1u << VIRTUAL_TIMER_IRQ);
    return timer_deliveries == 2 && !unexpected_irq;
}
