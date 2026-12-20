#!/usr/bin/env python3
import unittest
from dataclasses import replace
from medium_transaction import *

class Tests(unittest.TestCase):
    def frame(self, revision=1, payload=b"one"):
        return frame_for(11, 1, revision, payload)

    def test_normal_commit_is_recoverable(self):
        medium = Medium(); tx = Transaction(medium)
        self.assertEqual(tx.publish(self.frame()), Status.COMMITTED)
        fresh = Transaction(medium)
        status, frame = fresh.query()
        self.assertEqual(status, Status.NOT_COMMITTED)
        self.assertEqual(frame, self.frame())

    def test_preflight_has_no_medium_side_effect(self):
        medium = Medium(); tx = Transaction(medium)
        self.assertEqual(tx.publish(self.frame(payload=b"")), Status.NOT_COMMITTED)
        self.assertIsNone(medium.descriptor)
        self.assertFalse(medium.frames)

    def test_every_post_dispatch_fault_is_uncertain_and_latched(self):
        for phase in Transaction.phases:
            medium = Medium(); tx = Transaction(medium)
            self.assertEqual(tx.publish(self.frame(), phase), Status.UNCERTAIN, phase)
            self.assertTrue(tx.read_only)
            self.assertEqual(tx.publish(self.frame(2, b"retry")), Status.NOT_COMMITTED)
            self.assertEqual(tx.attempts, 1)

    def test_fresh_recovery_never_invents_value(self):
        old = self.frame(); candidate = self.frame(2, b"two")
        for phase in Transaction.phases:
            medium = Medium(); self.assertEqual(Transaction(medium).publish(old), Status.COMMITTED)
            self.assertEqual(Transaction(medium).publish(candidate, phase), Status.UNCERTAIN)
            status, observed = Transaction(medium).query()
            self.assertEqual(status, Status.NOT_COMMITTED)
            self.assertIn(observed, (old, candidate), phase)

    def test_corrupt_descriptor_fails_read_only(self):
        medium = Medium(); Transaction(medium).publish(self.frame())
        medium.descriptor = replace(medium.descriptor, frame_digest=b"bad")
        tx = Transaction(medium)
        self.assertEqual(tx.publish(self.frame(2, b"two")), Status.UNAVAILABLE_READ_ONLY)
        self.assertTrue(tx.read_only)
        self.assertEqual(tx.query()[0], Status.UNAVAILABLE_READ_ONLY)

    def test_generation_mismatch_fails_closed(self):
        medium = Medium(); Transaction(medium).publish(self.frame())
        medium.descriptor = replace(medium.descriptor, object_generation=2)
        self.assertEqual(Transaction(medium).query()[0], Status.UNAVAILABLE_READ_ONLY)

    def test_query_has_no_mutation(self):
        medium = Medium(); Transaction(medium).publish(self.frame())
        before = (dict(medium.frames), medium.descriptor)
        Transaction(medium).query()
        self.assertEqual((medium.frames, medium.descriptor), before)

    def test_bounded_audit(self):
        medium = Medium(); tx = Transaction(medium); tx.publish(self.frame())
        event = tx.audit[-1]
        self.assertEqual(event.component, "MediumTransaction")
        self.assertEqual(event.reason, "committed")
        self.assertNotIn("payload", repr(event))
        self.assertNotIn("object_id", repr(event))

    def test_generated_corrupt_descriptor_rejects(self):
        for index in range(128):
            medium = Medium(); Transaction(medium).publish(self.frame())
            medium.descriptor = replace(medium.descriptor, revision=1000 + index)
            self.assertEqual(Transaction(medium).query()[0], Status.UNAVAILABLE_READ_ONLY)

if __name__ == "__main__":
    unittest.main(verbosity=2)
