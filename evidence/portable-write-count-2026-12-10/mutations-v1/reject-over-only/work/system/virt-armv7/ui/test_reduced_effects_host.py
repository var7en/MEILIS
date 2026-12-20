"""Sanitize actual reduced-effects rendering and settings/action bodies; no guest disk."""
import argparse
from pathlib import Path
import subprocess

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--reference-panels',type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
ui=Path(__file__).resolve().parent
panels=(ui/'panels.h').read_text();phone=(ui/'phone.h').read_text();settings=(ui/'settings.h').read_text();ramfb=(ui.parent/'ramfb.c').read_text()
render=panels.split('static struct box pane_rect',1)[0]
reference=(a.reference_panels.read_text() if a.reference_panels else panels.replace('    if(reduced_effects){rectangle(b,BACKGROUND);return;}\n','',1)).split('static struct box pane_rect',1)[0]
for old,new in [('scan','ref_scan'),('smooth','ref_smooth'),('corners','ref_corners'),('corner','ref_corner'),('glass','ref_glass')]:
    import re
    reference=re.sub(r'\b'+old+r'\b',new,reference)
program=r'''
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
struct box {unsigned x,y,w,h;};
static unsigned width=480,height=800;
static uint32_t frame[480*800+2],original[480*800],expected[480*800];
static uint32_t *pixels=frame+1;
static uint32_t BACKGROUND=0xffffff,INK=0;
static const uint32_t FOCUS=0x777777;
static unsigned char effects[4]={77,81,63,99},material=3,material_strength=89,ui_style;
'''
program+='static bool reduced_effects'+phone.split('static bool reduced_effects',1)[1].split(';',1)[0]+';\n'
program+='static void rectangle('+ramfb.split('static void rectangle(',1)[1].split('static void surface',1)[0]
program+=render+reference
program+=r'''
static unsigned pane,section,emitted,flips,page,removing,tile_edit;
static bool typing_note,recipient,no_service,resetting;
enum view {OVERVIEW,DIAGNOSTICS};static enum view view;
enum {ADAPT_IDLE,TG_SLOTS=6,TG_ACTIONS=8,CELLS=24};
static unsigned communication_result,browser_result;
static unsigned char system_tiles[6]={1,2,3,4,5,6},slots[24];
static char quick[5]="2700",members[2][6];
static struct {unsigned open,store;} tile_groups;
static void tg_project(const unsigned *s,const unsigned char *in,unsigned open,unsigned char *out){(void)s;(void)open;memcpy(out,in,6);}
static bool is_inside(struct box b,unsigned x,unsigned y){return x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h;}
static unsigned item(char c){return c>='A'?10+c-'A':c-'0';}
static unsigned slot_of(unsigned id){for(unsigned i=0;i<CELLS;i++)if(slots[i]==id)return i;return CELLS;}
static void remove_app(unsigned id){for(unsigned i=0;i<CELLS;i++)if(slots[i]==id)slots[i]=0;}
static struct box slot_box(unsigned i){return (struct box){i%4*120,64+i/4*112,120,112};}
static void emit_layout(void){emitted++;}
static void settings_reset(unsigned n){section=n;}
static void system_tile_action(unsigned id){(void)id;}
static void flip(void){flips++;}
static void text(unsigned x,unsigned y,const char *s,unsigned size,unsigned c){(void)size;(void)c;assert(x<480&&y<800&&s);}
static void number(unsigned x,unsigned y,unsigned v,unsigned size,unsigned c){(void)v;text(x,y,"",size,c);}
static void surface(struct box b,unsigned r,unsigned c){(void)r;rectangle(b,c);}
static void setting(unsigned top,const char *s){text(28,top+38,s,1,INK);}
static const char *const materials[]={"plain","matte","wet","fog"};
'''
program+='static struct box pane_rect'+panels.split('static struct box pane_rect',1)[1].split('static void tile_symbol',1)[0].split('static void chip',1)[0]
program+='static struct box system_tile_box'+panels.split('static struct box system_tile_box',1)[1].split('static void tile_symbol',1)[0]
program+='static struct box item_box'+panels.split('static struct box item_box',1)[1].split('static struct box system_tile_box',1)[0]
program+='static void panel_action'+panels.split('static void panel_action',1)[1]
program+='static void style_settings(bool render,unsigned x,unsigned y){\n'+settings.split('}else if(section==10){',1)[1].split('}else if(section==11){',1)[0]+'}\n'
program+=r'''
static void fill(void){for(unsigned i=0;i<480*800;i++)pixels[i]=original[i]=(i*7919u)^0x2b4c6d;frame[0]=0xdeadbeef;frame[480*800+1]=0xaabbccdd;}
static void check_opaque(struct box b,unsigned group){
 fill();memset(scan,0xa7,sizeof scan);memset(corners,0xc3,sizeof corners);
 glass(b,group);
 assert(frame[0]==0xdeadbeef&&frame[480*800+1]==0xaabbccdd);
 for(unsigned y=0;y<800;y++)for(unsigned x=0;x<480;x++)assert(pixels[y*480+x]==(is_inside(b,x,y)?BACKGROUND:original[y*480+x]));
 for(unsigned i=0;i<800;i++)assert(scan[i]==0xa7a7a7a7);
 for(unsigned i=0;i<4;i++)for(unsigned j=0;j<24*24;j++)assert(corners[i][j]==0xc3c3c3c3);
}
int main(void){
 assert(!reduced_effects);
 unsigned char saved[4];memcpy(saved,effects,4);
 /* Both entry points toggle without serial/volume writes or resetting config. */
 for(unsigned n=0;n<100000;n++){
  unsigned e=emitted;bool old=reduced_effects;pane=2;
  if(n<50000)style_settings(false,240,650);else panel_action(330,330,330,330);
  assert(reduced_effects!=old&&emitted==e&&pane==2);
  assert(!memcmp(effects,saved,4)&&material==3&&material_strength==89);
 }
 reduced_effects=false;
 unsigned xy[][2]={{27,650},{452,650},{240,629},{240,694},{0,700}};
 for(unsigned i=0;i<sizeof xy/sizeof *xy;i++){style_settings(false,xy[i][0],xy[i][1]);assert(!reduced_effects);}
 style_settings(true,0,0);assert(!reduced_effects);
 pane=2;unsigned e=emitted;panel_action(100,330,100,330);assert(flips==1&&emitted==e+1&&!reduced_effects);
 pane=3;members[0][0]=0;panel_action(330,330,330,330);assert(!reduced_effects);
 /* Real panel geometries and a small panel across all supported materials/strengths. */
 reduced_effects=true;
 for(unsigned theme=0;theme<2;theme++){
  BACKGROUND=theme?0x101010:0xfafafa;INK=theme?0xfafafa:0x101010;
  for(material=0;material<4;material++)for(unsigned g=0;g<=2;g+=2){
   for(unsigned strength=0;strength<=100;strength+=25){
    material_strength=strength;check_opaque((struct box){16,12,448,744},g);
    check_opaque((struct box){16,210,448,548},g);check_opaque((struct box){16,210,448,380},g);
   }
   for(unsigned strength=0;strength<=100;strength++){
    material_strength=strength;memset(scan,0xa7,sizeof scan);glass((struct box){32,32,64,64},g);
    for(unsigned i=0;i<800;i++)assert(scan[i]==0xa7a7a7a7);
    assert(!memcmp(effects,saved,4)&&material_strength==strength);
   }
  }
 }
 /* Off must reproduce pre-override output, including all material branches. */
 reduced_effects=false;
 for(material=0;material<4;material++)for(unsigned g=0;g<=2;g+=2){
  material_strength=67;fill();ref_glass((struct box){16,210,100,100},g);memcpy(expected,pixels,sizeof expected);
  fill();glass((struct box){16,210,100,100},g);assert(!memcmp(expected,pixels,sizeof expected));
 }
 puts("PASS actual rendering/settings/panel actions: 100000 toggles; no emit/config loss; opaque panel framebuffer+scratch guards; all materials/strengths; pre-override output restored");
}
'''
s=a.out/'actual-effects.c';s.write_text(program)
b=(a.out/'actual-effects').resolve()
subprocess.run(['clang','-std=c11','-Wall','-Wextra','-Werror','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer',str(s),'-o',str(b)],check=True)
subprocess.run([str(b)],check=True)
