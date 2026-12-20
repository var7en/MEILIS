"""Private, host-only Stage 10 Storage uncertainty reopen/query model.

This deterministic in-memory fixture is not an on-disk format, filesystem, or
Storage service.  It exists solely to ensure an UNCERTAIN write is never
silently shown as saved before a distinct reopened-session query resolves it.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
import hashlib
import zlib

MAX_OBJECT_BYTES = 256


class Status(Enum):
    OK = auto()
    DENIED = auto()
    STALE = auto()
    REVOKED = auto()
    READ_ONLY = auto()
    INVALID = auto()


class CommitResult(Enum):
    COMMITTED = auto()
    NOT_COMMITTED = auto()
    UNCERTAIN = auto()


class QueryResult(Enum):
    RESOLVED_COMMITTED = auto()
    RESOLVED_NOT_COMMITTED = auto()
    UNAVAILABLE_READ_ONLY = auto()


@dataclass(frozen=True)
class Handle:
    slot: int
    generation: int
    session: int


@dataclass(frozen=True)
class UncertainTicket:
    serial: int
    candidate_sha256: bytes
    candidate_length: int
    prior_generation: int
    origin_session: int


@dataclass
class _Grant:
    generation: int
    session: int
    rights: frozenset[str]
    live: bool = True


@dataclass
class _Descriptor:
    generation: int
    checksum: int


class Medium:
    """Test-controlled two-bank state shared only by host-model instances."""

    def __init__(self) -> None:
        self.banks: list[bytes | None] = [None, None]
        self.descriptors: list[_Descriptor | None] = [None, None]
        self.next_session = 1
        self.next_ticket = 1
        self.tickets: dict[int, UncertainTicket] = {}
        self.used_tickets: set[int] = set()

    @staticmethod
    def checksum(value: bytes) -> int:
        return zlib.crc32(value) & 0xffffffff

    def recover(self) -> tuple[Status, int, bytes]:
        valid: list[tuple[int, int, bytes]] = []
        for index, descriptor in enumerate(self.descriptors):
            value = self.banks[index]
            if descriptor is not None and value is not None and descriptor.generation > 0 and \
                    descriptor.checksum == self.checksum(value):
                valid.append((descriptor.generation, index, bytes(value)))
        if not valid:
            if any(item is not None for item in self.banks + self.descriptors):
                return Status.READ_ONLY, 0, b""
            return Status.OK, 0, b""
        valid.sort()
        if len(valid) == 2 and valid[0][0] == valid[1][0]:
            return Status.READ_ONLY, 0, b""
        generation, _, value = valid[-1]
        return Status.OK, generation, value


class StorageService:
    """Serialized fixture with explicit post-UNCERTAIN reopened-session query."""

    def __init__(self, medium: Medium) -> None:
        self.medium = medium
        self.session = medium.next_session
        medium.next_session += 1
        self.status, self.generation, self.committed = medium.recover()
        self.draft = bytes(self.committed)
        self.write_latched = self.status is not Status.OK
        self._grants: dict[int, _Grant] = {}
        self._next_grant = 1

    def open_workspace(self, rights: frozenset[str] = frozenset({"read", "write", "commit"})) -> Handle:
        slot = self._next_grant
        self._next_grant += 1
        self._grants[slot] = _Grant(1, self.session, rights)
        return Handle(slot, 1, self.session)

    def revoke(self, handle: Handle) -> Status:
        grant = self._grant(handle)
        if grant is None:
            return Status.STALE
        if not grant.live:
            return Status.REVOKED
        grant.live = False
        return Status.OK

    def _grant(self, handle: Handle) -> _Grant | None:
        grant = self._grants.get(handle.slot)
        if grant is None or handle.session != self.session or grant.session != self.session or \
                grant.generation != handle.generation:
            return None
        return grant

    def _allow(self, handle: Handle, right: str) -> Status:
        grant = self._grant(handle)
        if grant is None:
            return Status.STALE
        if not grant.live:
            return Status.REVOKED
        if right not in grant.rights:
            return Status.DENIED
        return Status.OK

    def write(self, handle: Handle, value: bytes) -> Status:
        if (status := self._allow(handle, "write")) is not Status.OK:
            return status
        if self.write_latched:
            return Status.READ_ONLY
        if len(value) > MAX_OBJECT_BYTES:
            return Status.INVALID
        self.draft = bytes(value)
        return Status.OK

    def commit(self, handle: Handle, fail_after: str | None = None) -> tuple[CommitResult, UncertainTicket | None]:
        if self._allow(handle, "commit") is not Status.OK or self.write_latched or len(self.draft) > MAX_OBJECT_BYTES:
            return CommitResult.NOT_COMMITTED, None
        candidate = bytes(self.draft)
        target = self.generation % 2
        next_generation = self.generation + 1
        self.medium.banks[target] = candidate
        if fail_after == "bank":
            self.medium.banks[target] = candidate[:len(candidate) // 2]
            return self._uncertain(candidate)
        if fail_after == "flush_bank":
            return self._uncertain(candidate)
        self.medium.descriptors[target] = _Descriptor(next_generation, Medium.checksum(candidate))
        if fail_after == "descriptor":
            self.medium.descriptors[target] = None
            return self._uncertain(candidate)
        if fail_after in {"flush_descriptor", "readback"}:
            return self._uncertain(candidate)
        status, generation, value = self.medium.recover()
        if status is not Status.OK or generation != next_generation or value != candidate:
            return self._uncertain(candidate)
        self.generation, self.committed = generation, value
        return CommitResult.COMMITTED, None

    def _uncertain(self, candidate: bytes) -> tuple[CommitResult, UncertainTicket]:
        self.write_latched = True
        serial = self.medium.next_ticket
        self.medium.next_ticket += 1
        ticket = UncertainTicket(
            serial, hashlib.sha256(candidate).digest(), len(candidate), self.generation, self.session
        )
        self.medium.tickets[serial] = ticket
        return CommitResult.UNCERTAIN, ticket

    def reopen_query(self, handle: Handle, ticket: UncertainTicket) -> tuple[Status, QueryResult | None, bytes | None]:
        if self._allow(handle, "read") is not Status.OK:
            return self._allow(handle, "read"), None, None
        if not isinstance(ticket, UncertainTicket) or ticket.origin_session == self.session or \
                ticket.serial <= 0 or len(ticket.candidate_sha256) != 32 or \
                ticket.candidate_length < 0 or ticket.candidate_length > MAX_OBJECT_BYTES or \
                ticket.prior_generation < 0 or self.medium.tickets.get(ticket.serial) != ticket or \
                ticket.serial in self.medium.used_tickets:
            return Status.INVALID, None, None
        self.medium.used_tickets.add(ticket.serial)
        if self.status is not Status.OK:
            return Status.OK, QueryResult.UNAVAILABLE_READ_ONLY, None
        digest = hashlib.sha256(self.committed).digest()
        if len(self.committed) == ticket.candidate_length and digest == ticket.candidate_sha256:
            return Status.OK, QueryResult.RESOLVED_COMMITTED, bytes(self.committed)
        return Status.OK, QueryResult.RESOLVED_NOT_COMMITTED, bytes(self.committed)


def saved_success_allowed(result: CommitResult | QueryResult) -> bool:
    """UI fixture: raw UNCERTAIN is never success; only resolved reopened state is."""
    return result is CommitResult.COMMITTED or result is QueryResult.RESOLVED_COMMITTED
