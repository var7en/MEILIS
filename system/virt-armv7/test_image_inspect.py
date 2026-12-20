"""Structural ARM ELF sanity checks; no executable launch or trust qualification."""
import os
import contextlib
import hashlib
import io
from pathlib import Path
import random
import struct
import tempfile
import unittest

import image

HEADER = struct.Struct('<16sHHIIIIIHHHHHH')
PROGRAM = struct.Struct('<8I')


def fixture():
    ident = b'\x7fELF\x01\x01\x01' + bytes(9)
    header = HEADER.pack(ident, 2, 40, 1, 0x40200000, 52, 0, 0, 52, 32, 3, 0, 0, 0)
    segments = ((1, 148, 0x40200000, 0x40200000, 4, 4, 5, 4),
                (1, 152, 0x40201000, 0x40201000, 4, 4, 4, 4),
                (1, 156, 0x40202000, 0x40202000, 4, 32, 6, 4))
    return header + b''.join(PROGRAM.pack(*p) for p in segments) + b'CODEINITDATA'


def header_field(data, index, value):
    out = bytearray(data)
    fields = list(HEADER.unpack_from(out))
    fields[index] = value
    HEADER.pack_into(out, 0, *fields)
    return bytes(out)


def program_field(data, segment, index, value):
    out = bytearray(data)
    fields = list(PROGRAM.unpack_from(out, 52 + segment * 32))
    fields[index] = value
    PROGRAM.pack_into(out, 52 + segment * 32, *fields)
    return bytes(out)


class InspectTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='meilis-inspect-')
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'image.elf'

    def inspect(self, data):
        self.path.write_bytes(data)
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                result = image.inspect(self.path)
        finally:
            self.assertEqual(self.path.read_bytes(), data, 'inspection changed input')
        return result, output.getvalue()

    def reject(self, data):
        self.path.write_bytes(data)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            with self.assertRaises(ValueError):
                image.inspect(self.path)
        self.assertEqual(output.getvalue(), '', 'invalid ELF printed success')
        self.assertEqual(self.path.read_bytes(), data)

    def test_valid_fixture_returns_exact_bytes_and_hash(self):
        data = fixture()
        result, text = self.inspect(data)
        self.assertEqual(result, data)
        self.assertIn('sha256=' + hashlib.sha256(data).hexdigest(), text)
        self.assertIn('disjoint RX/R/RW load segments', text)

    def test_every_truncated_prefix_rejected(self):
        for length in range(len(fixture())):
            with self.subTest(length=length):
                self.reject(fixture()[:length])

    def test_program_offset_outside_file(self):
        for segment in range(3):
            for offset in (len(fixture()) + 1, 0xfffffffc, 0xffffffff):
                with self.subTest(segment=segment, offset=offset):
                    self.reject(program_field(fixture(), segment, 1, offset))

    def test_program_range_past_end(self):
        for segment in range(3):
            with self.subTest(segment=segment):
                self.reject(program_field(fixture(), segment, 1, len(fixture()) - 3))

    def test_file_size_exceeds_memory_size(self):
        for segment in range(3):
            data = program_field(fixture(), segment, 5, 3)
            with self.subTest(segment=segment):
                self.reject(data)

    def test_elf_version(self):
        for version in (0, 2, 0xffffffff):
            with self.subTest(version=version):
                self.reject(header_field(fixture(), 3, version))

    def test_elf_header_size(self):
        for size in (0, 51, 53, 0xffff):
            with self.subTest(size=size):
                self.reject(header_field(fixture(), 8, size))

    def test_program_header_size(self):
        for size in (0, 31, 33, 0xffff):
            with self.subTest(size=size):
                self.reject(header_field(fixture(), 9, size))

    def test_program_count(self):
        for count in (0, 1, 2, 4, 0xffff):
            with self.subTest(count=count):
                self.reject(header_field(fixture(), 10, count))

    def test_program_table_offset(self):
        for offset in (0, 1, 51, len(fixture()) - 95, len(fixture()), 0xfffffffc):
            with self.subTest(offset=offset):
                self.reject(header_field(fixture(), 5, offset))

    def test_zero_file_data_segment_valid_bss(self):
        data = program_field(fixture()[:156], 2, 4, 0)
        result, _ = self.inspect(data)
        self.assertEqual(result, data)

    def test_zero_file_range_still_requires_in_file_offset(self):
        data = program_field(fixture(), 2, 4, 0)
        self.reject(program_field(data, 2, 1, len(data) + 1))

    def test_valid_gapped_header_table(self):
        data = fixture()
        shifted = header_field(data[:52] + bytes(16) + data[52:], 5, 68)
        out = bytearray(shifted)
        for segment in range(3):
            fields = list(PROGRAM.unpack_from(out, 68 + segment * 32))
            fields[1] += 16
            PROGRAM.pack_into(out, 68 + segment * 32, *fields)
        result, _ = self.inspect(bytes(out))
        self.assertEqual(result, bytes(out))

    def test_old_memory_layout_checks_remain(self):
        for segment, field, value in ((0, 0, 2), (0, 6, 7), (1, 6, 6), (2, 6, 4),
                (0, 3, 0x40200004), (1, 3, 0x40200000), (2, 3, 0x40201000),
                (1, 4, 0), (1, 5, 0), (2, 5, 0x100000)):
            with self.subTest(segment=segment, field=field, value=value):
                self.reject(program_field(fixture(), segment, field, value))
        self.reject(program_field(program_field(fixture(), 1, 4, 0), 1, 5, 0))
        for field, value in ((1, 3), (2, 3), (4, 0x40200004)):
            with self.subTest(field=field, value=value):
                self.reject(header_field(fixture(), field, value))
        for pos in range(7):
            data = bytearray(fixture())
            data[pos] ^= 0x40
            self.reject(bytes(data))

    def test_independent_generated_file_range_oracle(self):
        rng = random.Random(0x454c4632)
        for case in range(4096):
            data = fixture()
            segment = rng.randrange(3)
            length = rng.randrange(148, 224)
            offset = rng.choice((rng.randrange(256), 0xfffffffc, 0xffffffff))
            data = data[:length].ljust(length, b'\0')
            data = program_field(data, segment, 1, offset)
            expected = offset + 4 <= length
            # Other segments retain their original four-byte ranges.
            expected = expected and all(148 + 4 * i + 4 <= length for i in range(3) if i != segment)
            with self.subTest(case=case, length=length, offset=offset):
                if expected:
                    self.assertEqual(self.inspect(data)[0], data)
                else:
                    self.reject(data)

    def test_canonical_copy_valid_and_payload_truncation_rejected(self):
        path = Path(os.environ.get('MEILIS_TEST_ELF', image.ROOT / 'build/meilis.elf'))
        data = path.read_bytes()
        self.assertEqual(self.inspect(data)[0], data)
        header = HEADER.unpack_from(data)
        table_end = header[5] + header[9] * header[10]
        self.reject(data[:table_end])
        segments = [PROGRAM.unpack_from(data, header[5] + i * header[9]) for i in range(3)]
        for segment in segments:
            if segment[4]:
                self.reject(data[:segment[1] + segment[4] - 1])


if __name__ == '__main__':
    unittest.main()
