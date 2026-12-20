/* Portrait home shares its coordinates and icon masks with the project editor. */
#include "symbols.h"

static bool editing;
static unsigned pane;
static unsigned moving = CELLS;
static unsigned columns=COLS,rows_count=ROWS;
#define COLS columns
#define ROWS rows_count
#define CELLS (columns*rows_count)
static unsigned grid_x,grid_y;static bool magnified;
static const char *const titles[] = {"Домой", "Тесты", "Настройки", "Файлы", "Калькулятор", "Телефон", "Часы","Магазин","","","Шахматы","Шашки","Календарь","СМС","Браузер","Сокобан","Судоку"};

static void centered(unsigned cx, unsigned y, const char *s, unsigned size, uint32_t color)
{
    unsigned w = 0;
    const char *p = s;
    while (*p)
        w += glyph_for(decode(&p), size)->advance;
    text(cx > w/2 ? cx-w/2 : 0, y, s, size, color);
}

static struct box slot_box(unsigned i)
{
    if(COLS!=4||ROWS!=6){
        if(magnified){
            unsigned cx=i%COLS-grid_x,cy=i/COLS-grid_y;
            if(cx>=4||cy>=6)return (struct box){0,0,0,0};
            return (struct box){cx*120,64+cy*112,120,112};
        }
        unsigned col=i%COLS,row=i/COLS,x=480*col/COLS,y=688*row/ROWS;
        return (struct box){x,64+y,480*(col+1)/COLS-x,688*(row+1)/ROWS-y};
    }
    return (struct box){120*(i%4), i>=20 ? 640 : 64+112*(i/4),120,112};
}

static bool folder(unsigned id) { return id==8 || id==9; }
static bool removable(unsigned id) { return id && id!=2 && id!=7 && !folder(id); }
static char code(unsigned id) {return "0123456789ABCDEFG"[id];}
static unsigned item(char c) {return c>='A'?10+c-'A':c-'0';}
static void flip(void) {automatic=false;dark=!dark;}
static unsigned char game_mode[2];
#include "puzzles.h"
#include "volume.h"
static void report_layout(void)
{
#ifndef __ANDROID__
    console_write("HOME4 ");
    console_putc(automatic?'2':dark?'1':'0');
    for (unsigned i=0;i<CELLS;i++) console_putc(code(slots[i]));
    for (unsigned i=0;i<4;i++) { console_putc(' '); console_decimal(effects[i]); }
    for (unsigned i=0;i<2;i++) { console_putc(' '); console_write(*members[i]?members[i]:"-"); }
    console_write(outline?" 1 ":" 0 "); console_write(quick);console_write(wall_on?" 1 ":" 0 ");
    console_decimal(notices[0]);console_putc(' ');console_decimal(notices[1]);console_putc(' ');console_decimal(nav);console_putc(' ');console_decimal(COLS);console_putc(' ');console_decimal(ROWS);
    console_putc(' ');console_decimal(ui_style);console_putc(' ');console_decimal(material);console_putc(' ');console_decimal(material_strength);console_putc(' ');
    for(unsigned i=0;i<6;i++)console_putc('0'+system_tiles[i]);
    console_line("");
#endif
}

static void emit_layout(void){save_screen_volume();report_layout();}

static void app_symbol(unsigned x,unsigned y,unsigned id)
{
    if (folder(id)&&!outline) {
        surface((struct box){x,y,64,64},18,INK);
        surface((struct box){x+12,y+19,21,13},3,BACKGROUND);
        surface((struct box){x+12,y+24,40,24},4,BACKGROUND);
        return;
    }
        const uint8_t *rgba=custom_icons[id-1];
        if (!rgba&&!outline) surface((struct box){x,y,64,64},18,INK);
        for (unsigned j=0;j<4096;j++) {
            unsigned a=rgba ? rgba[j*4+3] : symbols[id-1][j];
            uint32_t color=rgba ? (uint32_t)rgba[j*4]*65536+rgba[j*4+1]*256+rgba[j*4+2] : outline?INK:BACKGROUND;
            if (a) {
                uint32_t *px=pixels+(y+j/64)*width+x+j%64;
                *px=mix(*px,color,(a+8)/16);
            }
        }
}

static void phone_home(void)
{
    if(wall_on&&wallpaper)for(unsigned i=58*480;i<756*480;i++)
        pixels[i]=mix(BACKGROUND,wallpaper[i/(480*4)*120+i%480/4],3);
    if (pane!=1) {
    text(24,38,editing ? "Сменить фон" : COLS>4||ROWS>6?magnified?"Весь экран":"Увеличить":"MEILIS",1,INK);
    if(editing)centered(240,38,"Сетка",1,INK);
    if (!editing) centered(240,38,"Шторка",1,INK);
    centered(409,38,editing ? "Готово" : "Изменить",1,INK);
    }
    if(COLS==4&&ROWS==6)rectangle((struct box){24,629,432,1},LINE);
    for (unsigned i=0;i<CELLS;i++) {
        struct box b=slot_box(i);
        if(!b.w)continue;
        unsigned id=slots[i], x=b.x+28, y=b.y+8;
        if((COLS!=4||ROWS!=6)&&!magnified){
            if(moving==i)rectangle(b,FOCUS);
            if(!id){
                if(editing)pixels[(b.y+b.h/2)*480+b.x+b.w/2]=INK;
                continue;
            }
            // Scratch tile after mailbox, within the reserved 2 MiB framebuffer.
            uint32_t *base=pixels;
            pixels=base+480*800+1;width=120;
            rectangle((struct box){0,0,120,112},BACKGROUND);
            app_symbol(28,8,id);
            centered(60,95,folder(id)?folder_names[id-8]:titles[id],0,INK);
            unsigned w=b.w<120?b.w:120;if(w*112>b.h*120)w=b.h*120/112;
            unsigned h=w*112/120;
            for(unsigned r=0;r<h;r++)for(unsigned c=0;c<w;c++){
                unsigned rr=(2*r+1)*56/h,cc=(2*c+1)*60/w;
                uint32_t value=pixels[rr*120+cc];
                if(w<60){
                    unsigned dr=28/h,dc=30/w;
                    value=mix(mix(pixels[(rr-dr)*120+cc-dc],pixels[(rr+dr)*120+cc-dc],8),
                        mix(pixels[(rr-dr)*120+cc+dc],pixels[(rr+dr)*120+cc+dc],8),8);
                }
                if(value!=BACKGROUND)base[(b.y+(b.h-h)/2+r)*480+b.x+(b.w-w)/2+c]=value;
            }
            pixels=base;width=480;continue;
        }
        if (moving==i) surface(b,18,FOCUS);
        if (!id || id>16) {
            if (editing) surface((struct box){x+29,y+29,6,6},3,INK);
            continue;
        }
        app_symbol(x,y,id);
        centered(b.x+60,b.y+95,!folder(id)?titles[id]:folder_names[id-8],0,INK);
    }
    if(volume<0)centered(240,769,"Ошибка записи. Перенесите правки в конструктор.",0,INK);
    else if(magnified&&!editing)centered(240,762,"Для прокрутки тяните за пустое место.",0,INK);
    else if (editing)
        centered(240,769,moving==CELLS ? "Для папки поставьте один значок на другой" : "Выберите новое место",0,INK);
}

static unsigned slot_of(unsigned id);
#include "tools.h"
#include "games.h"
#include "puzzle_ui.h"

static unsigned slot_of(unsigned id)
{
    for (unsigned i=0;i<CELLS;i++) if (slots[i]==id) return i;
    if (removable(id)) {
        for (unsigned f=0;f<2;f++)
            for (unsigned m=0;members[f][m];m++)
                if (members[f][m]==code(id))
                    for (unsigned i=0;i<CELLS;i++) if (slots[i]==8+f) return i;
    }
    return CELLS;
}

static void remove_app(unsigned id)
{
    unsigned i=slot_of(id);
    if (i==CELLS || id==STORE || id==DIAGNOSTICS) return;
    if (slots[i]==id) { slots[i]=0; return; }
    char *s=members[slots[i]-8];
    while (*s && *s!=code(id)) s++;
    while (*s) { *s=s[1]; s++; }
}

static void move_slot(unsigned from,unsigned to)
{
    unsigned a=slots[from], b=slots[to];
    if (removable(a) && removable(b)) {
        for (unsigned f=0;f<2;f++) if (slot_of(8+f)==CELLS) {
            members[f][0]=code(b); members[f][1]=code(a); members[f][2]=0;
            slots[from]=0; slots[to]=8+f;
            return;
        }
    }
    if (removable(a) && folder(b)) {
        char *p=members[b-8];
        while (*p) ++p;
        if (p-members[b-8]>=5) return;
        p[0]=code(a); p[1]=0; slots[from]=0;
    } else {
        slots[to]=a; slots[from]=b;
    }
}

static void setting(unsigned y,const char *name)
{
    surface((struct box){28,y,424,64},ui_style==1?22:ui_style==2?4:16,FOCUS);
    if(ui_style)text(46,y+38,name,1,INK);
    else centered(240,y+38,name,1,INK);
    if(ui_style==1)text(430,y+38,">",1,INK);
}

static const unsigned optional[]={4,6,3,5,1,10,11,12,13,14,15,16};
static unsigned page;
static unsigned removing;
static void draw_store(void)
{
    text(28,135,"Магазин",3,INK);
    text(28,179,"Встроенный каталог. Работает без сети.",1,INK);
    for (unsigned row=0;row<(page==2?2u:5u);row++) {
        unsigned id=optional[5*page+row], y=210+row*90;
        text(28,y+38,titles[id],1,INK);
        surface((struct box){240,y,212,64},16,FOCUS);
        centered(346,y+39,slot_of(id)==CELLS ? "Добавить" :
            removing==id ? "Удалить точно?" : "Удалить",1,INK);
    }
    setting(648,page==2?"К началу     3 / 3":page?"Головоломки     2 / 3  >":"Игры и приложения     1 / 3  >");
    if(android)action_button(28,718,424,"Приложения Android и каталоги",false);
    else text(28,731,volume==1?"Изменения сохраняются в этой системе.":"Для сохранения вернитесь в конструктор.",0,INK);
}

static bool store_tap(unsigned x,unsigned y)
{
    if(android&&y>=718){host_request(16);return true;}
    if(y>=648 && y<712) {page=(page+1)%3;removing=0; return true;}
    for (unsigned row=0;row<(page==2?2u:5u);row++) {
        if (!is_inside((struct box){240,210+row*90,212,64},x,y)) continue;
        unsigned id=optional[5*page+row], i=slot_of(id);
        if (i==CELLS) {
            unsigned free=slot_of(0);
            if (free==CELLS) return false;
            slots[free]=id;
        } else {
            if (removing!=id) { removing=id; return true; }
            remove_app(id);
            for(unsigned i=0;i<4;i++)if(quick[i]==code(id))quick[i]='0';
            if (id==DIAL) { for (unsigned k=0;k<sizeof dial;k++) dial[k]=0; digits=0; }
            if (id==CALC) calculate(12);
            if (id==WATCH) { ticking=false; elapsed=0; due_min[0]=0; }
            if (id==CALENDAR) {due_min[1]=note_bytes=0;note[0]=0;}
            if (id==SMS) {letters=0;draft[0]=0;}
            if (id==CHESS||id==CHECKERS)end_game(id==CHECKERS);
            if (id==FILES) selected_file=first_file=0;
        }
        removing=0;
        emit_layout();
        return true;
    }
    removing=0;
    return true;
}

#include "settings.h"
static void close_tool(void)
{
    if(view==WATCH){ticking=false;elapsed=0;}
    if(view==DIAL||view==SMS){digits=0;for(unsigned i=0;i<sizeof dial;i++)dial[i]=0;}
    if(view==SMS){letters=0;for(unsigned i=0;i<sizeof draft;i++)draft[i]=0;}
    if(view==CALC)calculate(12);
    if(view==CHESS||view==CHECKERS)end_game(view==CHECKERS);
}
static void nav_draw(void)
{
    if(nav){centered(nav==1?80:400,790,"Назад",0,INK);centered(240,790,"Домой",0,INK);centered(nav==1?400:80,790,"Закрыть",0,INK);}
    else surface((struct box){177,780,126,6},3,INK);
}
static bool phone_action(unsigned,unsigned);
static void phone_back(void)
{
    if(view==DIAGNOSTICS&&section)settings_back();
    else if(typing_note)typing_note=false;
    else if(view==STORE&&page)page=removing=0;
    else phone_action(240,785);
}
static bool phone_action(unsigned x, unsigned y)
{
    if(nav&&y>=773&&(x<160||x>=320)){
        if((x<160)==(nav==1))phone_back();
        else if(view!=OVERVIEW)phone_action(400,32);
        return true;
    }
    if (y>=773 || (y<58 && view!=OVERVIEW)) {
        if(x>=330&&y<58)close_tool();
        again=false;settings_reset(0);removing=page=0;typing_note=no_service=resetting=recipient=false;communication_result=browser_result=ADAPT_IDLE;
        if (editing) emit_layout();
        editing=false; moving=CELLS; view=OVERVIEW;
        return true;
    }
    if (view==STORE) return store_tap(x,y);
    if(view==DIAGNOSTICS && y>=112){phone_settings(false,x,y);return true;}
    if(view==FILES&&(android?y>=180&&y<245:y>=685&&y<733)){host_request(2);return true;}
    if(android&&view==LAUNCHER&&y>=180&&y<245){host_request(12);return true;}
    if(view==CHESS||view==CHECKERS){game_ui(false,x,y);return true;}
    if(view==SOKOBAN||view==SUDOKU){puzzle_ui(false,x,y);return true;}
    if(view>=CALC)return tools_action(x,y);
    if (view!=OVERVIEW) return false;
    if (y<58 && x>338) {
        if (editing) emit_layout();
        editing=!editing; moving=CELLS;
        return true;
    }
    if(editing&&y<58&&x>=180&&x<=338){
        editing=false;moving=CELLS;emit_layout();view=DIAGNOSTICS;grid_settings();return true;
    }
    if(!editing&&y<58&&x<165&&(COLS>4||ROWS>6)){
        magnified=!magnified;return true;
    }
    if (editing && y<58 && x<180) { flip(); return true; }
    for (unsigned i=0;i<CELLS;i++) {
        if (!is_inside(slot_box(i),x,y)) continue;
        if (editing) {
            if (moving<CELLS) {
                if (i!=moving) move_slot(moving,i);
                moving=CELLS;
            } else if (slots[i]) moving=i;
        } else if (folder(slots[i])) pane=slots[i]-5;
        else if (slots[i]<=SUDOKU) view=(enum view)slots[i];
        return true;
    }
    return false;
}
