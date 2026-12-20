"""Isolated standard-library tests; never open production Builder data or launch tools."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

BUILDER = Path(__file__).resolve().parents[1]
ROOT = BUILDER.parent
MODULE = Path(os.environ.get('MEILIS_INVENTORY_TEST_MODULE', BUILDER/'scripts/offline_input_inventory.py'))
spec = importlib.util.spec_from_file_location('inventory', MODULE)
inv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)


class InventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = (ROOT/inv.INDEX).read_bytes()
        cls.original_paths = inv.paths_from_index(cls.original)
        text = cls.original.decode()
        start = text.index('let files = [') + len('let files = [')
        end = text.index('];', start)
        cls.prefix, cls.suffix = text[:start], text[end:]

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='inventory-test-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)/'source'
        self.root.mkdir()
        self.index = self.root/inv.INDEX
        self.index.parent.mkdir(parents=True)
        self.runtime = self.root/inv.RUNTIME
        self.runtime.mkdir(parents=True)
        self.write_list('"a.c", "ui/b.h",')
        (self.runtime/'a.c').write_bytes(b'code\0\xff')
        (self.runtime/'ui').mkdir()
        (self.runtime/'ui/b.h').write_bytes(b'header')

    def write_list(self, body):
        self.index.write_text(self.prefix+body+self.suffix)

    def baseline(self, value=None):
        value = inv.snapshot(self.root) if value is None else value
        path = Path(self.temporary.name)/'baseline.json'
        data = json.dumps(value, sort_keys=True, indent=2).encode()
        path.write_bytes(data)
        return path, hashlib.sha256(data).hexdigest()

    def test_real_existing_index(self):
        self.assertEqual(len(self.original_paths), 57)
        value = inv.snapshot(ROOT)
        self.assertEqual(set(value['entries']), set(self.original_paths))
        for name, item in value['entries'].items():
            data = (ROOT/inv.RUNTIME/name).read_bytes()
            self.assertEqual(item, dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        self.assertEqual(value['index_record']['sha256'], hashlib.sha256(self.original).hexdigest())

    def test_snapshot_repeat_and_labels(self):
        value = inv.snapshot(self.root)
        self.assertEqual(value, inv.snapshot(self.root))
        self.assertEqual(value['authenticity'], 'not-verified')
        self.assertEqual(value['compatibility'], 'not-tested')
        self.assertEqual(value['licensing'], 'not-assessed')
        self.assertEqual(value['entries']['a.c']['bytes'], 6)
        self.assertNotIn(str(self.root), json.dumps(value))
        self.assertEqual(inv.decode_snapshot(json.dumps(value).encode()), value)

    def test_compare_match(self):
        path, digest = self.baseline()
        self.assertEqual(inv.check(self.root, path, digest)['result'], 'MATCH')

    def test_changed_bytes(self):
        path, digest = self.baseline()
        (self.runtime/'a.c').write_bytes(b'changed')
        result = inv.check(self.root, path, digest)
        self.assertEqual(result['result'], 'MISMATCH')
        self.assertEqual(result['different_inputs'], ['a.c'])
        self.assertFalse(result['index_changed'])

    def test_removed_index_entry(self):
        path, digest = self.baseline()
        self.write_list('"a.c",')
        result = inv.check(self.root, path, digest)
        self.assertEqual(result['different_inputs'], ['ui/b.h'])
        self.assertTrue(result['index_changed'])
        self.assertEqual(result['result'], 'MISMATCH')

    def test_added_index_entry(self):
        path, digest = self.baseline()
        (self.runtime/'new.c').write_bytes(b'new')
        self.write_list('"a.c", "ui/b.h", "new.c",')
        self.assertEqual(inv.check(self.root, path, digest)['different_inputs'], ['new.c'])

    def test_unindexed_files_not_claimed(self):
        first = inv.snapshot(self.root)
        (self.runtime/'unindexed.c').write_bytes(b'not indexed')
        self.assertEqual(first, inv.snapshot(self.root))

    def test_missing_input(self):
        (self.runtime/'a.c').unlink()
        with self.assertRaises(OSError):
            inv.snapshot(self.root)

    def test_literal_grammar(self):
        for body in ['', '"a.c"', 'include!("x"),', '"a.c",/*x*/', 'r"a.c",', '"a\\x2ec",', 'foo,', '"a.c";']:
            with self.subTest(body=body), self.assertRaises(ValueError):
                inv.paths_from_index((self.prefix+body+self.suffix).encode())

    def test_invalid_paths(self):
        for name in ['', '.', '..', '../a.c', 'ui/../a.c', '/absolute', 'a//b', 'a/', './a', 'a\\b', 'https://x', 'a\x00b', 'é.c', 'a'*241]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                inv.checked_path(name)

    def test_valid_paths(self):
        for name in ['a.c', 'ui/a-b_2.h', 'OFL-Inter.txt', 'x/.hidden']:
            self.assertEqual(inv.checked_path(name), name)

    def test_path_traversal_in_index(self):
        for name in ['../x', '/absolute', 'ui/../x', 'a//b']:
            self.write_list(json.dumps(name)+',')
            with self.subTest(name=name), self.assertRaises(ValueError):
                inv.snapshot(self.root)

    def test_duplicate_case_paths(self):
        for body in ['"a.c", "a.c",', '"a.c", "A.c",']:
            self.write_list(body)
            with self.assertRaises(ValueError):
                inv.snapshot(self.root)

    def test_unknown_generator(self):
        changed = self.index.read_bytes().replace(b'tauri_build::build();', b'evil();')
        with self.assertRaisesRegex(ValueError, 'generator shape'):
            inv.paths_from_index(changed)

    def test_non_utf8_index(self):
        self.index.write_bytes(b'\xff')
        with self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_missing_and_duplicate_lists(self):
        for data in [b'not a list', self.original+self.original, b'let files = [']:
            with self.assertRaises(ValueError):
                inv.paths_from_index(data)

    def test_file_count_limit(self):
        self.write_list(','.join('"f%d"'%i for i in range(inv.MAX_FILES+1))+',')
        with self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_file_symlink(self):
        (self.runtime/'a.c').unlink()
        (self.runtime/'a.c').symlink_to(self.runtime/'ui/b.h')
        with self.assertRaises(OSError):
            inv.snapshot(self.root)

    def test_directory_symlink(self):
        (self.runtime/'ui/b.h').unlink()
        (self.runtime/'ui').rmdir()
        (self.runtime/'ui').symlink_to(self.index.parent, target_is_directory=True)
        with self.assertRaises(OSError):
            inv.snapshot(self.root)

    def test_root_symlink(self):
        alias = Path(self.temporary.name)/'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(OSError):
            inv.snapshot(alias)

    def test_index_symlink(self):
        target = self.index.with_name('saved')
        self.index.rename(target)
        self.index.symlink_to(target)
        with self.assertRaises(OSError):
            inv.snapshot(self.root)

    def test_hardlink(self):
        os.link(self.runtime/'a.c', self.runtime/'linked')
        with self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_fifo_no_block(self):
        (self.runtime/'a.c').unlink()
        os.mkfifo(self.runtime/'a.c')
        with self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_directory_as_file(self):
        (self.runtime/'a.c').unlink()
        (self.runtime/'a.c').mkdir()
        with self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_file_size_limit(self):
        with mock.patch.object(inv, 'MAX_FILE', 5), self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_total_size_limit(self):
        with mock.patch.object(inv, 'MAX_TOTAL', 8), self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_read_growth_limit(self):
        with inv.Tree(self.root) as tree:
            with mock.patch.object(inv.os, 'read', return_value=b'x'*20), self.assertRaises(ValueError):
                tree.read(inv.RUNTIME+'/a.c', 10)

    def test_changed_during_read(self):
        real = os.fstat
        calls = 0
        def changed(fd):
            nonlocal calls
            value = real(fd)
            calls += 1
            if calls == 2:
                attrs = {name: getattr(value, name) for name in ['st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns']}
                attrs['st_mtime_ns'] += 1
                return type('Changed', (), attrs)()
            return value
        with inv.Tree(self.root) as tree:
            with mock.patch.object(inv.os, 'fstat', side_effect=changed), self.assertRaises(ValueError):
                tree.read(inv.RUNTIME+'/a.c', 100)

    def test_changed_index_between_reads(self):
        original = inv.Tree.read
        calls = 0
        def read(tree, name, limit):
            nonlocal calls
            data = original(tree, name, limit)
            if name == inv.INDEX:
                calls += 1
                if calls == 2:
                    return data+b'\n'
            return data
        with mock.patch.object(inv.Tree, 'read', new=read), self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_pinned_baseline_required(self):
        path, digest = self.baseline()
        for bad in ['', 'A'*64, '0'*64, 'x', None]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                inv.check(self.root, path, bad)
        path.write_bytes(path.read_bytes()+b'\n')
        with self.assertRaises(ValueError):
            inv.check(self.root, path, digest)

    def test_snapshot_schema_and_claims(self):
        value = inv.snapshot(self.root)
        for key, item in [('schema', True), ('schema', 2), ('authenticity', 'verified'), ('compatibility', 'qualified'), ('unknown', 1), ('entries', []), ('entries', {}), ('index_record', {})]:
            changed = dict(value)
            changed[key] = item
            with self.subTest(key=key, item=item), self.assertRaises(ValueError):
                inv.decode_snapshot(json.dumps(changed).encode())

    def test_snapshot_records(self):
        for item in [{'bytes': True, 'sha256': '0'*64}, {'bytes': -1, 'sha256': '0'*64}, {'bytes': 1, 'sha256': 'A'*64}, {'bytes': 1, 'sha256': 'x'}, {'bytes': 0, 'sha256': '0'*64, 'extra': 0}]:
            value = inv.snapshot(self.root)
            value['entries']['a.c'] = item
            with self.assertRaises(ValueError):
                inv.decode_snapshot(json.dumps(value).encode())

    def test_duplicate_json_keys(self):
        data = json.dumps(inv.snapshot(self.root))
        duplicate = data.replace('"schema": 1,', '"schema": 1, "schema": 1,', 1)
        self.assertNotEqual(data, duplicate)
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            inv.decode_snapshot(duplicate.encode())
        duplicate = data.replace('"bytes": 6,', '"bytes": 6, "bytes": 6,', 1)
        self.assertNotEqual(data, duplicate)
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            inv.decode_snapshot(duplicate.encode())

    def test_snapshot_missing_keys_and_bad_json(self):
        value = inv.snapshot(self.root)
        for key in value:
            partial = dict(value)
            del partial[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                inv.decode_snapshot(json.dumps(partial).encode())
        for data in [b'null', b'[]', b'{', b'\xff']:
            with self.subTest(data=data), self.assertRaises(ValueError):
                inv.decode_snapshot(data)

    def test_snapshot_byte_limits(self):
        value = inv.snapshot(self.root)
        value['entries']['a.c']['bytes'] = inv.MAX_FILE + 1
        with self.assertRaises(ValueError):
            inv.decode_snapshot(json.dumps(value).encode())
        value = inv.snapshot(self.root)
        with mock.patch.object(inv, 'MAX_TOTAL', 8), self.assertRaises(ValueError):
            inv.decode_snapshot(json.dumps(value).encode())

    def test_index_metadata_size_limit(self):
        with mock.patch.object(inv, 'MAX_METADATA', len(self.index.read_bytes())-1), self.assertRaises(ValueError):
            inv.snapshot(self.root)

    def test_baseline_metadata_size_limit(self):
        path, digest = self.baseline()
        with mock.patch.object(inv, 'MAX_METADATA', path.stat().st_size-1), self.assertRaises(ValueError):
            inv.check(self.root, path, digest)

    def test_snapshot_limits(self):
        with self.assertRaises(ValueError):
            inv.decode_snapshot(b' '*(inv.MAX_METADATA+1))
        value = inv.snapshot(self.root)
        value['entries'] = {'f%d'%i: inv.record(b'') for i in range(inv.MAX_FILES+1)}
        with self.assertRaises(ValueError):
            inv.decode_snapshot(json.dumps(value).encode())

    def test_snapshot_path_and_case(self):
        for names in [('../a',), ('a', 'A')]:
            value = inv.snapshot(self.root)
            value['entries'] = {n: inv.record(b'') for n in names}
            with self.assertRaises(ValueError):
                inv.decode_snapshot(json.dumps(value).encode())

    def test_baseline_symlink_hardlink(self):
        path, digest = self.baseline()
        alias = path.with_name('alias.json')
        alias.symlink_to(path)
        with self.assertRaises(OSError):
            inv.check(self.root, alias, digest)
        alias.unlink()
        os.link(path, alias)
        with self.assertRaises(ValueError):
            inv.check(self.root, path, digest)

    def test_no_content_writes_or_tool_exec(self):
        before = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        path, digest = self.baseline()
        with mock.patch.object(subprocess, 'run', side_effect=AssertionError('exec')), mock.patch.object(os, 'system', side_effect=AssertionError('exec')), mock.patch.object(Path, 'write_bytes', side_effect=AssertionError('write')), mock.patch.object(Path, 'write_text', side_effect=AssertionError('write')):
            self.assertEqual(inv.check(self.root, path, digest)['result'], 'MATCH')
        after = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def call_main(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = inv.main(['--root', str(self.root), *map(str, args)])
        return code, json.loads(output.getvalue())

    def test_cli_results(self):
        code, value = self.call_main('snapshot')
        self.assertEqual(code, 0)
        path, digest = self.baseline(value)
        self.assertEqual(self.call_main('check', '--baseline', path, '--baseline-sha256', digest)[0], 0)
        (self.runtime/'a.c').write_bytes(b'other')
        self.assertEqual(self.call_main('check', '--baseline', path, '--baseline-sha256', digest)[0], 1)
        self.assertEqual(self.call_main('check', '--baseline', path, '--baseline-sha256', '0'*64)[0], 2)

    def test_cli_rejects_malformed_or_missing(self):
        (self.runtime/'a.c').unlink()
        code, value = self.call_main('snapshot')
        self.assertEqual((code, value['result']), (2, 'REJECTED'))
        path = Path(self.temporary.name)/'deep.json'
        path.write_bytes(b'['*2000+b']'*2000)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(self.call_main('check', '--baseline', path, '--baseline-sha256', digest)[0], 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
