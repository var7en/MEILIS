import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'guest-v2';out.mkdir();source=out/'source-inputs';source.mkdir();records=[]
for n in ['rules.h','bot.h','games.h','pieces.h','test_dead_material.c']:
 shutil.copyfile(r/'system/virt-armv7/ui'/n,source/n)
for n in ['guest_support.h','guest_support.c','guest_start.S','guest.ld']:
 shutil.copyfile(r/'system/virt-armv7/experiments/ipc'/n,source/n)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={p.name:sha(p) for p in source.iterdir()}
text=(source/'test_dead_material.c').read_text();old='#include <stdio.h>\n#include <string.h>\n#include <assert.h>'
new='''#include <stddef.h>
#include "guest_support.h"
static size_t strlen(const char *s){size_t n=0;while(s[n])n++;return n;}
static char *strcpy(char *d,const char *s){char *p=d;while((*p++=*s++)){}return d;}
static int strcmp(const char *a,const char *b){while(*a&&*a==*b){a++;b++;}return (unsigned char)*a-(unsigned char)*b;}
'''
assert text.count(old)==1;text=text.replace(old,new)
old='printf("PASS dead material: %u predicate/leaf checks, transitions, promotion, stalemate/mate/draughts, actual bot/controller/undo/no-save\\n",checks);'
assert text.count(old)==1;text=text.replace(old,'puts("DEAD MATERIAL ARM predicate/bot/controller PASS");')
assert text.count('int main(void)')==1;text=text.replace('int main(void)','int run_test(void)')
text+='\nvoid guest_main(void){guest_exit((unsigned)run_test());}\n'
(source/'guest_test.c').write_text(text)
def run(label,cmd):
 cmd=list(map(str,cmd));p=subprocess.run(cmd,capture_output=True,timeout=180)
 (out/(label+'.stdout')).write_bytes(p.stdout);(out/(label+'.stderr')).write_bytes(p.stderr)
 records.append(dict(label=label,command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
 assert p.returncode==0 and not p.stderr,(label,p.returncode,p.stderr.decode(errors='replace'));return p.stdout
clang=run('clang',['xcrun','--find','clang']).decode().strip()
sysroot=Path(run('sysroot',[Path.home()/'.cargo/bin/rustc','--print','sysroot']).decode().strip());lld=sysroot/'lib/rustlib/aarch64-apple-darwin/bin/rust-lld'
qemu=shutil.which('qemu-system-arm',path='/opt/homebrew/bin:'+os.environ['PATH']);assert qemu
elfs=[]
for build in ['first','repeat']:
 d=out/build;d.mkdir();objects=[]
 for n in ['guest_test.c','guest_support.c','guest_start.S']:
  obj=d/(n+'.o');flags=[clang,'--target=armv7-none-eabi','-mcpu=cortex-a15','-marm','-mfloat-abi=soft','-ffreestanding','-fno-builtin','-fno-stack-protector','-O2','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-mno-unaligned-access','-I',source]
  if n.endswith('.c'):flags+=['-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function']
  run(build+'-'+n,flags+['-c',source/n,'-o',obj]);objects.append(obj)
 elf=d/'dead-material.elf';run(build+'-link',[lld,'-flavor','gnu','-m','armelf','--no-undefined','-T',source/'guest.ld',*objects,'-o',elf]);elfs.append(elf)
assert elfs[0].read_bytes()==elfs[1].read_bytes()
logs=[]
for i,elf in enumerate(elfs):
 log=run('qemu-'+str(i+1),[qemu,'-machine','virt,secure=off,virtualization=off','-cpu','cortex-a15','-m','64M','-display','none','-serial','stdio','-monitor','none','-nic','none','-no-reboot','-semihosting-config','enable=on,target=native','-kernel',elf])
 assert log==b'DEAD MATERIAL ARM predicate/bot/controller PASS\n';logs.append(log)
assert logs[0]==logs[1]
for n,h in hashes.items():assert sha(source/n)==h
(out/'result.json').write_text(json.dumps(dict(result='PASS',builds_identical=True,cold_runs=2,exact_game_headers=True,test_adapter='libc/assert/output only; predicate/transition/bot/controller test bodies unchanged',ui_platform_stubs=True,privileged_directed_harness=True,elf_sha256=sha(elfs[0]),source_hashes=hashes),indent=2)+'\n');print('PASS two identical directed ARM builds and QEMU runs, exact game headers')
