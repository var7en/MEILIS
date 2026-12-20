"""Private host-only Stage 19 recovery-selection fixture."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
import hashlib


class Status(Enum):
    RECOVERED_CURRENT = auto()
    NOT_COMMITTED = auto()
    UNAVAILABLE_READ_ONLY = auto()


@dataclass(frozen=True)
class Candidate:
    object_id: int
    generation: int
    revision: int
    payload: bytes
    published: bool
    digest: bytes


def make(object_id, generation, revision, payload, published=True):
    payload = bytes(payload)
    digest = hashlib.sha256(
        repr((object_id, generation, revision, payload, published)).encode()
    ).digest()
    return Candidate(object_id, generation, revision, payload, published, digest)


def valid(candidate, object_id):
    return (
        isinstance(candidate, Candidate)
        and candidate.object_id == object_id
        and candidate.generation > 0
        and candidate.revision > 0
        and candidate.digest
        == make(
            candidate.object_id,
            candidate.generation,
            candidate.revision,
            candidate.payload,
            candidate.published,
        ).digest
    )


class Recovery:
    """Read-only selection of a single bounded fixture candidate."""

    def __init__(self, object_id, candidates):
        self.object_id = object_id
        self.candidates = tuple(candidates)
        self.audit = []

    def recover(self):
        if not self.candidates:
            return self._result(Status.NOT_COMMITTED, None, "empty")
        if any(not valid(candidate, self.object_id) for candidate in self.candidates):
            return self._result(Status.UNAVAILABLE_READ_ONLY, None, "invalid")

        published = [candidate for candidate in self.candidates if candidate.published]
        if not published:
            return self._result(Status.NOT_COMMITTED, None, "not_published")
        highest_generation = max(candidate.generation for candidate in published)
        highest = [
            candidate for candidate in published if candidate.generation == highest_generation
        ]
        if len(set(highest)) != 1:
            return self._result(Status.UNAVAILABLE_READ_ONLY, None, "conflict")
        return self._result(Status.RECOVERED_CURRENT, highest[0], "selected")

    def _result(self, status, candidate, reason):
        correlation = hashlib.sha256(reason.encode()).hexdigest()[:12]
        self.audit.append(("Recovery", reason, correlation))
        return status, candidate
