/* Settings expose MEILIS capabilities; platform-specific routes stay in the adapter. */
static unsigned section,gw,gh;
static unsigned settings_history[8],settings_depth;
static void settings_open(unsigned next)
{
    if(next==section)return;
    tg_cancel_name();tile_groups.deleting=false;
    for(unsigned i=0;i<settings_depth;i++)if(settings_history[i]==next){settings_depth=i;section=next;return;}
    if(settings_depth<8)settings_history[settings_depth++]=section;
    section=next;
}
static void settings_reset(unsigned next){tg_cancel_name();tile_groups.deleting=false;settings_depth=0;section=next;}
static void settings_back(void){if(tile_groups.renaming){tg_cancel_name();return;}tile_groups.deleting=false;section=settings_depth?settings_history[--settings_depth]:0;}
static enum adaptive_service service_selected;
#ifndef __ANDROID__
static struct page_stats device_pages;
#endif
static const char *const materials[]={"Обычное стекло","Матовое стекло","Влажное стекло","Запотевшее стекло"};
static const char *const tile_names[]={"Пусто","Тема","Уведомления","Wi-Fi","Bluetooth","Звук","Устройство","Оформление","Править шторку"};
static unsigned tile_edit;
static void system_tile_action(unsigned id)
{
    if(!id||id>8)return;
    if(id==1){flip();emit_layout();return;}
    if(id==2){bool on=(notices[0]|notices[1])&1;for(unsigned i=0;i<2;i++)notices[i]=on?notices[i]&~1u:notices[i]|1u;emit_layout();return;}
    pane=0;view=DIAGNOSTICS;
    if(id==3||id==4){service_selected=id==3?ADAPT_WIFI:ADAPT_BLUETOOTH;settings_reset(13);return;}
    settings_reset(id==5?5:id==6?6:id==8?11:1);
    if(id==7)pane=2;
}
static void grid_settings(void){settings_open(9);gw=COLS;gh=ROWS;}
static void resize_home(void){
    static unsigned char shuffled[1600],pending[17];
    unsigned n=0;
    for(unsigned i=0;i<gw*gh;i++)shuffled[i]=0;
    for(unsigned i=0;i<CELLS;i++){
        if(!slots[i])continue;
        unsigned x=COLS==1?0:((i%COLS)*(gw-1)+(COLS-1)/2)/(COLS-1);
        unsigned y=ROWS==1?0:((i/COLS)*(gh-1)+(ROWS-1)/2)/(ROWS-1);
        if(!shuffled[y*gw+x])shuffled[y*gw+x]=slots[i];
        else pending[n++]=slots[i];
    }
    unsigned j=0;
    for(unsigned i=0;i<gw*gh;i++){
        slots[i]=shuffled[i];
        if(!slots[i]&&j<n)slots[i]=pending[j++];
    }
    columns=gw;rows_count=gh;moving=CELLS;magnified=false;grid_x=grid_y=0;
    settings_reset(0);view=OVERVIEW;emit_layout();
}
static unsigned quick_index(unsigned id)
{
    for(unsigned i=0;i<4;i++)if(quick[i]==code(id))return i;
    return 4;
}
#include "tile_groups_ui.h"
static void phone_settings(bool render,unsigned x,unsigned y)
{
    const char *const names[]={"Настройки","Экран и оформление","Шторка и функции","Связь и интернет",
        "Приложения","Звук и уведомления","Устройство","Защита и доступ","Помощь MEILIS","Сетка экрана","Стиль и материалы","Системные плитки","Адаптация MEILIS","Возможность системы","Ярлыки приложений","Управление","Группы функций (RAM)"};
    if(render){
        text(28,154,names[section],2,INK);
        if(section)action_button(353,116,104,"Назад",false);
    }else if(section&&x>=345&&x<457&&y>=112&&y<169){settings_back();return;}
    if(section==16){tile_groups_settings(render,x,y);return;}
    if(section==12){
        for(unsigned i=0;i<ADAPT_COUNT;i++){
            unsigned top=195+i*46;
            struct adaptive_status status=service_info((enum adaptive_service)i);
            if(render){
                text(28,top+28,service_name((enum adaptive_service)i),0,INK);
                text(295,top+28,service_state_name(status.state),0,INK);
            }else if(x>=24&&x<456&&y>=top&&y<top+44){service_selected=(enum adaptive_service)i;settings_open(13);return;}
        }
        if(render){
            text(28,690,"Одна MEILIS. Возможности зависят от адаптера.",0,INK);
            action_button(24,716,432,"Помощь и границы системы",false);
        }else if(x>=24&&x<456&&y>=716&&y<764)settings_open(8);
        return;
    }
    if(section==13){
        if(render){
            text(28,227,service_name(service_selected),2,INK);
            text(28,286,service_state_name(service_info(service_selected).state),1,INK);
            text(28,350,service_detail(service_selected),0,INK);
            text(28,425,"Настройки не устанавливают драйверы.",0,INK);
            text(28,465,"Внешний мост не означает успех операции.",0,INK);
            text(28,505,"Без сервиса доступная локальная работа остаётся.",0,INK);
            setting(580,"Все возможности MEILIS");
        }else if(x>=24&&x<456&&y>=580&&y<644)settings_open(12);
        return;
    }
    if(!section){
        for(unsigned i=1;i<=8;i++){
            unsigned top=185+(ui_style==2?(i-1)/2*136:70*(i-1));
            unsigned left=ui_style==2?24+(i-1)%2*220:28;
            if(render){
                if(ui_style==2){
                    surface((struct box){left,top,212,120},12,FOCUS);
                    char n[4];put_uint(n,i,1);text(left+18,top+36,n,2,INK);
                    centered(left+106,top+88,i==8?"Адаптация MEILIS":names[i],0,INK);
                }else setting(top,i==8?"Адаптация MEILIS":names[i]);
            }else if(y>=top&&y<top+(ui_style==2?120u:64u)&&x>=left&&x<left+(ui_style==2?212u:424u)) {
                if(i==4){view=STORE;page=removing=0;}
                else settings_open(i==8?12:i);
                return;
            }
        }
    }else if(section==10){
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
    }else if(section==11){
        if(render){
            text(28,200,"Выберите место, затем действие.",1,INK);
            text(28,234,"Перетаскивайте плитки в шторке.",0,INK);
        }
        for(unsigned i=0;i<6;i++){
            unsigned lx=24+i%3*148,ly=258+i/3*62;
            if(render)action_button(lx,ly,140,tile_names[system_tiles[i]],tile_edit==i);
            else if(x>=lx&&x<lx+140&&y>=ly&&y<ly+48){tile_edit=i;return;}
        }
        for(unsigned id=0;id<=8;id++){
            unsigned lx=24+id%2*220,ly=402+id/2*62;
            if(render)action_button(lx,ly,210,tile_names[id],system_tiles[tile_edit]==id);
            else if(x>=lx&&x<lx+210&&y>=ly&&y<ly+48){
                unsigned prev=system_tiles[tile_edit];
                if(id)for(unsigned i=0;i<6;i++)if(system_tiles[i]==id)system_tiles[i]=prev;
                system_tiles[tile_edit]=id;emit_layout();return;
            }
        }
        if(render)text(28,750,"Wi-Fi и Bluetooth не эмулируют подключение.",0,INK);
    }else if(section==9){
        for(unsigned i=0;i<2;i++){
            unsigned *v=i?&gh:&gw,top=240+i*138;
            if(render){
                centered(240,top-20,i?"Ряды":"Столбцы",1,INK);
                action_button(24,top,90,"-",false);action_button(366,top,90,"+",false);
                char label[8];put_uint(label,*v,1);centered(240,top+34,label,2,INK);
            }else if(y>=top&&y<top+48){
                if(x<120&&*v>1)--*v;
                if(x>360&&*v<40)++*v;
                return;
            }
        }
        if(render){
            action_button(24,480,132,"4 x 6",false);action_button(174,480,132,"6 x 8",false);action_button(324,480,132,"40 x 40",false);
            if(gw*gh>=16)setting(580,"Применить сетку");
            else centered(240,620,"Нужно хотя бы 16 мест.",1,INK);
            centered(240,695,"Все приложения и папки сохранятся.",0,INK);
        }else if(y>=480&&y<528){gw=x<162?4:x<312?6:40;gh=x<162?6:x<312?8:40;}
        else if(y>=580&&y<644&&gw*gh>=16)resize_home();
    }else if(section==1){
        if(android){if(render)centered(240,758,"Масштаб и главный экран Android  >",0,INK);else if(y>=735){host_request(20);return;}}
        const char *const items[]={outline?"Значки    /    Линии":"Значки    /    Плитки",
            automatic&&solar>=0?"Тема    /    По солнцу":automatic?"Тема    /    По времени":dark?"Тема    /    Ночь":"Тема    /    День",
            "Сетка рабочего стола","Прозрачность и размытие",
            wall_on?"Скрыть обои":"Показать обои","Стиль настроек и стекло",
            android?"День и ночь по солнцу":"День с 07:00 до 20:00",nav==0?"Управление    /    Жесты":nav==1?"Кнопки    /    Назад слева":"Кнопки    /    Назад справа"};
        for(unsigned i=0;i<8;i++){
            unsigned top=180+70*i;
            bool active=(i!=4||wallpaper)&&(i!=6||android);
            if(render) {
                if(active)setting(top,items[i]);
                else centered(240,top+38,i==4?"Фоновое фото не выбрано":items[i],0,INK);
            }else if(active&&y>=top&&y<top+64){
                if(i==0)outline=!outline;
                if(i==1){
                    if(automatic){automatic=false;dark=false;}
                    else if(!dark)dark=true;
                    else {automatic=true;dark=night();}
                }
                if(i==2)grid_settings();
                if(i==3)pane=2;
                if(i==4)wall_on=!wall_on;
                if(i==5)settings_open(10);
                if(i==6)host_request(15);
                if(i==7)settings_open(15);
                if(i==0||i==1||i==4)emit_layout();
                return;
            }
        }
    }else if(section==15){
        const char *const modes[]={"Жесты","Кнопки: Назад слева","Кнопки: Назад справа"};
        for(unsigned i=0;i<3;i++){
            unsigned top=200+i*80;
            if(render)action_button(24,top,432,modes[i],nav==i);
            else if(x>=24&&x<456&&y>=top&&y<top+48){nav=i;emit_layout();return;}
        }
        if(render){
            text(28,500,"Снизу вверх - домой. Слева - назад.",0,INK);
            text(28,544,"Кнопки: Назад / Домой / Закрыть.",0,INK);
            text(28,588,"Домой оставляет состояние сессии.",0,INK);
            text(28,632,"Закрыть завершает текущую сессию.",0,INK);
            text(28,690,"Обзор недавних приложений ещё не готов.",0,INK);
        }
    }else if(section==2){
        if(render){
            setting(195,"Выбрать системные плитки");
            setting(280,"Открыть шторку");
            setting(365,"Стиль и материалы");
            text(28,485,"Тема и локальные уведомления переключаются.",0,INK);
            text(28,529,"Wi-Fi / Bluetooth: пока сведения, не радио.",0,INK);
            setting(550,"Группы функций (RAM, необязательно)");
            setting(660,"Ярлыки приложений (необязательно)");
        }else if(x>=24&&x<456){
            if(y>=195&&y<259)settings_open(11);
            else if(y>=280&&y<344){tile_groups.open=0;pane=1;}
            else if(y>=365&&y<429)settings_open(10);
            else if(y>=550&&y<614)settings_open(16);
            else if(y>=660&&y<724)settings_open(14);
        }
    }else if(section==14){
        if(render){
            text(26,201,"Необязательные ярлыки, не функции ОС.",0,INK);
            text(26,235,"До четырёх; порядок - перетаскиванием.",0,INK);
        }
        unsigned n=0;
        for(unsigned id=1;id<=16;id++){
            if(folder(id)||slot_of(id)==CELLS)continue;
            unsigned q=quick_index(id),lx=24+n%2*220,ly=255+n/2*56;
            ++n;
            if(render)action_button(lx,ly,210,titles[id],q!=4);
            else if(x>=lx&&x<lx+210&&y>=ly&&y<ly+48) {
                if(q!=4)quick[q]='0';
                else if(quick_index(0)<4)quick[quick_index(0)]=code(id);
                emit_layout();return;
            }
        }
        if(render){
            setting(660,"Системные плитки шторки");
            if(quick_index(0)==4)centered(240,750,"Уберите кнопку, чтобы добавить другую.",0,INK);
        }else if(y>=660&&y<724)settings_open(11);
    }else if(section==3){
        const enum adaptive_service entries[]={ADAPT_WIFI,ADAPT_BLUETOOTH,ADAPT_CALL,ADAPT_SMS};
        for(unsigned i=0;i<4;i++){
            unsigned top=192+i*110;
            enum adaptive_service service=entries[i];
            if(render){
                text(28,top+28,service_name(service),1,INK);
                text(245,top+28,service_state_name(service_info(service).state),0,INK);
                text(28,top+66,service_detail(service),0,INK);
            }else if(x>=24&&x<456&&y>=top&&y<top+100){service_selected=service;settings_open(13);return;}
        }
        if(render)setting(660,"Все возможности MEILIS");
        else if(y>=660&&y<724)settings_open(12);
    }else if(section==5){
        static unsigned src;
        unsigned n=notices[src];
        const char *options[]={src?"Календарь   >   К часам":"Часы   >   К календарю",
          (n&1)?"Уведомления включены":"Уведомления выключены",
          (n&2)?"Со звуком":"Без звука",(n&4)?"Название видно":"Название скрыто",
          (n&8)?"Значок виден":"Значок скрыт",!(n&48)?"Текст скрыт":(n&48)==16?"Текст сокращён":"Текст полностью",
          (n&64)?"Свёрнуто":"Развёрнуто","Уведомления и звук Android"};
        for(unsigned i=0;i<(android?8u:7u);i++){
            unsigned top=180+70*i;
            if(render)setting(top,options[i]);
            else if(y>=top&&y<top+64){
                if(!i)src^=1;
                else if(i==7)host_request(11);
                else {
                    notices[src]=i==5?(n&~48u)|((((n>>4&3)+1)%3)<<4):n^(i==6?64:1u<<(i-1));
                    emit_layout();
                }return;
            }
        }
        if(render)text(28,android?756:685,service_detail(ADAPT_SOUND),0,INK);
    }else if(section==7){
        static int integrity;
        if(render){
            setting(200,android?"Защитник":"Защитник   /   Проверить файлы");
            if(android)setting(284,"Блокировка и биометрия Android");
            else{
#ifndef __ANDROID__
                text(24,304,"Проверка CRC32 перед каждым запуском.",0,INK);
                text(24,343,integrity>0?"Встроенные файлы целы":integrity?"Ошибка проверки":"Нажмите для проверки",1,INK);
                text(28,396,"Карантин тестовых программ",1,INK);
                setting(417,blocked_programs&1?"hello    /    Разрешить":"hello    /    Запретить запуск");
                setting(495,blocked_programs&2?"longcalc    /    Разрешить":"longcalc    /    Запретить запуск");
                text(24,603,running?"Дождитесь завершения задачи.":"Запрет действует в этой сборке.",0,INK);
                text(24,646,"В QEMU нет датчиков биометрии.",0,INK);
                text(24,689,"Вирусной базы и блокировки экрана пока нет.",0,INK);
#endif
            }
        }else if(y>=200&&y<264){
#ifdef __ANDROID__
            host_request(19);
#else
            integrity=init_image_check()?1:-1;
#endif
        }else if(android&&y>=284&&y<348)host_request(13);
#ifndef __ANDROID__
        else if(!running&&((y>=417&&y<481)||(y>=495&&y<559))){
            blocked_programs^=y<481?1:2;save_screen_volume();
        }
#endif
    }else if(section==6&&!android){
#ifndef __ANDROID__
        if(render){
            unsigned sectors=0;bool disk=block_capacity(&sectors);
            text(28,210,"MEILIS / ARMv7 / Cortex-A15",1,INK);
            text(28,250,"Память профиля, МБ",1,INK);number(378,250,(RAM_END-RAM_BASE)/(1024*1024),1,INK);
            text(28,290,"Экран",1,INK);number(300,290,width,1,INK);text(346,290,"x",1,INK);number(394,290,height,1,INK);
            text(28,330,"Ранний пул: свободно / занято",0,INK);number(350,330,device_pages.free,1,INK);number(405,330,device_pages.used,1,INK);
            text(28,370,disk?"Virtio-blk: секторов":"Virtio-blk: нет носителя",1,INK);if(disk)number(338,370,sectors,1,INK);
            text(28,414,volume==1?"MEILUI01: сохранение включено":volume<0?"MEILUI01: ошибка, запись остановлена":"MEILUI01: диск настроек не подключён",0,INK);
            text(28,454,"MEILFS01: только чтение",1,INK);
            text(28,494,"Возможности и адаптация MEILIS  >",0,INK);
            text(28,534,pointer_active?"Указатель: подключён":"Указатель: недоступен",0,INK);
            setting(580,"Стиль настроек и стекло");
            setting(660,"Системные плитки шторки");
        }else if(y>=470&&y<516)settings_open(12);
        else if(y>=580&&y<644)settings_open(10);
        else if(y>=660&&y<724)settings_open(11);
#endif
    }else if(section==8){
        if(render){
            text(28,220,"MEILIS - симбиоз",2,INK);
            text(28,267,"Своя система, общие возможности приложений.",0,INK);
            text(28,313,"Модель ИИ в систему не загружена.",1,INK);
            setting(376,"Адаптация и возможности MEILIS");
            setting(458,"Настроить экран");
            text(28,584,"Домой сохраняет состояние приложения.",0,INK);
            text(28,621,"Закрыть завершает текущую сессию.",0,INK);
            text(28,658,service_detail(ADAPT_SAVE),0,INK);
            text(28,700,"Любое физическое устройство не подтверждено.",0,INK);
        }else if(y>=376&&y<440)settings_open(12);
        else if(y>=458&&y<522)settings_open(1);
    }else if(android){
        if(render){
            setting(200,section==6?"Что поддерживает устройство":"Открыть настройки Android");
            if(section==6)setting(284,"Выбрать фото для обоев");
            text(28,390,"Это компаньон, не ядро MEILIS.",0,INK);
            text(28,430,"Обработчик и результат не подтверждены.",0,INK);
            setting(500,"Возможности собственной MEILIS");
        }else if(y>=500&&y<564)settings_open(12);
        else if(section==6&&y>=284&&y<348)host_request(14);
        else if(y>=200&&y<264)host_request(section==3?10:section==5?11:section==6?12:13);
    }else if(render){
        const char *const network[]={"Wi-Fi и Bluetooth","Адаптеры не подключены.","Мобильная связь","В QEMU нет модема и SIM.","Звонки и СМС недоступны."};
        const char *const sound[]={"Будильник и напоминание","Сигнал в открытом окне Mac.","Громкость","Регулируется на компьютере.","В виртуальной системе нет аудиодрайвера."};
        const char *const hardware[]={"Виртуальный ARMv7","512 МБ памяти. Экран 480 x 800.","Камера не подключена","Режимы съёмки скрыты.","Файлы образа доступны для чтения."};
        const char *const system[]={"Русский язык","Время берётся с компьютера.","Конфиденциальность","В этом образе нет доступа к геолокации.","Правки сохраните через конструктор."};
        const char *const *items=section==3?network:section==5?sound:section==6?hardware:system;
        for(unsigned i=0;i<5;i++)text(28,234+i*68,items[i],i==0||i==2?2:0,INK);
    }
}
