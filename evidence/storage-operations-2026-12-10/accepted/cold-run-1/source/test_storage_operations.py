#!/usr/bin/env python3
import unittest
from dataclasses import replace
from storage_operations import *

class Tests(unittest.TestCase):
    def fresh(self):
        return Operations(), Grant(7, 11), Request("r1", "PUBLISH", 11, 1, b"one", 20)

    def test_malformed_before_dispatch(self):
        store, grant, request = self.fresh()
        self.assertEqual(store.execute(grant, replace(request, payload=b"x" * 65)).status, Status.INVALID)
        self.assertEqual(store.dispatches, 0)
        self.assertFalse(store.values)

    def test_revoked_and_scope_refuse_before_dispatch(self):
        store, grant, request = self.fresh()
        self.assertEqual(store.execute(replace(grant, live=False), request).status, Status.REVOKED)
        self.assertEqual(store.execute(Grant(7, 12), request).status, Status.DENIED)
        self.assertEqual(store.dispatches, 0)

    def test_cancelled_before_dispatch(self):
        store, grant, request = self.fresh()
        self.assertEqual(store.execute(grant, replace(request, cancelled=True)).status, Status.CANCELLED)
        self.assertEqual(store.dispatches, 0)
        self.assertFalse(store.values)

    def test_deadline_before_dispatch(self):
        store, grant, request = self.fresh()
        self.assertEqual(store.execute(grant, replace(request, deadline=10)).status, Status.DEADLINE_EXCEEDED)
        self.assertEqual(store.dispatches, 0)

    def test_exact_replay_is_cached(self):
        store, grant, request = self.fresh()
        first = store.execute(grant, request)
        self.assertEqual(first.status, Status.COMMITTED)
        self.assertEqual(store.execute(grant, request), first)
        self.assertEqual(store.dispatches, 1)

    def test_same_id_cannot_retarget(self):
        store, grant, request = self.fresh()
        self.assertEqual(store.execute(grant, request).status, Status.COMMITTED)
        changed = replace(request, object_id=12, payload=b"other")
        self.assertEqual(store.execute(Grant(7, 12), changed).status, Status.INVALID)
        self.assertEqual(store.dispatches, 1)
        self.assertEqual(store.values, {11: (1, b"one")})

    def test_old_revision_has_no_side_effect(self):
        store, grant, request = self.fresh()
        store.execute(grant, replace(request, request_id="first", revision=2))
        reply = store.execute(grant, replace(request, request_id="old", revision=1, payload=b"old"))
        self.assertEqual(reply.status, Status.NOT_COMMITTED)
        self.assertEqual(store.values[11], (2, b"one"))

    def test_query_is_read_only(self):
        store, grant, request = self.fresh()
        before = dict(store.values)
        reply = store.execute(grant, replace(request, request_id="query", operation="QUERY", payload=b""))
        self.assertEqual(reply.status, Status.NOT_COMMITTED)
        self.assertEqual(store.values, before)

    def test_bounded_audit(self):
        store, grant, request = self.fresh()
        store.execute(grant, request)
        event = store.audit[-1]
        self.assertEqual(event[0], "StorageOperation")
        self.assertEqual(event[1], "COMMITTED")
        self.assertNotIn("one", repr(event))
        self.assertNotIn("11", repr(event))

    def test_generated_hostile_ids(self):
        store, grant, request = self.fresh()
        for index in range(128):
            bad = replace(request, request_id="x" * 17 + str(index))
            self.assertEqual(store.execute(grant, bad).status, Status.INVALID)
        self.assertEqual(store.dispatches, 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
