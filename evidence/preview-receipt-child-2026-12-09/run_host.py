"""Fresh actual crate, exact open_saved adapter with owned cat backend only."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];name=sys.argv[1];assert name in ['baseline-v1','host-v1'];o=s/name;o.mkdir(exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
names=set(json.loads((s/'baseline.json').read_text()))
if name=='host-v1':names.add('OS-BUILDER/src-tauri/src/builders/receipt_child_tests.rs')
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:names.update(str(p.relative_to(r)) for p in (r/directory).rglob('*') if p.is_file())
source=o/'source-inputs'
for n in sorted(names):
 p=source/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,p)
hashes={n:sha(source/n) for n in sorted(names)};(o/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=o/'work';shutil.copytree(source,work)
if name=='baseline-v1':
 p=work/'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs';original=p.read_text();p.write_text(original+'\n#[cfg(all(test, unix))]\nmod receipt_child_tests;\n');shutil.copyfile(s/'receipt_child_tests.rs',p.with_name('receipt_child_tests.rs'))
 (o/'adaptation.json').write_text(json.dumps(dict(only_mod_declaration_and_tests_added=True,original_open_saved_unchanged=True,original_sha256=hashes['OS-BUILDER/src-tauri/src/builders/virtual_machine.rs']),indent=2)+'\n')
temp=o/'temp';temp.mkdir();env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),TMPDIR=str(temp)+'/',PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0');records=[]
for i in range(1,2 if name=='baseline-v1' else 4):
 cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib']
 if name=='baseline-v1':cmd+=['receipt_child_tests']
 cmd+=['--','--test-threads=1'];meta=dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),environment={k:env[k] for k in ['PATH','CARGO_NET_OFFLINE','CARGO_TARGET_DIR','TMPDIR','PYTHONDONTWRITEBYTECODE','RUSTUP_AUTO_INSTALL']});(o/f'command-{i}.json').write_text(json.dumps(meta,indent=2)+'\n')
 with (o/f'stdout-{i}').open('xb') as stdout,(o/f'stderr-{i}').open('xb') as stderr:p=subprocess.run(cmd,cwd=meta['cwd'],env=env,stdout=stdout,stderr=stderr,timeout=1800)
 text=(o/f'stdout-{i}').read_text();records.append(dict(returncode=p.returncode,summary=[l for l in text.splitlines() if l.startswith('test result:')]));print(text[-14000:]);print((o/f'stderr-{i}').read_text()[-2000:])
assert all(sha(source/n)==h for n,h in hashes.items());(o/'result.json').write_text(json.dumps(dict(actual_crate=True,exact_body_adapter=True,real_start_exercised=False,source_files=len(hashes),source_snapshot_unchanged=True,runs=records),indent=2)+'\n');print(json.dumps(records,indent=2))
