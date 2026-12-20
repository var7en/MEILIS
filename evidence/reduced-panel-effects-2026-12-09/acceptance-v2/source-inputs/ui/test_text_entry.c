#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "text_entry.h"

static void key(struct te_editor *e, unsigned code)
{
    te_event(e,code,1);te_event(e,code,0);
}
static void clear(struct te_editor *e)
{
    assert(ti_select(&e->field,e->token,0,e->field.length));
    assert(te_insert(e,"",0));
}
int main(void)
{
    char a[161]={0},b[65]={0},number[22]={0};
    struct te_editor e={.layout=TI_QWERTY};
    assert(te_focus(&e,TE_MESSAGE,a,sizeof a,0));
    key(&e,16);assert(!strcmp(a,"q"));
    assert(!te_event(&e,16,2));assert(!strcmp(a,"q"));
    te_event(&e,16,1);te_event(&e,16,2);assert(!strcmp(a,"qqq"));
    assert(!te_event(&e,16,1));assert(!strcmp(a,"qqq"));
    uint64_t token=e.token;
    assert(te_focus(&e,TE_NOTE,b,sizeof b,0));assert(e.token!=token);
    assert(!te_event(&e,16,2));assert(!b[0]);
    assert(!ti_insert(&e.field,token,"x",1));
    te_event(&e,16,0);key(&e,16);assert(!strcmp(b,"q"));
    clear(&e);te_event(&e,42,1);te_event(&e,54,1);te_event(&e,42,0);
    key(&e,16);assert(!strcmp(b,"Q"));te_event(&e,54,0);
    key(&e,58);key(&e,16);assert(!strcmp(b,"QQ"));
    te_event(&e,42,1);key(&e,16);key(&e,2);te_event(&e,42,0);
    assert(!strcmp(b,"QQq!"));key(&e,58);
    clear(&e);te_event(&e,29,1);key(&e,57);te_event(&e,29,0);
    assert(e.layout==TI_JCUKEN&&!e.upper);
    key(&e,16);key(&e,41);assert(!strcmp(b,"йё"));
    key(&e,105);key(&e,14);assert(!strcmp(b,"ё"));
    te_event(&e,42,1);key(&e,106);te_event(&e,42,0);
    assert(e.field.anchor==0&&e.field.cursor==2);
    key(&e,30);assert(!strcmp(b,"ф"));
    te_event(&e,29,1);key(&e,30);te_event(&e,29,0);
    assert(e.field.anchor==0&&e.field.cursor==2);
    key(&e,111);assert(!b[0]);
    key(&e,28);key(&e,15);assert(!b[0]);
    te_event(&e,56,1);key(&e,16);te_event(&e,56,0);assert(!b[0]);
    te_event(&e,125,1);key(&e,16);te_event(&e,125,0);assert(!b[0]);
    assert(te_insert(&e,"🙂",4));key(&e,14);assert(!b[0]);
    assert(te_insert(&e,"0123456789012345678901234567890123456789012345678901234567890123",64));
    assert(!te_insert(&e,"Я",2));assert(e.field.length==64);
    assert(ti_select(&e.field,e.token,0,2));assert(te_insert(&e,"Я",2));assert(e.field.length==64);
    assert(te_focus(&e,TE_NUMBER,number,21,0));
    assert(te_insert(&e,"+",1));assert(!te_insert(&e,"+",1));assert(!te_insert(&e,"a",1));
    assert(te_insert(&e,"1234567890123456789",19));assert(e.field.length==20);
    assert(!te_insert(&e,"0",1));assert(!te_insert(&e,"x",(size_t)-1));
    assert(ti_select(&e.field,e.token,0,0));assert(!te_insert(&e,"0",1));
    assert(ti_select(&e.field,e.token,1,2));assert(!te_insert(&e,"+",1));
    assert(!strcmp(number,"+1234567890123456789"));
    assert(ti_select(&e.field,e.token,0,20));assert(te_insert(&e,"7",1));
    te_blur(&e);assert(!strcmp(number,"7"));
    te_event(&e,30,1);assert(te_focus(&e,TE_MESSAGE,a,sizeof a,strlen(a)));
    assert(!te_event(&e,30,2));te_event(&e,30,0);
    clear(&e);e.layout=TI_QWERTY;
    te_event(&e,29,1);te_event(&e,97,1);te_event(&e,29,0);
    key(&e,57);assert(e.layout==TI_JCUKEN);te_event(&e,97,0);
    key(&e,16);assert(!strcmp(a,"й"));
    te_event(&e,29,1);te_event(&e,97,1);te_event(&e,29,0);
    key(&e,30);assert(e.field.anchor==0&&e.field.cursor==2);te_event(&e,97,0);
    key(&e,14);assert(!a[0]);
    for(unsigned i=0;i<8;i++){
        const unsigned modifiers[]={29,42,54,56,97,100,125,126};
        unsigned mod=modifiers[i];
        te_event(&e,mod,1);te_blur(&e);
        assert(te_focus(&e,TE_MESSAGE,a,sizeof a,0));
        key(&e,16);assert(!a[0]);
        te_event(&e,mod,0);key(&e,16);assert(!strcmp(a,"й"));clear(&e);
        te_blur(&e);te_event(&e,mod,1);
        assert(te_focus(&e,TE_MESSAGE,a,sizeof a,0));
        key(&e,16);assert(!a[0]);te_event(&e,mod,0);
    }
    te_blur(&e);key(&e,58);key(&e,28);key(&e,16);
    assert(!a[0]&&!e.upper);assert(te_focus(&e,TE_MESSAGE,a,sizeof a,0));
    unsigned seed=20261208;
    for(unsigned i=0;i<200000;i++){
        seed=seed*1664525u+1013904223u;
        unsigned code=(seed>>16)%140,value=(seed>>8)%4;
        te_event(&e,code,value);
        if(i%37==0) {te_blur(&e);assert(te_focus(&e,TE_MESSAGE,a,sizeof a,strlen(a)));}
        assert(ti_active(&e.field,e.token));assert(strlen(a)==e.field.length);
        assert(e.field.length<sizeof a);
    }
    te_blur(&e);ti_wipe(a,sizeof a);ti_wipe(b,sizeof b);ti_wipe(number,sizeof number);
    for(unsigned i=0;i<sizeof a;i++)assert(!a[i]);
    puts("PASS text entry: ownership/focus, release/repeat, both shifts, caps, EN/RU, selection, limits, validation, stale tokens, UTF-8; 200000 transitions");
}
