#!/usr/bin/env python3
from dataclasses import replace
import unittest

from recovery_selection import Candidate, Recovery, Status, make


class RecoverySelectionTests(unittest.TestCase):
    object_id = 11

    def candidate(self, generation=1, revision=1, payload=b"one", published=True):
        return make(self.object_id, generation, revision, payload, published)

    def test_empty_recovery_discloses_no_record(self):
        status, observed = Recovery(self.object_id, ()).recover()
        self.assertEqual(status, Status.NOT_COMMITTED)
        self.assertIsNone(observed)

    def test_unique_highest_valid_published_candidate_is_selected(self):
        low = self.candidate()
        high = self.candidate(2, 2, b"two")
        status, observed = Recovery(self.object_id, (low, high)).recover()
        self.assertEqual(status, Status.RECOVERED_CURRENT)
        self.assertEqual(observed, high)

    def test_known_non_published_higher_generation_allows_prior_current(self):
        current = self.candidate()
        reserved = self.candidate(2, 2, b"reserved", published=False)
        status, observed = Recovery(self.object_id, (current, reserved)).recover()
        self.assertEqual(status, Status.RECOVERED_CURRENT)
        self.assertEqual(observed, current)

    def test_invalid_highest_candidate_blocks_lower_fallback(self):
        current = self.candidate()
        corrupt = replace(self.candidate(2, 2, b"two"), digest=b"corrupt")
        status, observed = Recovery(self.object_id, (current, corrupt)).recover()
        self.assertEqual(status, Status.UNAVAILABLE_READ_ONLY)
        self.assertIsNone(observed)

    def test_foreign_candidate_blocks_disclosure(self):
        foreign = make(12, 2, 2, b"foreign")
        status, observed = Recovery(self.object_id, (self.candidate(), foreign)).recover()
        self.assertEqual(status, Status.UNAVAILABLE_READ_ONLY)
        self.assertIsNone(observed)

    def test_equal_generation_conflict_fails_closed(self):
        first = self.candidate(2, 2, b"first")
        second = self.candidate(2, 3, b"second")
        status, observed = Recovery(self.object_id, (first, second)).recover()
        self.assertEqual(status, Status.UNAVAILABLE_READ_ONLY)
        self.assertIsNone(observed)

    def test_malformed_candidate_fails_closed(self):
        malformed = Candidate(self.object_id, 0, 1, b"bad", True, b"digest")
        self.assertEqual(
            Recovery(self.object_id, (malformed,)).recover()[0],
            Status.UNAVAILABLE_READ_ONLY,
        )

    def test_recovery_is_read_only_and_never_rewrites_originating_outcome(self):
        candidates = [self.candidate()]
        recovery = Recovery(self.object_id, candidates)
        before = (tuple(candidates), tuple(recovery.candidates))
        status, observed = recovery.recover()
        self.assertEqual(status, Status.RECOVERED_CURRENT)
        self.assertEqual(observed, self.candidate())
        self.assertEqual((tuple(candidates), tuple(recovery.candidates)), before)
        self.assertNotEqual(status.name, "COMMITTED")

    def test_bounded_diagnostics_omit_candidate_content_and_object_id(self):
        recovery = Recovery(self.object_id, (self.candidate(payload=b"secret"),))
        recovery.recover()
        event = recovery.audit[-1]
        self.assertEqual(event[0], "Recovery")
        self.assertEqual(event[1], "selected")
        self.assertNotIn("secret", repr(event))
        self.assertNotIn("11", repr(event))

    def test_generated_conflicting_highest_generation_corpus_refuses(self):
        for index in range(128):
            first = self.candidate(2, index + 1, f"first-{index}".encode())
            second = self.candidate(2, index + 129, f"second-{index}".encode())
            self.assertEqual(
                Recovery(self.object_id, (first, second)).recover()[0],
                Status.UNAVAILABLE_READ_ONLY,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
