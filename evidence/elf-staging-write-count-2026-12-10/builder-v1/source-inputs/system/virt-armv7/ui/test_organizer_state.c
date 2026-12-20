#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "organizer_state.h"

static struct org_content content(enum org_kind kind,const char *title)
{
    return (struct org_content){kind,title,"",strlen(title),0,false,false,
        kind==ORG_EVENT||kind==ORG_ALARM,kind==ORG_EVENT||kind==ORG_ALARM?1800000000:0};
}
static void title(struct ou_state *s,const char *value)
{
    assert(strlen(value)<sizeof s->draft.title);
    memcpy(s->draft.title,value,strlen(value)+1);
}
static void zero(const void *data,size_t n)
{
    const unsigned char *p=data;while(n--)assert(!*p++);
}
int main(void)
{
    struct ou_state s={0};
    assert(!ou_begin(&s,0,0));
    for(unsigned kind=0;kind<ORG_KINDS;++kind){
        ou_open(&s,(enum org_kind)kind);assert(s.active&&!s.composing&&!s.page);
        unsigned limit=kind<2?16:8;
        for(unsigned i=0;i<limit;++i){
            assert(ou_begin(&s,0,1800000039));
            assert(s.draft.has_due==(kind>=2));assert(!s.draft.enabled);
            if(kind>=2)assert(s.draft.due_utc==1800000000);
            title(&s,"й№🙂");
            unsigned existing=0;for(unsigned j=0;j<ORG_ITEMS;++j)existing+=s.store.items[j].id!=0;
            enum org_result expected=existing<ORG_ITEMS?ORG_OK:ORG_FULL;
            assert(ou_save(&s)==expected);
            if(expected==ORG_FULL){assert(s.composing);ou_cancel(&s);break;}
        }
        if(kind==1){assert(ou_count(&s)==16);ou_close(&s);ou_open(&s,ORG_EVENT);}
    }
    ou_close(&s);zero(&s,sizeof s);
    ou_open(&s,ORG_TASK);
    assert(ou_begin(&s,0,0));assert(ou_save(&s)==ORG_INVALID&&s.composing);
    title(&s," ");assert(ou_save(&s)==ORG_INVALID);
    title(&s,"Task");s.draft.completed=true;assert(ou_save(&s)==ORG_OK);
    const struct org_item *item=ou_row(&s,0);assert(item&&item->completed);uint64_t id=item->id;
    assert(!ou_begin(&s,UINT64_MAX,0));assert(!ou_row(&s,OU_PAGE));
    assert(ou_begin(&s,id,0));title(&s,"Draft");ou_cancel(&s);zero(&s.draft,sizeof s.draft);
    assert(!strcmp(org_find(&s.store,id)->title,"Task"));
    assert(ou_begin(&s,id,0));struct org_content c=content(ORG_TASK,"Concurrent");
    assert(org_save(&s.store,id,s.draft.revision,&c).result==ORG_OK);
    assert(ou_save(&s)==ORG_CONFLICT&&s.composing);
    s.deleting=true;assert(ou_delete(&s)==ORG_CONFLICT&&org_find(&s.store,id));
    ou_cancel(&s);assert(ou_begin(&s,id,0));assert(ou_delete(&s)==ORG_INVALID);
    s.deleting=true;assert(ou_delete(&s)==ORG_OK&&!org_find(&s.store,id));
    zero(&s.store.items[0],sizeof s.store.items[0]);zero(&s.draft,sizeof s.draft);
    ou_open(&s,ORG_ALARM);assert(ou_begin(&s,0,0));ou_shift(&s,-60);assert(!s.draft.due_utc);
    ou_shift(&s,60);assert(s.draft.due_utc==60);ou_shift(&s,-60);assert(!s.draft.due_utc);
    s.draft.due_utc=ORG_END_UTC-60;ou_shift(&s,60);assert(s.draft.due_utc==ORG_END_UTC-60);
    ou_shift(&s,-86400);assert(s.draft.due_utc==ORG_END_UTC-86460);
    title(&s,"Signal");assert(ou_save(&s)==ORG_OK);
    assert(org_due(&s.store,ORG_END_UTC-1,NULL,0)==0);
    ou_open(&s,ORG_NOTE);assert(!ou_begin(&s,ou_row(&s,0)?ou_row(&s,0)->id:UINT64_MAX,0));
    for(unsigned i=0;i<16;++i){assert(ou_begin(&s,0,0));title(&s,"Note");assert(ou_save(&s)==ORG_OK);}
    s.page=3;assert(ou_row(&s,0)&&!ou_row(&s,1));id=ou_row(&s,0)->id;
    assert(ou_begin(&s,id,0));s.deleting=true;assert(ou_delete(&s)==ORG_OK&&s.page==2);
    uint32_t random=1;
    for(unsigned i=0;i<100000;++i){
        random=random*1664525u+1013904223u;
        switch(random%8){
            case 0:ou_open(&s,(enum org_kind)((random>>8)%ORG_KINDS));break;
            case 1:ou_begin(&s,0,random);break;
            case 2:if(s.composing){title(&s,"Тест");ou_save(&s);}break;
            case 3:ou_cancel(&s);break;
            case 4:{const struct org_item *row=ou_row(&s,(random>>16)%OU_PAGE);if(row)ou_begin(&s,row->id,random);break;}
            case 5:s.deleting=true;ou_delete(&s);break;
            case 6:ou_shift(&s,random&256?60:-60);break;
            case 7:if(i%257==0)ou_close(&s);break;
        }
        assert(s.page*OU_PAGE<=16);
        for(unsigned j=0;j<ORG_ITEMS;++j)if(s.store.items[j].id){
            const struct org_item *it=&s.store.items[j];
            struct org_content checked={it->kind,it->title,it->body,strlen(it->title),strlen(it->body),it->completed,it->enabled,it->has_due,it->due_utc};
            assert(org_content_valid(&checked)&&!it->enabled);
            for(unsigned k=j+1;k<ORG_ITEMS;++k)assert(s.store.items[k].id!=it->id);
        }
    }
    ou_close(&s);zero(&s,sizeof s);
    puts("PASS organizer controller: shared store/quotas/pages/CRUD/conflicts/cancel/full wipe/UTC limits/no delivery; 100000 transitions");
}
