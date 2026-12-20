#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "adaptive.h"

static bool android,pointer_active,keyboard_active;
static int volume;
#include "services.h"

int main(void)
{
    assert(adaptive_resolve(ADAPT_UNKNOWN,0).state==ADAPT_UNKNOWN);
    assert(adaptive_resolve(ADAPT_UNAVAILABLE,0).state==ADAPT_UNAVAILABLE);
    assert(adaptive_resolve(ADAPT_UNAVAILABLE,4).state==ADAPT_EXTERNAL);
    assert(adaptive_resolve(ADAPT_LOCAL,4).request==0);
    assert(adaptive_resolve(ADAPT_FAILED,4).state==ADAPT_FAILED);
    assert(adaptive_resolve(ADAPT_SESSION,4).state==ADAPT_SESSION);
    assert(adaptive_resolve((enum adaptive_state)-1,4).state==ADAPT_UNKNOWN);
    assert(!adaptive_number(NULL));
    assert(!adaptive_number(""));
    assert(!adaptive_number("+"));
    assert(!adaptive_number("1+2"));
    assert(!adaptive_number("12;3"));
    assert(!adaptive_number(" 123"));
    assert(adaptive_number("+123"));
    assert(adaptive_number("12345678901234567890"));
    assert(!adaptive_number("123456789012345678901"));
    assert(adaptive_text(NULL)==ADAPT_NEED_TEXT);
    assert(adaptive_text("")==ADAPT_NEED_TEXT);
    assert(adaptive_text(" \t\r\n")==ADAPT_NEED_TEXT);
    assert(adaptive_text("тест")==ADAPT_IDLE);
    assert(adaptive_text("\xf0\x9f\x8c\x8d")==ADAPT_IDLE);
    assert(adaptive_text("\xc0\xaf")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\xed\xa0\x80")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\xf4\x90\x80\x80")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\xe2\x82")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\x80")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\x01")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\x7f")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\xe0\x80\xaf")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\xf0\x80\x80\xaf")==ADAPT_BAD_TEXT);
    assert(adaptive_text("\xf5\x80\x80\x80")==ADAPT_BAD_TEXT);
    char text[162];memset(text,'a',160);text[160]=0;
    assert(adaptive_text(text)==ADAPT_IDLE);
    text[160]='a';text[161]=0;assert(adaptive_text(text)==ADAPT_BAD_TEXT);
    assert(service_info((enum adaptive_service)-1).state==ADAPT_UNKNOWN);
    assert(service_info(ADAPT_CALL).state==ADAPT_UNAVAILABLE);
    assert(service_info(ADAPT_SMS).state==ADAPT_UNAVAILABLE);
    assert(service_info(ADAPT_WIFI).state==ADAPT_UNAVAILABLE);
    assert(service_info(ADAPT_BLUETOOTH).state==ADAPT_UNAVAILABLE);
    assert(service_info(ADAPT_SAVE).state==ADAPT_SESSION);
    assert(service_info(ADAPT_INPUT).state==ADAPT_UNAVAILABLE);
    pointer_active=true;assert(service_info(ADAPT_INPUT).state==ADAPT_LOCAL);
    pointer_active=false;keyboard_active=true;assert(service_info(ADAPT_INPUT).state==ADAPT_LOCAL);
    volume=1;assert(service_info(ADAPT_SAVE).state==ADAPT_LOCAL);
    volume=-1;assert(service_info(ADAPT_SAVE).state==ADAPT_FAILED);
    assert(adaptive_intent(ADAPT_CALL,service_info(ADAPT_CALL),"+",0)==ADAPT_NEED_NUMBER);
    assert(adaptive_intent(ADAPT_SMS,service_info(ADAPT_SMS),"123","  ")==ADAPT_NEED_TEXT);
    assert(adaptive_intent(ADAPT_CALL,service_info(ADAPT_CALL),"123",0)==ADAPT_NO_SERVICE);
    android=true;
    assert(service_info(ADAPT_SAVE).state==ADAPT_UNKNOWN);
    assert(service_info(ADAPT_INPUT).state==ADAPT_UNKNOWN);
    assert(service_info(ADAPT_CALL).state==ADAPT_EXTERNAL);
    assert(service_info(ADAPT_SMS).state==ADAPT_EXTERNAL);
    assert(service_info(ADAPT_WIFI).state==ADAPT_EXTERNAL);
    assert(adaptive_intent(ADAPT_CALL,service_info(ADAPT_CALL),"123",0)==ADAPT_REQUESTED);
    assert(adaptive_intent(ADAPT_SMS,service_info(ADAPT_SMS),"123","тест")==ADAPT_REQUESTED);
    assert(adaptive_intent(ADAPT_SMS,service_info(ADAPT_SMS),"123","\xc0\xaf")==ADAPT_BAD_TEXT);
    assert(adaptive_intent(ADAPT_BROWSER,service_info(ADAPT_BROWSER),0,0)==ADAPT_REQUESTED);
    assert(adaptive_intent(ADAPT_CALL,(struct adaptive_status){ADAPT_EXTERNAL,5},"123",0)==ADAPT_NO_SERVICE);
    assert(adaptive_intent(ADAPT_CALL,(struct adaptive_status){ADAPT_LOCAL,0},"123",0)==ADAPT_NO_SERVICE);
    assert(adaptive_intent(ADAPT_CALL,(struct adaptive_status){ADAPT_FAILED,4},"123",0)==ADAPT_SERVICE_FAILED);
    assert(adaptive_intent(ADAPT_WIFI,service_info(ADAPT_WIFI),"123",0)==ADAPT_NO_SERVICE);
    for(unsigned i=0;i<ADAPT_COUNT;i++){
        assert(service_name((enum adaptive_service)i));
        assert(service_state_name(service_info((enum adaptive_service)i).state));
        assert(service_detail((enum adaptive_service)i));
    }
    assert(service_state_name((enum adaptive_state)-1));
    puts("PASS: adaptive resolver, actual adapter mapping, bounded input/UTF-8, no phantom native executor, external request != success");
}
