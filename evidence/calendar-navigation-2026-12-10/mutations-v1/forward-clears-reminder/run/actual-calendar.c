
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
struct box {unsigned x,y,w,h;};
static unsigned draw_calls,alarm_draws,alarm_actions,opened,blurred;
static const unsigned INK=1,FOCUS=2,BACKGROUND=3;
static bool android;
static uint32_t now=1800000000;
static unsigned day,shown_month,alarm_min[2],due_min[2];
static bool past,typing_note;
static unsigned note_bytes;
struct editor_stub {unsigned marker;};
struct organizer_stub {unsigned marker;};
static struct editor_stub editor={42};
static struct organizer_stub organizer={91};
enum {ORG_EVENT=2};
static void te_blur(struct editor_stub *e){e->marker=0;blurred++;}
static void ou_open(struct organizer_stub *s,unsigned kind){assert(kind==ORG_EVENT);s->marker=kind;opened++;}
static void text(unsigned x,unsigned y,const char *s,unsigned scale,unsigned color){
    (void)s;(void)scale;(void)color;assert(x<480&&y<773);draw_calls++;
}
static void centered(unsigned x,unsigned y,const char *s,unsigned scale,unsigned color){text(x,y,s,scale,color);}
static void surface(struct box b,unsigned radius,unsigned color){
    (void)radius;(void)color;assert(b.x+b.w<=480&&b.y+b.h<=773);draw_calls++;
}
static void action_button(unsigned x,unsigned y,unsigned w,const char *s,bool filled){
    (void)s;(void)filled;assert(x+w<=480&&y+48<=773);draw_calls++;
}
static bool is_inside(struct box b,unsigned x,unsigned y){return x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h;}
static void alarm_ui(unsigned index){assert(index==1);alarm_draws++;}
static void alarm_action(unsigned index,unsigned x,unsigned y){assert(index==1);(void)x;(void)y;alarm_actions++;}
static char *put_uint(char *p,unsigned v,unsigned digits_min)
{
    char b[12]; unsigned n=0;
    do {b[n++]='0'+v%10; v/=10;} while(v||n<digits_min);
    while(n) *p++=b[--n];
    *p=0; return p;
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
        if(x>370&&(first.y<2105||(first.y==2105&&first.m<12))){shown_month+=count;due_min[1]=0;}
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

static unsigned checks;
static void untouched(unsigned selected,bool expected_past){
    assert(day==selected&&now==1800000000&&past==expected_past&&!typing_note&&note_bytes==4);
    assert(alarm_min[0]==11&&alarm_min[1]==12&&due_min[0]==13&&due_min[1]==14);
    assert(editor.marker==42&&organizer.marker==91&&!opened&&!blurred&&!alarm_actions);checks++;
}
static void seed(unsigned month){
    day=12345;shown_month=month;past=true;typing_note=false;note_bytes=4;
    alarm_min[0]=11;alarm_min[1]=12;due_min[0]=13;due_min[1]=14;
    editor.marker=42;organizer.marker=91;opened=blurred=alarm_actions=alarm_draws=draw_calls=0;
}
static unsigned day_of(unsigned year,unsigned month){
    unsigned d=0;
    for(unsigned y=1970;y<year;y++)d+=337+days(y,2);
    for(unsigned m=1;m<month;m++)d+=days(year,m);
    return d;
}
static void late_month(unsigned month){
    assert(month>=1&&month<=11);seed(day_of(2105,month));
    unsigned before=shown_month;calendar_ui(false,400,90);
    assert(shown_month==before+days(2105,month));untouched(12345,true);
}
int main(int argc,char **argv){
    if(argc==2){
        assert(argv[1][0]>='1'&&argv[1][0]<='9');
        unsigned m=(unsigned)(argv[1][0]-'0');
        if(argv[1][1]){assert(argv[1][0]=='1'&&(argv[1][1]=='0'||argv[1][1]=='1')&&!argv[1][2]);m=10+(unsigned)(argv[1][1]-'0');}
        late_month(m);puts("PASS calendar late-year month advance");return 0;
    }
    assert(argc==1);FILE *corpus=fopen("days.txt","r");assert(corpus);
    unsigned y,m,d,dow,first,count,index=0;
    while(fscanf(corpus,"%u %u %u %u %u %u",&y,&m,&d,&dow,&first,&count)==6){
        struct date got=from_day(index);assert(got.y==y&&got.m==m&&got.d==d&&days(y,m)==count);
        char actual[16],expected[16];date_text(actual,index);
        assert(snprintf(expected,sizeof expected,"%02u.%02u.%04u",d,m,y)==10);
        assert(!strcmp(actual,expected)&&strlen(actual)==10);checks++;
        seed(first);unsigned pos=dow+7*((d-1+(first+3)%7)/7);
        unsigned x=24+62*(pos%7)+30,top=160+44*(pos/7);
        calendar_ui(false,x,top+20);assert(day==index);untouched(index,false);
        unsigned old=day;calendar_ui(true,0,0);assert(draw_calls&&alarm_draws==1&&day==old&&shown_month==first);untouched(old,false);
        ++index;
    }
    assert(feof(corpus)&&!ferror(corpus)&&fclose(corpus)==0&&index==49673);
    seed(0);unsigned month=0;
    for(unsigned year=1970;year<=2105;year++)for(unsigned mon=1;mon<=12;mon++){
        assert(shown_month==day_of(year,mon));calendar_ui(false,400,90);
        if(year==2105&&mon==12)assert(shown_month==day_of(year,mon));
        else assert(shown_month==day_of(year,mon)+days(year,mon));
        untouched(12345,true);month++;checks++;
    }
    assert(month==1632);
    for(unsigned year=2105;;year--){
        for(unsigned mon=12;mon;mon--){
            assert(shown_month==day_of(year,mon));unsigned before=shown_month;
            calendar_ui(false,60,90);
            if(year==1970&&mon==1)assert(!shown_month);else assert(shown_month==before-from_day(before-1).d);
            untouched(12345,true);checks++;
        }
        if(year==1970)break;
    }
    for(unsigned i=0;i<20;i++){calendar_ui(false,60,90);assert(!shown_month);untouched(12345,true);}
    shown_month=day_of(2105,12);
    for(unsigned i=0;i<20;i++){calendar_ui(false,400,90);assert(shown_month==day_of(2105,12));untouched(12345,true);}
    for(unsigned mon=1;mon<12;mon++)late_month(mon);
    seed(day_of(2000,2));unsigned old=shown_month;
    const unsigned edge[][2]={{60,68},{60,117},{400,68},{400,117},{240,90}};
    for(unsigned i=0;i<sizeof edge/sizeof *edge;i++){calendar_ui(false,edge[i][0],edge[i][1]);assert(shown_month==old);}
    seed(0);calendar_ui(false,100,460);assert(opened==1&&blurred==1&&organizer.marker==ORG_EVENT&&!editor.marker);
    seed(0);calendar_ui(false,300,460);assert(typing_note&&!opened&&!blurred);
    printf("PASS calendar navigation: %u grouped checks, 49673 reference days, 1632 months each direction\n",checks);
}
