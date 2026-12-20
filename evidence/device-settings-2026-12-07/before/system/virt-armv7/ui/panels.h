/* Bounded separable box blur in the portrait framebuffer, one scanline of scratch. */
static uint32_t scan[480];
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
    unsigned tr=effects[group], r=(effects[group+1]*24+50)/100;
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
        else *pixel=mix(BACKGROUND,*pixel,(tr*16+50)/100);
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
    return (struct box){16,pane==1?12:210,448,pane==1?464:380};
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
    surface((struct box){35,y+16,243,48},14,BACKGROUND);
    text(46,y+49,pane>=3?folder_names[pane-3]:pane==1?"Шторка":"Оформление",2,INK);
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
    chip(248,y+100,190,pane==1?"Оформление":"Без эффектов");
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
    if(pane==1&&sy>=380&&sy<465&&sx>=32&&sx<448&&y>=380&&y<465&&x>=32&&x<448){
        unsigned a=(sx-32)/104,b2=(x-32)/104,id=item(quick[a]);
        if(a!=b2){char t=quick[a];quick[a]=quick[b2];quick[b2]=t;emit_layout();}
        else{
            typing_note=recipient=no_service=resetting=false;section=removing=page=pane=0;
            if(id&&slot_of(id)!=CELLS)view=(enum view)id;
            else {section=2;view=DIAGNOSTICS;}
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
        if (x<240) {view=DIAGNOSTICS;section=pane=0;typing_note=recipient=no_service=resetting=false;page=0;}
        else pane=2;
    } else {
        if (x<240) flip();
        else for (unsigned i=0;i<4;i++) effects[i]=0;
        emit_layout();
    }
}
