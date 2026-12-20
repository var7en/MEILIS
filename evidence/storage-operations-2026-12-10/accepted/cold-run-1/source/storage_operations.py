"""Private host-only Stage 17 Storage operation semantic fixture."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto
import hashlib

MAX_PAYLOAD = 64

class Status(Enum):
    COMMITTED = auto(); NOT_COMMITTED = auto(); INVALID = auto(); REVOKED = auto()
    DENIED = auto(); CANCELLED = auto(); DEADLINE_EXCEEDED = auto(); UNCERTAIN = auto()

@dataclass(frozen=True)
class Grant:
    subject: int
    object_id: int
    live: bool = True

@dataclass(frozen=True)
class Request:
    request_id: str
    operation: str
    object_id: int
    revision: int
    payload: bytes
    deadline: int
    cancelled: bool = False

@dataclass(frozen=True)
class Reply:
    status: Status
    correlation: str

class Operations:
    def __init__(self, now=10):
        self.now = now
        self.values = {}
        self.terminal = {}
        self.dispatches = 0
        self.audit = []

    def execute(self, grant, request):
        if not self._valid_request(request):
            return self._reply(Status.INVALID, "invalid")
        if not isinstance(grant, Grant) or not grant.live:
            return self._reply(Status.REVOKED, "revoked")
        if grant.object_id != request.object_id:
            return self._reply(Status.DENIED, "scope")
        if request.cancelled:
            return self._reply(Status.CANCELLED, "cancelled")
        if request.deadline <= self.now:
            return self._reply(Status.DEADLINE_EXCEEDED, "deadline")
        prior = self.terminal.get(request.request_id)
        if prior is not None:
            if prior[0] != request:
                return self._reply(Status.INVALID, "idempotency")
            return prior[1]
        self.dispatches += 1
        if request.operation == "QUERY":
            reply = self._reply(Status.NOT_COMMITTED, "query")
        elif request.operation == "PUBLISH":
            old = self.values.get(request.object_id)
            if old is not None and request.revision <= old[0]:
                reply = self._reply(Status.NOT_COMMITTED, "revision")
            else:
                self.values[request.object_id] = (request.revision, bytes(request.payload))
                reply = self._reply(Status.COMMITTED, "committed")
        else:
            reply = self._reply(Status.INVALID, "operation")
        self.terminal[request.request_id] = (request, reply)
        return reply

    def _valid_request(self, request):
        return (isinstance(request, Request) and isinstance(request.request_id, str)
                and 0 < len(request.request_id) <= 16
                and request.operation in ("PUBLISH", "QUERY")
                and isinstance(request.object_id, int) and request.object_id > 0
                and isinstance(request.revision, int) and request.revision > 0
                and isinstance(request.deadline, int) and isinstance(request.payload, bytes)
                and len(request.payload) <= MAX_PAYLOAD
                and (request.operation != "PUBLISH" or len(request.payload) > 0))

    def _reply(self, status, reason):
        correlation = hashlib.sha256(reason.encode()).hexdigest()[:12]
        reply = Reply(status, correlation)
        self.audit.append(("StorageOperation", status.name, correlation))
        return reply
