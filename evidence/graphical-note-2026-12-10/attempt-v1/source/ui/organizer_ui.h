#ifndef MEILIS_PRIVATE_ORGANIZER_UI_H
#define MEILIS_PRIVATE_ORGANIZER_UI_H

static const char *const organizer_kinds[] = {"Заметки","Задачи","События","Сигналы"};

static void organizer_preview(const char *s,unsigned y)
{
    char line[ORG_BODY_BYTES+1]; unsigned n=0,w=0;
    while (*s) {
        const char *p=s; unsigned ch=decode(&p),adv=glyph_for(ch,0)->advance;
        if(w+adv>402 || n+(unsigned)(p-s)>=sizeof line)break;
        while(s<p)line[n++]=*s++;
        w+=adv;
    }
    line[n]=0;text(36,y,line,0,INK);
}
static void organizer_text(void)
{
    const char *start=editor.field.data;
    if(!start)return;
    unsigned line=0,x=24,cursor_line=0;
    for(const char *p=start;*p;){
        const char *next=p;unsigned adv=glyph_for(decode(&next),0)->advance;
        if(x+adv>456){++line;x=24;}
        if((size_t)(p-start)==editor.field.cursor)cursor_line=line;
        x+=adv;p=next;
    }
    if(editor.field.cursor==editor.field.length)cursor_line=line;
    unsigned first=cursor_line>4?cursor_line-4:0;
    size_t lo=editor.field.anchor<editor.field.cursor?editor.field.anchor:editor.field.cursor;
    size_t hi=editor.field.anchor>editor.field.cursor?editor.field.anchor:editor.field.cursor;
    line=0;x=24;
    for(const char *p=start;;){
        const char *next=p;unsigned adv=*p?glyph_for(decode(&next),0)->advance:0;
        if(x+adv>456){++line;x=24;}
        if(line>=first&&line<first+5){
            unsigned y=205+(line-first)*22;
            bool selected=(size_t)(p-start)>=lo&&(size_t)(p-start)<hi;
            if(*p){
                char key[5]={0};for(unsigned i=0;i<(unsigned)(next-p);++i)key[i]=p[i];
                if(selected)rectangle((struct box){x,y-16,adv,20},INK);
                text(x,y,key,0,selected?BACKGROUND:INK);
            }
            if((size_t)(p-start)==editor.field.cursor)rectangle((struct box){x,y-16,2,20},selected?BACKGROUND:INK);
        }
        if(!*p)break;
        x+=adv;p=next;
    }
}
static bool organizer_back(void)
{
    if(!organizer.active||(view!=WATCH&&view!=CALENDAR))return false;
    if(organizer.kind==ORG_NOTE)return nui_back();
    te_blur(&editor);
    if(organizer.field)organizer.field=0;
    else if(organizer.composing)ou_cancel(&organizer);
    else organizer.active=false;
    return true;
}
static void organizer_ui(bool render,unsigned x,unsigned y)
{
    struct ou_state *s=&organizer;
    if(s->kind==ORG_NOTE){nui_ui(render,x,y);return;}
    struct org_item *d=&s->draft;
    if(s->composing&&s->field){
        if(render){
            text(24,106,s->field==TE_ORG_TITLE?"Заголовок / 64 байта":"Текст / 256 байт",2,INK);
            organizer_text();type_keys(true,0,0);
            text(24,387,"Только RAM. Готово не сохраняет на диск.",0,INK);
            text(24,405,"Закрыть: очистить общий список.",0,INK);
            action_button(24,706,432,"Готово",true);
        }else if(is_inside((struct box){24,706,432,48},x,y)){
            te_blur(&editor);s->field=0;
        }else type_keys(false,x,y);
        return;
    }
    if(render){
        text(24,101,"Органайзер / RAM",2,INK);
        text(24,128,"Нет сохранения после перезапуска и доставки.",0,INK);
    }
    if(s->composing){
        if(render){
            action_button(24,151,432,"Заголовок  >",false);organizer_preview(d->title,221);
            action_button(24,237,432,"Текст  >",false);organizer_preview(d->body,307);
            if(d->has_due){
                uint32_t utc=(uint32_t)d->due_utc;
                char when[32];date_text(when,utc/86400);when[10]=' ';
                put_time(when+11,utc%86400,false);
                text(24,354,"UTC / время записи, не работающий сигнал",0,INK);
                centered(240,393,when,2,INK);
                const char *const labels[]={"- день","+ день","- час","+ час","- мин","+ мин"};
                for(unsigned i=0;i<6;++i)action_button(24+146*(i%3),416+58*(i/3),140,labels[i],false);
            }else if(d->kind==ORG_TASK)action_button(24,355,432,d->completed?"Выполнено":"Отметить выполненной",d->completed);
            const char *error=s->result==ORG_OK?"":s->result==ORG_FULL?"Лимит записей. Удалите ненужную.":
                s->result==ORG_CONFLICT?"Конфликт версии. Отмените и откройте заново.":
                s->result==ORG_INVALID?"Нужен непустой заголовок UTF-8.":"Запись не изменена: ошибка состояния.";
            text(24,566,error,0,INK);
            if(d->id)action_button(24,589,432,s->deleting?"Удалить точно?":"Удалить запись",false);
            text(24,666,"Закрыть часы/календарь: очистить весь RAM-список.",0,INK);
            action_button(24,706,208,"Отмена",false);action_button(240,706,216,"В RAM",true);
        }else{
            if(is_inside((struct box){24,589,432,48},x,y)&&d->id){
                if(s->deleting){te_blur(&editor);ou_delete(s);}else s->deleting=true;
                return;
            }
            s->deleting=false;
            if(is_inside((struct box){24,151,432,48},x,y)||is_inside((struct box){24,237,432,48},x,y)){
                te_blur(&editor);s->field=y<230?TE_ORG_TITLE:TE_ORG_BODY;
            }else if(is_inside((struct box){24,706,208,48},x,y)){te_blur(&editor);ou_cancel(s);}
            else if(is_inside((struct box){240,706,216,48},x,y)){te_blur(&editor);ou_save(s);}
            else if(d->kind==ORG_TASK&&is_inside((struct box){24,355,432,48},x,y))d->completed=!d->completed;
            else if(d->has_due){
                const int shift[]={-86400,86400,-3600,3600,-60,60};
                for(unsigned i=0;i<6;++i)if(is_inside((struct box){24+146*(i%3),416+58*(i/3),140,48},x,y))ou_shift(s,shift[i]);
            }
        }
        return;
    }
    for(unsigned i=0;i<ORG_KINDS;++i){
        struct box b={24+110*i,151,102,48};
        if(render)action_button(b.x,b.y,b.w,organizer_kinds[i],s->kind==i);
        else if(is_inside(b,x,y)){te_blur(&editor);ou_open(s,(enum org_kind)i);return;}
    }
    for(unsigned row=0;row<OU_PAGE;++row){
        const struct org_item *item=ou_row(s,row);
        if(!item)continue;
        struct box b={24,216+74*row,432,66};
        if(render){
            surface(b,12,FOCUS);organizer_preview(item->title,b.y+26);
            text(36,b.y+53,item->kind==ORG_TASK?(item->completed?"Выполнено":"Не выполнено"):
                item->has_due?"UTC / доставка отсутствует":"Заметка в памяти",0,INK);
        }else if(is_inside(b,x,y)){te_blur(&editor);ou_begin(s,item->id,now);return;}
    }
    unsigned count=ou_count(s);
    if(render){
        char status[24];char *p=put_uint(status,count,1);*p++=' ';*p++='/';*p++=' ';
        put_uint(p,s->kind==ORG_NOTE||s->kind==ORG_TASK?16:8,1);centered(240,620,status,1,INK);
        action_button(24,642,100,"<",false);action_button(132,642,216,"+ Запись",true);action_button(356,642,100,">",false);
        text(24,722,"Закрыть часы/календарь: очистить весь RAM-список.",0,INK);
        text(24,748,"Назад: выход. Домой: оставить в RAM.",0,INK);
    }else if(is_inside((struct box){24,642,100,48},x,y)){if(s->page)--s->page;}
    else if(is_inside((struct box){356,642,100,48},x,y)){if((s->page+1)*OU_PAGE<count)++s->page;}
    else if(is_inside((struct box){132,642,216,48},x,y)){
        te_blur(&editor);ou_begin(s,0,view==CALENDAR?(uint64_t)day*86400:now);
    }
}

#endif
