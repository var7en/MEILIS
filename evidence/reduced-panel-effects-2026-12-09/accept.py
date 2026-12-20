"""One-shot copied-source host/mutant/build/regression campaign."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
out=stage/'acceptance-v4';out.mkdir(exist_ok=False)
guest=root/'system/virt-armv7'
ignore=shutil.ignore_patterns('build','__pycache__')
shutil.copytree(guest,out/'source-inputs',ignore=ignore)
shutil.copytree(out/'source-inputs',out/'work')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs={str(p.relative_to(out/'source-inputs')):sha(p) for p in sorted((out/'source-inputs').rglob('*')) if p.is_file()}
(out/'source-hashes.json').write_text(json.dumps(inputs,indent=2)+'\n')
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PATH='/opt/homebrew/bin:'+os.environ['PATH'])
work=out/'work';reference=stage/'before/system/virt-armv7/ui/panels.h'
def run(name,argv,expected=0):
    r=subprocess.run(argv,cwd=work,env=env,capture_output=True,text=True)
    (out/(name+'.stdout')).write_text(r.stdout);(out/(name+'.stderr')).write_text(r.stderr)
    (out/(name+'.json')).write_text(json.dumps(dict(argv=list(map(str,argv)),returncode=r.returncode),indent=2)+'\n')
    assert r.returncode==expected,(name,r.returncode,r.stdout[-1000:],r.stderr[-1500:])
    return r
script=work/'ui/test_reduced_effects_host.py'
for name in ['host-first','host-repeat']:
    run(name,[sys.executable,'-B',str(script),'--out',str(out/name),'--reference-panels',str(reference)])
mutants={
 'no-render-bypass':('ui/panels.h','if(reduced_effects){rectangle(b,BACKGROUND);return;}','if(false){rectangle(b,BACKGROUND);return;}'),
 'wrong-opaque-colour':('ui/panels.h','if(reduced_effects){rectangle(b,BACKGROUND);return;}','if(reduced_effects){rectangle(b,INK);return;}'),
 'settings-stuck-on':('ui/settings.h','reduced_effects=!reduced_effects;','reduced_effects=true;'),
 'panel-stuck-on':('ui/panels.h','else reduced_effects=!reduced_effects;','else reduced_effects=true;'),
 'config-loss':('ui/panels.h','else reduced_effects=!reduced_effects;','else {reduced_effects=!reduced_effects;effects[0]=0;material=0;}'),
 'unwanted-persistence':('ui/panels.h','else reduced_effects=!reduced_effects;','else {reduced_effects=!reduced_effects;emit_layout();}'),
 'default-on':('ui/phone.h','static bool reduced_effects;','static bool reduced_effects=true;'),
}
results={}
for name,(path,old,new) in mutants.items():
    p=work/path;original=p.read_text();assert original.count(old)==1
    mutant=original.replace(old,new);(out/(name+'.source')).write_text(mutant)
    try:
        p.write_text(mutant)
        r=subprocess.run([sys.executable,'-B',str(script),'--out',str(out/name),'--reference-panels',str(reference)],cwd=work,env=env,capture_output=True,text=True)
        (out/(name+'.stdout')).write_text(r.stdout);(out/(name+'.stderr')).write_text(r.stderr)
        binary=out/name/'actual-effects'
        assert binary.exists() and r.returncode!=0 and 'Assertion failed:' in r.stderr,(name,r.stdout,r.stderr)
        results[name]=dict(compiled=True,assertion_failure=True,returncode=r.returncode,source_sha256=sha(out/(name+'.source')))
    finally:p.write_text(original)
run('host-restored',[sys.executable,'-B',str(script),'--out',str(out/'host-restored'),'--reference-panels',str(reference)])
for n,h in inputs.items():assert sha(work/n)==h,n
# Real guest regression in the disposable source tree, never canonical output.
run('regression',[sys.executable,'-B',str(work/'image.py'),'test','--out',str(out/'regression-build')])
assert 'RESULT: 32/32 QEMU checks plus persistence;' in (out/'regression.stdout').read_text()
sys.path.insert(0,str(work));sys.path.insert(0,str(root/'OS-BUILDER/src-tauri/src/builders'))
import image,phone_project
config=json.loads((root/'evidence/controls-navigation-2026-12-08/fixture/config.json').read_text())
config.update(effects=[75,80,65,90],controls=dict(style=0,material=3,strength=89,tiles=[1,2,3,4,5,6]))
fixture=out/'fixture';fixture.mkdir();(fixture/'config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
(work/'ui/layout.h').write_text(phone_project.header(config))
# Build subprocess to capture exact command/toolchain output and avoid parent global state.
code='import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);import image;image.build(Path(sys.argv[2]),screen_volume=True)'
run('fixture-build',[sys.executable,'-B','-c',code,str(work),str(fixture)])
for mode in ['with-volume','without-volume']:
    argv=[sys.executable,'-B',str(work/'ui/test_reduced_effects_input.py'),str(fixture/'meilis.elf'),str(fixture/'config.json'),'--out',str(out/mode)]
    if mode=='without-volume':argv+=['--without-volume']
    run(mode,argv)
repeat=out/'fixture-repeat';repeat.mkdir()
run('fixture-repeat-build',[sys.executable,'-B','-c',code,str(work),str(repeat)])
built={p.name:sha(p) for p in fixture.iterdir() if p.is_file() and p.name!='config.json'}
assert built=={p.name:sha(p) for p in repeat.iterdir() if p.is_file()}
(out/'reproducibility.json').write_text(json.dumps(dict(result='PASS',files=built),indent=2)+'\n')
for name in ['runtime','organizer','tile_groups']:
    run('legacy-'+name+'-host',[sys.executable,'-B',str(work/f'ui/test_{name}_host.py'),'--out',str(out/('legacy-'+name+'-host'))])
for name in ['runtime','organizer','tile_groups']:
    run('legacy-'+name+'-input',[sys.executable,'-B',str(work/f'ui/test_{name}_input.py'),str(fixture/'meilis.elf'),str(fixture/'config.json'),'--out',str(out/('legacy-'+name+'-input'))])
plain_config=json.loads((root/'evidence/controls-navigation-2026-12-08/fixture/config.json').read_text())
(work/'ui/layout.h').write_text(phone_project.header(plain_config))
controls=out/'controls-fixture';controls.mkdir();(controls/'config.json').write_text(json.dumps(plain_config,indent=2)+'\n')
run('controls-fixture-build',[sys.executable,'-B','-c',code,str(work),str(controls)])
run('legacy-controls',[sys.executable,'-B',str(work/'ui/test_controls.py'),str(controls/'meilis.elf'),str(controls/'config.json'),'--legacy-elf',str(root/'evidence/settings-readiness-2026-12-07/device-final/meilis.elf'),'--capture-dir',str(out/'legacy-controls')])
result=dict(result='PASS',full_host_runs=3,transitions_per_host_run=100000,compiled_assertion_mutants=results,qemu_regression=32,persistence_regression=True,reproducibility=True,directed_qemu=['with-volume','without-volume'],reduced_navigation_combinations_per_mode=9,reduced_group_routes_per_mode=3,legacy_host_suites=3,legacy_input_suites=3,legacy_style_navigation_combinations=9,identical_fixture_files=len(built),source_files=len(inputs),independent_review=False)
(out/'acceptance.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
