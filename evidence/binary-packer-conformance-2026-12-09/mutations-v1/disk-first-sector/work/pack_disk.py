#!/usr/bin/env python3
"""Build a MEILFS01 fixture from a flat directory of small ASCII text files."""

import argparse
from pathlib import Path
import re
import struct
import zlib


SECTOR_SIZE = 512
MAX_FILE = 4096
HEADER = struct.Struct("<8sIIII")
ENTRY = struct.Struct("<16sIIII")
MAX_FILES = SECTOR_SIZE // ENTRY.size


def pack_header(count, sectors, directory):
    fields = HEADER.pack(b"MEILFS01", 0, count, sectors, zlib.crc32(directory))
    return (fields + struct.pack("<I", zlib.crc32(fields))).ljust(SECTOR_SIZE, b"\0")


def build(source):
    if source.is_symlink() or not source.is_dir():
        raise ValueError("source must be a real directory")
    files = sorted(source.iterdir(), key=lambda item: item.name)
    if not 1 <= len(files) <= MAX_FILES:
        raise ValueError(f"source must contain between 1 and {MAX_FILES} files")

    directory = bytearray()
    payload = bytearray()
    for path in files:
        if (path.is_symlink() or not path.is_file() or
                not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,14}", path.name)):
            raise ValueError(f"not a supported flat file name: {path.name!r}")
        with path.open("rb") as file:
            data = file.read(MAX_FILE + 1)
        if not 1 <= len(data) <= MAX_FILE or any(ch != 10 and not 32 <= ch <= 126 for ch in data):
            raise ValueError(f"expected non-empty ASCII text up to {MAX_FILE} bytes: {path.name}")
        start = 3 + len(payload) // SECTOR_SIZE
        directory.extend(ENTRY.pack(path.name.encode("ascii"), start, len(data), zlib.crc32(data), 0))
        payload.extend(data)
        payload.extend(bytes(-len(data) % SECTOR_SIZE))
    directory = directory.ljust(SECTOR_SIZE, b"\0")
    sectors = 2 + len(payload) // SECTOR_SIZE
    return pack_header(len(files), sectors, directory) + directory + payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="new raw image; existing paths are refused")
    args = parser.parse_args()
    try:
        image = build(args.source)
        with args.output.open("xb") as output:
            output.write(image)
        args.output.chmod(0o444)
    except (OSError, ValueError) as error:
        parser.exit(1, f"pack_disk: {error}\n")
    print(f"{args.output}: {len(image)} bytes, {len(image) // SECTOR_SIZE} sectors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
