"""Private, host-only model for the D-13 common-contract acceptance surface."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntFlag, auto
from typing import Dict, List, Optional, Tuple


MAX_MESSAGE = 64
IPC_VERSION = 1
MAX_ENDPOINT_CREDIT = 2
MAX_DIAGNOSTICS = 16


class Status(Enum):
    OK = auto()
    INVALID = auto()
    DENIED = auto()
    NOT_FOUND = auto()
    CONFLICT = auto()
    QUOTA = auto()
    TIMEOUT = auto()
    CANCELLED = auto()
    UNAVAILABLE = auto()
    REVOKED = auto()
    STALE_HANDLE = auto()
    NOT_COMMITTED = auto()
    UNCERTAIN = auto()
    CORRUPT_OR_READ_ONLY = auto()


class Rights(IntFlag):
    NONE = 0
    START = 1
    STOP = 2
    SEND = 4
    READ = 8
    WRITE = 16
    COMMIT = 32


class DomainState(Enum):
    CREATED = auto()
    STARTING = auto()
    ACTIVE = auto()
    STOPPING = auto()
    EXITED = auto()
    FAULTED = auto()
    REAPED = auto()


class CommitResult(Enum):
    COMMITTED = auto()
    NOT_COMMITTED = auto()
    UNCERTAIN = auto()


@dataclass(frozen=True)
class Handle:
    slot: int
    generation: int


@dataclass
class Grant:
    target: Tuple[str, int]
    rights: Rights
    parent: Optional[int]
    live: bool = True


@dataclass
class Domain:
    name: str
    sensitive: bool
    state: DomainState = DomainState.CREATED


@dataclass
class Endpoint:
    owner_domain: int
    pending: List[int]


@dataclass
class Request:
    endpoint: int
    sender: int
    payload: bytes
    deadline: int
    state: str = "QUEUED"


@dataclass
class Workspace:
    owner_domain: int
    committed: bytes = b""
    draft: bytes = b""


class CommonContractModel:
    """Trusted serialized test model; its handles are not real capabilities."""

    def __init__(self) -> None:
        self.security_ready = False
        self.now = 0
        self._domains: Dict[int, Domain] = {}
        self._grants: Dict[int, Grant] = {}
        self._endpoints: Dict[int, Endpoint] = {}
        self._requests: Dict[int, Request] = {}
        self._workspaces: Dict[int, Workspace] = {}
        self._next_domain = 1
        self._next_grant = 1
        self._next_endpoint = 1
        self._next_request = 1
        self._next_workspace = 1
        self._generations: Dict[Tuple[str, int], int] = {}
        self._next_commit_result: Optional[CommitResult] = None
        self.diagnostics: List[Status] = []
        self.bootstrap = self._create_domain("bootstrap", sensitive=False)

    def _record(self, status: Status) -> Status:
        if status is not Status.OK:
            self.diagnostics.append(status)
            del self.diagnostics[:-MAX_DIAGNOSTICS]
        return status

    def _new_handle(self, kind: str, slot: int) -> Handle:
        key = (kind, slot)
        generation = self._generations.get(key, 0) + 1
        self._generations[key] = generation
        return Handle(slot, generation)

    def _valid(self, kind: str, handle: Handle, table: Dict[int, object]) -> bool:
        return handle.slot in table and self._generations.get((kind, handle.slot)) == handle.generation

    def _create_domain(self, name: str, sensitive: bool) -> Handle:
        slot = self._next_domain
        self._next_domain += 1
        self._domains[slot] = Domain(name, sensitive)
        return self._new_handle("domain", slot)

    def set_security_ready(self, ready: bool) -> None:
        self.security_ready = ready

    def create_service(self, name: str, sensitive: bool) -> Handle:
        return self._create_domain(name, sensitive)

    def grant(self, target: Tuple[str, int], rights: Rights, parent: Optional[Handle] = None) -> Tuple[Status, Optional[Handle]]:
        if rights == Rights.NONE:
            return self._record(Status.INVALID), None
        parent_slot = None
        if parent is not None:
            if not self._valid("grant", parent, self._grants):
                return self._record(Status.STALE_HANDLE), None
            source = self._grants[parent.slot]
            if not source.live:
                return self._record(Status.REVOKED), None
            if source.target != target or rights & ~source.rights:
                return self._record(Status.DENIED), None
            parent_slot = parent.slot
        slot = self._next_grant
        self._next_grant += 1
        self._grants[slot] = Grant(target, rights, parent_slot)
        return Status.OK, self._new_handle("grant", slot)

    def delegate(self, source: Handle, rights: Rights) -> Tuple[Status, Optional[Handle]]:
        if not self._valid("grant", source, self._grants):
            return self._record(Status.STALE_HANDLE), None
        grant = self._grants[source.slot]
        if not grant.live:
            return self._record(Status.REVOKED), None
        return self.grant(grant.target, rights, source)

    def revoke(self, handle: Handle) -> Status:
        if not self._valid("grant", handle, self._grants):
            return self._record(Status.STALE_HANDLE)
        if not self._grants[handle.slot].live:
            return self._record(Status.REVOKED)
        doomed = {handle.slot}
        changed = True
        while changed:
            changed = False
            for slot, grant in self._grants.items():
                if grant.live and grant.parent in doomed and slot not in doomed:
                    doomed.add(slot)
                    changed = True
        for slot in doomed:
            self._grants[slot].live = False
        return Status.OK

    def _authorize(self, handle: Handle, target: Tuple[str, int], right: Rights) -> Status:
        if not self._valid("grant", handle, self._grants):
            return self._record(Status.STALE_HANDLE)
        grant = self._grants[handle.slot]
        if not grant.live:
            return self._record(Status.REVOKED)
        if grant.target != target or not (grant.rights & right):
            return self._record(Status.DENIED)
        return Status.OK

    def start(self, domain: Handle, authority: Handle) -> Status:
        if not self._valid("domain", domain, self._domains):
            return self._record(Status.STALE_HANDLE)
        status = self._authorize(authority, ("domain", domain.slot), Rights.START)
        if status is not Status.OK:
            return status
        record = self._domains[domain.slot]
        if record.sensitive and not self.security_ready:
            return self._record(Status.UNAVAILABLE)
        if record.state is not DomainState.CREATED:
            return self._record(Status.CONFLICT)
        record.state = DomainState.STARTING
        return Status.OK

    def ready(self, domain: Handle) -> Status:
        if not self._valid("domain", domain, self._domains):
            return self._record(Status.STALE_HANDLE)
        record = self._domains[domain.slot]
        if record.state is not DomainState.STARTING:
            return self._record(Status.CONFLICT)
        record.state = DomainState.ACTIVE
        return Status.OK

    def stop(self, domain: Handle, authority: Handle) -> Status:
        if not self._valid("domain", domain, self._domains):
            return self._record(Status.STALE_HANDLE)
        status = self._authorize(authority, ("domain", domain.slot), Rights.STOP)
        if status is not Status.OK:
            return status
        record = self._domains[domain.slot]
        if record.state not in (DomainState.STARTING, DomainState.ACTIVE):
            return self._record(Status.CONFLICT)
        record.state = DomainState.STOPPING
        return Status.OK

    def exited(self, domain: Handle, faulted: bool = False) -> Status:
        if not self._valid("domain", domain, self._domains):
            return self._record(Status.STALE_HANDLE)
        record = self._domains[domain.slot]
        if record.state is not DomainState.STOPPING and not faulted:
            return self._record(Status.CONFLICT)
        record.state = DomainState.FAULTED if faulted else DomainState.EXITED
        return Status.OK

    def reap(self, domain: Handle) -> Status:
        if not self._valid("domain", domain, self._domains):
            return self._record(Status.STALE_HANDLE)
        record = self._domains[domain.slot]
        if record.state not in (DomainState.EXITED, DomainState.FAULTED):
            return self._record(Status.CONFLICT)
        record.state = DomainState.REAPED
        return Status.OK

    def open_endpoint(self, service: Handle) -> Tuple[Status, Optional[Handle]]:
        if not self._valid("domain", service, self._domains):
            return self._record(Status.STALE_HANDLE), None
        if self._domains[service.slot].state is not DomainState.ACTIVE:
            return self._record(Status.UNAVAILABLE), None
        slot = self._next_endpoint
        self._next_endpoint += 1
        self._endpoints[slot] = Endpoint(service.slot, [])
        return Status.OK, self._new_handle("endpoint", slot)

    def send(self, endpoint: Handle, sender: Handle, payload: bytes, version: int, deadline: int) -> Tuple[Status, Optional[Handle]]:
        if not self._valid("endpoint", endpoint, self._endpoints):
            return self._record(Status.STALE_HANDLE), None
        if version != IPC_VERSION or len(payload) > MAX_MESSAGE or deadline <= self.now:
            return self._record(Status.INVALID), None
        status = self._authorize(sender, ("endpoint", endpoint.slot), Rights.SEND)
        if status is not Status.OK:
            return status, None
        record = self._endpoints[endpoint.slot]
        if len(record.pending) >= MAX_ENDPOINT_CREDIT:
            return self._record(Status.QUOTA), None
        slot = self._next_request
        self._next_request += 1
        self._requests[slot] = Request(endpoint.slot, sender.slot, bytes(payload), deadline)
        record.pending.append(slot)
        return Status.OK, self._new_handle("request", slot)

    def receive(self, endpoint: Handle, service: Handle) -> Tuple[Status, Optional[Tuple[Handle, bytes]]]:
        if not self._valid("endpoint", endpoint, self._endpoints):
            return self._record(Status.STALE_HANDLE), None
        record = self._endpoints[endpoint.slot]
        if record.owner_domain != service.slot:
            return self._record(Status.DENIED), None
        self.advance(self.now)
        for slot in record.pending:
            request = self._requests[slot]
            if request.state == "QUEUED":
                request.state = "INFLIGHT"
                return Status.OK, (Handle(slot, self._generations[("request", slot)]), bytes(request.payload))
        return self._record(Status.NOT_FOUND), None

    def cancel(self, request: Handle, sender: Handle) -> Status:
        if not self._valid("request", request, self._requests):
            return self._record(Status.STALE_HANDLE)
        record = self._requests[request.slot]
        if record.sender != sender.slot:
            return self._record(Status.DENIED)
        if record.state not in ("QUEUED", "INFLIGHT"):
            return self._record(Status.CONFLICT)
        record.state = "CANCELLED"
        return Status.OK

    def advance(self, now: int) -> Status:
        if now < self.now:
            return self._record(Status.INVALID)
        self.now = now
        for request in self._requests.values():
            if request.state in ("QUEUED", "INFLIGHT") and request.deadline <= now:
                request.state = "TIMEOUT"
        return Status.OK

    def create_workspace(self, owner: Handle) -> Tuple[Status, Optional[Handle], Optional[Handle]]:
        if not self._valid("domain", owner, self._domains):
            return self._record(Status.STALE_HANDLE), None, None
        slot = self._next_workspace
        self._next_workspace += 1
        self._workspaces[slot] = Workspace(owner.slot)
        workspace = self._new_handle("workspace", slot)
        status, data_cap = self.grant(("workspace", slot), Rights.READ | Rights.WRITE | Rights.COMMIT)
        return status, workspace, data_cap

    def write_draft(self, workspace: Handle, authority: Handle, data: bytes) -> Status:
        if not self._valid("workspace", workspace, self._workspaces):
            return self._record(Status.STALE_HANDLE)
        status = self._authorize(authority, ("workspace", workspace.slot), Rights.WRITE)
        if status is not Status.OK:
            return status
        self._workspaces[workspace.slot].draft = bytes(data)
        return Status.OK

    def inject_next_commit(self, result: CommitResult) -> None:
        self._next_commit_result = result

    def commit(self, workspace: Handle, authority: Handle) -> CommitResult:
        if not self._valid("workspace", workspace, self._workspaces):
            self._record(Status.STALE_HANDLE)
            return CommitResult.NOT_COMMITTED
        status = self._authorize(authority, ("workspace", workspace.slot), Rights.COMMIT)
        if status is not Status.OK:
            return CommitResult.NOT_COMMITTED
        result = self._next_commit_result or CommitResult.COMMITTED
        self._next_commit_result = None
        if result is CommitResult.COMMITTED:
            record = self._workspaces[workspace.slot]
            record.committed = bytes(record.draft)
        elif result is CommitResult.NOT_COMMITTED:
            self._record(Status.NOT_COMMITTED)
        else:
            self._record(Status.UNCERTAIN)
        return result

    def reopen(self, workspace: Handle, authority: Handle) -> Tuple[Status, Optional[bytes]]:
        if not self._valid("workspace", workspace, self._workspaces):
            return self._record(Status.STALE_HANDLE), None
        status = self._authorize(authority, ("workspace", workspace.slot), Rights.READ)
        if status is not Status.OK:
            return status, None
        return Status.OK, bytes(self._workspaces[workspace.slot].committed)
