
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
static bool reduced_effects;
static void rectangle(struct box box, uint32_t color)
{
    if (box.x >= width || box.y >= height || box.w > width - box.x || box.h > height - box.y)
        return;
    for (unsigned y = box.y; y < box.y + box.h; ++y) {
        uint32_t *row = pixels + y * width + box.x;
        for (unsigned x = 0; x < box.w; ++x)
            row[x] = color;
    }
}

static uint32_t mix(uint32_t back, uint32_t front, unsigned alpha)
{
    uint32_t result = 0;
    for (unsigned shift = 0; shift < 24; shift += 8) {
        const unsigned a = (back >> shift) & 255, b = (front >> shift) & 255;
        result |= ((a * (16 - alpha) + b * alpha + 8) >> 4) << shift;
    }
    return result;
}

/* Bounded separable box blur in the portrait framebuffer, one scanline of scratch. */
static uint32_t scan[800];
static void smooth(uint32_t *base,unsigned stride,int n,int r)
{
    unsigned sum[3]={0};
    for (int i=0;i<n;i++) scan[i]=base[i*stride];
    for (int i=-r;i<=r;i++)
        for (int c=0;c<3;c++) sum[c]+=(scan[i<0?0:i]>>(8*c))&255;
    for (int i=0;i<n;i++) {
        uint32_t old=scan[i<r?0:i-r], next=scan[i+r+1<n?i+r+1:n-1], color=0;
        for (int c=0;c<3;c++) {
            unsigned shift=c*8;
            color|=((sum[c]+r)/(2*r+1))<<shift;
            sum[c]+=((next>>shift)&255)-((old>>shift)&255);
        }
        base[i*stride]=color;
    }
}

static uint32_t corners[4][24*24];
static uint32_t *corner(struct box b,int i,unsigned x,unsigned y)
{
    return pixels+(b.y+((i&2)?b.h-1-y:y))*width+b.x+((i&1)?b.w-1-x:x);
}

static void glass(struct box b,unsigned group)
{
    if(reduced_effects){rectangle(b,BACKGROUND);return;}
    unsigned tr=effects[group], strength=material_strength;
    unsigned r=(effects[group+1]*24+50)/100;
    if(material&&strength){
        unsigned minimum_tr=strength*(material==2?85:65)/100;
        if(tr<minimum_tr)tr=minimum_tr;
        unsigned minimum=(strength*(material==1?24:material==2?12:18)+50)/100;
        if(r<minimum)r=minimum;
    }
    uint32_t *p=pixels+b.y*width+b.x;
    for (unsigned y=0;y<24;y++) for (unsigned x=0;x<24;x++)
        for (unsigned i=0;i<4;i++) corners[i][24*y+x]=*corner(b,i,x,y);
    if (tr && r) {
        for (unsigned y=0;y<b.h;y++) smooth(p+y*width,1,b.w,r);
        for (unsigned x=0;x<b.w;x++) smooth(p+x,width,b.h,r);
    }
    uint32_t edge=mix(BACKGROUND,INK,6);
    for (unsigned y=0;y<b.h;y++) for (unsigned x=0;x<b.w;x++) {
        uint32_t *pixel=p+y*width+x;
        if (!x||!y||x+1==b.w||y+1==b.h) *pixel=edge;
        else {
            *pixel=mix(BACKGROUND,*pixel,(tr*16+50)/100);
            if(material&&strength){
                unsigned grain=((x*17+y*29+(x*y)%31)%7)*strength/100;
                if(material==1)*pixel=mix(*pixel,BACKGROUND,grain/2);
                if(material==3){
                    unsigned mist=(3+((x/26+y/22)%4))*strength/100;
                    *pixel=mix(*pixel,BACKGROUND,mist);
                }
                if(material==2){
                    int dx=(int)((x+(y/56%2)*19)%57)-28,dy=(int)(y%56)-28;
                    unsigned d=dx*dx+dy*dy;
                    if(d>90&&d<145)*pixel=mix(*pixel,dy<0?INK:BACKGROUND,(dy<0?3:6)*strength/100);
                    else if(d<90)*pixel=mix(*pixel,BACKGROUND,2*strength/100);
                }
            }
        }
    }
    for (unsigned y=0;y<24;y++) for (unsigned x=0;x<24;x++) {
        int dx=47-2*(int)x,dy=47-2*(int)y;
        unsigned d=dx*dx+dy*dy;
        for (unsigned i=0;i<4;i++) {
            uint32_t *q=corner(b,i,x,y);
            if (d>=49*49) *q=corners[i][24*y+x];
            else if (d>=47*47) *q=mix(edge,corners[i][24*y+x],(d-47*47)/12);
            else if (d>=45*45) *q=mix(*q,edge,(d-45*45)/12);
        }
    }
}

/* Bounded separable box blur in the portrait framebuffer, one scanline of scratch. */
static uint32_t ref_scan[800];
static void ref_smooth(uint32_t *base,unsigned stride,int n,int r)
{
    unsigned sum[3]={0};
    for (int i=0;i<n;i++) ref_scan[i]=base[i*stride];
    for (int i=-r;i<=r;i++)
        for (int c=0;c<3;c++) sum[c]+=(ref_scan[i<0?0:i]>>(8*c))&255;
    for (int i=0;i<n;i++) {
        uint32_t old=ref_scan[i<r?0:i-r], next=ref_scan[i+r+1<n?i+r+1:n-1], color=0;
        for (int c=0;c<3;c++) {
            unsigned shift=c*8;
            color|=((sum[c]+r)/(2*r+1))<<shift;
            sum[c]+=((next>>shift)&255)-((old>>shift)&255);
        }
        base[i*stride]=color;
    }
}

static uint32_t ref_corners[4][24*24];
static uint32_t *ref_corner(struct box b,int i,unsigned x,unsigned y)
{
    return pixels+(b.y+((i&2)?b.h-1-y:y))*width+b.x+((i&1)?b.w-1-x:x);
}

static void ref_glass(struct box b,unsigned group)
{
    unsigned tr=effects[group], strength=material_strength;
    unsigned r=(effects[group+1]*24+50)/100;
    if(material&&strength){
        unsigned minimum_tr=strength*(material==2?85:65)/100;
        if(tr<minimum_tr)tr=minimum_tr;
        unsigned minimum=(strength*(material==1?24:material==2?12:18)+50)/100;
        if(r<minimum)r=minimum;
    }
    uint32_t *p=pixels+b.y*width+b.x;
    for (unsigned y=0;y<24;y++) for (unsigned x=0;x<24;x++)
        for (unsigned i=0;i<4;i++) ref_corners[i][24*y+x]=*ref_corner(b,i,x,y);
    if (tr && r) {
        for (unsigned y=0;y<b.h;y++) ref_smooth(p+y*width,1,b.w,r);
        for (unsigned x=0;x<b.w;x++) ref_smooth(p+x,width,b.h,r);
    }
    uint32_t edge=mix(BACKGROUND,INK,6);
    for (unsigned y=0;y<b.h;y++) for (unsigned x=0;x<b.w;x++) {
        uint32_t *pixel=p+y*width+x;
        if (!x||!y||x+1==b.w||y+1==b.h) *pixel=edge;
        else {
            *pixel=mix(BACKGROUND,*pixel,(tr*16+50)/100);
            if(material&&strength){
                unsigned grain=((x*17+y*29+(x*y)%31)%7)*strength/100;
                if(material==1)*pixel=mix(*pixel,BACKGROUND,grain/2);
                if(material==3){
                    unsigned mist=(3+((x/26+y/22)%4))*strength/100;
                    *pixel=mix(*pixel,BACKGROUND,mist);
                }
                if(material==2){
                    int dx=(int)((x+(y/56%2)*19)%57)-28,dy=(int)(y%56)-28;
                    unsigned d=dx*dx+dy*dy;
                    if(d>90&&d<145)*pixel=mix(*pixel,dy<0?INK:BACKGROUND,(dy<0?3:6)*strength/100);
                    else if(d<90)*pixel=mix(*pixel,BACKGROUND,2*strength/100);
                }
            }
        }
    }
    for (unsigned y=0;y<24;y++) for (unsigned x=0;x<24;x++) {
        int dx=47-2*(int)x,dy=47-2*(int)y;
        unsigned d=dx*dx+dy*dy;
        for (unsigned i=0;i<4;i++) {
            uint32_t *q=ref_corner(b,i,x,y);
            if (d>=49*49) *q=ref_corners[i][24*y+x];
            else if (d>=47*47) *q=mix(edge,ref_corners[i][24*y+x],(d-47*47)/12);
            else if (d>=45*45) *q=mix(*q,edge,(d-45*45)/12);
        }
    }
}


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
static struct box pane_rect(void)
{
    return (struct box){16,pane==1?12:210,448,pane==1?744:pane==2?548:380};
}

static struct box system_tile_box(unsigned i)
{
    return (struct box){32+i%3*140,490+i/3*100,136,92};
}
static struct box item_box(unsigned n)
{
    return (struct box){39+134*(n%3),302+120*(n/3),126,110};
}

static void panel_action(unsigned sx,unsigned sy,unsigned x,unsigned y)
{
    struct box b=pane_rect();
    unsigned group=pane==1?0:2;
    if(pane==2&&sy>=604&&sy<650&&y>=604&&y<650){pane=0;view=DIAGNOSTICS;settings_reset(10);return;}
    if(pane==1){
        if(sx>=42&&sx<438&&x>=42&&x<438&&sy>=708&&sy<754&&y>=708&&y<754){
            if(tile_groups.open)tile_groups.open=0;
            else{pane=0;view=DIAGNOSTICS;settings_reset(11);}return;
        }
        unsigned char shown[TG_SLOTS];tg_project(&tile_groups.store,system_tiles,tile_groups.open,shown);
        for(unsigned i=0;i<6;i++)if(is_inside(system_tile_box(i),sx,sy)){
            for(unsigned j=0;j<6;j++)if(is_inside(system_tile_box(j),x,y)){
                if(i!=j){
                    if(shown[i]<=TG_ACTIONS&&shown[j]<=TG_ACTIONS&&shown[i]==system_tiles[i]&&shown[j]==system_tiles[j]){
                        unsigned t=system_tiles[i];system_tiles[i]=system_tiles[j];system_tiles[j]=t;emit_layout();
                    }
                }else if(shown[i]>TG_ACTIONS)tile_groups.open=shown[i]-TG_ACTIONS;
                else if(shown[i])system_tile_action(shown[i]);
                else if(!tile_groups.open&&shown[i]==system_tiles[i]){pane=0;view=DIAGNOSTICS;settings_reset(11);tile_edit=i;}
                return;
            }
            return;
        }
    }
    if(pane==1&&sy>=380&&sy<465&&sx>=32&&sx<448&&y>=380&&y<465&&x>=32&&x<448){
        unsigned a=(sx-32)/104,b2=(x-32)/104,id=item(quick[a]);
        if(a!=b2){char t=quick[a];quick[a]=quick[b2];quick[b2]=t;emit_layout();}
        else{
            typing_note=recipient=no_service=resetting=false;communication_result=browser_result=ADAPT_IDLE;settings_reset(0);removing=page=pane=0;
            if(id&&slot_of(id)!=CELLS)view=(enum view)id;
            else {settings_reset(14);view=DIAGNOSTICS;}
        }
        return;
    }
    if (pane<3) {
        for (unsigned j=0;j<2;j++) {
            if (is_inside((struct box){43,b.y+213+j*90,394,49},sx,sy)) {
                effects[group+j]=x<70?0:x>410?100:((x-70)*100+170)/340;
                emit_layout(); return;
            }
        }
    } else {
        char *apps=members[pane-3];
        if (is_inside((struct box){132,538,216,46},x,y) && sy>=538) {
            unsigned pos=slot_of(pane+5);
            slots[pos]=0;
            for (unsigned i=0;apps[i];i++) slots[i?slot_of(0):pos]=item(apps[i]);
            *apps=0; pane=0; emit_layout(); return;
        }
        for (unsigned i=0;apps[i];i++) {
            if (!is_inside(item_box(i),sx,sy)) continue;
            unsigned id=item(apps[i]);
            if (!is_inside(b,x,y)) {
                unsigned dst=slot_of(0);
                for (unsigned j=0;j<CELLS;j++)
                    if (!slots[j] && is_inside(slot_box(j),x,y)) dst=j;
                remove_app(id); slots[dst]=id; emit_layout();
            } else if (is_inside(item_box(i),x,y)) view=(enum view)id;
            pane=0; return;
        }
    }
    if (!is_inside(b,x,y) || (y<b.y+76 && x>295) || (pane==1 && sy>y+60)) {
        pane=0; return;
    }
    if (pane>=3 || y<b.y+100 || y>b.y+146 || x<42 || x>=438 || (x>=232 && x<248)) return;
    if (pane==1) {
        if (x<240) {view=DIAGNOSTICS;settings_reset(0);pane=0;typing_note=recipient=no_service=resetting=false;communication_result=browser_result=ADAPT_IDLE;page=0;}
        else pane=2;
    } else {
        if (x<240) {flip();emit_layout();}
        else {reduced_effects=!reduced_effects;effects[0]=0;material=0;}
    }
}
static void style_settings(bool render,unsigned x,unsigned y){

        const char *const styles[]={"Компоновка: MEILIS","Компоновка: Apple-подобная","Компоновка: Android-подобная"};
        if(render){
            setting(195,styles[ui_style]);
            setting(280,materials[material]);
            text(28,392,"Интенсивность материала",1,INK);
            number(360,392,material_strength,1,INK);
            surface((struct box){40,426,400,6},3,FOCUS);
            surface((struct box){40+4*material_strength-10,416,20,26},8,INK);
            setting(498,"Показать шторку");
            text(28,600,"Стиль не меняет ядро или приложения.",0,INK);
            setting(630,reduced_effects?"Вернуть эффекты панелей":"Без эффектов панелей (RAM)");
            text(28,734,"Режим до перезапуска. Настройки не стираются.",0,INK);
        }else if(y>=195&&y<259){ui_style=(ui_style+1)%3;emit_layout();}
        else if(y>=280&&y<344){material=(material+1)%4;emit_layout();}
        else if(y>=406&&y<460){material_strength=x<40?0:x>440?100:(x-40)/4;emit_layout();}
        else if(y>=498&&y<562){tile_groups.open=0;pane=1;}
        else if(x>=28&&x<452&&y>=630&&y<694)reduced_effects=!reduced_effects;
    }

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
