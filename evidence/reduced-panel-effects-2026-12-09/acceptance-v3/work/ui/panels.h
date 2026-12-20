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

static struct box pane_rect(void)
{
    return (struct box){16,pane==1?12:210,448,pane==1?744:pane==2?548:380};
}

static void chip(unsigned x,unsigned y,unsigned w,const char *label)
{
    surface((struct box){x,y,w,46},14,INK);
    centered(x+w/2,y+29,label,1,BACKGROUND);
}

static struct box item_box(unsigned n)
{
    return (struct box){39+134*(n%3),302+120*(n/3),126,110};
}

static struct box system_tile_box(unsigned i)
{
    return (struct box){32+i%3*140,490+i/3*100,136,92};
}
static void tile_symbol(unsigned x,unsigned y,unsigned id)
{
    for(int j=0;j<24;j++)for(int i=0;i<24;i++){
        int dx=i-12,dy=j-12;unsigned d=dx*dx+dy*dy;bool on=false;
        if(id==1)on=d<105&&(i<12||d>76);
        if(id==2)on=(j>=5&&j<17&&(i==6||i==18))||(j==17&&i>=5&&i<=19)||(j>=20&&i>=10&&i<=14)||(j==4&&i>=8&&i<=16);
        if(id==3){int r=dx*dx+(j-22)*(j-22);on=(j<20&&((r>340&&r<390)||(r>165&&r<200)||(r>50&&r<72)))||(j>20&&i>10&&i<14);}
        if(id==4)on=i==11||(j<12&&j>=3&&(i==j+8||i==20-j))||(j>=12&&j<=21&&(i==j-1||i==32-j));
        if(id==5)on=(i>=4&&i<9&&j>=8&&j<17)||(i>=9&&i<14&&j>=12-i/2&&j<=12+i/2)||(i==18&&j>=6&&j<=18);
        if(id==6)on=((i==6||i==18)&&j>=2&&j<=22)||((j==2||j==22)&&i>=6&&i<=18);
        if(id==7)on=(i>2&&i<22&&(j==6||j==12||j==18))||(i>=6&&i<=9&&j>=3&&j<=9)||(i>=15&&i<=18&&j>=9&&j<=15);
        if(id==8)on=(i>=4&&i<=20&&(j==5||j==12||j==19))||(i==4&&j>=5&&j<=19);
        if(id>8)on=(i>=3&&i<=21&&(j==7||j==20))||(j>=7&&j<=20&&(i==3||i==21))||(j==4&&i>=4&&i<=11)||(j>=4&&j<=7&&i==11);
        if(on)pixels[(y+j)*width+x+i]=INK;
    }
}
static void panel_draw(void)
{
    struct box b=pane_rect();
    unsigned y=b.y, group=pane==1?0:2;
    glass(b,group);
    if(pane==1)for(unsigned i=0;i<4;i++){
        unsigned id=item(quick[i]),x=52+i*104;
        surface((struct box){x-5,385,74,74},16,BACKGROUND);
        if(id&&slot_of(id)!=CELLS)app_symbol(x,390,id);
        else centered(x+32,432,"+",2,INK);
    }
    if(pane==1){
        unsigned char shown[TG_SLOTS];tg_project(&tile_groups.store,system_tiles,tile_groups.open,shown);
        for(unsigned i=0;i<6;i++){
            struct box tile=system_tile_box(i);unsigned id=shown[i];
            if(id>TG_ACTIONS){
                surface(tile,ui_style==2?8:22,BACKGROUND);
                tile_symbol(tile.x+56,tile.y+8,id);
                centered(tile.x+68,tile.y+53,tile_groups.store.groups[id-TG_ACTIONS-1].name,0,INK);
                centered(tile.x+68,tile.y+77,"RAM / Открыть",0,INK);continue;
            }
            if(!id&&(tile_groups.open||system_tiles[i]))continue;
            bool service_tile=id>=3&&id<=5;
            struct adaptive_status status=service_info(id==3?ADAPT_WIFI:id==4?ADAPT_BLUETOOTH:ADAPT_SOUND);
            surface(tile,ui_style==2?8:22,BACKGROUND);
            tile_symbol(tile.x+56,tile.y+8,id);
            centered(tile.x+68,tile.y+53,tile_names[id],0,INK);
            centered(tile.x+68,tile.y+77,service_tile?service_state_name(status.state):!id?"—":id==1?dark?"Ночь":"День":id==2?((notices[0]|notices[1])&1)?"Включены":"Выключены":"Открыть",0,INK);
        }
        if(tile_groups.store.groups[0].active||tile_groups.store.groups[1].active)
            centered(240,690,"Группы: только RAM, до перезапуска ОС.",0,INK);
        chip(42,708,396,tile_groups.open?"Назад к шторке":"Править системные плитки");
    }
    if(pane==2){
        chip(42,604,396,"Стиль настроек и материал");
        centered(240,684,reduced_effects?"Без эффектов панелей (RAM)":materials[material],1,INK);
        number(350,724,material_strength,1,INK);text(393,724,"%",1,INK);
    }
    surface((struct box){35,y+16,243,48},14,BACKGROUND);
    const char *heading=pane>=3?folder_names[pane-3]:pane==1?tile_groups.open?tile_groups.store.groups[tile_groups.open-1].name:"Шторка":"Оформление";
    text(46,y+49,heading,fit_text(heading,2,220),INK);
    chip(308,y+16,132,"Закрыть");
    if (pane>=3) {
        char *apps=members[pane-3];
        chip(132,538,216,"Разобрать папку");
        if (!*apps) chip(50,y+150,380,"Перетащите сюда приложение");
        for (unsigned i=0;apps[i];i++) {
            struct box cell=item_box(i);
            unsigned id=item(apps[i]);
            surface(cell,16,BACKGROUND);
            app_symbol(cell.x+31,cell.y+8,id);
            centered(cell.x+63,cell.y+96,titles[id],0,INK);
        }
        return;
    }
    chip(42,y+100,190,pane==1?"Настройки":"Сменить фон");
    chip(248,y+100,190,pane==1?"Оформление":reduced_effects?"Вернуть эффекты":"Без эффектов (RAM)");
    for (unsigned j=0;j<2;j++) {
        unsigned v=effects[group+j], top=y+184+j*90;
        surface((struct box){42,top,396,75},15,BACKGROUND);
        text(62,top+27,j?"Размытие":"Прозрачность",1,INK);
        number(358,top+27,v,1,INK);
        text(399,top+27,"%",1,INK);
        unsigned x=70+(340*v+50)/100;
        surface((struct box){70,top+50,340,6},3,mix(BACKGROUND,INK,4));
        rectangle((struct box){70,top+50,x-70,6},INK);
        surface((struct box){x-10,top+43,20,20},10,INK);
    }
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
        else reduced_effects=!reduced_effects;
    }
}
