"""Read-only AST checks: emitted receipt expression and downstream grammar, no workflow imports."""
import ast,hashlib,json,re
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1];base=root/'OS-BUILDER/src-tauri/src/builders'
project=(base/'phone_project.py').read_text();workflow=(base/'virtual_workflow.py').read_text();machine=(base/'virtual_machine.rs').read_text()
prepare=next(n for n in ast.parse(project).body if isinstance(n,ast.FunctionDef) and n.name=='prepare')
returned=next(n.value for n in ast.walk(prepare) if isinstance(n,ast.Return))
assert isinstance(returned,ast.Dict)
for n in ast.walk(returned):
    assert isinstance(n,(ast.Dict,ast.Constant,ast.Call,ast.Name,ast.Load)),type(n)
    if isinstance(n,ast.Call):assert isinstance(n.func,ast.Name) and n.func.id=='str' and len(n.args)==1 and not n.keywords
expression=compile(ast.Expression(returned),'<actual phone_project.prepare receipt expression>','eval')
launch=next(n for n in ast.parse(workflow).body if isinstance(n,ast.FunctionDef) and n.name=='launch')
patterns=[n.args[0].value for n in ast.walk(launch) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='fullmatch']
assert patterns==[r'meilis-builder[.A-Za-z0-9_-]{1,80}',r'MEILUI01[a-f0-9]{64}']
records=[]
for label,path in [('ordinary','/private/tmp/Мейлис, sample'),('1024-byte-ascii-path','/'+'a'*1023),('1024-byte-escaping-path','/'+'\x01'*1023)]:
    receipt=eval(expression,{'__builtins__':{},'str':str},dict(bundle=path,path=path,digest='a'*64,session='meilis-builder'+'x'*80,tag='MEILUI01'+'b'*64))
    assert set(receipt)=={'bundle','artifact','sha256','session','bank','tag'}
    assert re.fullmatch(patterns[0],receipt['bank']) and re.fullmatch(patterns[1],receipt['tag'])
    receipt['session']='meilis-builder.Resumed';receipt['pid']=2**32-1
    # ensure_ascii=True is conservative for Unicode compared with serde_json's writer.
    encoded=json.dumps(receipt,ensure_ascii=True).encode();assert len(encoded)<65536
    records.append(dict(label=label,encoded_bytes=len(encoded),receipt=receipt))
for byte in range(128):
    ch=chr(byte)
    allowed=ch.isascii() and (ch.isalnum() or ch in '.-_')
    assert bool(re.fullmatch(patterns[0],'meilis-builder'+ch))==allowed
resume=machine.split('    pub fn resume(data:&Path)')[1].split('    fn start(')[0]
assert resume.index('read_resume_receipt(')<resume.index('SourceDirectory::new()')<resume.index('Self::open_saved(')<resume.index('crate::storage::AppState::open(')
result=dict(result='PASS',method='AST-evaluated actual return dict only; no prepare/build/QEMU/import executed',source_hashes={n:hashlib.sha256((base/n).read_bytes()).hexdigest() for n in ['phone_project.py','virtual_workflow.py','virtual_machine.rs']},workflow_patterns=patterns,writer_receipt_fixtures=records,bank_may_differ_from_session=True,unknown_fields_preserved=True,scope='1024-byte synthetic path scenarios, not all filesystem/package/platform qualification')
with (stage/'writer-compatibility.json').open('x') as f:f.write(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(result='PASS',fixture_bytes=[v['encoded_bytes'] for v in records],workflow_imported=False,qemu_run=False),indent=2))
