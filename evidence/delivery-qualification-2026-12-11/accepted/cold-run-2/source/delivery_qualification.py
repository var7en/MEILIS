"""Private host-only Stage 23 candidate-manifest validator."""
from dataclasses import dataclass
from enum import Enum,auto
class Status(Enum): ELIGIBLE=auto(); INELIGIBLE=auto()
@dataclass(frozen=True)
class Candidate: source:str; artifact:str; inputs:str; target:str; excluded:tuple; evidence:tuple; rollback:str; review:str
def validate(c):
 if not isinstance(c,Candidate):return Status.INELIGIBLE
 required=(c.source,c.artifact,c.inputs,c.target,c.rollback,c.review)
 if any(not isinstance(x,str) or not x for x in required):return Status.INELIGIBLE
 if c.target in c.excluded or len(set(c.evidence))!=len(c.evidence):return Status.INELIGIBLE
 if not {'build','install','rollback','security'}.issubset(set(c.evidence)):return Status.INELIGIBLE
 return Status.ELIGIBLE
class Qualification:
 def __init__(self):self.audit=[]
 def check(self,c):
  status=validate(c);self.audit.append(('Qualification','eligible' if status is Status.ELIGIBLE else 'ineligible'));return status
