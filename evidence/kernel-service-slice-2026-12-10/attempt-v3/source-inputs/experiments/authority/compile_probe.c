#include "authority.h"

bool authority_compile_probe(struct am_model *m, uint8_t *out)
{
    struct am_key a = am_domain_create(m, 1, 2);
    struct am_key h = am_page_create(m, a, AM_ALL);
    struct am_key child = am_delegate(m, a, h, a, AM_READ);
    uint8_t value = 42;
    bool ok = am_write(m, a, h, 0, &value, 1) && am_read(m, a, child, 0, out, 1);
    ok = am_revoke(m, a, h) && ok;
    ok = am_domain_close(m, a) && ok;
    return am_invariants(m) && ok;
}
