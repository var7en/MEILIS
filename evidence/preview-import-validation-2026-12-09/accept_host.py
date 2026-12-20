"""One-shot repeated actual-crate tests and assertion mutant sensitivity."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

stage=Path(__file__).resolve().parent
out=stage/'host-final-v1'
assert not (out/'acceptance.json').exists()
meta=json.loads((out/'command.json').read_text())
env=os.environ.copy();env.update(meta['environment'])
cmd=meta['command'];cwd=meta['cwd']
work=Path(cwd)/'src/builders/phone.rs'
accepted=work.read_text()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert accepted==(stage.parents[1]/'OS-BUILDER/src-tauri/src/builders/phone.rs').read_text()
assert '27 passed; 0 failed; 1 ignored' in (out/'stdout').read_text()
assert json.loads((out/'result.json').read_text())['returncode']==0
records=[]
def run(label,command):
    with (out/(label+'.stdout')).open('xb') as stdout,(out/(label+'.stderr')).open('xb') as stderr:
        p=subprocess.run(command,cwd=cwd,env=env,stdout=stdout,stderr=stderr,timeout=300)
    text=(out/(label+'.stdout')).read_text();errors=(out/(label+'.stderr')).read_text()
    records.append(dict(label=label,command=command,returncode=p.returncode))
    return p.returncode,text,errors
rc,text,errors=run('repeat',cmd)
assert rc==0 and '27 passed; 0 failed; 1 ignored' in text
mutants={
 'boolean-coercion':('match token {"0"=>Ok(false),"1"=>Ok(true),_=>Err("Неверный флаг предпросмотра".into())}','Ok(token=="1")'),
 'unknown-version-fallback':('if !matches!(version,"2"|"3"|"4") {return Err("Неизвестная версия предпросмотра".into());}','if !matches!(version,"2"|"3"|"4") {continue;}'),
 'bare-tag-fallback':('let old=screen.clone();','if words.clone().next().is_none() {continue;}\n        let old=screen.clone();'),
 'skip-semantic-validation':('        screen.validate()?;\n        if screen==old','        if screen==old'),
 'reader-truncates-at-limit':('reader.take(2_000_001)','reader.take(2_000_000)'),
 'oldest-record-first':('for line in text.lines().rev()','for line in text.lines()'),
 'skip-previous-screen-recheck':('read(&tx,id)?!=Some(previous) || incoming(&tx,dir,id)?.as_ref()!=Some(&screen)','false || incoming(&tx,dir,id)?.as_ref()!=Some(&screen)'),
 'skip-log-recheck':('read(&tx,id)?!=Some(previous) || incoming(&tx,dir,id)?.as_ref()!=Some(&screen)','read(&tx,id)?!=Some(previous) || false'),
}
checks={}
try:
    for name,(old,new) in mutants.items():
        assert accepted.count(old)==1,name
        mutated=accepted.replace(old,new)
        (out/(name+'.rs')).write_text(mutated)
        work.write_text(mutated)
        command=cmd[:5]+['import_tests']+cmd[5:]
        rc,text,errors=run('mutant-'+name,command)
        assert rc==101 and 'test result: FAILED.' in text and 'panicked at' in text and 'error[E' not in errors,(name,rc,text,errors)
        checks[name]=dict(compiled=True,returncode=rc,assertion_failure=True,source_sha256=hashlib.sha256(mutated.encode()).hexdigest())
finally:
    work.write_text(accepted)
rc,text,errors=run('restored',cmd)
assert rc==0 and '27 passed; 0 failed; 1 ignored' in text
for n,h in json.loads((out/'source-hashes.json').read_text()).items():
    assert sha(out/'source-inputs'/n)==h,n
result=dict(result='PASS',actual_crate=True,tests_passed_per_run=27,ignored_guest_workflows=1,full_runs=3,new_import_tests=13,deterministic_corpus_per_run=50000,mutation_checks=checks,independent_review=False)
(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
(out/'acceptance.json').write_text(json.dumps(result,indent=2)+'\n')
(out/'hashes.json').write_text(json.dumps({str(p.relative_to(out)):sha(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='hashes.json' and p.relative_to(out).parts[0] not in ['work','temp']},indent=2)+'\n')
print(json.dumps(result,indent=2))
