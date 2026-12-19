"""Private, host-only Stage 11 app-data record contract fixture.

This deterministic fixture is not a filesystem, a durable format, an Organizer
writer, or a public API. It validates one bounded copied record envelope only.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum, auto
import hashlib
import struct
import zlib

MAGIC = b"MAPP"
KIND = 1
ID_BYTES = 16
MAX_PAYLOAD = 256
MAX_REVISION = (1 << 63) - 1
HEADER = struct.Struct(">4sBB16sQHI")
RIGHTS = frozenset({"read", "write", "commit", "export"})


class Status(Enum):
    OK = auto()
    INVALID = auto()
    DENIED = auto()
    STALE = auto()
    REVOKED = auto()
    NOT_COMMITTED = auto()
    READ_ONLY = auto()


class SaveOutcome(Enum):
    COMMITTED = auto()
    NOT_COMMITTED = auto()
    UNCERTAIN = auto()
    RESOLVED_COMMITTED = auto()
    RESOLVED_NOT_COMMITTED = auto()
    UNAVAILABLE_READ_ONLY = auto()


@dataclass(frozen=True)
class Record:
    record_id: bytes
    revision: int
    title: str
    body: str
    state: str


@dataclass(frozen=True)
class Handle:
    slot: int
    generation: int
    record_id: bytes


@dataclass
class _Grant:
    generation: int
    record_id: bytes
    rights: frozenset[str]
    parent: int | None
    live: bool = True


def _checksum(metadata: bytes, payload: bytes) -> int:
    return zlib.crc32(metadata + payload) & 0xffffffff


def _payload(record: Record, version: int) -> bytes:
    if version == 1:
        text = record.title + "\n" + record.body
    elif version == 2:
        text = record.title + "\n" + record.body + "\n" + record.state
    else:
        raise ValueError("unsupported fixture version")
    return text.encode("utf-8")


def encode(record: Record, version: int = 2) -> bytes:
    if not isinstance(record.record_id, bytes) or len(record.record_id) != ID_BYTES or \
            not 0 < record.revision <= MAX_REVISION:
        raise ValueError("invalid record metadata")
    payload = _payload(record, version)
    if not 0 < len(payload) <= MAX_PAYLOAD:
        raise ValueError("invalid payload length")
    metadata = struct.pack(">4sBB16sQH", MAGIC, version, KIND, record.record_id, record.revision, len(payload))
    return metadata + struct.pack(">I", _checksum(metadata, payload)) + payload


def decode(blob: bytes) -> tuple[Status, Record | None]:
    """Fully validate and return a copied canonical semantic record."""
    if not isinstance(blob, bytes) or len(blob) < HEADER.size:
        return Status.INVALID, None
    try:
        magic, version, kind, record_id, revision, size, checksum = HEADER.unpack(blob[:HEADER.size])
    except struct.error:
        return Status.INVALID, None
    payload = blob[HEADER.size:]
    metadata = blob[:HEADER.size - 4]
    if magic != MAGIC or version not in {1, 2} or kind != KIND or len(record_id) != ID_BYTES or \
            not 0 < revision <= MAX_REVISION or not 0 < size <= MAX_PAYLOAD or len(payload) != size:
        return Status.INVALID, None
    expected = _checksum(metadata, payload)
    if expected != checksum:
        return Status.INVALID, None
    try:
        fields = payload.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        return Status.INVALID, None
    if len(fields) != (2 if version == 1 else 3) or not fields[0] or not fields[1]:
        return Status.INVALID, None
    state = "open" if version == 1 else fields[2]
    if state not in {"open", "closed"}:
        return Status.INVALID, None
    return Status.OK, Record(bytes(record_id), revision, fields[0], fields[1], state)


def saved_success(outcome: SaveOutcome) -> bool:
    return outcome in {SaveOutcome.COMMITTED, SaveOutcome.RESOLVED_COMMITTED}


class RecordStore:
    """Serialized test-only record owner with attenuable forgeable handles."""
    def __init__(self, initial_blob: bytes) -> None:
        status, record = decode(bytes(initial_blob))
        self.status = status
        self.record = record
        self.draft: Record | None = None
        self._grants: dict[int, _Grant] = {}
        self._children: dict[int, set[int]] = {}
        self._next_slot = 1
        if record is not None:
            self.owner = self._issue(record.record_id, RIGHTS, None)
        else:
            self.owner = Handle(0, 0, b"")

    def _issue(self, record_id: bytes, rights: frozenset[str], parent: int | None) -> Handle:
        slot = self._next_slot
        self._next_slot += 1
        self._grants[slot] = _Grant(1, bytes(record_id), frozenset(rights), parent)
        if parent is not None:
            self._children.setdefault(parent, set()).add(slot)
        return Handle(slot, 1, bytes(record_id))

    def _grant(self, handle: Handle) -> _Grant | None:
        grant = self._grants.get(handle.slot)
        if grant is None or grant.generation != handle.generation or grant.record_id != handle.record_id:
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

    def delegate(self, parent: Handle, rights: frozenset[str]) -> tuple[Status, Handle | None]:
        if self._allow(parent, "read") is not Status.OK or not rights or not rights <= self._grant(parent).rights:
            return Status.DENIED, None
        return Status.OK, self._issue(parent.record_id, rights, parent.slot)

    def revoke(self, handle: Handle) -> Status:
        grant = self._grant(handle)
        if grant is None:
            return Status.STALE
        if not grant.live:
            return Status.REVOKED
        def close(slot: int) -> None:
            self._grants[slot].live = False
            for child in self._children.get(slot, set()):
                close(child)
        close(handle.slot)
        return Status.OK

    def read(self, handle: Handle) -> tuple[Status, Record | None]:
        if (status := self._allow(handle, "read")) is not Status.OK or self.record is None:
            return status if self.record is not None else Status.INVALID, None
        return Status.OK, replace(self.record)

    def stage(self, handle: Handle, candidate: Record) -> Status:
        if (status := self._allow(handle, "write")) is not Status.OK:
            return status
        if self.record is None or candidate.record_id != self.record.record_id or \
                candidate.revision <= self.record.revision or candidate.revision > MAX_REVISION:
            return Status.NOT_COMMITTED
        encoded = encode(candidate, 2)
        status, checked = decode(encoded)
        if status is not Status.OK or checked != candidate:
            return Status.NOT_COMMITTED
        self.draft = replace(candidate)
        return Status.OK

    def commit(self, handle: Handle, outcome: SaveOutcome) -> Status:
        if (status := self._allow(handle, "commit")) is not Status.OK:
            return status
        if self.draft is None:
            return Status.NOT_COMMITTED
        if outcome is SaveOutcome.COMMITTED:
            self.record, self.draft = self.draft, None
            return Status.OK
        if outcome is SaveOutcome.UNCERTAIN:
            return Status.READ_ONLY
        return Status.NOT_COMMITTED

    def export(self, handle: Handle) -> tuple[Status, bytes | None]:
        if (status := self._allow(handle, "export")) is not Status.OK or self.record is None:
            return status if self.record is not None else Status.INVALID, None
        return Status.OK, bytes(encode(self.record, 2))
