#!/usr/bin/env python3
import argparse,hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
I=('confidentiality_policy.py','test_confidentiality_policy.py')
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(d,a):
 p=subprocess.run(a,cwd=d,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);return p.returncode,'$ '+' '.join(a[1:])+'\n'+p.stdout+p.stderr
def cold(d):
 t=''
 for a in ((sys.executable,'-m','py_compile',*I),(sys.executable,I[1])):
  c,o=run(d,a);t+=o
  if c:raise RuntimeError('baseline failed')
 s=d/I[0];old=s.read_text();needle='if context.locked or context.revoked:return Status.DENIED'
 if old.count(needle)!=1:raise RuntimeError('lock mutation target missing')
 s.write_text(old.replace(needle,'if False: # lock-state bypass'))
 c,o=run(d,(sys.executable,I[1]));t+='$ mutation: lock-state bypass must fail\n'+o
 if c==0:raise RuntimeError('lock-state bypass passed')
 s.write_text(old);t=t.replace(str(d),'<copied-source>');t=re.sub(r'Ran (\d+) tests? in \d+\.\d+s',r'Ran \1 tests in <elapsed>',t);(d/'transcript.txt').write_text(t)
 return {'returncode':0,'transcript_sha256':hashlib.sha256(t.encode()).hexdigest(),'source_sha256':{n:h(d/n) for n in I},'mutation':'lock-state bypass detected'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);o=p.parse_args().out.resolve()
 if o.exists():raise SystemExit('refusing existing output')
 src=Path(__file__).resolve().parent;hs={n:h(src/n) for n in I};o.mkdir(parents=True);rs=[]
 for x in (1,2):
  d=o/f'cold-run-{x}'/'source';d.mkdir(parents=True)
  for n in I:shutil.copy2(src/n,d/n)
  rs.append(cold(d))
 if any(r['source_sha256']!=hs for r in rs) or rs[0]['transcript_sha256']!=rs[1]['transcript_sha256']:raise RuntimeError('integrity mismatch')
 (o/'result.json').write_text(json.dumps({'stage':'Stage 22 private confidentiality/key-policy model','result':'PASS','checks':6,'input_sha256':hs,'cold_runs':rs,'bounds':{'hostile_contexts':128},'limits':['host-only policy-state fixture; no encryption, key material, filesystem, Storage API/service, Kernel, QEMU or ELF integration','does not establish confidentiality, authentication, key ownership, secure deletion or hardware binding','does not authorize production-data changes or unblock U-11/U-15/U-12...U-18']},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
