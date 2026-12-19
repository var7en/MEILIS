#!/usr/bin/env python3
"""Create disposable copied-input evidence for the Stage 14 authority fixture."""
from __future__ import annotations
import argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

INPUTS=("principal_object_authority.py","test_principal_object_authority.py")
def digest(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def command(destination:Path,args:tuple[str,...])->tuple[int,str]:
 completed=subprocess.run(args,cwd=destination,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 return completed.returncode,"$ "+" ".join(args[1:])+"\n"+completed.stdout+completed.stderr
def run_once(destination:Path)->dict[str,object]:
 transcript=""
 for args in ((sys.executable,"-m","py_compile",*INPUTS),(sys.executable,"test_principal_object_authority.py")):
  code,output=command(destination,args);transcript+=output
  if code:
   (destination/"transcript.txt").write_text(transcript);raise RuntimeError(f"copied acceptance command failed with {code}")
 source=destination/INPUTS[0];original=source.read_text();needle="if self._revoked(authority.serial):return Status.REVOKED,None"
 if original.count(needle)!=1:raise RuntimeError("ancestor-revocation mutation target missing or ambiguous")
 source.write_text(original.replace(needle,"if False:return Status.REVOKED,None"))
 code,output=command(destination,(sys.executable,"test_principal_object_authority.py"));transcript+="$ mutation: ancestor-revocation bypass must fail\n"+output
 if code==0:
  (destination/"transcript.txt").write_text(transcript);raise RuntimeError("ancestor-revocation bypass unexpectedly passed")
 source.write_text(original);transcript=transcript.replace(str(destination),"<copied-source>");transcript=re.sub(r"Ran (\d+) tests? in \d+\.\d+s",r"Ran \1 tests in <elapsed>",transcript)
 (destination/"transcript.txt").write_text(transcript)
 return {"returncode":0,"transcript_sha256":hashlib.sha256(transcript.encode()).hexdigest(),"source_sha256":{name:digest(destination/name) for name in INPUTS},"mutation":"ancestor-revocation bypass detected"}
def main()->None:
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--out",type=Path,required=True);args=parser.parse_args();out=args.out.resolve()
 if out.exists():raise SystemExit(f"refusing existing output: {out}")
 source=Path(__file__).resolve().parent;hashes={name:digest(source/name) for name in INPUTS};out.mkdir(parents=True);runs=[]
 for index in (1,2):
  copied=out/f"cold-run-{index}"/"source";copied.mkdir(parents=True)
  for name in INPUTS:shutil.copy2(source/name,copied/name)
  runs.append(run_once(copied))
 if any(run["source_sha256"]!=hashes for run in runs):raise RuntimeError("copied input hash mismatch")
 if runs[0]["transcript_sha256"]!=runs[1]["transcript_sha256"]:raise RuntimeError("cold-run transcript mismatch")
 result={"stage":"Stage 14 private principal/object-authority model","result":"PASS","input_sha256":hashes,"cold_runs":runs,"checks":10,"bounds":{"principals":2,"objects":2,"rights":["read","write"],"hostile_forged_authorities":128,"delegation_depth":1},"limits":["host-only deterministic semantic model; no Kernel, QEMU, ELF, disk, Builder, or production integration","not a capability ABI, principal/object encoding, identity system, namespace, Storage API, filesystem, IPC, process model, encryption or security proof","fixture identities and Security allow-set are trusted local model objects, not Kernel-enforced authority or independent Security service","does not authorize MEILFS01 writes, runtime integration or change U-11/U-15/U-12 through U-18"]}
 (out/"result.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
