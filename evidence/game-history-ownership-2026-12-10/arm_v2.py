"""Same full history test on ARM; libc/assert/entry/output adapter only."""
import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'arm-v2';out.mkdir();source=out/'source-inputs';source.mkdir();records=[]
for n in ['rules.h','bot.h','games.h','pieces.h','test_game_history.c']:shutil.copy2(r/'system/virt-armv7/ui'/n,source/n)
for n in ['guest_support.h','guest_support.c','guest_start.S','guest.ld']:shutil.copy2(r/'system/virt-armv7/experiments/ipc'/n,source/n)
support=source/'guest_support.c';support.write_text(support.read_text()+'\nvoid __aeabi_memcpy4(void *dst,const void *src,size_t size){(void)memcpy(dst,src,size);}\n')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={p.name:sha(p) for p in sorted(source.iterdir())};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
text=(source/'test_game_history.c').read_text();old='#include <stdio.h>\n#include <string.h>\n#include <assert.h>';assert text.count(old)==1;text=text.replace(old,'#include <stddef.h>\n#include "guest_support.h"')
old='''int main(int argc,char **argv){
    if(argc==2){
        assert(strlen(argv[1])==1&&argv[1][0]>='0'&&argv[1][0]<='3');
        int n=argv[1][0]-'0';ownership(n&1,n&2,true);
    }else{
        assert(argc==1);'''
assert text.count(old)==1;text=text.replace(old,'int run_test(void){\n    {')
old='printf("PASS game history and search ownership: %u grouped checks\\n",checks);';assert text.count(old)==1;text=text.replace(old,'assert(checks==26800);puts("GAME HISTORY ARM 26800 grouped checks PASS");')
text+='\nvoid guest_main(void){guest_exit((unsigned)run_test());}\n';(source/'guest_test.c').write_text(text)
def run(label,cmd):
 cmd=list(map(str,cmd));p=subprocess.run(cmd,capture_output=True,timeout=240);(out/(label+'.stdout')).write_bytes(p.stdout);(out/(label+'.stderr')).write_bytes(p.stderr);records.append(dict(label=label,command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');assert p.returncode==0 and not p.stderr,(label,p.returncode,p.stderr.decode(errors='replace'));return p.stdout
clang=run('clang',['xcrun','--find','clang']).decode().strip();sysroot=Path(run('sysroot',[Path.home()/'.cargo/bin/rustc','--print','sysroot']).decode().strip());lld=sysroot/'lib/rustlib/aarch64-apple-darwin/bin/rust-lld';qemu=shutil.which('qemu-system-arm',path='/opt/homebrew/bin:'+os.environ['PATH']);assert qemu
elfs=[]
for build in ['first','repeat']:
 d=out/build;d.mkdir();objects=[]
 for n in ['guest_test.c','guest_support.c','guest_start.S']:
  obj=d/(n+'.o');flags=[clang,'--target=armv7-none-eabi','-mcpu=cortex-a15','-marm','-mfloat-abi=soft','-ffreestanding','-fno-builtin','-fno-stack-protector','-O2','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-mno-unaligned-access','-I',source]
  if n.endswith('.c'):flags+=['-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function']
  run(build+'-'+n,flags+['-c',source/n,'-o',obj]);objects.append(obj)
 elf=d/'game-history.elf';run(build+'-link',[lld,'-flavor','gnu','-m','armelf','--no-undefined','-T',source/'guest.ld',*objects,'-o',elf]);elfs.append(elf)
assert elfs[0].read_bytes()==elfs[1].read_bytes()
for i,elf in enumerate(elfs):
 log=run('qemu-'+str(i+1),[qemu,'-machine','virt,secure=off,virtualization=off','-cpu','cortex-a15','-m','64M','-display','none','-serial','stdio','-monitor','none','-nic','none','-no-reboot','-semihosting-config','enable=on,target=native','-kernel',elf]);assert log==b'GAME HISTORY ARM 26800 grouped checks PASS\n',log
for n,h in hashes.items():assert sha(source/n)==h
(out/'result.json').write_text(json.dumps(dict(result='PASS',source_hashes=hashes,builds_identical=True,cold_runs=2,grouped_checks=26800,elf_sha256=sha(elfs[0]),exact_game_headers=True,test_adapter='libc/assert/output/entry selecting full case only',ui_platform_stubs=True,privileged_directed_harness=True),indent=2)+'\n');print('PASS two identical directed ARM builds/cold QEMU26800 grouped checks; drawing/platform stubs, not physical/rendering acceptance')
