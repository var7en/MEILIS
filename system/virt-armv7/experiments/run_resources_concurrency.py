#!/usr/bin/env python3
import argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path
INPUTS=('resources_concurrency.py','test_resources_concurrency.py')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def execute(d,args):
 p=subprocess.run(args,cwd=d,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);return p.returncode,'$ '+' '.join(args[1:])+'\n'+p.stdout+p.stderr
def cold(d):
 transcript=''
 for args in ((sys.executable,'-m','py_compile',*INPUTS),(sys.executable,INPUTS[1])):
  code,out=execute(d,args);transcript+=out
  if code:raise RuntimeError('baseline acceptance failed')
 source=d/INPUTS[0];original=source.read_text();needle='def _release(self,request):self.used_slots-=1;self.used_bytes-=request.cost'
 if original.count(needle)!=1:raise RuntimeError('release mutation target missing')
 source.write_text(original.replace(needle,'def _release(self,request):self.used_slots-=1 # byte-release bypass'))
 code,out=execute(d,(sys.executable,INPUTS[1]));transcript+='$ mutation: byte-reservation release bypass must fail\n'+out
 if code==0:raise RuntimeError('release mutation passed')
 source.write_text(original);transcript=transcript.replace(str(d),'<copied-source>');transcript=re.sub(r'Ran (\d+) tests? in \d+\.\d+s',r'Ran \1 tests in <elapsed>',transcript);(d/'transcript.txt').write_text(transcript)
 return {'returncode':0,'transcript_sha256':hashlib.sha256(transcript.encode()).hexdigest(),'source_sha256':{n:sha(d/n) for n in INPUTS},'mutation':'byte-reservation release bypass detected'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);out=p.parse_args().out.resolve()
 if out.exists():raise SystemExit('refusing existing output')
 source=Path(__file__).resolve().parent; hashes={n:sha(source/n) for n in INPUTS};out.mkdir(parents=True);runs=[]
 for n in (1,2):
  copied=out/f'cold-run-{n}'/'source';copied.mkdir(parents=True)
  for name in INPUTS:shutil.copy2(source/name,copied/name)
  runs.append(cold(copied))
 if any(r['source_sha256']!=hashes for r in runs) or runs[0]['transcript_sha256']!=runs[1]['transcript_sha256']:raise RuntimeError('cold-run integrity mismatch')
 result={'stage':'Stage 21 private resources/concurrency model','result':'PASS','checks':8,'input_sha256':hashes,'cold_runs':runs,'bounds':{'queue_slots':'test-controlled','byte_budget':'test-controlled','over_budget_cases':128},'limits':['host-only serialized in-memory fixture; no threads, processes, scheduler, IPC, Storage API/service, Kernel, QEMU or ELF integration','admission, cancellation and release are test controls, not real concurrent scheduling, fairness, timing or resource isolation','does not authorize MEILFS01 writes, production-data changes or unblock U-11/U-15/U-12...U-18']};(out/'result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
