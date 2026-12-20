"""One-shot copied actual-crate repeats, compiled assertion mutants and restored check."""
import hashlib,json,os,subprocess
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1];out=stage/'host-final-v2'
assert not (out/'acceptance.json').exists()
meta=json.loads((out/'command.json').read_text());env=dict(os.environ,**meta['environment']);cmd=meta['command'];cwd=Path(meta['cwd'])
path=cwd/'src/builders/virtual_machine.rs';accepted=path.read_text();records=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert accepted==(root/'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs').read_text()
assert json.loads((out/'result.json').read_text())['returncode']==0 and '58 passed; 0 failed; 1 ignored' in (out/'stdout').read_text()
def run(name,command):
    with (out/(name+'.stdout')).open('xb') as stdout,(out/(name+'.stderr')).open('xb') as stderr:
        p=subprocess.run(command,cwd=cwd,env=env,stdout=stdout,stderr=stderr,timeout=600)
    text=(out/(name+'.stdout')).read_text();errors=(out/(name+'.stderr')).read_text()
    records.append(dict(label=name,command=command,returncode=p.returncode))
    return p.returncode,text,errors
rc,text,errors=run('repeat',cmd);assert rc==0 and '58 passed; 0 failed; 1 ignored' in text
mutants={
 'truncate-at-limit':[('reader.take((RESUME_RECEIPT_LIMIT + 1) as u64)','reader.take(RESUME_RECEIPT_LIMIT as u64)')],
 'unbounded-read':[('fn decode_resume_receipt(reader: impl Read)','fn decode_resume_receipt(mut reader: impl Read)'),('reader.take((RESUME_RECEIPT_LIMIT + 1) as u64)','reader')],
 'reject-exact-limit':[('if bytes.len() > RESUME_RECEIPT_LIMIT {','if bytes.len() >= RESUME_RECEIPT_LIMIT {')],
 'skip-size-refusal':[('if bytes.len() > RESUME_RECEIPT_LIMIT {','if false {')],
 'follow-symlink':[('if !metadata.is_file() || metadata.file_type().is_symlink() {','if false {')],
 'skip-required-fields':[('for key in ["sha256", "session", "bank", "tag"] {','for key in ["sha256"; 0] {')],
 'skip-digest-grammar':[('"sha256" => resume_digest(text),','"sha256" => true,')],
 'skip-tag-grammar':[('"tag" => text.strip_prefix("MEILUI01").is_some_and(resume_digest),','"tag" => true,')],
 'skip-name-grammar':[('!suffix.is_empty() && suffix.len() <= 80 && suffix.bytes()\n                    .all(|b| b.is_ascii_alphanumeric() || b".-_".contains(&b))','true')],
 'allow-81-byte-suffix':[('suffix.len() <= 80','suffix.len() <= 81')],
 'accept-uppercase-hash':[("b.is_ascii_digit() || (b'a'..=b'f').contains(&b)",'b.is_ascii_hexdigit()')],
 'validate-after-unpack':[('''        let mut last = read_resume_receipt(&root.join("last-screen.json"))?;
        let previous=last["session"].as_str().ok_or("Нет сессии")?.to_string();
        let source=SourceDirectory::new()?;''','''        let source=SourceDirectory::new()?;
        let mut last = read_resume_receipt(&root.join("last-screen.json"))?;
        let previous=last["session"].as_str().ok_or("Нет сессии")?.to_string();''')],
}
checks={}
try:
    for name,edits in mutants.items():
        changed=accepted
        for old,new in edits:
            assert changed.count(old)==1,(name,old);changed=changed.replace(old,new,1)
        (out/(name+'.rs')).write_text(changed);path.write_text(changed)
        command=cmd[:5]+['resume_tests']+cmd[5:]
        rc,text,errors=run('mutant-'+name,command)
        assert rc==101 and 'test result: FAILED.' in text and 'panicked at' in text and 'error[E' not in errors,(name,rc,text[-3000:],errors[-2000:])
        checks[name]=dict(compiled=True,assertion_failure=True,returncode=rc,source_sha256=hashlib.sha256(changed.encode()).hexdigest())
finally:path.write_text(accepted)
rc,text,errors=run('restored',cmd);assert rc==0 and '58 passed; 0 failed; 1 ignored' in text
rc,text,errors=run('production-lib-check',[cmd[0],'check','--locked','--offline','--lib']);assert rc==0
hashes=json.loads((out/'source-hashes.json').read_text())
for n,h in hashes.items():
    assert sha(out/'source-inputs'/n)==h,n
    assert sha(out/'work'/n)==h,n
    assert sha(root/n)==h,n
result=dict(result='PASS',actual_crate=True,tests_passed_per_full_run=58,ignored_guest_workflows=1,full_runs=3,new_receipt_tests=15,baseline_reproduced_assertions=6,compiled_assertion_mutants=checks,production_lib_check=True,source_files=len(hashes),receipt_limit_bytes=65536,max_observed_reader_bytes=65537,sqlite_schema_changed=False,independent_review=False,ordering_check='source structural test; no resume runtime or SourceDirectory launch executed')
(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');(out/'acceptance.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
