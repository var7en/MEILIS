#ifndef MEILIS_UI_ADAPTIVE_H
#define MEILIS_UI_ADAPTIVE_H

#include <stdbool.h>
#include <stdint.h>

/* Private in-image policy, not a public ABI or a grant of device authority. */
enum adaptive_state {
    ADAPT_UNKNOWN, ADAPT_UNAVAILABLE, ADAPT_LOCAL, ADAPT_SESSION,
    ADAPT_EXTERNAL, ADAPT_FAILED
};
enum adaptive_service {
    ADAPT_CALL, ADAPT_SMS, ADAPT_BROWSER, ADAPT_WIFI, ADAPT_BLUETOOTH,
    ADAPT_SOUND, ADAPT_SAVE, ADAPT_INPUT, ADAPT_CALC, ADAPT_CLOCK, ADAPT_COUNT
};
struct adaptive_status { enum adaptive_state state; unsigned request; };
enum adaptive_result {
    ADAPT_IDLE, ADAPT_NEED_NUMBER, ADAPT_NEED_TEXT, ADAPT_BAD_TEXT,
    ADAPT_NO_SERVICE, ADAPT_SERVICE_FAILED, ADAPT_REQUESTED
};

static inline struct adaptive_status adaptive_resolve(enum adaptive_state local,unsigned bridge)
{
    if(local==ADAPT_LOCAL||local==ADAPT_SESSION||local==ADAPT_FAILED)
        return (struct adaptive_status){local,0};
    if(local!=ADAPT_UNKNOWN&&local!=ADAPT_UNAVAILABLE)
        return (struct adaptive_status){ADAPT_UNKNOWN,0};
    if(bridge)return (struct adaptive_status){ADAPT_EXTERNAL,bridge};
    return (struct adaptive_status){local,0};
}

static inline bool adaptive_number(const char *number)
{
    bool digit=false;
    if(!number)return false;
    for(unsigned i=0;i<=20;i++){
        unsigned char c=number[i];
        if(!c)return digit;
        if(i==20)return false;
        if(c>='0'&&c<='9')digit=true;
        else if(c!='+'||i)return false;
    }
    return false;
}

/* The composer stores at most 160 UTF-8 bytes, not 160 Unicode characters. */
static inline enum adaptive_result adaptive_text(const char *text)
{
    if(!text)return ADAPT_NEED_TEXT;
    bool visible=false;
    unsigned remaining=0,minimum=0;
    uint32_t code=0;
    for(unsigned i=0;i<=160;i++){
        unsigned char c=text[i];
        if(!c)return remaining?ADAPT_BAD_TEXT:visible?ADAPT_IDLE:ADAPT_NEED_TEXT;
        if(i==160)return ADAPT_BAD_TEXT;
        if(remaining){
            if((c&192)!=128)return ADAPT_BAD_TEXT;
            code=(code<<6)|(c&63);
            if(!--remaining&&(code<minimum||code>0x10ffff||(code>=0xd800&&code<=0xdfff)))return ADAPT_BAD_TEXT;
        }else if(c<128){
            if((c<32&&c!='\n'&&c!='\r'&&c!='\t')||c==127)return ADAPT_BAD_TEXT;
            if(c>32)visible=true;
        }else {
            visible=true;
            if(c>=0xc2&&c<=0xdf){remaining=1;minimum=0x80;code=c&31;}
            else if(c>=0xe0&&c<=0xef){remaining=2;minimum=0x800;code=c&15;}
            else if(c>=0xf0&&c<=0xf4){remaining=3;minimum=0x10000;code=c&7;}
            else return ADAPT_BAD_TEXT;
        }
    }
    return ADAPT_BAD_TEXT;
}

static inline enum adaptive_result adaptive_intent(enum adaptive_service service,
    struct adaptive_status status,const char *number,const char *text)
{
    if(service!=ADAPT_CALL&&service!=ADAPT_SMS&&service!=ADAPT_BROWSER)return ADAPT_NO_SERVICE;
    if(service!=ADAPT_BROWSER&&!adaptive_number(number))return ADAPT_NEED_NUMBER;
    if(service==ADAPT_SMS){
        enum adaptive_result result=adaptive_text(text);
        if(result!=ADAPT_IDLE)return result;
    }
    if(status.state==ADAPT_FAILED)return ADAPT_SERVICE_FAILED;
    if(status.state==ADAPT_EXTERNAL&&status.request==(service==ADAPT_CALL?4u:service==ADAPT_SMS?5u:1u))
        return ADAPT_REQUESTED;
    /* No native call, SMS or browser executor is registered in this slice. */
    return ADAPT_NO_SERVICE;
}

#endif
