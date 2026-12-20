#include "supervisor.h"
#include "../ipc/compile_probe.c"

bool sm_compile_probe(void);
bool sm_compile_probe(void)
{
    struct sm_model m = {0};
    struct am_key controller = sm_boot(&m);
    struct am_key key = sm_register(&m, controller, 2, 5, 10);
    bool ok = sm_start(&m, controller, key);
    struct sm_service *s = sm_lookup(&m, key);
    struct am_key domain = s ? s->domain : (struct am_key){0, 0};
    ok = sm_report(&m, key, domain, true) && ok;
    ok = sm_report(&m, key, domain, false) && ok;
    ok = sm_crash(&m, key, domain) && ok;
    ok = sm_advance(&m, controller, 5) && ok;
    ok = sm_stop(&m, controller, key) && ok;
    ok = sm_recover(&m, controller, key) && ok;
    ok = sm_remove(&m, controller, key) && ok;
    return sm_invariants(&m) && im_compile_probe() && ok;
}
