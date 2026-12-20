"""Private host-only Stage 18 logical medium/transaction fixture."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto
import hashlib

class Status(Enum):
    COMMITTED = auto(); NOT_COMMITTED = auto(); UNCERTAIN = auto(); UNAVAILABLE_READ_ONLY = auto()

@dataclass(frozen=True)
class Frame:
    object_id: int
    object_generation: int
    revision: int
    payload: bytes
    digest: bytes

@dataclass(frozen=True)
class Descriptor:
    object_id: int
    object_generation: int
    revision: int
    frame_digest: bytes

@dataclass(frozen=True)
class Audit:
    component: str
    reason: str
    correlation: str

def frame_for(object_id, object_generation, revision, payload):
    payload = bytes(payload)
    digest = hashlib.sha256(repr((object_id, object_generation, revision, payload)).encode()).digest()
    return Frame(object_id, object_generation, revision, payload, digest)

def descriptor_for(frame):
    return Descriptor(frame.object_id, frame.object_generation, frame.revision, frame.digest)

def valid_pair(frame, descriptor):
    return (isinstance(frame, Frame) and isinstance(descriptor, Descriptor)
            and frame.digest == frame_for(frame.object_id, frame.object_generation, frame.revision, frame.payload).digest
            and (frame.object_id, frame.object_generation, frame.revision, frame.digest)
                == (descriptor.object_id, descriptor.object_generation, descriptor.revision, descriptor.frame_digest))

class Medium:
    def __init__(self):
        self.frames = {}
        self.descriptor = None

    def recovered(self):
        if self.descriptor is None:
            return None
        frame = self.frames.get(self.descriptor.revision)
        return frame if valid_pair(frame, self.descriptor) else None

class Transaction:
    phases = ("payload", "barrier_payload", "descriptor", "barrier_descriptor", "verify")

    def __init__(self, medium):
        self.medium = medium
        self.read_only = False
        self.audit = []
        self.attempts = 0

    def publish(self, frame, fault=None):
        if self.read_only or not isinstance(frame, Frame) or frame.revision <= 0 or len(frame.payload) == 0:
            return self._reply(Status.NOT_COMMITTED, "preflight")
        current = self.medium.recovered()
        if current is None and self.medium.descriptor is not None:
            self.read_only = True
            return self._reply(Status.UNAVAILABLE_READ_ONLY, "corrupt")
        if current is not None and frame.revision <= current.revision:
            return self._reply(Status.NOT_COMMITTED, "revision")
        self.attempts += 1
        self.medium.frames[frame.revision] = frame
        if fault == "payload":
            return self._uncertain("payload")
        if fault == "barrier_payload":
            return self._uncertain("barrier_payload")
        self.medium.descriptor = descriptor_for(frame)
        if fault == "descriptor":
            return self._uncertain("descriptor")
        if fault == "barrier_descriptor":
            return self._uncertain("barrier_descriptor")
        if fault == "verify":
            return self._uncertain("verify")
        if not valid_pair(self.medium.frames.get(frame.revision), self.medium.descriptor):
            return self._uncertain("verify_failed")
        return self._reply(Status.COMMITTED, "committed")

    def query(self):
        frame = self.medium.recovered()
        return (self._reply(Status.UNAVAILABLE_READ_ONLY, "corrupt"), None) if frame is None and self.medium.descriptor is not None else (self._reply(Status.NOT_COMMITTED, "empty"), frame)

    def _uncertain(self, reason):
        self.read_only = True
        return self._reply(Status.UNCERTAIN, reason)

    def _reply(self, status, reason):
        correlation = hashlib.sha256(reason.encode()).hexdigest()[:12]
        self.audit.append(Audit("MediumTransaction", reason, correlation))
        return status
