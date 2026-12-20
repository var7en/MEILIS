"""Opt-in exact-source calendar/date host test; outputs must be a fresh private path."""
import argparse
from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path
import subprocess


def section(text, start, end):
    assert text.count(start) == text.count(end) == 1, (start, end)
    return start + text.split(start, 1)[1].split(end, 1)[0]


def prepare(source, out):
    out.mkdir(parents=True, exist_ok=False)
    raw = source.read_bytes()
    tools = raw.decode()
    origin, end = date(1970, 1, 1), date(2106, 1, 1)
    rows = []
    current = origin
    while current < end:
        nxt = date(current.year + (current.month == 12), current.month % 12 + 1, 1)
        first = date(current.year, current.month, 1)
        rows.append((current.year, current.month, current.day, current.weekday(),
                     (first - origin).days, (nxt - first).days))
        current += timedelta(days=1)
    assert len(rows) == 49673
    corpus = '\n'.join(' '.join(map(str, row)) for row in rows) + '\n'
    (out / 'days.txt').write_text(corpus)
    program = r'''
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
'''
    program += section(tools, 'static char *put_uint(', 'static char *put_time(')
    program += section(tools, 'struct date {', 'static unsigned day,')
    program += section(tools, 'static void calendar_ui(', '#include "organizer_ui.h"')
    program += r'''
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
'''
    (out / 'actual-calendar.c').write_text(program)
    (out / 'tools.h').write_bytes(raw)
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(out.iterdir()) if p.is_file()}
    (out / 'source-hashes.json').write_text(json.dumps(hashes, indent=2) + '\n')
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path(__file__).with_name('tools.h'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--compile-only', action='store_true')
    args = parser.parse_args()
    out = args.out.resolve()
    hashes = prepare(args.source.resolve(), out)
    cmd = ['clang', '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror',
           '-Wno-unused-function', '-Wno-unused-variable', '-fsanitize=address,undefined',
           '-fno-omit-frame-pointer', str(out / 'actual-calendar.c'), '-o', str(out / 'test')]
    built = subprocess.run(cmd, capture_output=True, timeout=120)
    (out / 'compile.stdout').write_bytes(built.stdout)
    (out / 'compile.stderr').write_bytes(built.stderr)
    assert built.returncode == 0, built.stderr.decode()
    if args.compile_only:
        return
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',
               UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    result = subprocess.run([str(out / 'test')], cwd=out, env=env, capture_output=True, timeout=300)
    (out / 'stdout').write_bytes(result.stdout)
    (out / 'stderr').write_bytes(result.stderr)
    assert result.returncode == 0 and b'PASS' in result.stdout and not result.stderr, (
        result.returncode, result.stdout.decode(), result.stderr.decode())
    assert all(hashlib.sha256((out / n).read_bytes()).hexdigest() == h for n, h in hashes.items())
    (out / 'result.json').write_text(json.dumps(dict(result='PASS', source_hashes=hashes,
        reference_days=49673, months_each_direction=1632, output=result.stdout.decode(),
        source_snapshot_unchanged=True, sanitizers='ASan/UBSan, leak detection disabled'), indent=2) + '\n')
    print(result.stdout.decode(), end='')


if __name__ == '__main__':
    main()
