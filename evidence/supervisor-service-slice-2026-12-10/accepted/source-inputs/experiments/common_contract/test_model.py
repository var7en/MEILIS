#!/usr/bin/env python3
"""Targeted self-tests for the private D-13 common-contract conformance model."""

import unittest

from model import (
    CommitResult,
    CommonContractModel,
    DomainState,
    IPC_VERSION,
    MAX_ENDPOINT_CREDIT,
    MAX_MESSAGE,
    Rights,
    Status,
)


class CommonContractTests(unittest.TestCase):
    def setUp(self):
        self.m = CommonContractModel()
        self.service = self.m.create_service("storage", sensitive=True)
        self.assertEqual(self.m.grant(("domain", self.service.slot), Rights.START | Rights.STOP)[0], Status.OK)
        self.control = self.m.grant(("domain", self.service.slot), Rights.START | Rights.STOP)[1]

    def start_service(self):
        self.m.set_security_ready(True)
        self.assertEqual(self.m.start(self.service, self.control), Status.OK)
        self.assertEqual(self.m.ready(self.service), Status.OK)

    def test_fail_closed_sensitive_start_then_recovery_lifecycle(self):
        self.assertEqual(self.m.start(self.service, self.control), Status.UNAVAILABLE)
        self.start_service()
        self.assertEqual(self.m.stop(self.service, self.control), Status.OK)
        self.assertEqual(self.m.exited(self.service), Status.OK)
        self.assertEqual(self.m.reap(self.service), Status.OK)
        self.assertEqual(self.m._domains[self.service.slot].state, DomainState.REAPED)

    def test_attenuation_revoke_and_stale_handle(self):
        root_status, root = self.m.grant(("object", 1), Rights.READ | Rights.WRITE)
        self.assertEqual(root_status, Status.OK)
        status, child = self.m.delegate(root, Rights.READ)
        self.assertEqual(status, Status.OK)
        self.assertEqual(self.m.delegate(child, Rights.WRITE)[0], Status.DENIED)
        self.assertEqual(self.m.revoke(root), Status.OK)
        self.assertEqual(self.m._authorize(child, ("object", 1), Rights.READ), Status.REVOKED)
        self.assertEqual(self.m._authorize(type(child)(999, 1), ("object", 1), Rights.READ), Status.STALE_HANDLE)

    def test_copied_ipc_version_bound_backpressure_deadline_cancel(self):
        self.start_service()
        _, endpoint = self.m.open_endpoint(self.service)
        _, send = self.m.grant(("endpoint", endpoint.slot), Rights.SEND)
        payload = bytearray(b"hello")
        status, request = self.m.send(endpoint, send, payload, IPC_VERSION, 10)
        self.assertEqual(status, Status.OK)
        payload[:] = b"xxxxx"
        status, received = self.m.receive(endpoint, self.service)
        self.assertEqual(status, Status.OK)
        self.assertEqual(received[1], b"hello")
        self.assertEqual(self.m.cancel(request, send), Status.OK)
        self.assertEqual(self.m.send(endpoint, send, b"x", IPC_VERSION + 1, 10)[0], Status.INVALID)
        self.assertEqual(self.m.send(endpoint, send, b"x" * (MAX_MESSAGE + 1), IPC_VERSION, 10)[0], Status.INVALID)
        self.assertEqual(self.m.send(endpoint, send, b"x", IPC_VERSION, 0)[0], Status.INVALID)
        for _ in range(MAX_ENDPOINT_CREDIT - 1):
            self.assertEqual(self.m.send(endpoint, send, b"q", IPC_VERSION, 10)[0], Status.OK)
        self.assertEqual(self.m.send(endpoint, send, b"q", IPC_VERSION, 10)[0], Status.QUOTA)
        self.m.advance(10)
        self.assertEqual(self.m._requests[request.slot].state, "CANCELLED")

    def test_storage_scoping_and_explicit_commit_results(self):
        self.start_service()
        status, one, cap_one = self.m.create_workspace(self.service)
        self.assertEqual(status, Status.OK)
        status, two, cap_two = self.m.create_workspace(self.service)
        self.assertEqual(status, Status.OK)
        self.assertEqual(self.m.write_draft(one, cap_two, b"cross"), Status.DENIED)
        self.assertEqual(self.m.write_draft(one, cap_one, b"v1"), Status.OK)
        self.assertEqual(self.m.commit(one, cap_one), CommitResult.COMMITTED)
        self.assertEqual(self.m.reopen(one, cap_one), (Status.OK, b"v1"))
        self.m.inject_next_commit(CommitResult.NOT_COMMITTED)
        self.assertEqual(self.m.write_draft(one, cap_one, b"v2"), Status.OK)
        self.assertEqual(self.m.commit(one, cap_one), CommitResult.NOT_COMMITTED)
        self.assertEqual(self.m.reopen(one, cap_one), (Status.OK, b"v1"))
        self.m.inject_next_commit(CommitResult.UNCERTAIN)
        self.assertEqual(self.m.commit(one, cap_one), CommitResult.UNCERTAIN)
        self.assertEqual(self.m.reopen(one, cap_one), (Status.OK, b"v1"))
        self.assertEqual(self.m.reopen(two, cap_two), (Status.OK, b""))
        self.assertIn(Status.NOT_COMMITTED, self.m.diagnostics)
        self.assertIn(Status.UNCERTAIN, self.m.diagnostics)


if __name__ == "__main__":
    unittest.main(verbosity=2)
