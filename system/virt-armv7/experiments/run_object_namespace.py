#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
INPUTS=("object_namespace.py","test_object_namespace.py")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cmd(d,a):
 p=subprocess.run(a,cwd=d,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);return p.returncode,"$ "+" ".join(a[1:])+"\n"+p.stdout+p.stderr
def once(d):
 t=""
 for a in ((sys.executable,"-m","py_compile",*INPUTS),(sys.executable,INPUTS[1])):
  c,o=cmd(d,a);t+=o
  if c:(d/"transcript.txt").write_text(t);raise RuntimeError("acceptance failure")
 p=d/INPUTS[0];original=p.read_text();needle="or (a.object_id is not None and a.object_id!=ref.object_id)"
 if original.count(needle)!=1:raise RuntimeError("mutation target missing")
 p.write_text(original.replace(needle,"or False"));c,o=cmd(d,(sys.executable,INPUTS[1]));t+="$ mutation: object-scope bypass must fail\n"+o
 if c==0:(d/"transcript.txt").write_text(t);raise RuntimeError("mutation bypass passed")
 p.write_text(original);t=t.replace(str(d),"<copied-source>");t=re.sub(r"Ran (\d+) tests? in \d+\.\d+s",r"Ran \1 tests in <elapsed>",t);(d/"transcript.txt").write_text(t)
 return {"returncode":0,"transcript_sha256":hashlib.sha256(t.encode()).hexdigest(),"source_sha256":{x:sha(d/x) for x in INPUTS},"mutation":"object-scope bypass detected"}
def main():
 o=argparse.ArgumentParser();o.add_argument("--out",type=Path,required=True);out=o.parse_args().out.resolve()
 if out.exists():raise SystemExit("refusing existing output")
 src=Path(__file__).resolve().parent;h={x:sha(src/x) for x in INPUTS};out.mkdir(parents=True);runs=[]
 for i in (1,2):
  d=out/f"cold-run-{i}"/"source";d.mkdir(parents=True)
  for x in INPUTS:shutil.copy2(src/x,d/x)
  runs.append(once(d))
 if any(x["source_sha256"]!=h for x in runs) or runs[0]["transcript_sha256"]!=runs[1]["transcript_sha256"]:raise RuntimeError("integrity mismatch")
 (out/"result.json").write_text(json.dumps({"stage":"Stage 15 private object-namespace model","result":"PASS","input_sha256":h,"cold_runs":runs,"checks":10,"bounds":{"workspaces":2,"objects":2,"forged_references":128},"limits":["host-only in-memory semantic fixture; no Kernel, QEMU, ELF, disk, Builder, or production integration","not a filesystem, path format, namespace API/ABI, Storage API, object encoding, IPC, process model or durability proof","fixture authority, logical workspace generation and tombstones are test controls, not Kernel enforcement","does not authorize MEILFS01 writes, runtime integration or change blocked tasks"]},indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
