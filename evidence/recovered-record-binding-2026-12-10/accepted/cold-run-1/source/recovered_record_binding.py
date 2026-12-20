"""Private host-only Stage 12 recovered-record binding fixture."""
from __future__ import annotations
from dataclasses import dataclass, replace
from enum import Enum, auto
import hashlib
import struct
import zlib

MAGIC=b"MAPP"; KIND=1; HEADER=struct.Struct(">4sBB16sQHI"); MAX=256
class Status(Enum): OK=auto(); INVALID=auto(); DENIED=auto(); STALE=auto(); REVOKED=auto(); READ_ONLY=auto()
class Commit(Enum): COMMITTED=auto(); UNCERTAIN=auto(); NOT_COMMITTED=auto()
class Query(Enum): RESOLVED_COMMITTED=auto(); RESOLVED_NOT_COMMITTED=auto(); UNAVAILABLE_READ_ONLY=auto()
@dataclass(frozen=True)
class Record: record_id:bytes; revision:int; title:str; body:str; state:str="open"
@dataclass(frozen=True)
class Handle: slot:int; generation:int; session:int
@dataclass(frozen=True)
class Ticket: serial:int; digest:bytes; length:int; prior_revision:int; origin:int
@dataclass
class Desc: generation:int; checksum:int
@dataclass
class Grant: generation:int; session:int; live:bool=True

def encode(record:Record, version:int=2)->bytes:
    if len(record.record_id)!=16 or not 0 < record.revision <= (1<<63)-1: raise ValueError("metadata")
    text=(record.title+"\n"+record.body) if version==1 else (record.title+"\n"+record.body+"\n"+record.state)
    payload=text.encode()
    if not 0 < len(payload)<=MAX: raise ValueError("payload")
    meta=struct.pack(">4sBB16sQH",MAGIC,version,KIND,record.record_id,record.revision,len(payload))
    return meta+struct.pack(">I",zlib.crc32(meta+payload)&0xffffffff)+payload

def decode(blob:bytes)->Record|None:
    if not isinstance(blob,bytes) or len(blob)<HEADER.size:return None
    try: magic,ver,kind,rid,rev,size,checksum=HEADER.unpack(blob[:HEADER.size])
    except struct.error:return None
    payload=blob[HEADER.size:]; meta=blob[:HEADER.size-4]
    if magic!=MAGIC or ver not in {1,2} or kind!=KIND or not 0<rev<=(1<<63)-1 or not 0<size<=MAX or len(payload)!=size or zlib.crc32(meta+payload)&0xffffffff!=checksum:return None
    try: fields=payload.decode().split("\n")
    except UnicodeDecodeError:return None
    if len(fields)!=(2 if ver==1 else 3) or not fields[0] or not fields[1]:return None
    state="open" if ver==1 else fields[2]
    if state not in {"open","closed"}:return None
    return Record(bytes(rid),rev,fields[0],fields[1],state)

def saved(result:Query|Commit|None)->bool:return result in {Commit.COMMITTED,Query.RESOLVED_COMMITTED}

class Medium:
 def __init__(self, prior:Record, prior_version:int=2):
  self.banks=[None,None];self.desc=[None,None];self.next_session=1;self.next_ticket=1;self.tickets={};self.used=set()
  self.prior=encode(decode(encode(prior,prior_version)),2); self.banks[0]=self.prior; self.desc[0]=Desc(1,zlib.crc32(self.prior)&0xffffffff)
 def recover(self):
  valid=[]
  for i,d in enumerate(self.desc):
   b=self.banks[i]
   if d:
    if not b or d.generation<=0 or d.checksum!=zlib.crc32(b)&0xffffffff:return Status.READ_ONLY,None
    valid.append((d.generation,bytes(b)))
  if not valid:return Status.READ_ONLY,None
  valid.sort(key=lambda x:x[0])
  if len(valid)==2 and valid[0][0]==valid[1][0]:return Status.READ_ONLY,None
  return Status.OK,valid[-1][1]

class Service:
 def __init__(self,medium:Medium):
  self.medium=medium;self.session=medium.next_session;medium.next_session+=1;self.grants={};self.next_grant=1
  self.status,self.current=medium.recover();self.read_only=self.status is not Status.OK
 def open(self):
  slot=self.next_grant;self.next_grant+=1;self.grants[slot]=Grant(1,self.session);return Handle(slot,1,self.session)
 def revoke(self,h):
  g=self.grants.get(h.slot)
  if not g or h.session!=self.session or h.generation!=g.generation:return Status.STALE
  g.live=False;return Status.OK
 def allow(self,h):
  g=self.grants.get(h.slot)
  if not g or h.session!=self.session or h.generation!=g.generation:return Status.STALE
  return Status.OK if g.live else Status.REVOKED
 def commit(self,h,candidate:bytes,phase:str|None=None):
  if self.allow(h) is not Status.OK or self.read_only or decode(candidate) is None or candidate!=encode(decode(candidate),2):return Commit.NOT_COMMITTED,None
  target=1; gen=2; self.medium.banks[target]=bytes(candidate)
  if phase=="bank": self.medium.banks[target]=candidate[:len(candidate)//2];return self._uncertain(candidate)
  if phase=="flush_bank":return self._uncertain(candidate)
  self.medium.desc[target]=Desc(gen,zlib.crc32(candidate)&0xffffffff)
  if phase=="descriptor":self.medium.desc[target]=None;return self._uncertain(candidate)
  if phase in {"flush_descriptor","readback"}:return self._uncertain(candidate)
  self.current=bytes(candidate);return Commit.COMMITTED,None
 def _uncertain(self,candidate):
  serial=self.medium.next_ticket;self.medium.next_ticket+=1;t=Ticket(serial,hashlib.sha256(candidate).digest(),len(candidate),decode(self.medium.prior).revision,self.session);self.medium.tickets[serial]=t;self.read_only=True;return Commit.UNCERTAIN,t
 def query(self,h,ticket:Ticket):
  if self.allow(h) is not Status.OK or h.session==ticket.origin or ticket.serial in self.medium.used or self.medium.tickets.get(ticket.serial) is not ticket:return None,None
  status,recovered=self.medium.recover()
  if status is not Status.OK:return Query.UNAVAILABLE_READ_ONLY,None
  record=decode(recovered)
  if record is None:return Query.UNAVAILABLE_READ_ONLY,None
  self.medium.used.add(ticket.serial)
  candidate_ok=len(recovered)==ticket.length and hashlib.sha256(recovered).digest()==ticket.digest
  if candidate_ok and recovered==encode(record,2):return Query.RESOLVED_COMMITTED,replace(record)
  prior=decode(self.medium.prior)
  if recovered==self.medium.prior and prior and prior.revision==ticket.prior_revision:return Query.RESOLVED_NOT_COMMITTED,replace(prior)
  return Query.UNAVAILABLE_READ_ONLY,None
