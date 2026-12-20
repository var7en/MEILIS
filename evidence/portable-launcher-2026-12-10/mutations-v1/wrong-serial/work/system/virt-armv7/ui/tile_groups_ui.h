static void tile_groups_settings(bool render,unsigned x,unsigned y)
{
    unsigned g=tile_groups.selected;
    struct tg_group *group=&tile_groups.store.groups[g];
    if(tile_groups.renaming){
        if(render){
            text(28,208,"Имя: 1-12 знаков, до 24 байт UTF-8.",0,INK);
            entry_text(tile_groups.name,28,266,1,false);
            text(28,302,"Пустое имя не принимается. Только RAM.",0,INK);
            type_keys(true,0,0);
            action_button(24,710,210,"Отмена",false);
            action_button(244,710,210,"Сохранить",false);
        }else if(y>=710&&y<758){
            if(x>=24&&x<234)tg_cancel_name();
            else if(x>=244&&x<454){
                size_t n=0;while(n<sizeof tile_groups.name&&tile_groups.name[n])n++;
                if(tg_rename(&tile_groups.store,g,tile_groups.name,n))tg_cancel_name();
            }
        }else type_keys(false,x,y);
        return;
    }
    for(unsigned i=0;i<TG_COUNT;i++){
        unsigned left=24+i*220;
        const char *label=tile_groups.store.groups[i].active?tile_groups.store.groups[i].name:i?"Группа 2: создать":"Группа 1: создать";
        if(render)action_button(left,195,210,label,g==i);
        else if(is_inside((struct box){left,195,210,48},x,y)){
            tile_groups.selected=i;tile_groups.deleting=false;return;
        }
    }
    if(render){
        action_button(24,262,210,group->active?tile_groups.deleting?"Точно разобрать?":"Разобрать":"Создать",false);
        if(group->active)action_button(244,262,210,"Переименовать",false);
        text(28,348,"Выберите функции; повторный выбор убирает.",0,INK);
        text(28,382,"Другая группа отдаёт функцию без копии.",0,INK);
    }else if(y>=262&&y<310){
        if(x>=24&&x<234){
            if(!group->active){
                const char *name=g?"Группа 2":"Группа 1";
                tg_create(&tile_groups.store,g,name,14);
            }else if(!tile_groups.deleting)tile_groups.deleting=true;
            else{tg_dissolve(&tile_groups.store,g);tile_groups.deleting=false;tile_groups.open=0;}
        }else if(x>=244&&x<454&&group->active){
            tg_cancel_name();
            for(unsigned i=0;i<sizeof tile_groups.name;i++)tile_groups.name[i]=group->name[i];
            tile_groups.renaming=true;tile_groups.deleting=false;
        }
        return;
    }
    if(group->active)for(unsigned id=1;id<=TG_ACTIONS;id++){
        unsigned left=24+(id-1)%2*220,top=410+(id-1)/2*62;
        if(render)action_button(left,top,210,tile_names[id],tg_owner(&tile_groups.store,id)==g+1);
        else if(is_inside((struct box){left,top,210,48},x,y)){
            tg_assign(&tile_groups.store,id,tg_owner(&tile_groups.store,id)==g+1?0:g+1);
            tile_groups.deleting=false;tile_groups.open=0;return;
        }
    }
    if(render){
        text(28,692,"Скрытые плитки не включаются автоматически.",0,INK);
        text(28,726,"Группы только в RAM, до перезапуска ОС.",0,INK);
        text(28,758,"Разбор сохраняет действия и порядок плиток.",0,INK);
    }
}
