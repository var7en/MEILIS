#!/usr/bin/env python3
"""Targeted acceptance checks for the private Stage 10 reopen/query fixture."""

from dataclasses import replace
import unittest

from storage_reopen_query import (
    CommitResult, Handle, Medium, QueryResult, Status, StorageService,
    UncertainTicket, saved_success_allowed,
)


class ReopenQueryTests(unittest.TestCase):
    def seed_uncertain(self, phase: str):
        medium = Medium()
        service = StorageService(medium)
        cap = service.open_workspace()
        self.assertEqual(service.write(cap, b"stable"), Status.OK)
        self.assertEqual(service.commit(cap)[0], CommitResult.COMMITTED)
        self.assertEqual(service.write(cap, b"candidate"), Status.OK)
        result, ticket = service.commit(cap, phase)
        self.assertEqual(result, CommitResult.UNCERTAIN)
        self.assertIsNotNone(ticket)
        self.assertEqual(service.write(cap, b"no-auto-retry"), Status.READ_ONLY)
        self.assertFalse(saved_success_allowed(result))
        return medium, service, cap, ticket

    def test_all_uncertain_phases_resolve_only_after_reopen(self):
        for phase in ("bank", "flush_bank", "descriptor", "flush_descriptor", "readback"):
            with self.subTest(phase=phase):
                medium, service, cap, ticket = self.seed_uncertain(phase)
                self.assertEqual(service.reopen_query(cap, ticket)[0], Status.INVALID)
                reopened = StorageService(medium)
                reopened_cap = reopened.open_workspace()
                status, resolution, value = reopened.reopen_query(reopened_cap, ticket)
                self.assertEqual(status, Status.OK)
                self.assertIn(resolution, (QueryResult.RESOLVED_COMMITTED, QueryResult.RESOLVED_NOT_COMMITTED))
                self.assertIn(value, (b"stable", b"candidate"))
                self.assertEqual(resolution is QueryResult.RESOLVED_COMMITTED, value == b"candidate")
                self.assertEqual(saved_success_allowed(resolution), value == b"candidate")

    def test_query_ticket_and_session_checks_refuse_before_resolution(self):
        medium, service, cap, ticket = self.seed_uncertain("readback")
        reopened = StorageService(medium)
        reopened_cap = reopened.open_workspace()
        variants = (
            replace(ticket, serial=0),
            replace(ticket, serial=99),
            replace(ticket, candidate_sha256=b"short"),
            replace(ticket, candidate_length=257),
            replace(ticket, prior_generation=ticket.prior_generation + 1),
        )
        for bad in variants:
            with self.subTest(bad=bad):
                self.assertEqual(reopened.reopen_query(reopened_cap, bad), (Status.INVALID, None, None))
        self.assertEqual(reopened.reopen_query(Handle(999, 1, reopened.session), ticket), (Status.STALE, None, None))
        self.assertEqual(reopened.revoke(reopened_cap), Status.OK)
        self.assertEqual(reopened.reopen_query(reopened_cap, ticket), (Status.REVOKED, None, None))

    def test_query_is_single_use_and_leaves_banks_descriptors_unchanged(self):
        medium, _, _, ticket = self.seed_uncertain("flush_descriptor")
        reopened = StorageService(medium)
        cap = reopened.open_workspace()
        before = (list(medium.banks), list(medium.descriptors))
        status, resolution, _ = reopened.reopen_query(cap, ticket)
        self.assertEqual(status, Status.OK)
        self.assertIs(resolution, QueryResult.RESOLVED_COMMITTED)
        self.assertEqual((medium.banks, medium.descriptors), before)
        self.assertEqual(reopened.reopen_query(cap, ticket), (Status.INVALID, None, None))

    def test_corrupt_or_ambiguous_recovery_is_unavailable_and_read_only(self):
        medium, _, _, ticket = self.seed_uncertain("readback")
        medium.banks[0] = b"damaged-prior"
        medium.banks[1] = b"damaged-candidate"
        reopened = StorageService(medium)
        cap = reopened.open_workspace()
        self.assertEqual(reopened.status, Status.READ_ONLY)
        self.assertEqual(reopened.write(cap, b"overwrite"), Status.READ_ONLY)
        self.assertEqual(reopened.reopen_query(cap, ticket), (Status.OK, QueryResult.UNAVAILABLE_READ_ONLY, None))

        medium, _, _, ticket = self.seed_uncertain("readback")
        medium.banks[0] = b"other"
        medium.descriptors[0] = type(medium.descriptors[1])(2, Medium.checksum(b"other"))
        ambiguous = StorageService(medium)
        cap = ambiguous.open_workspace()
        self.assertEqual(ambiguous.reopen_query(cap, ticket), (Status.OK, QueryResult.UNAVAILABLE_READ_ONLY, None))

    def test_only_committed_or_resolved_committed_allow_saved_success(self):
        self.assertTrue(saved_success_allowed(CommitResult.COMMITTED))
        self.assertFalse(saved_success_allowed(CommitResult.NOT_COMMITTED))
        self.assertFalse(saved_success_allowed(CommitResult.UNCERTAIN))
        self.assertTrue(saved_success_allowed(QueryResult.RESOLVED_COMMITTED))
        self.assertFalse(saved_success_allowed(QueryResult.RESOLVED_NOT_COMMITTED))
        self.assertFalse(saved_success_allowed(QueryResult.UNAVAILABLE_READ_ONLY))


if __name__ == "__main__":
    unittest.main(verbosity=2)
