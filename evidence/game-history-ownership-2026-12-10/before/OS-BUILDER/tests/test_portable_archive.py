"""Opt-in real-ZIP tests for portable archive staging ownership and failure cleanup."""
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'system/virt-armv7'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src-tauri/src/builders'))
import phone_project


class InjectedFailure(RuntimeError):
    pass


class PortableArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='meilis-portable-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / 'output'
        self.output.mkdir()
        self.guest = self.root / 'guest'
        (self.guest / 'ui').mkdir(parents=True)
        (self.guest / 'ui/OFL-Inter.txt').write_text('private license fixture\n')
        self.elf = self.root / 'meilis.elf'
        self.elf.write_bytes(b'private ELF fixture\0' * 32)
        self.digest = hashlib.sha256(self.elf.read_bytes()).hexdigest()
        self.tag = 'MEILUI01' + 'a' * 64
        self.bundle = self.output / ('MEILIS-OS-' + self.digest[:16] + '.zip')
        self.bundle.write_bytes(b'previous published bundle')
        self.sentinel = self.output / 'unrelated'
        self.sentinel.write_bytes(b'user-owned sentinel')
        self.before = {p.name: (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns) for p in self.output.iterdir()}
        self.error = InjectedFailure('injected original archive failure')
        self.addCleanup(mock.patch.stopall)
        mock.patch.object(phone_project.image, 'ROOT', self.guest).start()

    def call(self):
        return phone_project.portable(self.output, self.elf, self.digest, self.tag)

    def unchanged(self):
        after = {p.name: (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns) for p in self.output.iterdir()}
        self.assertEqual(after, self.before)
        self.assertEqual(self.elf.read_bytes(), b'private ELF fixture\0' * 32)

    def assert_failure(self):
        caught = None
        try:
            self.call()
        except BaseException as error:
            caught = error
        self.assertIs(caught, self.error, 'must preserve the original exception object')
        self.unchanged()

    def check_zip(self, license_present=True):
        result = self.call()
        self.assertEqual(result, self.bundle)
        self.assertEqual(set(p.name for p in self.output.iterdir()), {self.bundle.name, 'unrelated'})
        self.assertEqual(self.sentinel.read_bytes(), b'user-owned sentinel')
        with zipfile.ZipFile(result) as archive:
            expected = {'meilis.elf', 'start.py', 'Start.bat', 'Start.command', 'README.txt'}
            if license_present:
                expected.add('OFL-Inter.txt')
            self.assertEqual(set(archive.namelist()), expected)
            if license_present:
                self.assertEqual(archive.read('OFL-Inter.txt'), b'private license fixture\n')
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read('meilis.elf'), self.elf.read_bytes())
            script = archive.read('start.py').decode()
            self.assertIn(self.digest, script)
            self.assertIn(self.tag, script)
            self.assertNotIn('@DIGEST@', script)
            self.assertNotIn('@TAG@', script)
            self.assertNotIn('@ARGS@', script)
            compile(script, 'start.py', 'exec')
            self.assertEqual(archive.getinfo('Start.command').external_attr >> 16, 0o100755)
            self.assertIn(b'python3 -I start.py', archive.read('Start.command'))
            self.assertIn(b'py -3', archive.read('Start.bat'))

    def test_success_replaces_bundle_only(self):
        self.check_zip()

    def test_success_without_optional_license(self):
        (self.guest / 'ui/OFL-Inter.txt').unlink()
        self.check_zip(False)

    def test_success_new_bundle(self):
        self.bundle.unlink()
        self.check_zip()

    def test_zip_constructor_failure(self):
        with mock.patch.object(zipfile, 'ZipFile', side_effect=self.error):
            self.assert_failure()

    def test_elf_write_failure(self):
        with mock.patch.object(zipfile.ZipFile, 'write', side_effect=self.error):
            self.assert_failure()

    def test_script_write_failure(self):
        original = zipfile.ZipFile.writestr
        def write(archive, name, *args, **kwargs):
            if name == 'start.py':
                raise self.error
            return original(archive, name, *args, **kwargs)
        with mock.patch.object(zipfile.ZipFile, 'writestr', write):
            self.assert_failure()

    def test_license_write_failure(self):
        original = zipfile.ZipFile.write
        def write(archive, file, *args, **kwargs):
            if Path(file).name == 'OFL-Inter.txt':
                raise self.error
            return original(archive, file, *args, **kwargs)
        with mock.patch.object(zipfile.ZipFile, 'write', write):
            self.assert_failure()

    def test_zip_close_failure(self):
        original = zipfile.ZipFile.close
        def close(archive):
            active = archive.fp is not None
            original(archive)
            if active:
                raise self.error
        with mock.patch.object(zipfile.ZipFile, 'close', close):
            self.assert_failure()

    def test_replace_failure(self):
        with mock.patch.object(phone_project.os, 'replace', side_effect=self.error):
            self.assert_failure()

    def test_allocation_failure(self):
        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', side_effect=self.error):
            self.assert_failure()

    def test_cleanup_failure_preserves_original_error(self):
        original = Path.unlink
        attempts = []
        def unlink(path, *args, **kwargs):
            if path.parent == self.output and path.name not in self.before:
                attempts.append(path)
                raise PermissionError('injected cleanup failure')
            return original(path, *args, **kwargs)
        caught = None
        with mock.patch.object(Path, 'unlink', unlink), mock.patch.object(zipfile, 'ZipFile', side_effect=self.error):
            try:
                self.call()
            except BaseException as error:
                caught = error
        self.assertIs(caught, self.error)
        self.assertEqual(len(attempts), 1)
        self.assertEqual({p.name for p in self.output.iterdir()} - set(self.before), {attempts[0].name})
        self.assertEqual(self.bundle.read_bytes(), self.before[self.bundle.name][0])
        attempts[0].unlink()
        self.unchanged()

    def test_base_exception_cleanup(self):
        self.error = KeyboardInterrupt('injected control-flow exception')
        with mock.patch.object(zipfile, 'ZipFile', side_effect=self.error):
            self.assert_failure()

    def test_temporary_file_closed_before_replace(self):
        original_temp = tempfile.NamedTemporaryFile
        original_replace = os.replace
        handles = []
        def allocate(*args, **kwargs):
            handle = original_temp(*args, **kwargs)
            handles.append(handle)
            return handle
        def replace(source, target):
            self.assertEqual(len(handles), 1)
            self.assertTrue(handles[0].closed)
            self.assertEqual(Path(source), Path(handles[0].name))
            self.assertEqual(Path(target), self.bundle)
            return original_replace(source, target)
        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', allocate), mock.patch.object(phone_project.os, 'replace', replace):
            self.check_zip()

    def test_success_does_not_unlink_after_publish(self):
        with mock.patch.object(Path, 'unlink', side_effect=AssertionError('no unlink after successful publication')):
            self.check_zip()


if __name__ == '__main__':
    unittest.main()
