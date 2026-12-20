"""Private host-only Stage 21 bounded admission fixture."""
from dataclasses import dataclass
from enum import Enum, auto
class Status(Enum): ADMITTED=auto(); REFUSED=auto(); CANCELLED=auto(); COMPLETED=auto()
@dataclass(frozen=True)
class Request: request_id:str; object_id:int; cost:int
class Queue:
 def __init__(self,slots=2,bytes=8):self.slots=slots;self.bytes=bytes;self.used_slots=0;self.used_bytes=0;self.pending=[];self.audit=[]
 def admit(self,request,cancelled=False):
  if cancelled:return self._reply(Status.CANCELLED,'pre_cancel')
  if not isinstance(request,Request) or request.object_id<=0 or request.cost<=0 or request.cost>self.bytes:return self._reply(Status.REFUSED,'invalid')
  if self.used_slots>=self.slots or self.used_bytes+request.cost>self.bytes:return self._reply(Status.REFUSED,'exhausted')
  self.pending.append(request);self.used_slots+=1;self.used_bytes+=request.cost;return self._reply(Status.ADMITTED,'admitted')
 def cancel(self,request_id):
  for request in self.pending:
   if request.request_id==request_id:self.pending.remove(request);self._release(request);return self._reply(Status.CANCELLED,'waiting_cancel')
  return self._reply(Status.REFUSED,'missing')
 def complete(self,request_id):
  eligible=[r for r in self.pending if r.request_id==request_id]
  if not eligible:return self._reply(Status.REFUSED,'missing')
  request=eligible[0]
  if any(r.object_id==request.object_id for r in self.pending[:self.pending.index(request)]):return self._reply(Status.REFUSED,'ordered')
  self.pending.remove(request);self._release(request);return self._reply(Status.COMPLETED,'completed')
 def _release(self,request):self.used_slots-=1;self.used_bytes-=request.cost
 def _reply(self,status,reason):self.audit.append(('Queue',reason));return status
