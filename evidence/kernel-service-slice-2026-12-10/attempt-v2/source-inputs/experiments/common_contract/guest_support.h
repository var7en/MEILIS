#ifndef MEILIS_COMMON_CONTRACT_GUEST_SUPPORT_H
#define MEILIS_COMMON_CONTRACT_GUEST_SUPPORT_H

_Noreturn void guest_exit(unsigned code);
_Noreturn void guest_assert(const char *expression, unsigned line);
int puts(const char *text);
#define CHECK(expression) ((expression) ? (void)0 : guest_assert(#expression, __LINE__))

#endif
