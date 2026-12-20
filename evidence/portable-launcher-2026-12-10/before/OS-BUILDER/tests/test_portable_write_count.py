"""Opt-in real-ZIP fault injection for underlying staging write counts."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

import test_portable_archive as archive_tests

phone_project = archive_tests.phone_project


class PortableWriteCountTests(unittest.TestCase):
    setUp = archive_tests.PortableArchiveTests.setUp
    call = archive_tests.PortableArchiveTests.call
    unchanged = archive_tests.PortableArchiveTests.unchanged
    check_zip = archive_tests.PortableArchiveTests.check_zip

    def inject(self, location, result='short', failure=None):
        allocate = tempfile.NamedTemporaryFile
        records = []
        fired = []

        class File:
            def __init__(self, raw):
                self.raw = raw
                self.high = 0

            def __getattr__(self, name):
                return getattr(self.raw, name)

            def __enter__(self):
                self.raw.__enter__()
                return self

            def __exit__(self, *args):
                return self.raw.__exit__(*args)

            def write(self, data):
                pos = self.raw.tell()
                kind = ('rewrite' if pos < self.high else 'header') if data.startswith(b'PK\x03\x04') else 'central' if data.startswith(b'PK\x01\x02') else 'end' if data.startswith(b'PK\x05\x06') else 'payload'
                records.append((kind, len(data)))
                if data and not fired and (location == kind or location == len(records)):
                    fired.append((kind, len(data)))
                    if failure is not None:
                        raise failure
                    count = len(data) // 2 if result == 'short' else 0
                    if result == 'over':
                        count = len(data)
                    self.raw.write(data[:count])
                    self.high = max(self.high, self.raw.tell())
                    return {'none': None, 'negative': -1, 'over': len(data) + 1}.get(result, count)
                count = self.raw.write(data)
                self.high = max(self.high, self.raw.tell())
                return count

        def temporary(*args, **kwargs):
            return File(allocate(*args, **kwargs))

        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', temporary):
            with mock.patch.object(phone_project.os, 'replace', wraps=phone_project.os.replace) as replace:
                if location is None:
                    self.check_zip()
                else:
                    caught = None
                    try:
                        self.call()
                    except BaseException as error:
                        caught = error
                    self.assertTrue(fired, 'fault must reach a real nonempty ZIP write')
                    if failure is not None:
                        self.assertIs(caught, failure)
                    else:
                        self.assertIsInstance(caught, OSError, 'incomplete ZIP write must reject publication')
                        self.assertEqual(str(caught), 'Incomplete ZIP staging write')
                    replace.assert_not_called()
                    self.unchanged()
        return records

    def test_short_local_header(self):
        self.inject('header')

    def test_short_compressed_payload(self):
        self.inject('payload')

    def test_short_rewritten_header(self):
        self.inject('rewrite')

    def test_short_central_directory(self):
        self.inject('central')

    def test_short_end_record(self):
        self.inject('end')

    def test_zero_count(self):
        self.inject('payload', 'zero')

    def test_none_count(self):
        self.inject('payload', 'none')

    def test_negative_count(self):
        self.inject('payload', 'negative')

    def test_over_count(self):
        self.inject('payload', 'over')

    def test_original_write_exception(self):
        self.inject('payload', failure=self.error)

    def test_original_control_flow_exception(self):
        self.inject('payload', failure=KeyboardInterrupt('injected write interruption'))

    def test_success_all_real_write_kinds(self):
        records = self.inject(None)
        self.assertEqual({kind for kind, size in records if size}, {'header', 'payload', 'rewrite', 'central', 'end'})

    def test_success_deterministic_bytes(self):
        self.call()
        first = self.bundle.read_bytes()
        self.call()
        self.assertEqual(self.bundle.read_bytes(), first)
        self.assertEqual(hashlib.sha256(self.elf.read_bytes()).hexdigest(), self.digest)


if __name__ == '__main__':
    unittest.main()
