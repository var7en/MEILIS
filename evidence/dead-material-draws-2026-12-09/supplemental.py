"""Read-only structural/metric checks and extra signed-byte input cases."""
import difflib,hashlib,json,os,re,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'supplemental-v1';out.mkdir();ui=out/'ui';shutil.copytree(s/'host-final-v2/ui',ui)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in json.loads((s/'host-final-v2/source-hashes.json').read_text()).items():assert sha(ui/n)==h and sha(r/'system/virt-armv7/ui'/n)==h,n
rules=(ui/'rules.h').read_text();before=(s/'before/system/virt-armv7/ui/rules.h').read_text()
board=lambda text:re.search(r'struct board \{.*?\n\};',text,re.S)[0]
assert board(rules)==board(before)
for n in ['rules.h','bot.h','games.h']:
 old=(s/'before/system/virt-armv7/ui'/n).read_text();new=(ui/n).read_text()
 (out/(n+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='before/'+n,tofile='after/'+n)))
# Match the real atlas at text size 2 and the current glyph_for mapping.
font=r/'system/virt-armv7/ui/font_atlas.h';text=font.read_text();head=text.split('};',1)[0]
glyphs=[list(map(int,g)) for g in re.findall(r'\{\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\}',head)]
assert len(glyphs)==4*161
message='Ничья: нет материала';x=24;min_x=480;max_x=0;min_y=800;max_y=0
for ch in message:
 c=ord(ch);idx=95+c-1040 if 1040<=c<=1103 else 159 if c==1025 else 160 if c==1105 else (c if 32<=c<=126 else ord('?'))-32
 off,left,top,width,height,advance=glyphs[2*161+idx]
 if width and height:min_x=min(min_x,x+left);max_x=max(max_x,x+left+width);min_y=min(min_y,160+top);max_y=max(max_y,160+top+height)
 x+=advance
assert min_x>=24 and max_x<=456 and max_y<190 and min_y>=120,(min_x,max_x,min_y,max_y)
code='''#define main original_main
#include "test_dead_material.c"
#undef main
int main(void){
    unsigned cases=0;
    for(int p=-128;p<=127;p++)for(int side=-1;side<=1;side+=2){
        struct board b=empty_board();b.side=side;b.sq[20]=(signed char)p;
        expect_material(&b,p==0||p==BISHOP||p==-BISHOP||p==KNIGHT||p==-KNIGHT);cases++;
    }
    struct board b=empty_board();b.sq[20]=BISHOP;b.sq[29]=BISHOP;b.sq[38]=-BISHOP;
    expect_material(&b,true);b.sq[38]=0;b.sq[39]=-BISHOP;expect_material(&b,false);
    b=empty_board();b.sq[58]=BISHOP;b.sq[57]=-BISHOP;
    assert(legal_chess(&b,60,59));play(&b,false,60,59,QUEEN);assert(!b.end);
    b=empty_board();b.sq[58]=BISHOP;b.sq[57]=KNIGHT;
    assert(legal_chess(&b,60,59));play(&b,false,60,59,QUEEN);assert(!b.end);
    printf("PASS supplemental signed-byte values: %u; extra bishops and negative terminal transitions\\n",cases);
}
'''
(ui/'supplemental.c').write_text(code)
flags=['/usr/bin/clang','-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-g','-O1']
records=[]
for label,cmd in [('compile',flags+[str(ui/'supplemental.c'),'-o',str(out/'supplemental')]),('run',[str(out/'supplemental')])]:
 p=subprocess.run(cmd,capture_output=True,text=True,env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1'),timeout=120)
 (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr);records.append(dict(label=label,command=cmd,returncode=p.returncode));assert p.returncode==0,(label,p.stderr)
for n,h in json.loads((s/'host-final-v2/source-hashes.json').read_text()).items():assert sha(ui/n)==h and sha(r/'system/virt-armv7/ui'/n)==h,n
(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');(out/'result.json').write_text(json.dumps(dict(result='PASS',board_declaration_identical=True,signed_byte_cases=512,extra_transitions=True,status=dict(text=message,atlas_sha256=sha(font),size=2,advance=x-24,ink_bounds=[min_x,min_y,max_x,max_y],method='static real glyph metrics; not screenshot/renderer qualification'),end_consumers='read-only source search: rules writer, bot terminal score, games blocking/rendering; no board serialization added'),ensure_ascii=False,indent=2)+'\n');print('PASS supplemental signed-byte classes, negative transitions, board layout declaration and actual status font metrics')
