"""Private D-13 C-05 storage/recovery conformance model.

This is a deterministic host-only model of a two-generation storage service.  It
is neither a filesystem implementation nor an on-disk MEILIS format.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
import zlib


MAX_OBJECT_BYTES = 256


class CommitResult(Enum):
    COMMITTED = auto()
    NOT_COMMITTED = auto()
    UNCERTAIN = auto()


class Status(Enum):
    OK = auto()
    DENIED = auto()
    INVALID = auto()
    REVOKED = auto()
    STALE_HANDLE = auto()
    CORRUPT_OR_READ_ONLY = auto()


@dataclass(frozen=True)
class Handle:
    slot: int
    generation: int


@dataclass
class _Grant:
    workspace: int
    rights: frozenset[str]
    generation: int
    live: bool = True


@dataclass
class _Descriptor:
    generation: int
    checksum: int


class Medium:
    """Two candidate banks and descriptors, persisted across service instances."""

    def __init__(self) -> None:
        self.banks: list[bytes | None] = [None, None]
        self.descriptors: list[_Descriptor | None] = [None, None]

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
                return Status.CORRUPT_OR_READ_ONLY, 0, b""
            return Status.OK, 0, b""
        valid.sort()
        if len(valid) == 2 and valid[0][0] == valid[1][0]:
            return Status.CORRUPT_OR_READ_ONLY, 0, b""
        generation, _, value = valid[-1]
        return Status.OK, generation, value


class StorageService:
    """Serialized scoped-object storage service with explicit commit outcomes."""

    def __init__(self, medium: Medium) -> None:
        self.medium = medium
        self.status, self.generation, self.committed = medium.recover()
        self.draft = bytes(self.committed)
        self.write_latched = self.status is not Status.OK
        self._grants: dict[int, _Grant] = {}
        self._next_grant = 1

    def open_workspace(self, rights: frozenset[str] = frozenset({"read", "write", "commit", "export"})) -> Handle:
        slot = self._next_grant
        self._next_grant += 1
        self._grants[slot] = _Grant(1, rights, 1)
        return Handle(slot, 1)

    def delegate(self, source: Handle, rights: frozenset[str]) -> tuple[Status, Handle | None]:
        grant = self._grant(source)
        if grant is None:
            return Status.STALE_HANDLE, None
        if not grant.live:
            return Status.REVOKED, None
        if not rights or not rights.issubset(grant.rights):
            return Status.DENIED, None
        return Status.OK, self.open_workspace(rights)

    def revoke(self, handle: Handle) -> Status:
        grant = self._grant(handle)
        if grant is None:
            return Status.STALE_HANDLE
        if not grant.live:
            return Status.REVOKED
        grant.live = False
        return Status.OK

    def _grant(self, handle: Handle) -> _Grant | None:
        grant = self._grants.get(handle.slot)
        return grant if grant is not None and grant.generation == handle.generation else None

    def _allow(self, handle: Handle, right: str) -> Status:
        grant = self._grant(handle)
        if grant is None:
            return Status.STALE_HANDLE
        if not grant.live:
            return Status.REVOKED
        if right not in grant.rights:
            return Status.DENIED
        return Status.OK

    def write(self, handle: Handle, value: bytes) -> Status:
        status = self._allow(handle, "write")
        if status is not Status.OK:
            return status
        if self.write_latched:
            return Status.CORRUPT_OR_READ_ONLY
        if len(value) > MAX_OBJECT_BYTES:
            return Status.INVALID
        self.draft = bytes(value)
        return Status.OK

    def read(self, handle: Handle) -> tuple[Status, bytes | None]:
        status = self._allow(handle, "read")
        return (status, bytes(self.committed)) if status is Status.OK else (status, None)

    def export(self, handle: Handle) -> tuple[Status, bytes | None]:
        status = self._allow(handle, "export")
        return (status, bytes(self.committed)) if status is Status.OK else (status, None)

    def commit(self, handle: Handle, fail_after: str | None = None) -> CommitResult:
        """Attempt one transaction.

        ``fail_after`` is a deterministic test injection after a named I/O phase:
        ``bank``, ``flush_bank``, ``descriptor``, ``flush_descriptor`` or
        ``readback``.  Every injected I/O failure is UNCERTAIN and latches writes
        until a fresh service recovers the medium.
        """
        if self._allow(handle, "commit") is not Status.OK or self.write_latched or \
                len(self.draft) > MAX_OBJECT_BYTES:
            return CommitResult.NOT_COMMITTED
        target = self.generation % 2
        candidate = bytes(self.draft)
        next_generation = self.generation + 1
        self.medium.banks[target] = candidate
        if fail_after == "bank":
            self.medium.banks[target] = candidate[:len(candidate) // 2]
            return self._uncertain()
        if fail_after == "flush_bank":
            return self._uncertain()
        self.medium.descriptors[target] = _Descriptor(next_generation, Medium.checksum(candidate))
        if fail_after == "descriptor":
            self.medium.descriptors[target] = None
            return self._uncertain()
        if fail_after in {"flush_descriptor", "readback"}:
            return self._uncertain()
        status, generation, value = self.medium.recover()
        if status is not Status.OK or generation != next_generation or value != candidate:
            return self._uncertain()
        self.generation, self.committed = generation, value
        return CommitResult.COMMITTED

    def _uncertain(self) -> CommitResult:
        self.write_latched = True
        return CommitResult.UNCERTAIN
