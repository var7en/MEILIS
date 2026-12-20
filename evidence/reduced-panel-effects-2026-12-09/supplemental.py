"""One-shot copied closure and communications regression; separate new outputs."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
stage=Path(__file__).resolve().parent;root=stage.parents[1]
out=stage/'supplemental-v1';out.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
run=stage/'acceptance-v2';guest=out/'source-inputs/system/virt-armv7'
shutil.copytree(run/'source-inputs',guest)
# Communications exercises runtime, not the changed effects-test script.
for n,h in json.loads((run/'source-hashes.json').read_text()).items():
    assert sha(guest/n)==h
    if not n.startswith('ui/test_'):assert sha(root/'system/virt-armv7'/n)==h,n
for n in ['OS-BUILDER/src-tauri/build.rs','OS-BUILDER/tests/test_embedded_sources.py']:
    p=out/'source-inputs'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,p)
hashes={str(p.relative_to(out/'source-inputs')):sha(p) for p in sorted((out/'source-inputs').rglob('*')) if p.is_file()}
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
fixture=run/'fixture';assert fixture.is_dir()
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PATH='/opt/homebrew/bin:'+os.environ['PATH'])
checks={}
for name,argv in [('embedded',[sys.executable,'-B',str(out/'source-inputs/OS-BUILDER/tests/test_embedded_sources.py'),'--out',str(out/'embedded')])]+[(mode,[sys.executable,'-B',str(guest/'ui/test_communications.py'),str(fixture/'meilis.elf'),str(fixture/'config.json'),'--capture-dir',str(out/mode)]+(['--without-volume'] if mode.endswith('without-volume') else [])) for mode in ['communications-with-volume','communications-without-volume']]:
    r=subprocess.run(argv,cwd=out,env=env,capture_output=True,text=True)
    (out/(name+'.stdout')).write_text(r.stdout);(out/(name+'.stderr')).write_text(r.stderr)
    checks[name]=dict(argv=argv,returncode=r.returncode)
    (out/(name+'.json')).write_text(json.dumps(checks[name],indent=2)+'\n')
    assert r.returncode==0,(name,r.stdout[-1500:],r.stderr[-1500:])
(out/'acceptance.json').write_text(json.dumps(dict(result='PASS',checks=checks,source_files=len(hashes),fixture_elf_sha256=sha(fixture/'meilis.elf'),physical_or_package_acceptance=False),indent=2)+'\n')
print('PASS bundled 57-file closure compile/inspect/boot and communications with/without private volume')
