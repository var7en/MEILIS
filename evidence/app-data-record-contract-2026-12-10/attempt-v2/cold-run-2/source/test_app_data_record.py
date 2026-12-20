#!/usr/bin/env python3
"""Directed checks for the private Stage 11 app-data record fixture."""
from __future__ import annotations

import hashlib
import random
import unittest

from app_data_record import (
    HEADER, ID_BYTES, MAX_REVISION, Handle, Record, RecordStore, SaveOutcome,
    Status, decode, encode, saved_success,
)

RID = b"organizer-note-1"
BASE = Record(RID, 1, "Plan", "Private fixture", "open")


class AppDataRecordTests(unittest.TestCase):
    def store(self, version: int = 2) -> RecordStore:
        return RecordStore(encode(BASE, version))

    def test_v1_migration_and_v2_canonical_export(self) -> None:
        store = self.store(1)
        status, record = store.read(store.owner)
        self.assertEqual(status, Status.OK)
        self.assertEqual(record, BASE)
        status, exported = store.export(store.owner)
        self.assertEqual(status, Status.OK)
        self.assertEqual(exported, encode(BASE, 2))
        self.assertEqual(decode(exported), (Status.OK, BASE))
        self.assertNotEqual(exported, encode(BASE, 1))

    def test_malformed_refuses_before_observation_or_mutation(self) -> None:
        good = encode(BASE)
        cases = [
            b"", good[:HEADER.size - 1], b"X" + good[1:],
            good[:4] + b"\x03" + good[5:], good[:5] + b"\x02" + good[6:],
            good[:HEADER.size - 5] + b"\x00\x00\x00\x00\x00" + good[HEADER.size:],
            good[:-1], good[:HEADER.size] + b"\xff",
        ]
        for blob in cases:
            self.assertEqual(decode(blob), (Status.INVALID, None))
            store = RecordStore(blob)
            self.assertEqual(store.status, Status.INVALID)
            self.assertEqual(store.read(store.owner), (Status.INVALID, None))
            self.assertEqual(store.export(store.owner), (Status.INVALID, None))
            self.assertIsNone(store.draft)

    def test_authority_attenuation_recursive_revoke_and_foreign_handle(self) -> None:
        store = self.store()
        status, reader = store.delegate(store.owner, frozenset({"read"}))
        self.assertEqual(status, Status.OK)
        self.assertEqual(store.export(reader)[0], Status.DENIED)
        self.assertEqual(store.stage(reader, Record(RID, 2, "New", "Body", "open")), Status.DENIED)
        status, child = store.delegate(store.owner, frozenset({"read", "export"}))
        self.assertEqual(status, Status.OK)
        status, grandchild = store.delegate(child, frozenset({"read"}))
        self.assertEqual(status, Status.OK)
        self.assertEqual(store.revoke(child), Status.OK)
        self.assertEqual(store.read(grandchild)[0], Status.REVOKED)
        foreign = Handle(store.owner.slot, store.owner.generation, b"x" * ID_BYTES)
        self.assertEqual(store.read(foreign)[0], Status.STALE)
        self.assertEqual(store.delegate(reader, frozenset({"write"}))[0], Status.DENIED)

    def test_identity_revision_and_copied_observations(self) -> None:
        store = self.store()
        before = store.record
        self.assertEqual(store.stage(store.owner, Record(RID, 1, "No", "Change", "open")), Status.NOT_COMMITTED)
        self.assertEqual(store.record, before)
        self.assertEqual(store.stage(store.owner, Record(b"x" * ID_BYTES, 2, "No", "Change", "open")), Status.NOT_COMMITTED)
        self.assertEqual(store.record, before)
        candidate = Record(RID, 2, "Next", "Copied", "closed")
        self.assertEqual(store.stage(store.owner, candidate), Status.OK)
        candidate = Record(RID, 99, "Mutated", "Caller", "open")
        self.assertEqual(store.commit(store.owner, SaveOutcome.COMMITTED), Status.OK)
        status, read = store.read(store.owner)
        self.assertEqual((status, read), (Status.OK, Record(RID, 2, "Next", "Copied", "closed")))
        status, blob = store.export(store.owner)
        self.assertEqual(status, Status.OK)
        altered = bytearray(blob)
        altered[-1] ^= 1
        self.assertEqual(decode(blob), (Status.OK, read))
        self.assertEqual(decode(bytes(altered)), (Status.INVALID, None))
        checksum_only = bytearray(encode(BASE))
        checksum_only[HEADER.size] = ord("Q")
        self.assertEqual(decode(bytes(checksum_only)), (Status.INVALID, None))

    def test_outcome_mapping_never_promotes_uncertain(self) -> None:
        self.assertTrue(saved_success(SaveOutcome.COMMITTED))
        self.assertTrue(saved_success(SaveOutcome.RESOLVED_COMMITTED))
        for outcome in SaveOutcome:
            if outcome not in {SaveOutcome.COMMITTED, SaveOutcome.RESOLVED_COMMITTED}:
                self.assertFalse(saved_success(outcome))
        store = self.store()
        self.assertEqual(store.stage(store.owner, Record(RID, 2, "Draft", "Body", "open")), Status.OK)
        self.assertEqual(store.commit(store.owner, SaveOutcome.NOT_COMMITTED), Status.NOT_COMMITTED)
        self.assertEqual(store.commit(store.owner, SaveOutcome.UNCERTAIN), Status.READ_ONLY)
        self.assertEqual(store.record, BASE)

    def test_deterministic_malformed_version_revision_corpus(self) -> None:
        rng = random.Random(11011)
        digest = hashlib.sha256()
        valid = encode(BASE)
        for index in range(512):
            blob = bytearray(valid)
            mode = index % 4
            if mode == 0:
                blob[4] = rng.choice([0, 3, 255])
            elif mode == 1:
                blob[HEADER.size - 12:HEADER.size - 4] = (0).to_bytes(8, "big")
            elif mode == 2:
                blob[-1] ^= rng.randrange(1, 256)
            else:
                blob.extend(b"x")
            status, record = decode(bytes(blob))
            self.assertEqual((status, record), (Status.INVALID, None))
            digest.update(status.name.encode())
        self.assertEqual(digest.hexdigest(), "086c0640fea591a29148a850e625679397f3c3dc9f6cfaaaad9ff95a42046107")

    def test_bounds_and_overflow_refuse(self) -> None:
        with self.assertRaises(ValueError):
            encode(Record(RID, MAX_REVISION + 1, "A", "B", "open"))
        with self.assertRaises(ValueError):
            encode(Record(RID, 2, "A" * 256, "B", "open"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
