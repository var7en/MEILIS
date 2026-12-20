"""Opt-in fault-injected stream-count tests, not OS short-write frequency claims."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import test_project_elf_staging as staging


class ElfWriteCountTests(unittest.TestCase):
    def setUp(self):
        self.f = staging.ProjectElfStagingTests('test_success_replaces_only_target')
        self.addCleanup(self.f.doCleanups)
        self.f.setUp()

    def stream(self, count, actual):
        allocate = tempfile.NamedTemporaryFile
        calls = []
        class Stream:
            def __init__(self, *args, **kwargs):
                self.file = allocate(*args, **kwargs)
                self.name = self.file.name
            def __enter__(self):
                return self
            def write(self, data):
                calls.append(bytes(data))
                self.file.write(data[:actual])
                return count
            def __exit__(self, *args):
                self.file.close()
        return mock.patch.object(staging.phone_project.tempfile, 'NamedTemporaryFile', Stream), calls

    def reject(self, count, actual, new=False, deny_unlink=False):
        f = self.f
        if new:
            f.artifact.unlink()
            del f.before[f.artifact.name]
        patch, writes = self.stream(count, actual)
        unlink = Path.unlink
        attempts = []
        def remove(path, *args, **kwargs):
            if path.parent == f.output and path.name not in f.before and path.suffix != '.log':
                attempts.append(path)
                if deny_unlink:
                    raise PermissionError('private unlink refusal')
            return unlink(path, *args, **kwargs)
        caught = None
        replace = staging.phone_project.os.replace
        with patch, mock.patch.object(staging.phone_project.os, 'replace', wraps=replace) as publish, mock.patch.object(Path, 'unlink', remove):
            try:
                f.call()
            except BaseException as error:
                caught = error
        print(json.dumps({'reported': count, 'actual': actual, 'source_bytes': len(f.data), 'published_bytes': f.artifact.stat().st_size if f.artifact.exists() else None, 'replace_calls': publish.call_count, 'portable_calls': f.portable.call_count, 'error_type': type(caught).__name__}))
        self.assertEqual(publish.call_count, 0, 'incomplete staging write must not publish an ELF under the full digest')
        self.assertIsInstance(caught, OSError)
        self.assertIn('Incomplete ELF staging write', str(caught))
        self.assertEqual(writes, [f.data], 'refuse an incomplete stream report without retrying')
        f.portable.assert_not_called()
        self.assertEqual(len(attempts), 1, 'exactly the owned unpublished temporary path is cleaned')
        if deny_unlink:
            self.assertTrue(attempts[0].is_file())
            self.assertEqual(attempts[0].read_bytes(), f.data[:actual])
            attempts[0].unlink()
        else:
            self.assertFalse(attempts[0].exists())
        f.unchanged()

    def test_zero_count(self):
        self.reject(0, 0)

    def test_positive_short_count(self):
        self.reject(7, 7)

    def test_one_byte_short_count(self):
        self.reject(len(self.f.data)-1, len(self.f.data)-1)

    def test_none_count(self):
        self.reject(None, 5)

    def test_negative_count(self):
        self.reject(-1, 5)

    def test_overreported_count(self):
        self.reject(len(self.f.data)+1, 5)

    def test_short_write_preserves_absent_target(self):
        self.reject(3, 3, new=True)

    def test_unlink_refusal_keeps_count_error(self):
        self.reject(7, 7, deny_unlink=True)

    def test_full_write_count_keeps_success(self):
        patch, writes = self.stream(len(self.f.data), len(self.f.data))
        with patch:
            self.f.check_success()
        self.assertEqual(writes, [self.f.data])


if __name__ == '__main__':
    unittest.main()
