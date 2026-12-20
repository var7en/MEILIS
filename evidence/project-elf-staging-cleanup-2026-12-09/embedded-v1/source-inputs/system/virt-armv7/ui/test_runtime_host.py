"""Sanitize actual runtime adapter, UTF-8 decoder/renderer and raw keyboard bodies."""
from pathlib import Path
import argparse
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=False)
ui = Path(__file__).resolve().parent
ramfb = (ui.parent / 'ramfb.c').read_text()
tools = (ui / 'tools.h').read_text()
kbd = (ui.parent / 'keyboard.c').read_text()
program = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "text_entry.h"
enum { DIAGNOSTICS=2, DIAL=5, WATCH=6, SMS=13, CALENDAR=12 };
static unsigned view,pane;
static bool portrait=true,editing;
static char dial[22]''' + tools.split('static char dial[22]', 1)[1].split('static enum adaptive_result', 1)[0] + r'''
''' + 'static unsigned decode' + ramfb.split('static unsigned decode', 1)[1].split('static const struct glyph *glyph_for', 1)[0] + r'''
struct box {unsigned x,y,w,h;};
struct glyph {unsigned advance;};
static const struct glyph glyph={8};
static const struct glyph *glyph_for(unsigned ch,unsigned size){(void)ch;(void)size;return &glyph;}
static unsigned glyphs,rectangles;
enum { INK=1, BACKGROUND=2, FOCUS=3 };
static void surface(struct box b,unsigned radius,unsigned color){(void)radius;assert(color==FOCUS&&b.x+b.w<=480&&b.y+b.h<=800);}
static void centered(unsigned x,unsigned y,const char *s,unsigned size,unsigned color){(void)s;(void)size;assert(x<480&&y<800&&color==INK);}
static bool is_inside(struct box b,unsigned x,unsigned y){return x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h;}
''' + 'static void entry_navigation' + tools.split('static void entry_navigation',1)[1].split('static const char *const alphabet',1)[0] + r'''
static void rectangle(struct box b,unsigned color){assert(b.x<480&&b.y<800&&b.w<=480&&b.h<=800);assert(color==INK||color==BACKGROUND);rectangles++;}
static void text(unsigned x,unsigned top,const char *key,unsigned size,unsigned color){(void)x;(void)top;(void)size;(void)color;const char *p=key;decode(&p);assert(!*p);glyphs++;}
''' + 'static void entry_text' + tools.split('static void entry_text',1)[1].split('static void message_text',1)[0] + r'''
enum { KEYBOARD_BATCH=32, QUEUE_SIZE=32, EV_SYN=0, EV_KEY=1 };
struct input_event {uint16_t type,code;uint32_t value;};
struct keyboard_event {uint16_t code;uint8_t value;bool failed;};
static struct input_event injected[QUEUE_SIZE];
static int pending,keyboard,failures;
static int events_poll(int *port,struct input_event *out){(void)port;memcpy(out,injected,sizeof injected);return pending;}
static void fail(int *port){(void)port;failures++;}
''' + 'unsigned keyboard_raw_poll' + kbd.split('unsigned keyboard_raw_poll',1)[1].split('unsigned keyboard_poll',1)[0] + r'''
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
'''
(args.out / 'actual-bodies.c').write_text(program)
for name, source in [('actual-bodies', args.out / 'actual-bodies.c'), ('text-entry', ui / 'test_text_entry.c')]:
    binary = args.out / name
    subprocess.run(['clang','-std=c11','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',
                    '-fno-omit-frame-pointer','-g','-I',str(ui),str(source),'-o',str(binary)], check=True)
    subprocess.run([str(binary.resolve())], check=True)
