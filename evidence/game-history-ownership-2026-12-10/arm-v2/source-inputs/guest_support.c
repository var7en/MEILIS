#include <stddef.h>
#include <stdint.h>
#include "guest_support.h"

void *memset(void *dst, int value, size_t size)
{
    uint8_t *p = dst;
    while (size--) *p++ = (uint8_t)value;
    return dst;
}

void *memcpy(void *dst, const void *src, size_t size)
{
    uint8_t *d = dst;
    const uint8_t *s = src;
    while (size--) *d++ = *s++;
    return dst;
}

int memcmp(const void *left, const void *right, size_t size)
{
    const uint8_t *a = left, *b = right;
    while (size--) {
        if (*a != *b) return *a < *b ? -1 : 1;
        ++a; ++b;
    }
    return 0;
}

void __aeabi_memclr8(void *dst, size_t size)
{
    (void)memset(dst, 0, size);
}

void __aeabi_memcpy8(void *dst, const void *src, size_t size)
{
    (void)memcpy(dst, src, size);
}

static void character(char c)
{
    volatile uint32_t *uart = (volatile uint32_t *)0x09000000;
    while (uart[6] & (1u << 5)) { }
    uart[0] = (uint8_t)c;
}

int puts(const char *text)
{
    while (*text) character(*text++);
    character('\n');
    return 0;
}

_Noreturn void guest_exit(unsigned code)
{
    uint32_t block[2] = {0x20026, code};
    register uint32_t operation __asm__("r0") = 0x20;
    register uint32_t *argument __asm__("r1") = block;
    __asm__ volatile("svc 0x123456" : "+r"(operation), "+r"(argument) : : "memory");
    for (;;) __asm__ volatile("wfi");
}

_Noreturn void guest_assert(const char *expression, unsigned line)
{
    char number[11];
    unsigned n = 0;
    do { number[n++] = (char)('0' + line % 10); line /= 10; } while (line);
    puts("IPC guest assertion failure:");
    puts(expression);
    while (n) character(number[--n]);
    character('\n');
    guest_exit(1);
}

void __aeabi_memcpy4(void *dst,const void *src,size_t size){(void)memcpy(dst,src,size);}
