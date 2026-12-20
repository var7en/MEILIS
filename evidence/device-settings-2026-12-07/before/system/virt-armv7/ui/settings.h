/* The Android companion delegates platform controls. The independent kernel
   exposes only the capabilities in the virtual machine definition. */
static unsigned section,gw,gh;
static void grid_settings(void){section=9;gw=COLS;gh=ROWS;}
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
    section=0;view=OVERVIEW;emit_layout();
}
static unsigned quick_index(unsigned id)
{
    for(unsigned i=0;i<4;i++)if(quick[i]==code(id))return i;
    return 4;
}
static void phone_settings(bool render,unsigned x,unsigned y)
{
    const char *const names[]={"Настройки","Экран и оформление","Кнопки шторки","Связь и интернет",
        "Приложения","Звук и уведомления","Устройство и камера","Защита и доступ","Помощь MEILIS","Сетка экрана"};
    if(render){
        text(28,154,names[section],2,INK);
        if(section)action_button(353,116,104,"Назад",false);
    }else if(section&&x>=345&&y>=112&&y<169){section=0;return;}
    if(!section){
        for(unsigned i=1;i<=8;i++){
            unsigned top=185+70*(i-1);
            if(render)setting(top,names[i]);
            else if(y>=top&&y<top+64) {
                if(i==4){view=STORE;page=removing=0;}
                else section=i;
                return;
            }
        }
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
            wall_on?"Скрыть обои":"Показать обои",android?"Выбрать фото":"Выбор фото в конструкторе",
            android?"День и ночь по солнцу":"День с 07:00 до 20:00",nav==0?"Управление    /    Жесты":nav==1?"Кнопки    /    Назад слева":"Кнопки    /    Назад справа"};
        for(unsigned i=0;i<8;i++){
            unsigned top=180+70*i;
            bool active=(i!=4||wallpaper)&&(i<5||i==7||android);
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
                if(i==5)host_request(14);
                if(i==6)host_request(15);
                if(i==7){nav=(nav+1)%3;emit_layout();}
                if(i==0||i==1||i==4)emit_layout();
                return;
            }
        }
    }else if(section==2){
        if(render){
            text(26,201,"Выберите до четырёх приложений.",1,INK);
            text(26,235,"Порядок меняется перетаскиванием в шторке.",0,INK);
        }
        unsigned n=0;
        for(unsigned id=1;id<=16;id++){
            if(folder(id)||slot_of(id)==CELLS)continue;
            unsigned q=quick_index(id),lx=24+n%2*220,ly=255+n/2*62;
            ++n;
            if(render)action_button(lx,ly,210,titles[id],q!=4);
            else if(x>=lx&&x<lx+210&&y>=ly&&y<ly+48) {
                if(q!=4)quick[q]='0';
                else if(quick_index(0)<4)quick[quick_index(0)]=code(id);
                emit_layout();return;
            }
        }
        if(render&&quick_index(0)==4)centered(240,725,"Уберите одну кнопку, чтобы добавить другую.",0,INK);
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
    }else if(section==8){
        if(render){
            text(28,220,"MEILIS Mind",2,INK);
            text(28,267,"Проверка возможностей по правилам.",1,INK);
            text(28,313,"Модель ИИ в систему не загружена.",1,INK);
            setting(376,"Показать возможности устройства");
            setting(458,"Настроить экран");
            text(28,584,"Домой сохраняет состояние приложения.",0,INK);
            text(28,621,"Закрыть завершает текущую сессию.",0,INK);
            text(28,658,volume==1?"Настройки хранятся на виртуальном диске.":android?"Сохранение в приложении Android.":"Нет диска настроек. Сохраните в редакторе.",0,INK);
        }else if(y>=376&&y<440)section=6;
        else if(y>=458&&y<522)section=1;
    }else if(android){
        if(render){
            setting(200,section==6?"Что поддерживает устройство":"Открыть настройки Android");
            text(28,330,"Доступность определяет система телефона.",0,INK);
        }else if(y>=200&&y<264)host_request(section==3?10:section==5?11:section==6?12:13);
    }else if(render){
        const char *const network[]={"Wi-Fi и Bluetooth","Адаптеры не подключены.","Мобильная связь","В QEMU нет модема и SIM.","Звонки и СМС недоступны."};
        const char *const sound[]={"Будильник и напоминание","Сигнал в открытом окне Mac.","Громкость","Регулируется на компьютере.","В виртуальной системе нет аудиодрайвера."};
        const char *const hardware[]={"Виртуальный ARMv7","512 МБ памяти. Экран 480 x 800.","Камера не подключена","Режимы съёмки скрыты.","Файлы образа доступны для чтения."};
        const char *const system[]={"Русский язык","Время берётся с компьютера.","Конфиденциальность","В этом образе нет доступа к геолокации.","Правки сохраните через конструктор."};
        const char *const *items=section==3?network:section==5?sound:section==6?hardware:system;
        for(unsigned i=0;i<5;i++)text(28,234+i*68,items[i],i==0||i==2?2:0,INK);
    }
}
