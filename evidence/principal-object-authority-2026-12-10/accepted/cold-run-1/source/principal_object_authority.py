"""Private host-only Stage 14 principal/object-authority semantic fixture."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum, auto

class Status(Enum):
    ALLOWED=auto(); INVALID=auto(); STALE_HANDLE=auto(); REVOKED=auto(); UNAVAILABLE=auto(); DENIED=auto(); TIMEOUT=auto(); QUOTA=auto()

@dataclass(frozen=True)
class Principal:
    slot:int; generation:int

@dataclass(frozen=True)
class Authority:
    serial:int; subject:Principal; object_class:str; scope:frozenset[str]; rights:frozenset[str]
    quota:int; expires_at:int; sensitive:bool; parent:int|None=None

@dataclass(frozen=True)
class RouteToken:
    serial:int

@dataclass(frozen=True)
class Audit:
    component:str; reason:str; generation:int

@dataclass
class State:
    authority:Authority; revoked:bool=False; used:int=0; reserved:int=0

class KernelFixture:
    """Trusted fixture registry, not a Kernel, process model, or capability ABI."""
    def __init__(self):
        self._principals:dict[int,int]={}; self._authorities:dict[int,State]={}; self._next=1
        self.security_available=True; self.security_allowed:set[int]=set(); self.audit:list[Audit]=[]; self.lookups=0
    def principal(self, slot:int=1)->Principal:
        generation=self._principals.get(slot,0)+1; self._principals[slot]=generation; return Principal(slot,generation)
    def retire(self, principal:Principal)->None:
        if self._principals.get(principal.slot)==principal.generation:self._principals[principal.slot]+=1
    def issue(self, subject:Principal, object_class:str, scope:frozenset[str], rights:frozenset[str], quota:int, expires_at:int, sensitive:bool=False)->Authority:
        if subject != Principal(subject.slot,self._principals.get(subject.slot,0)) or not object_class or not scope or not rights or quota<=0 or expires_at<0: raise ValueError("invalid initial authority")
        authority=Authority(self._next,subject,object_class,frozenset(scope),frozenset(rights),quota,expires_at,sensitive);self._next+=1
        self._authorities[authority.serial]=State(authority); return authority
    def delegate(self,parent:Authority, *, scope:frozenset[str], rights:frozenset[str], quota:int, expires_at:int, subject:Principal|None=None, sensitive:bool|None=None)->Authority|None:
        state=self._authorities.get(parent.serial)
        if state is None or state.authority is not parent or self._revoked(parent.serial):return None
        subject=parent.subject if subject is None else subject; sensitive=parent.sensitive if sensitive is None else sensitive
        free=parent.quota-state.used-state.reserved
        if subject!=parent.subject or not scope or not rights or not scope<=parent.scope or not rights<=parent.rights or quota<=0 or quota>free or expires_at>parent.expires_at or (parent.sensitive and not sensitive):return None
        child=Authority(self._next,subject,parent.object_class,frozenset(scope),frozenset(rights),quota,expires_at,sensitive,parent.serial);self._next+=1
        state.reserved+=quota;self._authorities[child.serial]=State(child);return child
    def revoke(self, authority:Authority)->Status:
        state=self._authorities.get(authority.serial)
        if state is None or state.authority is not authority:return Status.INVALID
        state.revoked=True;return Status.ALLOWED
    def authorize(self, authority:object, operation:str, object_ref:str, now:int)->Status:
        status,state=self._validate(authority,operation,object_ref,now)
        self.audit.append(Audit("KernelFixture",status.name,getattr(getattr(authority,"subject",None),"generation",0)))
        if status is Status.ALLOWED:
            self.lookups+=1;state.used+=1
        return status
    def _validate(self, authority:object, operation:str, object_ref:str, now:int)->tuple[Status,State|None]:
        if not isinstance(authority,Authority) or not isinstance(operation,str) or not isinstance(object_ref,str) or not operation or not object_ref:return Status.INVALID,None
        state=self._authorities.get(authority.serial)
        if state is None or state.authority is not authority:return Status.INVALID,None
        if self._principals.get(authority.subject.slot)!=authority.subject.generation:return Status.STALE_HANDLE,None
        if self._revoked(authority.serial):return Status.REVOKED,None
        if authority.sensitive and not self.security_available:return Status.UNAVAILABLE,None
        if authority.sensitive and authority.serial not in self.security_allowed:return Status.DENIED,None
        if operation not in authority.rights or object_ref not in authority.scope:return Status.DENIED,None
        if now>authority.expires_at:return Status.TIMEOUT,None
        if state.used>=authority.quota:return Status.QUOTA,None
        return Status.ALLOWED,state
    def _revoked(self, serial:int)->bool:
        seen=set()
        while serial is not None:
            if serial in seen:return True
            seen.add(serial);state=self._authorities.get(serial)
            if state is None:return True
            if state.revoked:return True
            serial=state.authority.parent
        return False
