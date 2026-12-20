"""Private host-only Stage 16 record-to-object binding fixture."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum,auto
import hashlib
class Status(Enum): COMMITTED=auto(); NOT_COMMITTED=auto(); INVALID=auto(); DENIED=auto(); STALE=auto(); REVOKED=auto()
@dataclass(frozen=True)
class Ref: workspace:int; object_id:int; generation:int; kind:str
@dataclass(frozen=True)
class Grant: ref:Ref; live:bool=True
@dataclass(frozen=True)
class Record: ref:Ref; revision:int; payload:bytes; digest:bytes

def make(ref,revision,payload):
 return Record(ref,revision,bytes(payload),hashlib.sha256(repr((ref,revision,bytes(payload))).encode()).digest())
def valid(record):return isinstance(record,Record) and record.revision>0 and bool(record.payload) and record.digest==make(record.ref,record.revision,record.payload).digest
class Store:
 def __init__(self):self.current={};self.lookups=0
 def bind(self,grant,candidate):
  if not isinstance(grant,Grant) or not isinstance(candidate,Record) or not valid(candidate):return Status.INVALID
  if not grant.live:return Status.REVOKED
  if candidate.ref.workspace!=grant.ref.workspace or candidate.ref.object_id!=grant.ref.object_id or candidate.ref.kind!=grant.ref.kind:return Status.DENIED
  if candidate.ref.generation!=grant.ref.generation:return Status.STALE
  self.lookups+=1;old=self.current.get(grant.ref)
  if old and candidate.revision<=old.revision:return Status.NOT_COMMITTED
  self.current[grant.ref]=candidate;return Status.COMMITTED
