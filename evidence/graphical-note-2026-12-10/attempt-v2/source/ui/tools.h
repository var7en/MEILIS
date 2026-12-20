/* PL031 provides civil time. Use the generic timer, never civil time, for durations. */
#include "services.h"
static uint32_t now;
static int solar=-1;
static bool compact;
#ifdef __ANDROID__
#define CIVIL_NOW mobile_time
#else
#define CIVIL_NOW (*(volatile const uint32_t *)0x09010000)
#endif
static bool night(void) { if(solar>=0)return solar; return now%86400<7*3600 || now%86400>=20*3600; }
static void host_request(unsigned service)
{
    // Best-effort external bridge request; no handler or completion acknowledgement.
    volatile uint32_t *mail=pixels+TALL_WIDTH*TALL_HEIGHT;
    *mail=((*mail+256)&0xffffff00u)|service; barrier();
}
static char *put_uint(char *p,unsigned v,unsigned digits_min)
{
    char b[12]; unsigned n=0;
    do {b[n++]='0'+v%10; v/=10;} while(v||n<digits_min);
    while(n) *p++=b[--n];
    *p=0; return p;
}
static char *put_time(char *p,unsigned sec,bool show_seconds)
{
    p=put_uint(p,sec/3600,2); *p++=':';
    p=put_uint(p,sec/60%60,2);
    if(show_seconds) { *p++=':'; p=put_uint(p,sec%60,2); }
    return p;
}
static void action_button(unsigned x,unsigned y,unsigned w,const char *label,bool filled)
{
    surface((struct box){x,y,w,48},15,filled?INK:FOCUS);
    centered(x+w/2,y+30,label,1,filled?BACKGROUND:INK);
}

/* Signed decimal, up to four fractional places. Products are checked before scaling. */
#define SCALE 10000
#define LIMIT 999999999999LL
static int64_t input,total;
static char op,expression[48];
static bool fresh=true,arithmetic_error,answered;
static int fraction=-1;
static const char *const calc_keys[]={"7","8","9","/","4","5","6","*","1","2","3","-","С","0","=","+"};
static const char *const dial_keys[]={"1","2","3","4","5","6","7","8","9","+","0","Стереть"};

static uint64_t divide(uint64_t n,uint64_t d)
{
    uint64_t q=0,r=0;
    for(unsigned i=0;i<64;i++){
        r=(r<<1)|(n>>63); n<<=1; q<<=1;
        if(r>=d){r-=d;q|=1;}
    }
    return q;
}
static char *decimal(char *p,int64_t v,int precision)
{
    if(v<0){*p++='-';v=-v;}
    unsigned whole=divide(v,SCALE), part=v-(int64_t)whole*SCALE;
    p=put_uint(p,whole,1);
    if(part||precision>=0){
        *p++=',';
        char *start=p; p=put_uint(p,part,4);
        while(p>start && (int)(p-start)>precision && p[-1]=='0') --p;
    }
    *p=0; return p;
}
static void describe(void)
{
    char *p=expression;
    if(op){p=decimal(p,total,-1); *p++=' '; *p++=op; *p++=' '; *p=0;}
    if(!op||!fresh) decimal(p,input,fraction);
}
static void calculate(unsigned i)
{
    const unsigned factor[]={1000,100,10,1};
    if(i==12){
        op=0;input=total=0;fresh=true;arithmetic_error=answered=false;fraction=-1;
        describe();return;
    }
    if(arithmetic_error)return;
    char c=i<16?*calc_keys[i]:',';
    if(i>=16 || (c>='0'&&c<='9')){
        if(fresh)input=0;
        fresh=answered=false;
        if(i==17) {
            if(fraction>0) {
                unsigned step=10*factor[--fraction]; input=divide(input,step)*step;
            } else if(!fraction) fraction=-1;
            else input=divide(input,10*SCALE)*SCALE;
        } else if(c==',') {if(fraction<0)fraction=0;}
        else if(fraction<0) input=input*10+(c-'0')*SCALE;
        else if(fraction<4) input+=(c-'0')*factor[fraction++];
        if(input>LIMIT)arithmetic_error=true;
        describe();return;
    }
    if(c=='=' && fresh && (op||answered))return;
    describe();
    if(!fresh || !op){
        int64_t result=input;
        uint64_t a=total<0?-total:total, b=input<0?-input:input;
        if(op=='+')result=total+input;
        if(op=='-')result=total-input;
        if(op=='*'||op=='/'){
            if((op=='/'&&!b)||(op=='*'&&b&&a>divide(LIMIT*SCALE,b))){
                arithmetic_error=true;return;
            }
            result=op=='*'?divide(a*b+SCALE/2,SCALE):divide(a*SCALE+b/2,b);
            if((total<0)!=(input<0))result=-result;
        }
        if(result>LIMIT||result< -LIMIT){arithmetic_error=true;return;}
        total=input=result;
    }
    answered=c=='='; op=answered?0:c;fresh=true;fraction=-1;
    if(!answered)describe();
}
static unsigned fit_text(const char *s,unsigned size,unsigned w)
{
    while(size){
        unsigned len=0;const char *p=s;
        while(*p)len+=glyph_for(decode(&p),size)->advance;
        if(len<=w)break;
        --size;
    }
    return size;
}

static char dial[22], draft[161], note[65];
static unsigned digits, letters, note_bytes, ringing;
static bool no_service, typing_note;
#include "text_entry.h"
#include "organizer_state.h"
#include "tile_groups.h"
static struct {
    struct tg_store store;
    unsigned selected,open;
    bool renaming,deleting;
    char name[TG_NAME_BYTES+1];
} tile_groups;
static inline void panel_back(void)
{
    if(pane==1&&tile_groups.open)tile_groups.open=0;
    else{pane=0;tile_groups.open=0;}
}
static struct ou_state organizer;
static struct te_editor editor = {.layout = TI_JCUKEN};
static void organizer_preview(const char *,unsigned);
static void organizer_text(void);
static void type_keys(bool,unsigned,unsigned);
#include "note_ui.h"
static void tg_cancel_name(void)
{
    if(editor.token&&editor.field.id==TE_GROUP_NAME)te_blur(&editor);
    tile_groups.renaming=false;ti_wipe(tile_groups.name,sizeof tile_groups.name);
}
static void entry_counts(void)
{
    if (!editor.token) return;
    unsigned n = editor.field.length;
    if (editor.field.id == TE_NUMBER) digits = n;
    else if (editor.field.id == TE_MESSAGE) letters = n;
    else if (editor.field.id == TE_NOTE) note_bytes = n;
}
static void entry_sync(void)
{
    if(pane!=1)tile_groups.open=0;
    bool org_view = organizer.active && (view == WATCH || view == CALENDAR);
    unsigned id = !portrait || pane || editing || ringing ? 0 :
        view == DIAGNOSTICS && tile_groups.renaming ? TE_GROUP_NAME :
        org_view ? (organizer.kind==ORG_NOTE ?
            (persistent_note.attempted&&persistent_note.composing ? persistent_note.field : 0) :
            (organizer.composing ? organizer.field : 0)) :
        view == DIAL ? TE_NUMBER : view == SMS ? TE_MESSAGE :
        view == CALENDAR && typing_note ? TE_NOTE : 0;
    entry_counts();
    if (!id) te_blur(&editor);
    else if(id==TE_GROUP_NAME){
        size_t n=0;while(n<sizeof tile_groups.name&&tile_groups.name[n])++n;
        te_focus(&editor,id,tile_groups.name,sizeof tile_groups.name,n);
    }
    else if (id == TE_ORG_TITLE || id == TE_ORG_BODY) {
        char *data = id == TE_ORG_TITLE ?
            (organizer.kind==ORG_NOTE ? persistent_note.store.draft.title : organizer.draft.title) :
            (organizer.kind==ORG_NOTE ? persistent_note.store.draft.body : organizer.draft.body);
        size_t cap = id == TE_ORG_TITLE ?
            (organizer.kind==ORG_NOTE ? sizeof persistent_note.store.draft.title : sizeof organizer.draft.title) :
            (organizer.kind==ORG_NOTE ? sizeof persistent_note.store.draft.body : sizeof organizer.draft.body);
        size_t n = 0;
        while (n < cap && data[n]) ++n;
        te_focus(&editor,id,data,cap,n);
    } else te_focus(&editor,id,id==TE_NUMBER?dial:id==TE_MESSAGE?draft:note,
        id==TE_NUMBER?21:id==TE_MESSAGE?sizeof draft:sizeof note,
        id==TE_NUMBER?digits:id==TE_MESSAGE?letters:note_bytes);
}
static bool entry_insert(const char *s,unsigned n)
{
    entry_sync();
    bool changed=te_insert(&editor,s,n);entry_counts();return changed;
}
static void entry_delete(void)
{
    entry_sync();ti_delete(&editor.field,editor.token,false);entry_counts();
}
static void entry_forget(unsigned id)
{
    te_blur(&editor);
    if(id==DIAGNOSTICS)tg_cancel_name();
    if(id==DIAL||id==SMS){ti_wipe(dial,sizeof dial);digits=0;}
    if(id==SMS){ti_wipe(draft,sizeof draft);letters=0;}
    if(id==CALENDAR){ti_wipe(note,sizeof note);note_bytes=0;typing_note=false;}
    if(id==WATCH||id==CALENDAR){
        if(organizer.active&&organizer.kind==ORG_NOTE){(void)nui_back();return;}
        ou_close(&organizer);
    }
}
static enum adaptive_result communication_result,browser_result;
static const char *communication_hint(enum adaptive_service service)
{
    switch(communication_result){
        case ADAPT_NEED_NUMBER:return "Введите номер: цифры и + в начале.";
        case ADAPT_NEED_TEXT:return "Введите текст сообщения.";
        case ADAPT_BAD_TEXT:return "Нужен UTF-8 текст до 160 байт.";
        case ADAPT_NO_SERVICE:return service==ADAPT_CALL?"Звонок недоступен. Нет модема.":"Не отправлено. Нет модема.";
        case ADAPT_SERVICE_FAILED:return "Сервис остановлен. Данные сохранены в памяти.";
        case ADAPT_REQUESTED:return "Запрошен внешний обработчик. Итог неизвестен.";
        default:return service_info(service).state==ADAPT_EXTERNAL?"Внешний мост. Обработчик не проверен.":"Нет модема. Данные остаются в памяти.";
    }
}
static void communication_request(enum adaptive_service service)
{
    struct adaptive_status status=service_info(service);
    communication_result=adaptive_intent(service,status,dial,draft);
    no_service=communication_result==ADAPT_NO_SERVICE||communication_result==ADAPT_SERVICE_FAILED;
    if(communication_result==ADAPT_REQUESTED)host_request(status.request);
}
static void entry_navigation(bool render,unsigned x,unsigned y,unsigned top,unsigned h,bool caps)
{
    const unsigned left[]={24,98,172,328},wide[]={68,68,caps?150:284,128};
    const char *const labels[]={"<",">","Выделить","Aa"};
    for(unsigned i=0;i<(caps?4u:3u);i++){
        struct box b={left[i],top,wide[i],h};
        if(render){surface(b,8,FOCUS);centered(b.x+b.w/2,b.y+h/2+6,labels[i],0,INK);}
        else if(is_inside(b,x,y)){
            if(i<2)ti_move(&editor.field,editor.token,i==1,false);
            else if(i==2)ti_select(&editor.field,editor.token,0,editor.field.length);
            else editor.upper=!editor.upper;
        }
    }
}
static const char *const alphabet[4][4]={
    {"йцукенгшщзх","фывапролджэ","ячсмитьбюъё",",.?!-:()"},
    {"ЙЦУКЕНГШЩЗХ","ФЫВАПРОЛДЖЭ","ЯЧСМИТЬБЮЪЁ",",.?!-:()"},
    {"1234567890","qwertyuiop","asdfghjkl","zxcvbnm@+"},
    {"!@#$%^&*()","QWERTYUIOP","ASDFGHJKL","ZXCVBNM@+"}
};
static void type_keys(bool render,unsigned x,unsigned y)
{
    entry_sync();
    unsigned set=editor.layout==TI_JCUKEN?(unsigned)editor.upper:2+(unsigned)editor.upper;
    for(unsigned r=0;r<4;r++){
        const char *p=alphabet[set][r];
        for(unsigned c=0;*p;c++){
            char key[5]={0};const char *start=p;decode(&p);
            unsigned len=p-start;for(unsigned j=0;j<len;j++)key[j]=start[j];
            struct box b={10+c*42,412+r*55,39,49};
            if(render){surface(b,8,FOCUS);centered(b.x+19,b.y+31,key,1,INK);}
            else if(is_inside(b,x,y)){entry_insert(key,len);return;}
        }
    }
    if(render){
        action_button(15,638,110,set==0?"АБВ":set==1?"EN":"абв",false);
        action_button(130,638,200,"Пробел",false);action_button(336,638,130,"Стереть",false);
        entry_navigation(true,0,0,326,48,true);
    } else if(y>=638&&y<686){
        if(x<128){
            if(set==0)editor.upper=true;
            else if(set==1){editor.layout=TI_QWERTY;editor.upper=false;}
            else {editor.layout=TI_JCUKEN;editor.upper=false;}
        } else if(x<332)entry_insert(" ",1);
        else entry_delete();
    } else entry_navigation(false,x,y,326,48,true);
}
static void entry_text(const char *s,unsigned x,unsigned top,unsigned size,bool wrap)
{
    const char *start=s;
    bool active=editor.token&&editor.field.data==s;
    size_t first=0,last=0;
    if(active){first=editor.field.anchor<editor.field.cursor?editor.field.anchor:editor.field.cursor;
        last=editor.field.anchor>editor.field.cursor?editor.field.anchor:editor.field.cursor;}
    for(;;){
        const char *p=s;unsigned code=*s?decode(&p):0;
        unsigned adv=code?glyph_for(code,size)->advance:0;
        if(wrap&&x+adv>456){top+=22;x=24;}
        bool cursor=active&&(size_t)(s-start)==editor.field.cursor;
        if(!code){if(cursor)rectangle((struct box){x,top-16,2,20},INK);break;}
        char key[5]={0};for(unsigned j=0;j<(unsigned)(p-s);j++)key[j]=s[j];
        bool selected=active&&(size_t)(s-start)>=first&&(size_t)(s-start)<last;
        if(selected)rectangle((struct box){x,top-16,adv,20},INK);
        text(x,top,key,size,selected?BACKGROUND:INK);
        if(cursor)rectangle((struct box){x,top-16,2,20},selected?BACKGROUND:INK);
        x+=adv;s=p;
    }
}
static void message_text(const char *s,unsigned top)
{
    entry_text(s,24,top,0,true);
}
static void composer(void)
{
    text(24,106,typing_note?"Напоминание":"Черновик СМС",3,INK);
    if(!typing_note)action_button(24,132,432,digits?dial:"Указать номер",false);
    message_text(typing_note?note:draft,209);
    text(24,387,typing_note?"Текст хранится до завершения сессии.":communication_hint(ADAPT_SMS),0,INK);
    type_keys(true,0,0);
    action_button(24,706,432,typing_note?"Готово":service_info(ADAPT_SMS).state==ADAPT_EXTERNAL?"Открыть сообщения":no_service?"Не отправлено  /  нет модема":"Отправить",typing_note);
}

static bool ticking;
static uint64_t elapsed,started;
static unsigned shown;
static unsigned millis(void)
{
    uint64_t ticks=elapsed+(ticking?timer_ticks()-started:0);
    return elapsed_seconds(ticks*1000,timer_frequency());
}
static struct box tool_key(unsigned i)
{
    unsigned cols=view==DIAL?3:view==WATCH?2:4;
    unsigned w=432/cols;
    return (struct box){24+w*(i%cols)+4,305+100*(i/cols),w-8,88};
}
static unsigned key_count(void){return view==DIAL?12:view==CALC?16:2;}
static void tool_action(unsigned i)
{
    if(view==CALC)calculate(i);
    else if(view==DIAL){
        no_service=false;communication_result=ADAPT_IDLE;
        if(i==11)entry_delete();
        else entry_insert(dial_keys[i],1);
    }else if(i){ticking=false;elapsed=0;}
    else {
        if(ticking)elapsed+=timer_ticks()-started;
        else started=timer_ticks();
        ticking=!ticking;
    }
}
struct date {unsigned y,m,d;};
static unsigned days(unsigned year,unsigned month)
{
    const unsigned char table[]={31,28,31,30,31,30,31,31,30,31,30,31};
    return table[month-1]+(month==2 && !(year%4) && (year%100 || !(year%400)));
}
static struct date from_day(unsigned day)
{
    unsigned y=1970,m=1;
    while(day>=337+days(y,2)){day-=337+days(y,2);y++;}
    while(day>=days(y,m)){day-=days(y,m);m++;}
    return (struct date){y,m,day+1};
}
static void date_text(char *p,unsigned day)
{
    struct date d=from_day(day);
    p=put_uint(p,d.d,2);*p++='.';p=put_uint(p,d.m,2);*p++='.';put_uint(p,d.y,4);
}
static unsigned day,shown_month,alarm_min[2],due_min[2];
static bool past,recipient;
static void civil_init(void)
{
    now=CIVIL_NOW;
    day=(now/60+1)/1440;
    shown_month=day+1-from_day(day).d;
    alarm_min[0]=alarm_min[1]=(now/60+1)%1440;
    if(automatic)dark=night();
}
static bool tick_clock(void)
{
    static uint64_t last;
    uint64_t t=timer_ticks();
    if(t-last<timer_frequency()/50)return false;
    last=t;
    uint32_t old=now;
    now=CIVIL_NOW;
    bool update= view==WATCH && (old!=now || (ticking&&millis()!=shown));
    if(automatic && dark!=night()){dark=night();update=true;}
    for(unsigned i=0;!ringing&&i<2;i++){
        if(due_min[i] && now/60>=due_min[i]){
            due_min[i]=0;update=true;if(!(notices[i]&1))continue;ringing=i+1;compact=notices[i]&64;if(notices[i]&2)host_request(3);
        }
    }
    return update;
}
static void draw_ring(void)
{
    unsigned n=notices[ringing-1],mode=(n>>4)&3;
    const char *title=(n&4)?(ringing==1?"Часы":"Календарь"):"Уведомление";
    char snippet[65];unsigned len=0;
    if(mode&&ringing==2){
        const char *p=note;for(unsigned i=0;*p&&i<14;i++)decode(&p);
        while(note+len<p){snippet[len]=note[len];len++;}
        if(*p){snippet[len++]='.';snippet[len++]='.';snippet[len++]='.';}
    }
    snippet[len]=0;
    if(compact){
        surface((struct box){10,10,460,90},20,INK);surface((struct box){12,12,456,86},19,BACKGROUND);
        if(n&8)app_symbol(27,22,ringing==1?6:12);
        text(106,47,title,1,INK);text(106,78,*snippet?snippet:"Нажмите, чтобы открыть",0,INK);
        text(422,65,"x",2,INK);return;
    }
    surface((struct box){10,220,460,324},20,INK);
    surface((struct box){12,222,456,320},20,BACKGROUND);
    centered(240,277,title,2,INK);if(n&8)app_symbol(27,239,ringing==1?6:12);
    char t[12];put_time(t,now%86400,false);centered(240,336,t,3,INK);
    if(ringing==2&&mode)message_text(mode==1?snippet:note,390);
    action_button(24,470,204,"Через 5 минут",false);
    action_button(242,470,214,"Закрыть",true);
}
static void alarm_ui(unsigned index)
{
    char time[16],when[40];
    unsigned t=alarm_min[index]*60;
    put_time(time,t,false);
    centered(240,562,time,3,INK);
    action_button(24,523,55,"- ч",false);action_button(88,523,55,"+ ч",false);
    action_button(337,523,55,"- м",false);action_button(401,523,55,"+ м",false);
    action_button(24,595,432,due_min[index]?"Выключить":android?"Сигнал в открытом MEILIS":index?"Напомнить":"Включить будильник",true);
    if(due_min[index]){
        date_text(when,due_min[index]/1440);when[10]=' ';put_time(when+11,due_min[index]%1440*60,false);
        centered(240,685,when,1,INK);
    } else centered(240,685,index&&past?"Выберите будущее время":"Выключено",1,INK);
    if(android)action_button(24,710,432,index?"Создать событие в Android":"Поставить будильник Android",false);
    else centered(240,729,"Один сигнал, пока открыто это окно",0,INK);
}
static void alarm_action(unsigned i,unsigned x,unsigned y)
{
    if(android&&y>=710&&y<758){host_request(i?18:17);return;}
    if(y>=523&&y<571 && (x<144||x>=337)){
        int change=x<83?-60:x<144?60:x<396?-1:1;
        alarm_min[i]=(1440+alarm_min[i]+change)%1440;due_min[i]=0;past=false;
    }
    if(y>=595&&y<643){
        if(due_min[i]){due_min[i]=0;return;}
        unsigned at=(i?day:now/86400)*1440+alarm_min[i];
        if(at<=now/60){if(i){past=true;return;}at+=1440;}
        due_min[i]=at;
    }
}
static void calendar_ui(bool render,unsigned x,unsigned y)
{
    struct date first=from_day(shown_month);
    unsigned count=days(first.y,first.m);
    if(render){
        char title[12];date_text(title,shown_month);
        centered(240,102,title+3,2,INK);
        action_button(28,69,78,"<",false);action_button(374,69,78,">",false);
        const char *const names[]={"Пн","Вт","Ср","Чт","Пт","Сб","Вс"};
        for(unsigned i=0;i<7;i++)centered(54+62*i,147,names[i],0,INK);
    } else if(y>=69&&y<117){
        if(x<110&&shown_month)shown_month-=from_day(shown_month-1).d;
        if(x>370&&(first.y<2105||(first.y==2105&&first.m<12)))shown_month+=count;
        return;
    }
    for(unsigned i=0;i<count;i++){
        unsigned pos=(shown_month+3)%7+i;
        struct box b={24+62*(pos%7),160+44*(pos/7),60,40};
        unsigned value=shown_month+i;
        if(render){
            if(value==day||value==now/86400)surface(b,11,value==day?INK:FOCUS);
            char label[4];put_uint(label,i+1,1);
            centered(b.x+30,b.y+26,label,1,value==day?BACKGROUND:INK);
            if(due_min[1]&&value==due_min[1]/1440)
                surface((struct box){b.x+47,b.y+16,6,6},3,value==day?BACKGROUND:INK);
        }else if(is_inside(b,x,y)){
            day=value;past=false;return;
        }
    }
    if(render){
        char title[12];date_text(title,day);
        text(24,437,title,0,INK);
        action_button(24,444,180,"Органайзер",false);
        action_button(217,444,239,note_bytes?"Изменить текст":"+ Текст",false);
        alarm_ui(1);
    }else if(is_inside((struct box){24,444,180,48},x,y)){te_blur(&editor);ou_open(&organizer,ORG_EVENT);}
    else if(y>=444&&y<492&&x>=217)typing_note=true;
    else alarm_action(1,x,y);
}
#include "organizer_ui.h"
static void draw_tool(void)
{
    entry_sync();
    if(organizer.active&&(view==WATCH||view==CALENDAR)){organizer_ui(true,0,0);return;}
    if(view==SMS||(view==CALENDAR&&typing_note)){composer();return;}
    if(view==CALENDAR){calendar_ui(true,0,0);return;}
    if(view==BROWSER){
        text(28,130,"MEILIS Браузер",3,INK);
        text(28,193,browser_result==ADAPT_REQUESTED?"Запрос передан. Открытие не подтверждено.":"Встроенного веб-движка пока нет.",0,INK);
        action_button(24,252,432,"Открыть через внешний мост",true);
        text(28,360,service_detail(ADAPT_BROWSER),0,INK);
        return;
    }
    if(view!=WATCH)text(28,119,titles[view],3,INK);
    if(view==DIAL){
        text(28,177,communication_hint(ADAPT_CALL),0,INK);
        if(digits){
            unsigned size=fit_text(dial,2,432),w=0;const char *p=dial;
            while(*p)w+=glyph_for(decode(&p),size)->advance;
            entry_text(dial,240-w/2,253,size,false);
        }else centered(240,253,"Введите номер",2,INK);
        entry_navigation(true,0,0,266,30,false);
        action_button(24,708,266,service_info(ADAPT_CALL).state==ADAPT_EXTERNAL?"Открыть вызов":"Вызов  /  нет модема",false);
        if(recipient||slot_of(SMS)<CELLS)action_button(301,708,155,"СМС",true);
    }else if(view==CALC){
        if(!expression[0])describe();
        bool result=answered||arithmetic_error;
        centered(240,result?191:244,expression,fit_text(expression,result?1:3,421),INK);
        if(arithmetic_error)centered(240,262,"Ошибка. Нажмите С.",2,INK);
        else if(answered){
            char answer[24];decimal(answer,input,-1);centered(240,263,answer,fit_text(answer,3,415),INK);
        }
        action_button(28,708,99,",",false);action_button(136,708,144,"Стереть",false);
        text(297,739,"До 4 знаков",0,INK);
    }else{
        char time[24],date[16];
        put_time(time,now%86400,true);date_text(date,now/86400);
        text(28,108,time,3,INK);text(291,105,date,1,INK);
        text(28,187,"Секундомер",2,INK);
        shown=millis();char *p=put_time(time,shown/1000,true);*p++='.';put_uint(p,shown%1000,3);
        centered(240,255,time,3,INK);
        action_button(24,405,432,"Органайзер: заметки, задачи, сигналы",false);
        text(28,480,"Будильник",2,INK);alarm_ui(0);
    }
    for(unsigned i=0;i<key_count();i++){
        struct box k=tool_key(i);
        const char *label=view==CALC?calc_keys[i]:view==DIAL?dial_keys[i]:i?"Сброс":ticking?"Пауза":"Старт";
        bool fill=view==CALC&&i==14;
        surface(k,18,fill?INK:FOCUS);centered(k.x+k.w/2,k.y+51,label,2,fill?BACKGROUND:INK);
    }
}
static bool tools_action(unsigned x,unsigned y)
{
    entry_sync();
    if(organizer.active&&(view==WATCH||view==CALENDAR)){organizer_ui(false,x,y);return true;}
    if(view==WATCH&&is_inside((struct box){24,405,432,48},x,y)){
        te_blur(&editor);ou_open(&organizer,ORG_ALARM);return true;
    }
    if(view==BROWSER){
        if(is_inside((struct box){24,252,432,48},x,y)){
            struct adaptive_status status=service_info(ADAPT_BROWSER);
            browser_result=adaptive_intent(ADAPT_BROWSER,status,0,0);
            if(browser_result==ADAPT_REQUESTED)host_request(status.request);
        }
        return true;
    }
    if(view==SMS||(view==CALENDAR&&typing_note)){
        if(!typing_note&&is_inside((struct box){24,132,432,48},x,y)){recipient=true;view=DIAL;no_service=false;communication_result=ADAPT_IDLE;}
        else if(is_inside((struct box){24,706,432,48},x,y)){if(typing_note)typing_note=false;else communication_request(ADAPT_SMS);}
        else {no_service=false;communication_result=ADAPT_IDLE;type_keys(false,x,y);}
        return true;
    }
    if(view==CALENDAR){calendar_ui(false,x,y);return true;}
    if(view==WATCH&&y>=510){alarm_action(0,x,y);return true;}
    if(view==DIAL&&y>=266&&y<296){entry_navigation(false,x,y,266,30,false);return true;}
    if(view==DIAL&&y>=708&&y<756){
        if(is_inside((struct box){24,708,266,48},x,y))communication_request(ADAPT_CALL);
        else if(is_inside((struct box){301,708,155,48},x,y)&&(recipient||slot_of(SMS)<CELLS)){
            recipient=no_service=typing_note=false;communication_result=ADAPT_IDLE;view=SMS;
        }
        return true;
    }
    if(view==CALC&&y>=708&&y<756&&x<281){calculate(x<132?16:17);return true;}
    for(unsigned i=0;i<key_count();i++)
        if(is_inside(tool_key(i),x,y)){tool_action(i);return true;}
    return false;
}
