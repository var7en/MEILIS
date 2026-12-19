"""Private host-only Stage 15 object-namespace fixture."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum,auto
class Status(Enum): OK=auto(); INVALID=auto(); STALE=auto(); REVOKED=auto(); DENIED=auto(); NOT_FOUND=auto(); READ_ONLY=auto()
@dataclass(frozen=True)
class Authority: serial:int; workspace:int; workspace_gen:int; kind:str; object_id:int|None=None; live:bool=True
@dataclass(frozen=True)
class Ref: workspace:int; workspace_gen:int; object_id:int; object_gen:int; kind:str
@dataclass(frozen=True)
class Audit: component:str; reason:str; generation:int
@dataclass
class Obj: generation:int; kind:str; content:bytes; live:bool=True
class Namespace:
 def __init__(self):self.workspaces={};self.objects={};self.tombstones=set();self.next_object=1;self.lookups=0;self.audit=[]
 def workspace(self,slot=1):self.workspaces[slot]=self.workspaces.get(slot,0)+1;return slot
 def authority(self,workspace,kind="record",object_id=None):return Authority(1,workspace,self.workspaces[workspace],kind,object_id)
 def create(self,a,content):
  if not self._auth(a):return None
  oid=self.next_object;self.next_object+=1;key=(a.workspace,oid);self.objects[key]=Obj(1,a.kind,bytes(content));return Ref(a.workspace,a.workspace_gen,oid,1,a.kind)
 def resolve(self,a,ref):
  status,obj=self._resolve(a,ref);self.audit.append(Audit("Namespace",status.name,getattr(ref,"object_gen",0)))
  if status is Status.OK:self.lookups+=1;return status,bytes(obj.content)
  return status,None
 def delete(self,a,ref):
  status,obj=self._resolve(a,ref)
  if status is not Status.OK:return status
  obj.live=False;self.tombstones.add((ref.workspace,ref.object_id,ref.object_gen));return Status.OK
 def _auth(self,a):return isinstance(a,Authority) and a.live and self.workspaces.get(a.workspace)==a.workspace_gen
 def _resolve(self,a,ref):
  if not isinstance(ref,Ref) or not self._auth(a):return (Status.INVALID if not isinstance(ref,Ref) else Status.REVOKED),None
  if (a.workspace,a.workspace_gen,a.kind)!=(ref.workspace,ref.workspace_gen,ref.kind) or (a.object_id is not None and a.object_id!=ref.object_id):return Status.DENIED,None
  if self.workspaces.get(ref.workspace)!=ref.workspace_gen:return Status.STALE,None
  obj=self.objects.get((ref.workspace,ref.object_id))
  if not obj:return Status.NOT_FOUND,None
  if obj.generation!=ref.object_gen:return Status.STALE,None
  if not obj.live:return Status.STALE,None
  if obj.kind!=ref.kind:return Status.DENIED,None
  return Status.OK,obj
