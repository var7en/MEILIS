"""Observe the already-frozen baseline helper's published bytes, separately from assertions."""
import hashlib,json,sys,zipfile
from pathlib import Path
s=Path(__file__).resolve().parent;o=s/'baseline-observation-v2';o.mkdir();work=s/'baseline-v1/work';sys.path.insert(0,str(work/'OS-BUILDER/tests'))
from test_portable_write_count import PortableWriteCountTests
records=[]
for location,result in [('header','short'),('payload','short'),('rewrite','short'),('central','short'),('end','short'),('payload','zero'),('payload','none'),('payload','negative'),('payload','over')]:
 c=PortableWriteCountTests();c.setUp()
 try:
  try:c.inject(location,result)
  except AssertionError as e:assert 'incomplete ZIP write must reject publication' in str(e)
  else:raise AssertionError('expected original rejection assertion')
  data=c.bundle.read_bytes();assert data!=c.before[c.bundle.name][0]
  name=location+'-'+result;(o/(name+'.zip')).write_bytes(data)
  error=None;bad=None
  try:
   with zipfile.ZipFile(c.bundle) as z:bad=z.testzip()
  except Exception as e:error=type(e).__name__+': '+str(e)
  valid=error is None and bad is None
  if result=='over':assert valid,(name,error,bad)
  records.append(dict(case=name,published=True,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),valid_zip=valid,first_bad_member=bad,error=error))
 finally:c.doCleanups()
invalid=sum(not v['valid_zip'] for v in records);assert invalid>=5
result=dict(result='REPRODUCED',published_despite_invalid_count=9,invalid_archives=invalid,full_bytes_but_overreported_count=1,records=records)
(o/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
