"""Extra exact-source all-nonempty-write sweep and baseline byte equivalence."""
import hashlib,importlib.util,io,json,sys
from pathlib import Path
from unittest import mock
s=Path(__file__).resolve().parent;o=s/'sweep-v1';o.mkdir();work=s/'host-v1/work';sys.path.insert(0,str(work/'OS-BUILDER/tests'))
from test_portable_write_count import PortableWriteCountTests,phone_project
c=PortableWriteCountTests();c.setUp()
try:records=c.inject(None)
finally:c.doCleanups()
indices=[i for i,(_,size) in enumerate(records,1) if size];tested=[]
for i in indices:
 c=PortableWriteCountTests();c.setUp()
 try:c.inject(i);tested.append(dict(write_index=i,kind=records[i-1][0],requested=records[i-1][1]))
 finally:c.doCleanups()
helper='OS-BUILDER/src-tauri/src/builders/phone_project.py';spec=importlib.util.spec_from_file_location('baseline_phone_project',s/'before'/helper);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
c=PortableWriteCountTests();c.setUp()
try:
 with mock.patch('zipfile.time.localtime',return_value=(2026,12,10,0,0,0,3,344,0)):
  c.call();fixed=c.bundle.read_bytes();old.portable(c.output,c.elf,c.digest,c.tag);baseline=c.bundle.read_bytes()
 assert fixed==baseline
 (o/'fixed.zip').write_bytes(fixed);(o/'baseline.zip').write_bytes(baseline)
finally:c.doCleanups()
raw=io.BytesIO();adapter=phone_project._ZipStagingWriter(raw);assert adapter.write(b'')==0 and adapter.write(memoryview(b'abc'))==3;assert adapter.tell()==3 and adapter.seek(1)==1 and adapter.write(b'X')==1;adapter.flush();assert raw.getvalue()==b'aXc';assert adapter.closed is False;raw.close();assert adapter.closed is True
result=dict(result='PASS',nonempty_writes_rejected=len(tested),records=tested,baseline_archive_bytes_identical=True,archive_sha256=hashlib.sha256(fixed).hexdigest(),archive_bytes=len(fixed),empty_and_memoryview_writes=True,seek_tell_flush_closed_delegation=True)
(o/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
