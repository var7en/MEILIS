"""Version 2: copied fixture plus explicit screen-volume tag, never live runtime."""
import contextlib,difflib,hashlib,importlib.util,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'render-v2';out.mkdir();source=out/'source-inputs';shutil.copytree(r/'system/virt-armv7',source,ignore=shutil.ignore_patterns('build','__pycache__'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=out/'work';shutil.copytree(source,work)
layout=(work/'ui/layout.h').read_text();adapted_layout=layout+'\n#ifdef MEILIS_SCREEN_VOLUME\nstatic const char volume_tag[]="MEILUI01'+hashlib.sha256(layout.encode()).hexdigest()+'";\n#endif\n';(work/'ui/layout.h').write_text(adapted_layout)
(out/'layout-tag.diff').write_text(''.join(difflib.unified_diff(layout.splitlines(True),adapted_layout.splitlines(True),fromfile='live/ui/layout.h',tofile='test-only/ui/layout.h')))
original=(work/'ramfb.c').read_text();needle='        pointer_active = pointer_init();\n        draw(pool);';assert original.count(needle)==1
fixture='''        pointer_active = pointer_init();
        /* Test-only legal synthetic position, no adjudication/controller/render stubs. */
        if(portrait){
            setup_board(&games[0],false);
            for(unsigned i=0;i<64;i++)games[0].sq[i]=0;
            games[0].sq[60]=KING;games[0].sq[4]=-KING;games[0].sq[58]=BISHOP;
            game_mode[0]=draft_mode[0]=2;player[0]=0;inverted[0]=menu_open[0]=false;
            saved_moves[0]=0;slots[4]=CHESS;view=CHESS;dark=automatic=false;
        }
        draw(pool);'''
adapted=original.replace(needle,fixture);(work/'ramfb.c').write_text(adapted);(out/'fixture.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),adapted.splitlines(True),fromfile='live/ramfb.c',tofile='test-only/ramfb.c')))
sys.path.insert(0,str(work));spec=importlib.util.spec_from_file_location('image',work/'image.py');image=importlib.util.module_from_spec(spec);spec.loader.exec_module(image)
os.environ['PATH']='/opt/homebrew/bin:'+os.environ['PATH'];os.environ['PYTHONDONTWRITEBYTECODE']='1'
for i in [1,2]:
 directory=out/f'build{i}';directory.mkdir()
 with (out/f'build{i}.stdout').open('w') as log,contextlib.redirect_stdout(log):image.build(directory,screen_volume=True)
assert sha(out/'build1/meilis.elf')==sha(out/'build2/meilis.elf')
records=[];results=[]
def execute(label,mode,elf):
 cmd=[sys.executable,'-B',str(s/'worker.py'),str(elf),str(out/label),mode,str(work)];p=subprocess.run(cmd,capture_output=True,text=True,timeout=240)
 (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr);records.append(dict(label=label,command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');return p
for mode in ['none','disk']:
 for i in [1,2]:
  label=mode+str(i);p=execute(label,mode,out/f'build{i}/meilis.elf');assert p.returncode==0,(label,p.stdout,p.stderr)
  results.append(json.loads((out/label/'result.json').read_text()))
 assert results[-1]['frames']==results[-2]['frames'],mode
mut=out/'mutant-work';shutil.copytree(work,mut);p=mut/'ui/games.h';text=p.read_text();old='b->end==CHESS_DEAD_MATERIAL?"Ничья: нет материала"';new='b->end==CHESS_DEAD_MATERIAL?"Пат. Ничья"';assert text.count(old)==1;p.write_text(text.replace(old,new))
oldroot=image.ROOT;image.ROOT=mut;directory=out/'mutant-build';directory.mkdir()
with (out/'mutant-build.stdout').open('w') as log,contextlib.redirect_stdout(log):image.build(directory,screen_volume=True)
image.ROOT=oldroot;p=execute('text-mutant','none',directory/'meilis.elf');assert p.returncode!=0 and 'status pixel mismatch' in p.stderr and "'draw'" in p.stderr,p.stderr
for n,h in hashes.items():
 assert sha(source/n)==h and sha(r/'system/virt-armv7'/n)==h,n
 if n not in ['ramfb.c','ui/layout.h']:assert sha(work/n)==h,n
assert (work/'ramfb.c').read_text()==adapted and (work/'ui/layout.h').read_text()==adapted_layout
(out/'result.json').write_text(json.dumps(dict(result='PASS',live_runtime_changes=False,captured_files=len(hashes),builds_identical=True,elf_sha256=sha(out/'build1/meilis.elf'),real_renderer=True,test_fixture_only_adapter=True,volume_tag_adapter=True,exact_game_headers=True,cold_runs=4,disk_modes=['none','disk'],full_frames_equal_per_mode=True,status_pixel_oracle=True,compiled_assertion_mutants=1,mutant_reached_actual_draw=True,live_sources_unchanged=True,not_verified=['physical/AppKit/package/device','arbitrary theme/style/scale','full chess legality/dead solver/tournament/persistence','process isolation/independent review']),indent=2)+'\n');print('PASS real renderer: identical builds, four QMP runs, exact atlas pixels/lifecycle/no-write and compiled wrong-text mutant')
