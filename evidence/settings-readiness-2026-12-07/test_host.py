"""Run current policy/game tests and the actual settings-history prefix under ASan/UBSan."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
ui = root / 'system/virt-armv7/ui'
with tempfile.TemporaryDirectory(prefix='meilis-host-', dir='/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode') as td:
    work = Path(td)
    prefix = (ui / 'settings.h').read_text().split('static enum adaptive_service service_selected;', 1)[0]
    history = work / 'history.c'
    history.write_text('#include <assert.h>\n' + prefix + r'''
int main(void) {
    gw=gh=0;assert(gw==gh);
    settings_reset(0);settings_open(12);settings_open(13);
    assert(section==13&&settings_depth==2);
    settings_open(12);assert(section==12&&settings_depth==1);
    settings_open(8);settings_open(12);assert(settings_depth==1);
    settings_back();assert(section==0&&settings_depth==0);
    settings_back();assert(section==0);
    settings_open(1);settings_open(10);settings_back();assert(section==1);
    settings_reset(0);
    for(unsigned i=1;i<=32;i++){settings_open(i);assert(settings_depth<=8);}
    assert(section==32&&settings_depth==8);
    for(unsigned i=0;i<8;i++)settings_back();
    assert(section==0&&settings_depth==0);
    for(unsigned i=0;i<100000;i++){
        settings_open(12);settings_open(13);settings_open(12);
        settings_open(8);settings_open(12);settings_back();
        assert(section==0&&settings_depth==0);
    }
    settings_reset(6);settings_open(6);assert(section==6&&settings_depth==0);
    settings_back();assert(section==0);
}
''')
    for name, source in [('adaptive', ui/'test_adaptive.c'), ('rules', ui/'test_rules.c'), ('games', ui/'test_games.c'), ('history', history)]:
        binary = work / name
        flags = ['-Wno-unused-function'] if name == 'games' else []
        subprocess.run(['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', *flags, '-O1', '-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer', str(source), '-o', str(binary)], check=True)
        subprocess.run([str(binary)], check=True)
        print(f'PASS {name}: strict Clang + ASan/UBSan', flush=True)
print('RESULT: four host suites including settings history overflow/cycles PASS')
