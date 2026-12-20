"""Opt-in private-fixture tests for prepare's unpublished ELF ownership only."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'system/virt-armv7'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src-tauri/src/builders'))
import phone_project


class InjectedFailure(RuntimeError):
    pass


class ProjectElfStagingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='meilis-elf-staging-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / 'output'
        self.output.mkdir()
        self.guest = self.root / 'guest'
        (self.guest / 'ui').mkdir(parents=True)
        self.data = b'private prepared ELF fixture\0' * 32
        self.digest = hashlib.sha256(self.data).hexdigest()
        self.artifact = self.output / (self.digest + '.elf')
        self.artifact.write_bytes(b'old published ELF')
        self.sentinel = self.output / 'unrelated'
        self.sentinel.write_bytes(b'user-owned sentinel')
        self.before = {p.name: (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns) for p in self.output.iterdir()}
        self.tag = 'MEILUI01' + 'a' * 64
        self.layout = 'private layout ' + self.tag + '\n'
        self.config = {'private': 'fixture'}
        self.bundle = self.output / 'fixture.zip'
        self.error = InjectedFailure('original ELF staging failure')
        self.addCleanup(mock.patch.stopall)
        mock.patch.object(phone_project.image, 'ROOT', self.guest).start()
        mock.patch.object(phone_project, 'header', return_value=self.layout).start()
        def build(work, screen_volume):
            self.assertTrue(screen_volume)
            self.work = work
            self.elf = work / 'meilis.elf'
            self.elf.write_bytes(self.data)
            print('private build fixture')
            return self.elf
        self.build = mock.patch.object(phone_project.image, 'build', side_effect=build).start()
        self.screen = mock.patch.object(phone_project.image, 'screen_roundtrip', return_value=True).start()
        self.portable = mock.patch.object(phone_project, 'portable', return_value=self.bundle).start()

    def call(self):
        return phone_project.prepare(self.output, self.config, 'private-session')

    def unchanged(self):
        after = {p.name: (p.read_bytes(), p.stat().st_mode, p.stat().st_mtime_ns) for p in self.output.iterdir() if p.name != 'private-session.build.log'}
        self.assertEqual(after, self.before)
        self.assertEqual(set(self.guest.iterdir()), {self.guest / 'ui'})

    def assert_failure(self):
        caught = None
        try:
            self.call()
        except BaseException as error:
            caught = error
        self.assertIs(caught, self.error, 'original exception identity must survive cleanup')
        self.portable.assert_not_called()
        self.unchanged()

    def check_success(self):
        result = self.call()
        self.assertEqual(result, {'bundle': str(self.bundle), 'sha256': self.digest, 'artifact': str(self.artifact), 'session': 'private-session', 'bank': 'private-session', 'tag': self.tag})
        self.assertEqual(self.artifact.read_bytes(), self.data)
        self.assertEqual(set(p.name for p in self.output.iterdir()), {self.artifact.name, 'unrelated', 'private-session.build.log'})
        self.assertEqual(self.sentinel.read_bytes(), self.before['unrelated'][0])
        self.assertEqual((self.guest / 'ui/layout.h').read_text(), self.layout)
        self.assertEqual((self.output / 'private-session.build.log').read_text(), 'private build fixture\n')
        self.assertFalse(self.work.exists())
        self.screen.assert_called_once_with(self.elf, self.work, 'portrait-test', self.config)
        self.portable.assert_called_once_with(self.output, self.elf, self.digest, self.tag)

    def allocate_proxy(self, write_error=False, close_error=False):
        allocate = tempfile.NamedTemporaryFile
        error = self.error
        class Proxy:
            def __init__(self, *args, **kwargs):
                self.file = allocate(*args, **kwargs)
                self.name = self.file.name
            def __enter__(self):
                return self
            def write(self, data):
                if write_error:
                    self.file.write(data[:5])
                    raise error
                return self.file.write(data)
            def __exit__(self, *args):
                self.file.close()
                if close_error:
                    raise error
        return mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', Proxy)

    def test_success_replaces_only_target(self):
        self.check_success()

    def test_success_new_artifact(self):
        self.artifact.unlink()
        self.check_success()

    def test_partial_write_failure(self):
        with self.allocate_proxy(write_error=True):
            self.assert_failure()

    def test_close_failure(self):
        with self.allocate_proxy(close_error=True):
            self.assert_failure()

    def test_replace_failure(self):
        with mock.patch.object(phone_project.os, 'replace', side_effect=self.error):
            self.assert_failure()

    def test_allocation_failure(self):
        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', side_effect=self.error):
            self.assert_failure()

    def test_second_elf_read_failure(self):
        read = Path.read_bytes
        reads = []
        def read_bytes(path):
            if path.name == 'meilis.elf':
                reads.append(path)
                if len(reads) == 2:
                    raise self.error
            return read(path)
        with mock.patch.object(Path, 'read_bytes', read_bytes):
            self.assert_failure()
        self.assertEqual(len(reads), 2)

    def test_control_flow_cleanup(self):
        self.error = KeyboardInterrupt('private control-flow fixture')
        with self.allocate_proxy(write_error=True):
            self.assert_failure()

    def test_cleanup_failure_preserves_original(self):
        unlink = Path.unlink
        attempts = []
        def deny(path, *args, **kwargs):
            if path.parent == self.output and path.name not in self.before and path.suffix != '.log':
                attempts.append(path)
                raise PermissionError('private unlink refusal')
            return unlink(path, *args, **kwargs)
        caught = None
        with self.allocate_proxy(write_error=True), mock.patch.object(Path, 'unlink', deny):
            try:
                self.call()
            except BaseException as error:
                caught = error
        self.assertIs(caught, self.error)
        self.assertEqual(len(attempts), 1)
        self.assertEqual({p.name for p in self.output.iterdir()} - set(self.before) - {'private-session.build.log'}, {attempts[0].name})
        self.assertEqual(self.artifact.read_bytes(), self.before[self.artifact.name][0])
        attempts[0].unlink()
        self.unchanged()

    def test_descriptor_closed_before_replace(self):
        allocate = tempfile.NamedTemporaryFile
        replace = phone_project.os.replace
        handles = []
        def track(*args, **kwargs):
            handle = allocate(*args, **kwargs)
            handles.append(handle)
            return handle
        def publish(source, target):
            self.assertEqual(len(handles), 1)
            self.assertTrue(handles[0].closed)
            self.assertEqual(Path(source), Path(handles[0].name))
            self.assertEqual(Path(target), self.artifact)
            return replace(source, target)
        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', track), mock.patch.object(phone_project.os, 'replace', publish):
            self.check_success()

    def test_success_never_unlinks_published_path(self):
        unlink = Path.unlink
        def guarded(path, *args, **kwargs):
            if path.parent == self.output:
                raise AssertionError('no unlink after ELF publication')
            return unlink(path, *args, **kwargs)
        with mock.patch.object(Path, 'unlink', guarded):
            self.check_success()

    def test_build_failure_before_allocation(self):
        self.build.side_effect = self.error
        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', side_effect=AssertionError('unexpected pre-check allocation')) as allocate:
            self.assert_failure()
        allocate.assert_not_called()

    def test_screen_failure_before_allocation(self):
        self.screen.return_value = False
        with mock.patch.object(phone_project.tempfile, 'NamedTemporaryFile', side_effect=AssertionError('unexpected pre-check allocation')) as allocate:
            with self.assertRaisesRegex(RuntimeError, 'Проверка экрана'):
                self.call()
        allocate.assert_not_called()
        self.portable.assert_not_called()
        self.unchanged()

    def test_late_bundle_failure_keeps_published_elf(self):
        self.portable.side_effect = self.error
        caught = None
        try:
            self.call()
        except BaseException as error:
            caught = error
        self.assertIs(caught, self.error)
        self.assertEqual(self.artifact.read_bytes(), self.data)
        self.assertEqual(set(p.name for p in self.output.iterdir()), {self.artifact.name, 'unrelated', 'private-session.build.log'})
        self.assertFalse(self.work.exists())
        self.assertEqual(self.sentinel.read_bytes(), self.before['unrelated'][0])


if __name__ == '__main__':
    unittest.main()
