#!/usr/bin/env python3
import argparse,hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
I=("record_object_binding.py","test_record_object_binding.py")
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def go(d,a):
 p=subprocess.run(a,cwd=d,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE);return p.returncode,"$ "+" ".join(a[1:])+"\n"+p.stdout+p.stderr
def run(d):
 t=""
 for a in ((sys.executable,"-m","py_compile",*I),(sys.executable,I[1])):
  c,o=go(d,a);t+=o
  if c:raise RuntimeError("test failure")
 p=d/I[0];x=p.read_text();n="candidate.ref.workspace!=grant.ref.workspace or candidate.ref.object_id!=grant.ref.object_id"
 if x.count(n)!=1:raise RuntimeError("target")
 p.write_text(x.replace(n,"False"));c,o=go(d,(sys.executable,I[1]));t+="$ mutation: object-binding bypass must fail\n"+o
 if c==0:raise RuntimeError("mutation passed")
 p.write_text(x);t=t.replace(str(d),"<copied-source>");t=re.sub(r"Ran (\d+) tests? in \d+\.\d+s",r"Ran \1 tests in <elapsed>",t);(d/"transcript.txt").write_text(t);return {"returncode":0,"transcript_sha256":hashlib.sha256(t.encode()).hexdigest(),"source_sha256":{i:h(d/i) for i in I},"mutation":"object-binding bypass detected"}
def main():
 a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);out=a.parse_args().out.resolve()
 if out.exists():raise SystemExit("refusing existing output")
 src=Path(__file__).resolve().parent;hashes={i:h(src/i) for i in I};out.mkdir(parents=True);runs=[]
 for k in (1,2):
  d=out/f"cold-run-{k}"/"source";d.mkdir(parents=True)
  for i in I:shutil.copy2(src/i,d/i)
  runs.append(run(d))
 if runs[0]["transcript_sha256"]!=runs[1]["transcript_sha256"]:raise RuntimeError("mismatch")
 (out/"result.json").write_text(json.dumps({"stage":"Stage 16 private record/object binding model","result":"PASS","checks":8,"input_sha256":hashes,"cold_runs":runs,"limits":["host-only semantic fixture; no format, Storage API, filesystem, Kernel, QEMU or durable medium","does not integrate prior stages or authorize protected writes"]},indent=2)+"\n")
if __name__=='__main__':main()
