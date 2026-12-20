"""Capture local stdlib implementation evidence; no external lookup or execution of archives."""
import hashlib,inspect,json,platform,sys,zipfile
from pathlib import Path
s=Path(__file__).resolve().parent;out=s/'stdlib-audit-v1';out.mkdir()
items={name:inspect.getsource(obj) for name,obj in [('ZipWriteFile.write',zipfile._ZipWriteFile.write),('ZipWriteFile.close',zipfile._ZipWriteFile.close),('ZipFile._open_to_write',zipfile.ZipFile._open_to_write),('ZipFile._write_end_record',zipfile.ZipFile._write_end_record)]}
for name,source in items.items():(out/(name+'.txt')).write_text(source)
assert 'self._fileobj.write(data)' in items['ZipWriteFile.write'] and 'return nbytes' in items['ZipWriteFile.write']
assert 'self.fp.write(endrec)' in items['ZipFile._write_end_record']
r=dict(result='OBSERVED',python=sys.version,platform=platform.platform(),zipfile_path=zipfile.__file__,zipfile_sha256=hashlib.sha256(Path(zipfile.__file__).read_bytes()).hexdigest(),notes=['ZipWriteFile.write calls file-object write without checking returned count, returns input count','ZipFile headers and end records also call fp.write without count validation','Private seekable wrapper is limited to phone_project.portable and delegates attributes; original temp file owns closure','This is author inspection and local exact-source tests, not independent review'])
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
