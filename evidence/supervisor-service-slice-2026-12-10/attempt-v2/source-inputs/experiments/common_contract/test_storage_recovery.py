#!/usr/bin/env python3
"""Targeted acceptance tests for the private C-05 storage/recovery model."""

import unittest

from storage_recovery import CommitResult, Handle, MAX_OBJECT_BYTES, Medium, Status, StorageService


class StorageRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.medium = Medium()
        self.service = StorageService(self.medium)
        self.cap = self.service.open_workspace()

    def restart(self):
        service = StorageService(self.medium)
        return service, service.open_workspace()

    def test_committed_data_survives_independent_service_restart_and_export(self):
        self.assertEqual(self.service.write(self.cap, b"first"), Status.OK)
        self.assertEqual(self.service.commit(self.cap), CommitResult.COMMITTED)
        restarted, cap = self.restart()
        self.assertEqual(restarted.read(cap), (Status.OK, b"first"))
        self.assertEqual(restarted.export(cap), (Status.OK, b"first"))
        self.assertEqual(restarted.generation, 1)

    def test_preflight_refusal_is_not_committed_and_does_not_touch_medium(self):
        before = (list(self.medium.banks), list(self.medium.descriptors))
        self.assertEqual(self.service.write(self.cap, b"x" * (MAX_OBJECT_BYTES + 1)), Status.INVALID)
        self.assertEqual(self.service.commit(Handle(999, 1)), CommitResult.NOT_COMMITTED)
        self.assertEqual((self.medium.banks, self.medium.descriptors), before)

    def test_attenuated_read_capability_cannot_write_or_commit(self):
        status, read_cap = self.service.delegate(self.cap, frozenset({"read"}))
        self.assertEqual(status, Status.OK)
        self.assertEqual(self.service.write(read_cap, b"forbidden"), Status.DENIED)
        self.assertEqual(self.service.commit(read_cap), CommitResult.NOT_COMMITTED)
        self.assertEqual(self.service.revoke(read_cap), Status.OK)
        self.assertEqual(self.service.read(read_cap)[0], Status.REVOKED)

    def test_uncertain_phases_never_report_committed_and_latch_current_service(self):
        self.assertEqual(self.service.write(self.cap, b"stable"), Status.OK)
        self.assertEqual(self.service.commit(self.cap), CommitResult.COMMITTED)
        for phase in ("bank", "flush_bank", "descriptor", "flush_descriptor", "readback"):
            with self.subTest(phase=phase):
                # A new service isolates every fault scenario from the prior one.
                medium = Medium()
                seed = StorageService(medium)
                seed_cap = seed.open_workspace()
                self.assertEqual(seed.write(seed_cap, b"stable"), Status.OK)
                self.assertEqual(seed.commit(seed_cap), CommitResult.COMMITTED)
                self.assertEqual(seed.write(seed_cap, b"candidate"), Status.OK)
                self.assertEqual(seed.commit(seed_cap, phase), CommitResult.UNCERTAIN)
                self.assertEqual(seed.write(seed_cap, b"retry"), Status.CORRUPT_OR_READ_ONLY)
                recovered = StorageService(medium)
                recovered_cap = recovered.open_workspace()
                status, value = recovered.read(recovered_cap)
                self.assertEqual(status, Status.OK)
                self.assertIn(value, (b"stable", b"candidate"))

    def test_corruption_or_ambiguous_generation_is_read_only(self):
        self.assertEqual(self.service.write(self.cap, b"one"), Status.OK)
        self.assertEqual(self.service.commit(self.cap), CommitResult.COMMITTED)
        self.medium.banks[0] = b"damaged"
        restarted, cap = self.restart()
        self.assertEqual(restarted.status, Status.CORRUPT_OR_READ_ONLY)
        self.assertEqual(restarted.write(cap, b"no overwrite"), Status.CORRUPT_OR_READ_ONLY)

        medium = Medium()
        service = StorageService(medium)
        cap = service.open_workspace()
        self.assertEqual(service.write(cap, b"one"), Status.OK)
        self.assertEqual(service.commit(cap), CommitResult.COMMITTED)
        medium.banks[1] = b"two"
        medium.descriptors[1] = type(medium.descriptors[0])(1, Medium.checksum(b"two"))
        ambiguous = StorageService(medium)
        self.assertEqual(ambiguous.status, Status.CORRUPT_OR_READ_ONLY)


if __name__ == "__main__":
    unittest.main(verbosity=2)
