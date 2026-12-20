"""Opt-in conformance checks for the existing MINI and MEILFS01 writers."""
import binascii
import os
from pathlib import Path
import random
import stat
import struct
import subprocess
import sys
import tempfile
import unittest

import initpack
import pack_disk


class PackerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='meilis-packer-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'files'
        self.source.mkdir()

    def put(self, files):
        for path in self.source.iterdir():
            path.unlink()
        for name, data in files:
            (self.source / name).write_bytes(data)

    def mini(self, image, files):
        self.assertIsInstance(image, bytes)
        self.assertEqual(image[:4], b'MINI')
        version, size, count = struct.unpack_from('<III', image, 4)
        self.assertEqual((version, size, count), (0, len(image), len(files)))
        self.assertLessEqual(size, 16384)
        cursor = 16 + 28 * count
        for i, (name, kind, payload) in enumerate(files):
            raw_name, stored_kind, offset, length = struct.unpack_from('<16sIII', image, 16 + 28 * i)
            self.assertEqual(raw_name, name.encode('ascii').ljust(16, b'\0'))
            self.assertEqual((stored_kind, offset, length), (kind, cursor, len(payload)))
            self.assertEqual(image[offset:offset + length], payload)
            cursor += length
        self.assertEqual(cursor, len(image))

    def disk(self, image, files):
        self.assertIsInstance(image, bytes)
        ordered = sorted(files)
        self.assertEqual(image[:8], b'MEILFS01')
        version, count, sectors, directory_crc, header_crc = struct.unpack_from('<IIIII', image, 8)
        self.assertEqual((version, count, sectors), (0, len(files), len(image) // 512))
        self.assertEqual(len(image) % 512, 0)
        self.assertEqual(header_crc, binascii.crc32(image[:24]))
        self.assertEqual(image[28:512], bytes(484))
        self.assertEqual(directory_crc, binascii.crc32(image[512:1024]))
        cursor = 1024
        for i, (name, payload) in enumerate(ordered):
            raw_name, sector, length, crc, flags = struct.unpack_from('<16sIIII', image, 512 + 32 * i)
            self.assertEqual(raw_name, name.encode('ascii').ljust(16, b'\0'))
            self.assertEqual((sector, length, crc, flags), (cursor // 512, len(payload), binascii.crc32(payload), 0))
            self.assertEqual(image[cursor:cursor + length], payload)
            padded_end = cursor + ((len(payload) + 511) // 512) * 512
            self.assertEqual(image[cursor + length:padded_end], bytes(padded_end - cursor - length))
            cursor = padded_end
        self.assertEqual(image[512 + 32 * count:1024], bytes(512 - 32 * count))
        self.assertEqual(cursor, len(image))

    def test_mini_golden(self):
        files = [('a', 1, b'x')]
        expected = b'MINI' + struct.pack('<III', 0, 45, 1) + b'a' + bytes(15) + struct.pack('<III', 1, 44, 1) + b'x'
        self.assertEqual(initpack.pack(files), expected)
        self.mini(expected, files)

    def test_mini_counts(self):
        for count in range(1, 9):
            files = [(f'f{i}', 1, b'text\n') for i in range(count)]
            self.mini(initpack.pack(files), files)
        for count in [0, 9]:
            with self.assertRaises(ValueError):
                initpack.pack([(f'f{i}', 1, b'x') for i in range(count)])

    def test_mini_names(self):
        for name in ['a', '0', 'a._-0', 'z' * 15]:
            files = [(name, 1, b'x')]
            self.mini(initpack.pack(files), files)
        for name in ['', 'a' * 16, '.a', '_a', '-a', 'A', 'a/b', 'a\\b', 'a b', 'я', 'a\0', 'a\n']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                initpack.pack([(name, 1, b'x')])
        with self.assertRaises(ValueError):
            initpack.pack([('a', 1, b'x'), ('a', 2, bytes(4))])

    def test_mini_text_alphabet(self):
        payload = ('\n' + ''.join(map(chr, range(32, 127))) + ''.join(map(chr, range(1040, 1104))) + 'Ёё').encode('utf8')
        files = [('text', 1, payload)]
        self.mini(initpack.pack(files), files)
        for payload in [b'\0', b'\t', b'\r', b'\x7f', b'\xff', 'é'.encode(), '🙂'.encode(), 'І'.encode(), b'\xd0']:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                initpack.pack([('a', 1, payload)])

    def test_mini_text_sizes(self):
        for size in [1, 1023, 1024]:
            files = [('a', 1, b'a' * size)]
            self.mini(initpack.pack(files), files)
        for size in [0, 1025]:
            with self.assertRaises(ValueError):
                initpack.pack([('a', 1, b'a' * size)])
        with self.assertRaises(ValueError):
            initpack.pack([('a', 1, ('я' * 513).encode())])

    def test_mini_executable_boundaries(self):
        for size in [4, 8, 4092, 4096]:
            files = [('exec', 2, bytes((i % 256 for i in range(size))))]
            self.mini(initpack.pack(files), files)
        for size in [0, 1, 2, 3, 5, 4095, 4097, 4100]:
            with self.assertRaises(ValueError):
                initpack.pack([('a', 2, bytes(size))])
        for kind in [0, 3, -1, 0xffffffff]:
            with self.assertRaises(ValueError):
                initpack.pack([('a', kind, bytes(4))])

    def test_mini_total_bound(self):
        files = [(f'p{i}', 2, bytes(4096)) for i in range(3)] + [('last', 2, bytes(3968))]
        image = initpack.pack(files)
        self.assertEqual(len(image), 16384)
        self.mini(image, files)
        with self.assertRaises(ValueError):
            initpack.pack(files[:-1] + [('last', 2, bytes(3972))])

    def test_mini_order_and_input_preserved(self):
        files = [('z', 1, bytearray(b'z')), ('a', 2, bytearray(b'1234'))]
        before = [(n, k, bytes(d)) for n, k, d in files]
        image = initpack.pack(files)
        self.mini(image, before)
        self.assertEqual([(n, k, bytes(d)) for n, k, d in files], before)
        self.assertEqual(initpack.pack(files), image)
        self.assertNotEqual(initpack.pack(list(reversed(files))), image)

    def test_mini_damage_variants(self):
        image = initpack.pack([('a', 1, b'abc'), ('b', 2, b'1234')])
        self.assertIs(initpack.test_image(image, None), image)
        for variant in ['INIT_TRUNCATED', 'INIT_BAD_RANGE', 'INIT_OVERSIZE_FILE', 'INIT_OVERLAP', 'INIT_DUPLICATE']:
            damaged = initpack.test_image(image, variant)
            self.assertIsInstance(damaged, bytes)
            self.assertNotEqual(damaged, image)
            if variant == 'INIT_TRUNCATED':
                self.assertEqual(damaged, image[:-1])
            elif variant == 'INIT_BAD_RANGE':
                self.assertEqual(struct.unpack_from('<I', damaged, 36)[0], 0xfffffffc)
            elif variant == 'INIT_OVERSIZE_FILE':
                self.assertEqual(struct.unpack_from('<I', damaged, 40)[0], 0xffffffff)
            elif variant == 'INIT_OVERLAP':
                self.assertEqual(struct.unpack_from('<I', damaged, 64)[0], struct.unpack_from('<I', image, 36)[0])
            else:
                self.assertEqual(damaged[44:60], image[16:32])
        with self.assertRaises(ValueError):
            initpack.test_image(image, 'unknown')
        self.assertEqual(image, initpack.pack([('a', 1, b'abc'), ('b', 2, b'1234')]))

    def test_mini_generated(self):
        rng = random.Random(0x4d494e49)
        for case in range(512):
            files = []
            for i in range(rng.randint(1, 8)):
                kind = rng.choice([1, 2])
                data = bytes(rng.randrange(256) for _ in range(4 * rng.randint(1, 16))) if kind == 2 else ''.join(rng.choice('abc Яё\n~') for _ in range(rng.randint(1, 48))).encode()
                files.append((f'f{case}_{i}', kind, data))
            self.mini(initpack.pack(files), files)

    def test_disk_golden(self):
        files = [('a', b'x')]
        self.put(files)
        directory = b'a' + bytes(15) + struct.pack('<IIII', 2, 1, binascii.crc32(b'x'), 0) + bytes(480)
        header = b'MEILFS01' + struct.pack('<IIII', 0, 1, 3, binascii.crc32(directory))
        expected = header + struct.pack('<I', binascii.crc32(header)) + bytes(484) + directory + b'x' + bytes(511)
        self.assertEqual(pack_disk.build(self.source), expected)
        self.disk(expected, files)

    def test_disk_counts(self):
        for count in range(1, 17):
            files = [(f'f{i}', b'x') for i in range(count)]
            self.put(files)
            self.disk(pack_disk.build(self.source), files)
        for count in [0, 17]:
            self.put([(f'f{i}', b'x') for i in range(count)])
            with self.assertRaises(ValueError):
                pack_disk.build(self.source)

    def test_disk_names(self):
        for name in ['a', '0', 'a._-0', 'z' * 15]:
            files = [(name, b'x')]
            self.put(files)
            self.disk(pack_disk.build(self.source), files)
        for name in ['a' * 16, '.a', '_a', '-a', 'A', 'a b', 'я', 'a\n']:
            self.put([(name, b'x')])
            with self.subTest(name=name), self.assertRaises(ValueError):
                pack_disk.build(self.source)

    def test_disk_file_sizes(self):
        for size in [1, 511, 512, 513, 4095, 4096]:
            files = [('a', b'x' * size)]
            self.put(files)
            self.disk(pack_disk.build(self.source), files)
        for size in [0, 4097, 8192]:
            self.put([('a', b'x' * size)])
            with self.assertRaises(ValueError):
                pack_disk.build(self.source)

    def test_disk_ascii(self):
        files = [('a', b'\n' + bytes(range(32, 127)))]
        self.put(files)
        self.disk(pack_disk.build(self.source), files)
        for byte in list(range(10)) + list(range(11, 32)) + list(range(127, 256)):
            self.put([('a', b'ok' + bytes([byte]))])
            with self.subTest(byte=byte), self.assertRaises(ValueError):
                pack_disk.build(self.source)

    def test_disk_source_types(self):
        absent = self.root / 'absent'
        file = self.root / 'file'
        file.write_bytes(b'x')
        link = self.root / 'link'
        link.symlink_to(self.source, target_is_directory=True)
        for source in [absent, file, link]:
            with self.assertRaises(ValueError):
                pack_disk.build(source)
        (self.source / 'dir').mkdir()
        with self.assertRaises(ValueError):
            pack_disk.build(self.source)
        (self.source / 'dir').rmdir()
        (self.source / 'alias').symlink_to(file)
        with self.assertRaises(ValueError):
            pack_disk.build(self.source)
        (self.source / 'alias').unlink()
        (self.source / 'alias').symlink_to(absent)
        with self.assertRaises(ValueError):
            pack_disk.build(self.source)

    def test_disk_order_padding_and_crcs(self):
        files = [('z', b'z' * 513), ('a', b'a'), ('m', b'm' * 4096)]
        self.put(files)
        image = pack_disk.build(self.source)
        self.disk(image, files)
        self.put(list(reversed(files)))
        self.assertEqual(pack_disk.build(self.source), image)
        self.put([('z', b'z' * 512 + b'y'), ('a', b'a'), ('m', b'm' * 4096)])
        changed = pack_disk.build(self.source)
        self.assertNotEqual(changed, image)
        self.assertNotEqual(changed[20:28], image[20:28])

    def test_disk_inputs_preserved(self):
        files = [('a', b'abc\n'), ('b', b'x' * 4096)]
        self.put(files)
        before = {p.name: (p.read_bytes(), stat.S_IMODE(p.stat().st_mode), p.stat().st_mtime_ns) for p in self.source.iterdir()}
        self.disk(pack_disk.build(self.source), files)
        after = {p.name: (p.read_bytes(), stat.S_IMODE(p.stat().st_mode), p.stat().st_mtime_ns) for p in self.source.iterdir()}
        self.assertEqual(before, after)
        self.assertEqual(set(p.name for p in self.root.iterdir()), {'files'})

    def cli(self, output):
        return subprocess.run([sys.executable, '-B', str(Path(pack_disk.__file__).resolve()), str(self.source), str(output)], capture_output=True, timeout=15, env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})

    def test_disk_cli_new_output(self):
        files = [('a', b'abc\n')]
        self.put(files)
        output = self.root / 'disk.raw'
        result = self.cli(output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.disk(output.read_bytes(), files)
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o444)
        self.assertIn(b'1536 bytes, 3 sectors', result.stdout)
        output.chmod(0o600)

    def test_disk_cli_existing_output(self):
        self.put([('a', b'x')])
        output = self.root / 'existing'
        output.write_bytes(b'owned sentinel')
        before = (output.read_bytes(), output.stat().st_mode, output.stat().st_mtime_ns)
        result = self.cli(output)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'pack_disk:', result.stderr)
        self.assertEqual((output.read_bytes(), output.stat().st_mode, output.stat().st_mtime_ns), before)
        alias = self.root / 'alias'
        alias.symlink_to(output)
        self.assertEqual(self.cli(alias).returncode, 1)
        self.assertTrue(alias.is_symlink())
        self.assertEqual((output.read_bytes(), output.stat().st_mode, output.stat().st_mtime_ns), before)

    def test_disk_cli_invalid_no_output(self):
        self.put([('a', b'\0')])
        output = self.root / 'missing'
        result = self.cli(output)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'pack_disk:', result.stderr)
        self.assertFalse(output.exists())
        self.assertEqual((self.source / 'a').read_bytes(), b'\0')

    def test_disk_generated(self):
        rng = random.Random(0x4d465330)
        for case in range(256):
            files = [(f'f{i}', bytes(rng.choice([10] + list(range(32, 127))) for _ in range(rng.randint(1, 1030)))) for i in range(rng.randint(1, 16))]
            rng.shuffle(files)
            self.put(files)
            self.disk(pack_disk.build(self.source), files)

    def test_disk_maximum_image(self):
        files = [(f'f{i}', b'x' * 4096) for i in range(16)]
        self.put(files)
        image = pack_disk.build(self.source)
        self.assertEqual(len(image), 66560)
        self.disk(image, files)

    def test_disk_header_helper(self):
        directory = bytes(range(256)) * 2
        header = pack_disk.pack_header(16, 130, directory)
        self.assertEqual(len(header), 512)
        self.assertEqual(struct.unpack_from('<8sIIII', header), (b'MEILFS01', 0, 16, 130, binascii.crc32(directory)))
        self.assertEqual(struct.unpack_from('<I', header, 24)[0], binascii.crc32(header[:24]))
        self.assertEqual(header[28:], bytes(484))


if __name__ == '__main__':
    unittest.main()
