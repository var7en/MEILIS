#ifndef MEILIS_IPC_GUEST_SUPPORT_H
#define MEILIS_IPC_GUEST_SUPPORT_H

void *memset(void *dst, int value, size_t size);
void *memcpy(void *dst, const void *src, size_t size);
int memcmp(const void *left, const void *right, size_t size);
int puts(const char *text);
_Noreturn void guest_exit(unsigned code);
_Noreturn void guest_assert(const char *expression, unsigned line);

#define assert(expression) ((expression) ? (void)0 : guest_assert(#expression, __LINE__))

#endif
