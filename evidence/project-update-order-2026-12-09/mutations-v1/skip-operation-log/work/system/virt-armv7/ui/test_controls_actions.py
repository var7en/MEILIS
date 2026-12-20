"""Exercise the actual system_tile_action body with strict host sanitizers."""
from pathlib import Path
import subprocess
import tempfile

ui = Path(__file__).resolve().parent
source = (ui / 'settings.h').read_text()
action = source.split('static void system_tile_action(unsigned id)\n', 1)[1].split('static void grid_settings', 1)[0]
program = r'''
#include <assert.h>
#include <stdbool.h>
#include <limits.h>
#include "adaptive.h"
static unsigned pane,view,section,emitted,reset_count;
static bool dark,automatic;
static unsigned char notices[2];
static enum adaptive_service service_selected;
enum { DIAGNOSTICS=2 };
static void flip(void){automatic=false;dark=!dark;}
static void emit_layout(void){emitted++;}
static void settings_reset(unsigned n){section=n;reset_count++;}
static void system_tile_action(unsigned id)
''' + action + r'''
int main(void){
    unsigned invalid[]={0,9,UINT_MAX};
    for(unsigned i=0;i<3;i++){
        pane=4;view=7;section=8;emitted=reset_count=0;
        system_tile_action(invalid[i]);
        assert(pane==4&&view==7&&section==8&&!emitted&&!reset_count);
    }
    for(unsigned first=0;first<128;first++)for(unsigned second=0;second<128;second++){
        notices[0]=first;notices[1]=second;emitted=reset_count=0;
        pane=1;view=7;
        system_tile_action(2);
        unsigned bit=((first|second)&1)?0:1;
        assert(notices[0]==((first&~1u)|bit)&&notices[1]==((second&~1u)|bit));
        assert(emitted==1&&!reset_count&&pane==1&&view==7);
        system_tile_action(2);
        assert((notices[0]&1)==(bit^1)&&(notices[1]&1)==(bit^1));
        assert((notices[0]&~1u)==(first&~1u)&&(notices[1]&~1u)==(second&~1u));
    }
    emitted=reset_count=0;dark=false;automatic=true;
    system_tile_action(1);assert(dark&&!automatic&&emitted==1&&!reset_count);
    system_tile_action(1);assert(!dark&&emitted==2);
    for(unsigned id=3;id<=8;id++){
        emitted=reset_count=0;pane=1;view=7;section=8;
        unsigned first=notices[0],second=notices[1];
        system_tile_action(id);
        assert(!emitted&&reset_count==1&&view==DIAGNOSTICS&&pane==(id==7?2u:0u));
        assert(notices[0]==first&&notices[1]==second);
        assert(section==(id<=4?13u:id==5?5u:id==6?6u:id==8?11u:1u));
        if(id<=4)assert(service_selected==(id==3?ADAPT_WIFI:ADAPT_BLUETOOTH));
    }
}
'''
with tempfile.TemporaryDirectory(prefix='meilis-controls-host-') as td:
    path = Path(td)
    (path / 'actions.c').write_text(program)
    subprocess.run(['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-O1', '-g',
                    '-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-I', str(ui),
                    str(path / 'actions.c'), '-o', str(path / 'actions')], check=True)
    subprocess.run([str(path / 'actions')], check=True)
print('PASS actual tile action: invalid IDs, all 16384 notification pairs, theme, capability routes; ASan/UBSan')
