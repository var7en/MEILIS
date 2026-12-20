#include "spic_h1.h"
#include <assert.h>
#include <string.h>

static void test_security_and_copy(void) {
    struct h1_model m; struct h1_key route, request, delivered; uint8_t input[] = {1,2,3,4}, received[H1_BYTES], reply[] = {9,8}, output[H1_BYTES]; uint32_t n;
    h1_init(&m); assert(h1_start(&m,H1_SENSITIVE)==H1_DENIED);
    assert(h1_start(&m,H1_SAFE_RECOVERY)==H1_OK); route=h1_current(&m,H1_SAFE_RECOVERY); assert(h1_ready(&m,route)==H1_OK);
    assert(h1_submit(&m,0,route,0,1,input,4,4,&request)==H1_BAD_VERSION);
    assert(h1_submit(&m,0,route,1,2,input,4,4,&request)==H1_BAD_OPCODE);
    assert(h1_submit(&m,0,route,1,1,input,65,4,&request)==H1_BAD_SIZE);
    assert(h1_submit(&m,0,route,1,1,input,4,0,&request)==H1_BAD_DEADLINE);
    assert(h1_submit(&m,0,route,1,1,input,4,4,&request)==H1_OK); input[0]=99;
    assert(h1_receive(&m,route,&delivered,received,&n)==H1_OK && h1_same(request,delivered) && n==4 && received[0]==1);
    assert(h1_reply(&m,route,request,reply,2)==H1_OK);
    assert(h1_take(&m,0,request,output,&n)==H1_OK && n==2 && output[0]==9);
    assert(h1_invariants(&m));
}
static void test_quotas_cancel_timeout(void) {
    struct h1_model m; struct h1_key r,a,b,c; uint8_t x[64]={0};
    h1_init(&m); assert(h1_start(&m,H1_SAFE_RECOVERY)==H1_OK); r=h1_current(&m,H1_SAFE_RECOVERY); assert(h1_ready(&m,r)==H1_OK);
    assert(h1_submit(&m,0,r,1,1,x,64,8,&a)==H1_OK); assert(h1_submit(&m,0,r,1,1,x,64,8,&b)==H1_OK);
    assert(h1_submit(&m,0,r,1,1,x,1,8,&c)==H1_QUOTA); assert(h1_cancel(&m,0,a)==H1_CANCELLED); assert(h1_take(&m,0,a,0,0)==H1_CANCELLED);
    assert(h1_submit(&m,0,r,1,1,x,1,8,&c)==H1_OK); assert(h1_advance(&m,8)==H1_OK); assert(h1_take(&m,0,b,0,0)==H1_TIMEOUT); assert(h1_take(&m,0,c,0,0)==H1_TIMEOUT); assert(h1_invariants(&m));
}
static void test_revocation_restart_and_stale(void) {
    struct h1_model m; struct h1_key old, next, q; uint8_t x=3;
    h1_init(&m); m.security_ready=true; assert(h1_start(&m,H1_SENSITIVE)==H1_OK); old=h1_current(&m,H1_SENSITIVE); assert(h1_ready(&m,old)==H1_OK);
    assert(h1_submit(&m,1,old,1,1,&x,1,8,&q)==H1_OK); assert(h1_fault(&m,old)==H1_OK); assert(h1_take(&m,1,q,0,0)==H1_REVOKED);
    assert(h1_ready(&m,old)==H1_STALE); assert(h1_advance(&m,0)==H1_OK); assert(m.services[H1_SENSITIVE].state==H1_BACKOFF);
    assert(h1_advance(&m,1)==H1_OK); next=h1_current(&m,H1_SENSITIVE); assert(!h1_same(old,next)); assert(h1_ready(&m,next)==H1_OK);
    assert(h1_fault(&m,next)==H1_OK && m.services[H1_SENSITIVE].state==H1_FAILED); assert(h1_invariants(&m));
}
static void test_storage_statuses_are_not_durability(void) {
    assert(H1_STORAGE_COMMITTED != H1_STORAGE_NOT_COMMITTED); assert(H1_STORAGE_UNCERTAIN != H1_STORAGE_COMMITTED); assert(H1_STORAGE_READ_ONLY != H1_STORAGE_COMMITTED);
}
int main(void) { test_security_and_copy(); test_quotas_cancel_timeout(); test_revocation_restart_and_stale(); test_storage_statuses_are_not_durability(); return 0; }
