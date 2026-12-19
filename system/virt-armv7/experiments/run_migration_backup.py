#!/usr/bin/env python3
import argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path
INPUTS=("migration_backup.py","test_migration_backup.py")
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def run(directory,args):
 p=subprocess.run(args,cwd=directory,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);return p.returncode,"$ "+" ".join(args[1:])+"\n"+p.stdout+p.stderr
def cold(directory):
 transcript=""
 for args in ((sys.executable,"-m","py_compile",*INPUTS),(sys.executable,INPUTS[1])):
  code,out=run(directory,args);transcript+=out
  if code:raise RuntimeError("baseline acceptance failed")
 source=directory/INPUTS[0];original=source.read_text();needle="if not valid(bundle,self.object_id):return self._reply(Status.REFUSED,None,\"invalid\")"
 if original.count(needle)!=1:raise RuntimeError("integrity mutation target missing")
 source.write_text(original.replace(needle,"if False: # bundle integrity bypass"));code,out=run(directory,(sys.executable,INPUTS[1]));transcript+="$ mutation: bundle integrity bypass must fail\n"+out
 if code==0:raise RuntimeError("bundle integrity mutation passed")
 source.write_text(original);transcript=transcript.replace(str(directory),"<copied-source>");transcript=re.sub(r"Ran (\d+) tests? in \d+\.\d+s",r"Ran \1 tests in <elapsed>",transcript);(directory/"transcript.txt").write_text(transcript)
 return {"returncode":0,"transcript_sha256":hashlib.sha256(transcript.encode()).hexdigest(),"source_sha256":{name:sha(directory/name) for name in INPUTS},"mutation":"bundle-integrity bypass detected"}
def main():
 parser=argparse.ArgumentParser();parser.add_argument("--out",required=True,type=Path);out=parser.parse_args().out.resolve()
 if out.exists():raise SystemExit("refusing existing output")
 source=Path(__file__).resolve().parent;hashes={name:sha(source/name) for name in INPUTS};out.mkdir(parents=True);runs=[]
 for n in (1,2):
  copied=out/f"cold-run-{n}"/"source";copied.mkdir(parents=True)
  for name in INPUTS:shutil.copy2(source/name,copied/name)
  runs.append(cold(copied))
 if any(r["source_sha256"]!=hashes for r in runs) or runs[0]["transcript_sha256"]!=runs[1]["transcript_sha256"]:raise RuntimeError("cold-run integrity mismatch")
 result={"stage":"Stage 20 private migration/backup model","result":"PASS","checks":9,"input_sha256":hashes,"cold_runs":runs,"bounds":{"bundles":"test-controlled","corrupt_bundles":128},"limits":["host-only in-memory fixture; no backup file, encryption, filesystem, Storage API/service, Kernel, QEMU or ELF integration","schema and integrity are test controls, not an actual record format, migration engine, key policy, backup delivery or durable restore","does not authorize MEILFS01 writes, production-data changes or unblock U-11/U-15/U-12...U-18"]};(out/"result.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
