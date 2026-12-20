
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "text_entry.h"
enum { DIAGNOSTICS=2, DIAL=5, WATCH=6, SMS=13, CALENDAR=12 };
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
static const struct glyph glyph={8};
static const struct glyph *glyph_for(unsigned ch,unsigned size){(void)ch;(void)size;return &glyph;}
static unsigned glyphs,rectangles;
enum { INK=1, BACKGROUND=2, FOCUS=3 };
static void surface(struct box b,unsigned radius,unsigned color){(void)radius;assert(color==FOCUS&&b.x+b.w<=480&&b.y+b.h<=800);}
static void centered(unsigned x,unsigned y,const char *s,unsigned size,unsigned color){(void)s;(void)size;assert(x<480&&y<800&&color==INK);}
static bool is_inside(struct box b,unsigned x,unsigned y){return x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h;}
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

static void rectangle(struct box b,unsigned color){assert(b.x<480&&b.y<800&&b.w<=480&&b.h<=800);assert(color==INK||color==BACKGROUND);rectangles++;}
static void text(unsigned x,unsigned top,const char *key,unsigned size,unsigned color){(void)x;(void)top;(void)size;(void)color;const char *p=key;decode(&p);assert(!*p);glyphs++;}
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

enum { KEYBOARD_BATCH=32, QUEUE_SIZE=32, EV_SYN=0, EV_KEY=1 };
struct input_event {uint16_t type,code;uint32_t value;};
struct keyboard_event {uint16_t code;uint8_t value;bool failed;};
static struct input_event injected[QUEUE_SIZE];
static int pending,keyboard,failures;
static int events_poll(int *port,struct input_event *out){(void)port;memcpy(out,injected,sizeof injected);return pending;}
static void fail(int *port){(void)port;failures++;}
unsigned keyboard_raw_poll(struct keyboard_event result[static KEYBOARD_BATCH])
{
    struct input_event events[QUEUE_SIZE];
    const int pending = events_poll(&keyboard, events);
    if (pending < 0) {
        result[0] = (struct keyboard_event){.failed = true};
        return 1;
    }
    unsigned count = 0;
    for (int i = 0; i < pending; ++i) {
        if (events[i].type == EV_SYN && events[i].code == 3) {
            fail(&keyboard);
            result[0] = (struct keyboard_event){.failed = true};
            return 1;
        }
        if (events[i].type != EV_KEY || events[i].value > 2)
            continue;
        result[count++] = (struct keyboard_event){events[i].code, events[i].value, false};
    }
    return count;
}


int main(void){
    assert(!no_service);
    view=DIAL;entry_sync();assert(editor.field.id==TE_NUMBER);
    assert(entry_insert("+12",3));assert(digits==3);
    uint64_t t=editor.token;
    entry_navigation(true,0,0,266,30,false);
    entry_navigation(false,60,280,266,30,false);assert(editor.field.cursor==2);
    entry_navigation(false,94,280,266,30,false);assert(editor.field.cursor==2);
    entry_navigation(false,130,280,266,30,false);assert(editor.field.cursor==3);
    entry_navigation(false,240,280,266,30,false);assert(editor.field.anchor==0&&editor.field.cursor==3);
    assert(ti_select(&editor.field,editor.token,3,3));
    pane=1;entry_sync();assert(!editor.token);pane=0;entry_sync();assert(editor.token!=t);
    assert(!ti_insert(&editor.field,t,"4",1));assert(digits==3);
    view=SMS;entry_sync();assert(entry_insert("й№🙂",9));assert(letters==9);
    entry_navigation(true,0,0,326,48,true);
    bool upper=editor.upper;entry_navigation(false,400,350,326,48,true);assert(editor.upper!=upper);
    entry_navigation(false,400,350,326,48,true);assert(editor.upper==upper);
    entry_navigation(false,60,350,326,48,true);assert(editor.field.cursor==5);
    entry_navigation(false,130,350,326,48,true);assert(editor.field.cursor==9);
    glyphs=rectangles=0;entry_text(draft,24,209,0,true);assert(glyphs==3&&rectangles==1);
    assert(ti_select(&editor.field,editor.token,2,5));
    glyphs=rectangles=0;entry_text(draft,24,209,0,true);assert(glyphs==3&&rectangles==2);
    entry_delete();assert(letters==6);assert(!strcmp(draft,"й🙂"));
    view=0;entry_sync();assert(!editor.token&&letters==6);
    view=SMS;entry_sync();assert(editor.field.length==6);
    ringing=1;entry_sync();assert(!editor.token);ringing=0;entry_sync();assert(editor.token);
    editing=true;entry_sync();assert(!editor.token);editing=false;
    portrait=false;entry_sync();assert(!editor.token);portrait=true;
    view=CALENDAR;typing_note=true;entry_sync();assert(entry_insert("Ё",2)&&note_bytes==2);
    entry_forget(CALENDAR);assert(!editor.token&&!typing_note&&!note_bytes);
    for(unsigned i=0;i<sizeof note;i++)assert(!note[i]);
    assert(letters==6&&digits==3);entry_forget(SMS);
    for(unsigned i=0;i<sizeof draft;i++)assert(!draft[i]);
    for(unsigned i=0;i<sizeof dial;i++)assert(!dial[i]);
    assert(!letters&&!digits);
    const char *sample="Aй№🙂",*p=sample;
    assert(decode(&p)=='A'&&p-sample==1);assert(decode(&p)==0x439&&p-sample==3);
    assert(decode(&p)==0x2116&&p-sample==6);assert(decode(&p)==0x1f642&&!*p);
    char invalid[][5]={{(char)0xe2,0},{(char)0xe2,(char)0x82,0},{(char)0xf0,(char)0x9f,(char)0x99,0},{(char)0xed,(char)0xa0,(char)0x80,0},{(char)0xf4,(char)0x90,(char)0x80,(char)0x80,0}};
    for(unsigned i=0;i<sizeof invalid/sizeof *invalid;i++){p=invalid[i];while(*p){const char *old=p;decode(&p);assert(p>old&&p<=invalid[i]+strlen(invalid[i]));}}
    struct keyboard_event out[KEYBOARD_BATCH];
    pending=32;for(unsigned i=0;i<32;i++)injected[i]=(struct input_event){EV_KEY,16,i%3};
    assert(keyboard_raw_poll(out)==32);for(unsigned i=0;i<32;i++)assert(out[i].code==16&&out[i].value==i%3&&!out[i].failed);
    injected[3].value=3;assert(keyboard_raw_poll(out)==31);
    injected[4]=(struct input_event){EV_SYN,3,0};assert(keyboard_raw_poll(out)==1&&out[0].failed&&failures==1);
    pending=-1;assert(keyboard_raw_poll(out)==1&&out[0].failed);
    pane=1;tile_groups.open=1;panel_back();assert(pane==1&&!tile_groups.open);panel_back();assert(!pane);
    puts("PASS actual runtime bodies: focus/view/pane/ring/desktop transitions, byte counters, wipe, UTF-8 decoding/render glyph count and selection, raw event bounds/releases/repeats/SYN_DROPPED/failure");
}
