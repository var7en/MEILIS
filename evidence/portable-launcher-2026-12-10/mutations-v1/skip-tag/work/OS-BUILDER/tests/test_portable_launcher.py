"""Opt-in exact generated launcher tests; only private fixtures and fake QEMU."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

import test_portable_archive as archive_tests

phone_project = archive_tests.phone_project


class PortableLauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='meilis-launcher-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bundle_root = self.root / 'распаковано с пробелом'
        self.bundle_root.mkdir()
        self.caller = self.root / 'другая папка'
        self.caller.mkdir()
        self.output = self.root / 'output'
        self.output.mkdir()
        self.guest = self.root / 'guest'
        self.guest.mkdir()
        self.elf = self.bundle_root / 'meilis.elf'
        self.elf_bytes = b'private launcher ELF fixture\0' * 19
        self.elf.write_bytes(self.elf_bytes)
        self.digest = hashlib.sha256(self.elf_bytes).hexdigest()
        self.tag = 'MEILUI01' + 'b' * 64
        self.disk = self.bundle_root / 'desktop.raw'
        self.initial = self.tag.encode().ljust(512, b'\0') + bytes(5120)
        self.sentinel = self.root / 'unrelated'
        self.sentinel.write_bytes(b'private user sentinel')
        self.bin = self.root / 'fake bin'
        self.bin.mkdir()
        self.qemu = self.bin / 'qemu-system-arm'
        self.qemu.write_text('#!' + sys.executable + '\nimport json,os,sys\nfrom pathlib import Path\nPath(os.environ["MEILIS_TEST_RECORD"]).write_text(json.dumps({"argv":sys.argv,"cwd":os.getcwd()}))\nsys.exit(37)\n')
        self.qemu.chmod(0o700)
        with mock.patch.object(phone_project.image, 'ROOT', self.guest):
            bundle = phone_project.portable(self.output, self.elf, self.digest, self.tag)
        with zipfile.ZipFile(bundle) as archive:
            self.script = archive.read('start.py').decode()
        self.start = self.bundle_root / 'start.py'
        self.start.write_text(self.script)
        self.calls = []
        self.record = self.root / 'handoff.json'

    def invoke(self, args=(), platform='linux', qemu='fixture', code=37, error=None):
        chosen = str(self.qemu) if qemu == 'fixture' else qemu
        def call(argv):
            self.calls.append((list(argv), Path.cwd()))
            if error is not None:
                raise error
            return code
        previous = Path.cwd()
        try:
            os.chdir(self.caller)
            with mock.patch.object(shutil, 'which', return_value=chosen), mock.patch.object(sys, 'platform', platform), mock.patch.object(sys, 'argv', [str(self.start)] + list(args)), mock.patch.object(subprocess, 'call', side_effect=call):
                with self.assertRaises(SystemExit) as caught:
                    exec(compile(self.script, str(self.start), 'exec'), {'__file__': str(self.start), '__name__': '__main__'})
            return caught.exception.code
        finally:
            os.chdir(previous)

    def snapshot(self, path):
        stat = path.lstat()
        data = os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
        return (data, stat.st_mode, stat.st_mtime_ns, stat.st_ino, stat.st_nlink)

    def reject(self, message='Не подходит файл настроек. Старые данные оставлены на месте.'):
        before = self.snapshot(self.disk)
        self.assertEqual(self.invoke(), message)
        self.assertEqual(self.calls, [], 'invalid fixture must not reach subprocess.call')
        self.assertEqual(self.snapshot(self.disk), before)
        self.assertEqual(self.sentinel.read_bytes(), b'private user sentinel')
        self.assertFalse((self.caller / 'desktop.raw').exists())

    def handoff(self, args=(), platform='linux', code=37):
        self.assertEqual(self.invoke(args=args, platform=platform, code=code), code)
        self.assertEqual(len(self.calls), 1)
        argv, cwd = self.calls[0]
        self.assertEqual(cwd, self.bundle_root)
        self.assertEqual(argv[0], str(self.qemu))
        self.assertEqual(argv[argv.index('-serial') + 1], 'stdio')
        self.assertEqual(argv[argv.index('-M') + 1], 'virt-11.1,secure=off,virtualization=off,gic-version=2')
        self.assertEqual(argv[argv.index('-nic') + 1], 'none')
        self.assertEqual(argv[argv.index('-monitor') + 1], 'none')
        self.assertEqual(argv[argv.index('-semihosting-config') + 1], 'enable=off')
        self.assertIn('loader,file=meilis.elf,cpu-num=0', argv)
        self.assertIn('name=opt/meilis/layout,string=portrait', argv)
        self.assertEqual(argv[-6:], ['-rtc', 'base=localtime', '-drive', 'file=desktop.raw,format=raw,if=none,id=ui,cache=writeback', '-device', 'virtio-blk-device,drive=ui'])
        self.assertEqual(argv.count('-drive'), 1)
        self.assertEqual(self.elf.read_bytes(), self.elf_bytes)
        self.assertEqual(self.sentinel.read_bytes(), b'private user sentinel')
        self.assertFalse((self.caller / 'desktop.raw').exists())
        return argv

    def child(self, args=()):
        env = dict(os.environ, PATH=str(self.bin), MEILIS_TEST_RECORD=str(self.record), PYTHONDONTWRITEBYTECODE='1')
        return subprocess.run([sys.executable, '-I', '-B', str(self.start)] + list(args), cwd=self.caller, env=env, capture_output=True, timeout=15)

    def test_no_qemu_stops_before_disk_creation(self):
        self.assertEqual(self.invoke(qemu=None), 'Для запуска нужен QEMU с машиной virt-11.1.')
        self.assertEqual(self.calls, [])
        self.assertFalse(self.disk.exists())

    def test_qemu_directory_stops_before_disk_creation(self):
        self.assertEqual(self.invoke(qemu=str(self.bin)), 'Для запуска нужен QEMU с машиной virt-11.1.')
        self.assertEqual(self.calls, [])
        self.assertFalse(self.disk.exists())

    def test_missing_elf_stops_before_disk_creation(self):
        self.elf.unlink()
        with self.assertRaises(FileNotFoundError):
            self.invoke()
        self.assertEqual(self.calls, [])
        self.assertFalse(self.disk.exists())

    def test_corrupt_elf_stops_before_disk_creation(self):
        self.elf.write_bytes(b'corrupted')
        self.assertEqual(self.invoke(), 'Образ повреждён.')
        self.assertEqual(self.calls, [])
        self.assertFalse(self.disk.exists())

    def test_corrupt_elf_preserves_existing_disk(self):
        self.disk.write_bytes(self.initial)
        self.elf.write_bytes(b'corrupted')
        self.reject('Образ повреждён.')

    def test_new_disk_exact_bytes_and_private_cwd(self):
        self.handoff()
        self.assertEqual(self.disk.read_bytes(), self.initial)

    def test_existing_disk_payload_and_metadata_preserved(self):
        data = self.initial[:512] + bytes(range(256)) * 20
        self.disk.write_bytes(data)
        before = self.snapshot(self.disk)
        self.handoff()
        self.assertEqual(self.snapshot(self.disk), before)

    def test_wrong_header_rejected_without_replacement(self):
        self.disk.write_bytes(b'X' + self.initial[1:])
        self.reject()

    def test_truncated_disk_rejected(self):
        self.disk.write_bytes(self.initial[:-1])
        self.reject()

    def test_oversized_disk_rejected(self):
        self.disk.write_bytes(self.initial + b'X')
        self.reject()

    def test_empty_disk_rejected(self):
        self.disk.write_bytes(b'')
        self.reject()

    def test_disk_directory_rejected(self):
        self.disk.mkdir()
        self.reject()

    def test_symlink_to_valid_disk_rejected(self):
        target = self.root / 'target.raw'
        target.write_bytes(self.initial)
        self.disk.symlink_to(target)
        before = self.snapshot(target)
        self.reject()
        self.assertEqual(self.snapshot(target), before)

    def test_dangling_symlink_not_followed_or_replaced(self):
        target = self.root / 'missing.raw'
        self.disk.symlink_to(target)
        before = self.snapshot(self.disk)
        with self.assertRaises(FileExistsError):
            self.invoke()
        self.assertEqual(self.calls, [])
        self.assertEqual(self.snapshot(self.disk), before)
        self.assertFalse(target.exists())

    def test_hardlink_rejected_and_both_names_preserved(self):
        target = self.root / 'target.raw'
        target.write_bytes(self.initial)
        os.link(target, self.disk)
        before = self.snapshot(target)
        self.reject()
        self.assertEqual(self.snapshot(target), before)

    def test_check_keeps_headless_display(self):
        argv = self.handoff(args=['--check'])
        self.assertEqual(argv[argv.index('-display') + 1], 'none')

    def test_darwin_uses_cocoa(self):
        argv = self.handoff(platform='darwin')
        self.assertEqual(argv[argv.index('-display') + 1], 'cocoa,show-cursor=on')

    def test_linux_uses_default_display(self):
        argv = self.handoff()
        self.assertEqual(argv[argv.index('-display') + 1], 'default,show-cursor=on')

    def test_windows_branch_uses_default_display(self):
        argv = self.handoff(platform='win32')
        self.assertEqual(argv[argv.index('-display') + 1], 'default,show-cursor=on')

    def test_unknown_cli_args_not_forwarded_to_qemu(self):
        argv = self.handoff(args=['--check', '-drive', 'file=user-owned.raw', '$(touch user-owned)'])
        self.assertNotIn('file=user-owned.raw', argv)
        self.assertNotIn('$(touch user-owned)', argv)
        self.assertNotIn('--check', argv)

    def test_zero_exit_forwarded(self):
        self.handoff(code=0)

    def test_handoff_exception_identity_preserves_existing_disk(self):
        self.disk.write_bytes(self.initial)
        before = self.snapshot(self.disk)
        error = OSError('private injected handoff failure')
        with self.assertRaises(OSError) as caught:
            self.invoke(error=error)
        self.assertIs(caught.exception, error)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.snapshot(self.disk), before)

    def test_generated_template_substitutions_and_syntax(self):
        compile(self.script, str(self.start), 'exec')
        self.assertIn(self.digest, self.script)
        self.assertIn(self.tag, self.script)
        for placeholder in ['@DIGEST@', '@TAG@', '@ARGS@']:
            self.assertNotIn(placeholder, self.script)

    def test_real_child_check_fake_qemu_argv_cwd_exit(self):
        result = self.child(['--check'])
        self.assertEqual(result.returncode, 37, result.stderr.decode())
        self.assertEqual(result.stdout, b'')
        self.assertEqual(result.stderr, b'')
        record = json.loads(self.record.read_text())
        self.assertEqual(record['cwd'], str(self.bundle_root))
        self.assertEqual(record['argv'][0], str(self.qemu))
        self.assertEqual(record['argv'][record['argv'].index('-display') + 1], 'none')
        self.assertEqual(record['argv'][-6:], ['-rtc', 'base=localtime', '-drive', 'file=desktop.raw,format=raw,if=none,id=ui,cache=writeback', '-device', 'virtio-blk-device,drive=ui'])
        self.assertEqual(self.disk.read_bytes(), self.initial)
        self.assertFalse((self.caller / 'desktop.raw').exists())

    def test_real_child_default_fake_qemu_preserves_existing_disk(self):
        self.disk.write_bytes(self.initial[:512] + b'Q' * 5120)
        before = self.snapshot(self.disk)
        result = self.child()
        self.assertEqual(result.returncode, 37, result.stderr.decode())
        record = json.loads(self.record.read_text())
        expected = 'cocoa,show-cursor=on' if sys.platform == 'darwin' else 'default,show-cursor=on'
        self.assertEqual(record['argv'][record['argv'].index('-display') + 1], expected)
        self.assertEqual(self.snapshot(self.disk), before)

    def test_real_child_bad_disk_never_calls_fake_qemu(self):
        self.disk.write_bytes(b'X' + self.initial[1:])
        before = self.snapshot(self.disk)
        result = self.child(['--check'])
        self.assertEqual(result.returncode, 1)
        self.assertIn('Не подходит файл настроек.', result.stderr.decode())
        self.assertFalse(self.record.exists())
        self.assertEqual(self.snapshot(self.disk), before)

    def test_real_child_corrupt_elf_never_creates_disk_or_calls_fake_qemu(self):
        self.elf.write_bytes(b'corrupted')
        result = self.child(['--check'])
        self.assertEqual(result.returncode, 1)
        self.assertIn('Образ повреждён.', result.stderr.decode())
        self.assertFalse(self.record.exists())
        self.assertFalse(self.disk.exists())


if __name__ == '__main__':
    unittest.main()
