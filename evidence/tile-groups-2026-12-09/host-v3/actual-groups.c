
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
enum {DIAGNOSTICS=2,DIAL=5,WATCH=6,SMS=13,CALENDAR=12};
static unsigned view,pane;
static bool portrait=true,editing;
static char dial[22], draft[161], note[65];
static unsigned digits, letters, note_bytes, ringing;
static bool no_service, typing_note;
#include "text_entry.h"
#include "organizer_state.h"
#include "tile_groups.h"
static struct {
    struct tg_store store;
    unsigned selected,open;
    bool renaming,deleting;
    char name[TG_NAME_BYTES+1];
} tile_groups;
static inline void panel_back(void)
{
    if(pane==1&&tile_groups.open)tile_groups.open=0;
    else{pane=0;tile_groups.open=0;}
}
static struct ou_state organizer;
static struct te_editor editor = {.layout = TI_JCUKEN};
static void tg_cancel_name(void)
{
    if(editor.token&&editor.field.id==TE_GROUP_NAME)te_blur(&editor);
    tile_groups.renaming=false;ti_wipe(tile_groups.name,sizeof tile_groups.name);
}
static void entry_counts(void)
{
    if (!editor.token) return;
    unsigned n = editor.field.length;
    if (editor.field.id == TE_NUMBER) digits = n;
    else if (editor.field.id == TE_MESSAGE) letters = n;
    else if (editor.field.id == TE_NOTE) note_bytes = n;
}
static void entry_sync(void)
{
    if(pane!=1)tile_groups.open=0;
    bool org_view = organizer.active && (view == WATCH || view == CALENDAR);
    unsigned id = !portrait || pane || editing || ringing ? 0 :
        view == DIAGNOSTICS && tile_groups.renaming ? TE_GROUP_NAME :
        org_view ? (organizer.composing ? organizer.field : 0) :
        view == DIAL ? TE_NUMBER : view == SMS ? TE_MESSAGE :
        view == CALENDAR && typing_note ? TE_NOTE : 0;
    entry_counts();
    if (!id) te_blur(&editor);
    else if(id==TE_GROUP_NAME){
        size_t n=0;while(n<sizeof tile_groups.name&&tile_groups.name[n])++n;
        te_focus(&editor,id,tile_groups.name,sizeof tile_groups.name,n);
    }
    else if (id == TE_ORG_TITLE || id == TE_ORG_BODY) {
        char *data = id == TE_ORG_TITLE ? organizer.draft.title : organizer.draft.body;
        size_t cap = id == TE_ORG_TITLE ? sizeof organizer.draft.title : sizeof organizer.draft.body;
        size_t n = 0;
        while (n < cap && data[n]) ++n;
        te_focus(&editor,id,data,cap,n);
    } else te_focus(&editor,id,id==TE_NUMBER?dial:id==TE_MESSAGE?draft:note,
        id==TE_NUMBER?21:id==TE_MESSAGE?sizeof draft:sizeof note,
        id==TE_NUMBER?digits:id==TE_MESSAGE?letters:note_bytes);
}
static bool entry_insert(const char *s,unsigned n)
{
    entry_sync();
    bool changed=te_insert(&editor,s,n);entry_counts();return changed;
}
static void entry_delete(void)
{
    entry_sync();ti_delete(&editor.field,editor.token,false);entry_counts();
}
static void entry_forget(unsigned id)
{
    te_blur(&editor);
    if(id==DIAGNOSTICS)tg_cancel_name();
    if(id==DIAL||id==SMS){ti_wipe(dial,sizeof dial);digits=0;}
    if(id==SMS){ti_wipe(draft,sizeof draft);letters=0;}
    if(id==CALENDAR){ti_wipe(note,sizeof note);note_bytes=0;typing_note=false;}
    if(id==WATCH||id==CALENDAR)ou_close(&organizer);
}
static unsigned decode(const char **value)
{
    unsigned c=(uint8_t)*(*value)++,extra,minimum;
    if(c<128)return c;
    if(c>=0xc2&&c<=0xdf){extra=1;minimum=0x80;c&=31;}
    else if(c>=0xe0&&c<=0xef){extra=2;minimum=0x800;c&=15;}
    else if(c>=0xf0&&c<=0xf4){extra=3;minimum=0x10000;c&=7;}
    else return '?';
    const char *p=*value;
    for(unsigned i=0;i<extra;i++){
        unsigned next=(uint8_t)*p;
        if((next&192)!=128)return '?';
        c=(c<<6)|(next&63);p++;
    }
    *value=p;
    return c<minimum||c>0x10ffff||(c>=0xd800&&c<=0xdfff)?'?':c;
}


struct box {unsigned x,y,w,h;};
struct glyph {unsigned advance;};
static struct glyph glyph={8};
static const struct glyph *glyph_for(unsigned c,unsigned s){(void)c;(void)s;return &glyph;}
enum { INK=1,BACKGROUND=2,FOCUS=3 };
static void surface(struct box b,unsigned r,unsigned c){(void)r;(void)c;assert(b.x+b.w<=480&&b.y+b.h<=773);}
static void rectangle(struct box b,unsigned c){surface(b,0,c);}
static void text(unsigned x,unsigned y,const char *s,unsigned size,unsigned c){(void)size;(void)c;assert(x<480&&y<773);while(*s)decode(&s);}
static void centered(unsigned x,unsigned y,const char *s,unsigned size,unsigned c){text(x,y,s,size,c);}
static bool is_inside(struct box b,unsigned x,unsigned y){return x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h;}
static void action_button(unsigned x,unsigned y,unsigned w,const char *s,bool f){surface((struct box){x,y,w,48},0,f);centered(x+w/2,y+30,s,1,INK);}
static void entry_navigation(bool render,unsigned x,unsigned y,unsigned top,unsigned h,bool caps)
{
    const unsigned left[]={24,98,172,328},wide[]={68,68,caps?150:284,128};
    const char *const labels[]={"<",">","Выделить","Aa"};
    for(unsigned i=0;i<(caps?4u:3u);i++){
        struct box b={left[i],top,wide[i],h};
        if(render){surface(b,8,FOCUS);centered(b.x+b.w/2,b.y+h/2+6,labels[i],0,INK);}
        else if(is_inside(b,x,y)){
            if(i<2)ti_move(&editor.field,editor.token,i==1,false);
            else if(i==2)ti_select(&editor.field,editor.token,0,editor.field.length);
            else editor.upper=!editor.upper;
        }
    }
}
static const char *const alphabet[4][4]={
    {"йцукенгшщзх","фывапролджэ","ячсмитьбюъё",",.?!-:()"},
    {"ЙЦУКЕНГШЩЗХ","ФЫВАПРОЛДЖЭ","ЯЧСМИТЬБЮЪЁ",",.?!-:()"},
    {"1234567890","qwertyuiop","asdfghjkl","zxcvbnm@+"},
    {"!@#$%^&*()","QWERTYUIOP","ASDFGHJKL","ZXCVBNM@+"}
};
static void type_keys(bool render,unsigned x,unsigned y)
{
    entry_sync();
    unsigned set=editor.layout==TI_JCUKEN?(unsigned)editor.upper:2+(unsigned)editor.upper;
    for(unsigned r=0;r<4;r++){
        const char *p=alphabet[set][r];
        for(unsigned c=0;*p;c++){
            char key[5]={0};const char *start=p;decode(&p);
            unsigned len=p-start;for(unsigned j=0;j<len;j++)key[j]=start[j];
            struct box b={10+c*42,412+r*55,39,49};
            if(render){surface(b,8,FOCUS);centered(b.x+19,b.y+31,key,1,INK);}
            else if(is_inside(b,x,y)){entry_insert(key,len);return;}
        }
    }
    if(render){
        action_button(15,638,110,set==0?"АБВ":set==1?"EN":"абв",false);
        action_button(130,638,200,"Пробел",false);action_button(336,638,130,"Стереть",false);
        entry_navigation(true,0,0,326,48,true);
    } else if(y>=638&&y<686){
        if(x<128){
            if(set==0)editor.upper=true;
            else if(set==1){editor.layout=TI_QWERTY;editor.upper=false;}
            else {editor.layout=TI_JCUKEN;editor.upper=false;}
        } else if(x<332)entry_insert(" ",1);
        else entry_delete();
    } else entry_navigation(false,x,y,326,48,true);
}
static void entry_text(const char *s,unsigned x,unsigned top,unsigned size,bool wrap)
{
    const char *start=s;
    bool active=editor.token&&editor.field.data==s;
    size_t first=0,last=0;
    if(active){first=editor.field.anchor<editor.field.cursor?editor.field.anchor:editor.field.cursor;
        last=editor.field.anchor>editor.field.cursor?editor.field.anchor:editor.field.cursor;}
    for(;;){
        const char *p=s;unsigned code=*s?decode(&p):0;
        unsigned adv=code?glyph_for(code,size)->advance:0;
        if(wrap&&x+adv>456){top+=22;x=24;}
        bool cursor=active&&(size_t)(s-start)==editor.field.cursor;
        if(!code){if(cursor)rectangle((struct box){x,top-16,2,20},INK);break;}
        char key[5]={0};for(unsigned j=0;j<(unsigned)(p-s);j++)key[j]=s[j];
        bool selected=active&&(size_t)(s-start)>=first&&(size_t)(s-start)<last;
        if(selected)rectangle((struct box){x,top-16,adv,20},INK);
        text(x,top,key,size,selected?BACKGROUND:INK);
        if(cursor)rectangle((struct box){x,top-16,2,20},selected?BACKGROUND:INK);
        x+=adv;s=p;
    }
}
static void message_text(const char *s,unsigned top)
{
    entry_text(s,24,top,0,true);
}
static const char *const tile_names[]={"Пусто","Тема","Уведомления","Wi-Fi","Bluetooth","Звук","Устройство","Оформление","Править шторку"};

#include "tile_groups_ui.h"
static void click(unsigned x,unsigned y){tile_groups_settings(false,x,y);entry_sync();}
static void draw(void){entry_sync();tile_groups_settings(true,0,0);}
static void clear(void){assert(ti_select(&editor.field,editor.token,0,editor.field.length));entry_delete();}
static uint32_t seed=12345;
static unsigned rnd(void){seed=seed*1664525u+1013904223u;return seed;}
int main(void){
 assert(!no_service);message_text("",200);entry_text("",24,200,0,true);
 view=DIAGNOSTICS;draw();click(100,280);assert(tile_groups.store.groups[0].active);
 click(100,430);click(330,430);assert(tg_owner(&tile_groups.store,1)==1&&tg_owner(&tile_groups.store,2)==1);
 click(330,210);click(100,280);click(100,430);assert(tg_owner(&tile_groups.store,1)==2);
 click(100,210);click(330,280);assert(editor.field.id==TE_GROUP_NAME);clear();
 assert(entry_insert("й№🙂",9));draw();uint64_t stale=editor.token;
 pane=1;entry_sync();assert(!editor.token);panel_back();entry_sync();
 assert(editor.token!=stale&&!ti_insert(&editor.field,stale,"x",1));
 click(330,735);assert(!editor.token&&!strcmp(tile_groups.store.groups[0].name,"й№🙂"));
 click(330,280);clear();click(330,735);assert(tile_groups.renaming);
 assert(entry_insert("abcdefghijklm",13));click(330,735);assert(tile_groups.renaming);
 clear();for(unsigned i=0;i<12;i++)assert(entry_insert("я",2));assert(!entry_insert("я",2));
 click(330,735);assert(!tile_groups.renaming&&strlen(tile_groups.store.groups[0].name)==24);
 click(330,280);entry_forget(DIAGNOSTICS);assert(!editor.token&&!tile_groups.renaming);
 for(unsigned i=0;i<sizeof tile_groups.name;i++)assert(!tile_groups.name[i]);
 assert(tile_groups.store.groups[0].active);tile_groups.open=1;pane=0;entry_sync();assert(!tile_groups.open);
 click(100,280);assert(tile_groups.deleting);
 click(100,280);assert(!tile_groups.store.groups[0].active&&!tg_owner(&tile_groups.store,2));
 assert(tg_owner(&tile_groups.store,1)==2);
 struct tg_store s={0};unsigned char slots[6]={1,2,3,4,5,6},out[6],flat[6];
 assert(tg_create(&s,0,"a",1)&&tg_create(&s,1,"b",1));
 assert(!tg_create(&s,0,"c",1)&&!tg_assign(&s,0,1)&&!tg_assign(&s,9,1)&&!tg_assign(&s,1,3));
 assert(!tg_rename(&s,0," ",1)&&!tg_rename(&s,0,"\n",1)&&!tg_rename(&s,0,"\xc0\x80",2));
 for(unsigned config=0;config<6561;config++){
  unsigned v=config;for(unsigned a=1;a<=8;a++){assert(tg_assign(&s,a,v%3));v/=3;}
  for(unsigned open=0;open<=3;open++){
   tg_project(&s,slots,open,out);unsigned seen=0;
   for(unsigned i=0;i<6;i++){
    unsigned owner=s.owner[slots[i]],expect=0;
    if(open==1||open==2){if(owner==open)expect=slots[i];}
    else if(!owner)expect=slots[i];
    else if(!(seen&(1u<<owner))){expect=8+owner;seen|=1u<<owner;}
    assert(out[i]==expect);
   }
  }
 }
 for(unsigned n=0;n<100000;n++){
  unsigned a=rnd()%10,g=rnd()%4;tg_assign(&s,a,g);
  if(!(n%31)){unsigned group=rnd()%2;tg_dissolve(&s,group);tg_create(&s,group,"new",3);}
  unsigned i=rnd()%6,j=rnd()%6;unsigned char t=slots[i];slots[i]=slots[j];slots[j]=t;
  memcpy(flat,slots,6);tg_project(&s,slots,rnd()%4,out);assert(!memcmp(flat,slots,6));
  for(unsigned k=0;k<6;k++)assert(out[k]<=10);
 }
 tg_dissolve(&s,0);tg_dissolve(&s,1);tg_project(&s,slots,0,out);assert(!memcmp(out,slots,6));
 unsigned char invalid[6]={255,9,0,1,8,2};tg_project(&s,invalid,0,out);assert(!out[0]&&!out[1]);
 for(unsigned y=0;y<801;y+=17)for(unsigned x=0;x<481;x+=19){tile_groups_settings(false,x,y);draw();}
 puts("PASS tile groups actual UI/input: create/transfer/UTF-8 bounds/save/cancel/stale focus/Close/dissolve/render/hit bounds; 6561 memberships x4 projections; 100000 transitions; slots unchanged");
}
