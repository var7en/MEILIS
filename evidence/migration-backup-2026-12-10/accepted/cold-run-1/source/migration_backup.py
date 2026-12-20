"""Private host-only Stage 20 migration/backup semantic fixture."""
from dataclasses import dataclass
from enum import Enum, auto
import hashlib

class Status(Enum): RESTORED=auto(); ALREADY_PRESENT=auto(); REFUSED=auto(); UNAVAILABLE_READ_ONLY=auto()
@dataclass(frozen=True)
class Bundle: object_id:int; generation:int; revision:int; schema:int; payload:bytes; digest:bytes
def create(object_id,generation,revision,schema,payload):
 payload=bytes(payload); digest=hashlib.sha256(repr((object_id,generation,revision,schema,payload)).encode()).digest(); return Bundle(object_id,generation,revision,schema,payload,digest)
def valid(bundle, object_id): return isinstance(bundle,Bundle) and bundle.object_id==object_id and bundle.generation>0 and bundle.revision>0 and bundle.schema in (1,2) and bundle.digest==create(bundle.object_id,bundle.generation,bundle.revision,bundle.schema,bundle.payload).digest
class Backup:
 def __init__(self, object_id, current=None, read_only=False): self.object_id=object_id; self.current=current; self.read_only=read_only; self.audit=[]
 def export(self):
  if self.read_only or self.current is None or not valid(self.current,self.object_id): return self._reply(Status.UNAVAILABLE_READ_ONLY,None,"unavailable")
  return self._reply(Status.ALREADY_PRESENT,self.current,"exported")
 def restore(self,bundle):
  if self.read_only:return self._reply(Status.UNAVAILABLE_READ_ONLY,None,"read_only")
  if not valid(bundle,self.object_id):return self._reply(Status.REFUSED,None,"invalid")
  if self.current is None:self.current=bundle;return self._reply(Status.RESTORED,bundle,"restored")
  if not valid(self.current,self.object_id):return self._reply(Status.UNAVAILABLE_READ_ONLY,None,"current_invalid")
  if bundle.revision < self.current.revision:return self._reply(Status.REFUSED,None,"downgrade")
  if bundle.revision == self.current.revision:
   return self._reply(Status.ALREADY_PRESENT,bundle,"replay") if bundle==self.current else self._reply(Status.REFUSED,None,"conflict")
  self.current=bundle;return self._reply(Status.RESTORED,bundle,"restored")
 def _reply(self,status,bundle,reason):self.audit.append(("Backup",reason,hashlib.sha256(reason.encode()).hexdigest()[:12]));return status,bundle
