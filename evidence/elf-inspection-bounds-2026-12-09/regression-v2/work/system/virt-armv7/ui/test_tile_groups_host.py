"""Sanitize actual tile-group UI/input bodies and bounded projection model."""
import argparse
from pathlib import Path
import subprocess

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=False)
ui=Path(__file__).resolve().parent
tools=(ui/'tools.h').read_text()
ramfb=(ui.parent/'ramfb.c').read_text()
settings=(ui/'settings.h').read_text()
program=r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
enum {DIAGNOSTICS=2,DIAL=5,WATCH=6,SMS=13,CALENDAR=12};
static unsigned view,pane;
static bool portrait=true,editing;
'''
program+='static char dial[22]'+tools.split('static char dial[22]',1)[1].split('static enum adaptive_result',1)[0]
program+='static unsigned decode'+ramfb.split('static unsigned decode',1)[1].split('static const struct glyph *glyph_for',1)[0]
program+=r'''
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
'''
program+='static void entry_navigation'+tools.split('static void entry_navigation',1)[1].split('static void composer',1)[0]
program+='static const char *const tile_names[]'+settings.split('static const char *const tile_names[]',1)[1].split(';',1)[0]+';\n'
program+=r'''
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
'''
source=args.out/'actual-groups.c'
source.write_text(program)
binary=(args.out/'actual-groups').resolve()
subprocess.run(['clang','-std=c11','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-omit-frame-pointer','-g','-I',str(ui),str(source),'-o',str(binary)],check=True)
subprocess.run([str(binary)],check=True)
