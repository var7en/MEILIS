"""Copied legal fixtures; real UI/kernel/virtio input, read-only QMP RAM probes."""
import contextlib,difflib,hashlib,importlib.util,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'pointer-v1';out.mkdir();source=out/'source-inputs';shutil.copytree(r/'system/virt-armv7',source,ignore=shutil.ignore_patterns('build','__pycache__'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work)
layout=(work/'ui/layout.h').read_text();adapted_layout=layout+'\n#ifdef MEILIS_SCREEN_VOLUME\nstatic const char volume_tag[]="MEILUI01'+hashlib.sha256(layout.encode()).hexdigest()+'";\n#endif\n';(work/'ui/layout.h').write_text(adapted_layout)
original=(work/'ramfb.c').read_text();needle='        pointer_active = pointer_init();\n        draw(pool);';assert original.count(needle)==1
fixture='''        pointer_active = pointer_init();
        if(portrait){
            for(unsigned ck=0;ck<2;ck++){
                setup_board(&games[ck],ck);
                game_mode[ck]=draft_mode[ck]=2;player[ck]=0;inverted[ck]=menu_open[ck]=false;
                remember_move(ck,&games[ck]);
                play(&games[ck],ck,ck?40:52,ck?33:36,QUEEN);
            }
            start_search(&games[1],true,3,123);
            for(unsigned i=0;i<17;i++)search_node();
            slots[4]=CHESS;slots[5]=CHECKERS;view=CHESS;dark=automatic=false;
        }
        draw(pool);'''
adapted=original.replace(needle,fixture);(work/'ramfb.c').write_text(adapted)
for name,before,after in [('ramfb.c',original,adapted),('ui/layout.h',layout,adapted_layout)]:
 (out/(Path(name).name+'.diff')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='live/'+name,tofile='test-only/'+name)))
sys.path.insert(0,str(work));spec=importlib.util.spec_from_file_location('image',work/'image.py');image=importlib.util.module_from_spec(spec);spec.loader.exec_module(image);os.environ['PATH']='/opt/homebrew/bin:'+os.environ['PATH'];os.environ['PYTHONDONTWRITEBYTECODE']='1'
for i in [1,2]:
 d=out/f'build{i}';d.mkdir()
 with (out/f'build{i}.stdout').open('w') as log,contextlib.redirect_stdout(log):image.build(d,screen_volume=True)
assert sha(out/'build1/meilis.elf')==sha(out/'build2/meilis.elf');records=[];results=[]
for mode in ['none','disk']:
 for i in [1,2]:
  label=mode+str(i);cmd=[sys.executable,'-B',str(s/'pointer-worker.py'),str(out/f'build{i}/meilis.elf'),str(out/label),mode,str(work)];p=subprocess.run(cmd,capture_output=True,text=True,timeout=360)
  (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr);records.append(dict(label=label,command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');assert p.returncode==0,(label,p.stdout,p.stderr)
  results.append(json.loads((out/label/'result.json').read_text()))
 assert results[-1]['snapshots']==results[-2]['snapshots'] and results[-1]['frames']==results[-2]['frames'],mode
for n,h in hashes.items():
 assert sha(source/n)==h and sha(r/'system/virt-armv7'/n)==h,n
 if n not in ['ramfb.c','ui/layout.h']:assert sha(work/n)==h,n
(out/'result.json').write_text(json.dumps(dict(result='PASS',cold_runs=4,builds_identical=True,elf_sha256=sha(out/'build1/meilis.elf'),source_files=len(hashes),copied_adaptations=['ramfb.c legal fixture/paused search','ui/layout.h volume tag'],headers_exact=True,read_only_QMP_ram_probe=True,real_UI_kernel_pointer=True,physical_input=False,process_security_enforcement=False),indent=2)+'\n');print('PASS4 actual QMP routes/RAM readbacks, two identical builds, Home/Close/remove cross-game ownership')
