#include "ipc.h"

bool im_compile_probe(void);

bool im_compile_probe(void)
{
    struct im_model m = {0};
    struct am_key service = am_domain_create(&m.authority, 16, 32);
    struct am_key sender = am_domain_create(&m.authority, 16, 32);
    struct am_key root = am_page_create(&m.authority, service, AM_ALL);
    struct am_key grant = am_delegate(&m.authority, service, root, sender, AM_WRITE);
    struct am_key endpoint = im_endpoint_open(&m, service, root, 4);
    uint8_t byte = 1;
    bool ok = am_write(&m.authority, service, root, 0, &byte, 1);
    ok = am_read(&m.authority, service, root, 0, &byte, 1) && ok;
    struct am_key request = im_send(&m, sender, grant, endpoint, IM_VERSION, &byte, 1, 100);
    struct im_message message;
    struct im_result result;
    ok = im_receive(&m, service, endpoint, &message) && ok;
    ok = im_reply(&m, service, endpoint, request, &byte, 1) && ok;
    ok = im_take(&m, sender, request, &result) && ok;
    request = im_send(&m, sender, grant, endpoint, IM_VERSION, &byte, 1, 100);
    ok = im_cancel(&m, sender, request) && ok;
    ok = im_advance(&m, 100) && ok;
    ok = im_revoke(&m, sender, grant) && ok;
    ok = im_endpoint_close(&m, service, endpoint) && ok;
    ok = im_domain_close(&m, sender) && ok;
    ok = im_domain_close(&m, service) && ok;
    return im_invariants(&m) && ok;
}
