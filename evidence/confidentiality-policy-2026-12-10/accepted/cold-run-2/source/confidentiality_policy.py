"""Private host-only Stage 22 key-policy/redaction fixture; contains no key material."""
from dataclasses import dataclass
from enum import Enum, auto
import hashlib
class Status(Enum): ALLOWED=auto(); DENIED=auto(); UNAVAILABLE_READ_ONLY=auto()
@dataclass(frozen=True)
class Context: principal:int; scope:int; purpose:str; locked:bool=False; revoked:bool=False; available:bool=True
def decide(context, expected_principal, expected_scope, purpose):
 if not isinstance(context,Context) or context.principal!=expected_principal or context.scope!=expected_scope or context.purpose!=purpose:return Status.DENIED
 if context.locked or context.revoked:return Status.DENIED
 if not context.available:return Status.UNAVAILABLE_READ_ONLY
 return Status.ALLOWED
class Policy:
 def __init__(self,principal,scope):self.principal=principal;self.scope=scope;self.audit=[]
 def request(self,context,purpose='storage'):
  status=decide(context,self.principal,self.scope,purpose);reason='allowed' if status is Status.ALLOWED else ('unavailable' if status is Status.UNAVAILABLE_READ_ONLY else 'denied');self.audit.append(('KeyPolicy',reason,hashlib.sha256(reason.encode()).hexdigest()[:12]));return status
