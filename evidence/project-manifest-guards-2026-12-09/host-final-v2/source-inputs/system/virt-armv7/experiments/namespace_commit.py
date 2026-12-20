#!/usr/bin/env python3
"""Exercise a proposed two-bank MEILFS01 container on temporary files."""

import os
from pathlib import Path
import struct
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from image import console_roundtrip
from pack_disk import build, MAX_FILES, MAX_FILE, SECTOR_SIZE

SECTOR = SECTOR_SIZE
BANK_SIZE = 2 * SECTOR + MAX_FILES * MAX_FILE
RECORD = struct.Struct("<8sQII")
MAGIC = b"MEILTX01"


def descriptor(generation, volume):
    fields = RECORD.pack(MAGIC, generation, len(volume), zlib.crc32(volume))
    return (fields + struct.pack("<I", zlib.crc32(fields))).ljust(SECTOR, b"\0")


def bank_offset(slot):
    return 2 * SECTOR + slot * BANK_SIZE


def write_at(disk, offset, content):
    disk.seek(offset)
    if disk.write(content) != len(content):
        raise OSError("short write")


def flush(disk):
    disk.flush()
    os.fsync(disk.fileno())


def recover(raw):
    if len(raw) != 2 * SECTOR + 2 * BANK_SIZE:
        raise ValueError("invalid container size")
    valid = []
    for slot in range(2):
        record = raw[slot * SECTOR:(slot + 1) * SECTOR]
        magic, generation, length, crc = RECORD.unpack_from(record)
        if (magic != MAGIC or generation == 0 or not 2 * SECTOR <= length <= BANK_SIZE
                or length % SECTOR or any(record[RECORD.size + 4:])
                or zlib.crc32(record[:RECORD.size]) != struct.unpack_from("<I", record, RECORD.size)[0]):
            continue
        offset = bank_offset(slot)
        volume = raw[offset:offset + length]
        if zlib.crc32(volume) == crc:
            valid.append((generation, slot, volume))
    if not valid or (len(valid) == 2 and valid[0][0] == valid[1][0]):
        raise ValueError("no unambiguous committed bank")
    return max(valid)


def publish(disk, slot, generation, volume, sync=flush):
    write_at(disk, bank_offset(slot), volume)
    sync(disk)
    record = descriptor(generation, volume)
    write_at(disk, slot * SECTOR, record)
    sync(disk)
    disk.seek(slot * SECTOR)
    if disk.read(SECTOR) != record:
        raise OSError("descriptor readback mismatch")
    disk.seek(bank_offset(slot))
    if disk.read(len(volume)) != volume:
        raise OSError("bank readback mismatch")


def exercise(image, scratch):
    source = scratch / "files"
    source.mkdir()
    payload = source / "note.txt"
    payload.write_text("alpha\n")
    alpha = build(source)
    payload.write_text("beta\n" * 140)
    beta = build(source)
    container = scratch / "container.raw"
    with container.open("x+b") as disk:
        disk.truncate(2 * SECTOR + 2 * BANK_SIZE)
        publish(disk, 0, 1, alpha)
        old = container.read_bytes()

        def verify(label, generation, contents):
            selected, _, volume = recover(container.read_bytes())
            if selected != generation or volume != contents:
                raise ValueError(f"{label}: unexpected recovery outcome")
            standalone = scratch / f"{label}.raw"
            standalone.write_bytes(volume)

            def check(expect):
                text = "alpha\n" if contents == alpha else "beta\n" * 140
                expect(b"disk cat note.txt\n", "disk cat note.txt\n" + text)

            if not console_roundtrip(image, disk=standalone, disk_checks=check):
                raise ValueError(f"{label}: guest rejected the recovered MEILFS01 volume")
            print(f"PASS {label}: generation {generation}", flush=True)

        write_at(disk, bank_offset(1), beta)
        flush(disk)
        verify("unpublished-bank", 1, alpha)
        write_at(disk, SECTOR, descriptor(2, beta)[:16])
        flush(disk)
        verify("torn-descriptor", 1, alpha)
        write_at(disk, 0, old)
        flush(disk)

        for failing_flush in (1, 2):
            flushes = 0

            def fail(disk):
                nonlocal flushes
                flushes += 1
                if flushes == failing_flush:
                    raise OSError("synthetic FLUSH failure")
                flush(disk)

            try:
                publish(disk, 1, 2, beta, sync=fail)
            except OSError as error:
                if str(error) != "synthetic FLUSH failure":
                    raise
                print(f"PASS no acknowledgement on FLUSH failure {failing_flush}", flush=True)
            else:
                raise ValueError("failed FLUSH was acknowledged")
            write_at(disk, 0, old)
            flush(disk)

        publish(disk, 1, 2, beta)
        verify("successful-commit", 2, beta)
        write_at(disk, bank_offset(1) + 3 * SECTOR, b"\0")
        flush(disk)
        verify("corrupt-new-payload", 1, alpha)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="meilis-namespace-commit-") as directory:
        exercise(Path(sys.argv[1]).resolve(strict=True), Path(directory))
