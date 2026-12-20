#!/usr/bin/env python3
"""Extract a relocation-free ELF32 little-endian ARM .text into a raw image."""

import struct
import sys
from pathlib import Path


def fail(message: str) -> None:
    raise SystemExit(f"elf_text_to_bin: {message}")


def main() -> None:
    if len(sys.argv) != 3:
        fail("usage: elf_text_to_bin.py INPUT.o OUTPUT.bin")

    source, destination = map(Path, sys.argv[1:])
    data = source.read_bytes()
    if len(data) < 52 or data[:4] != b"\x7fELF":
        fail("input is not an ELF file")
    if data[4] != 1 or data[5] != 1:
        fail("expected ELF32 little-endian input")

    header = struct.unpack_from("<16sHHIIIIIHHHHHH", data, 0)
    section_offset = header[6]
    section_entry_size = header[11]
    section_count = header[12]
    string_table_index = header[13]
    if section_entry_size < 40 or string_table_index >= section_count:
        fail("invalid ELF section table")

    sections = []
    for index in range(section_count):
        offset = section_offset + index * section_entry_size
        if offset + 40 > len(data):
            fail("section table exceeds file size")
        sections.append(struct.unpack_from("<IIIIIIIIII", data, offset))

    string_header = sections[string_table_index]
    string_start, string_size = string_header[4], string_header[5]
    strings = data[string_start : string_start + string_size]

    def section_name(name_offset: int) -> str:
        if name_offset >= len(strings):
            return ""
        end = strings.find(b"\0", name_offset)
        if end < 0:
            return ""
        return strings[name_offset:end].decode("ascii", errors="replace")

    text_index = next(
        (i for i, section in enumerate(sections) if section_name(section[0]) == ".text"),
        None,
    )
    if text_index is None:
        fail("no .text section found")

    text = sections[text_index]
    if text[1] != 1:
        fail(".text is not a PROGBITS section")
    for section in sections:
        if section[1] in (4, 9) and section[7] == text_index and section[5] > 0:
            fail("relocations target .text; a real linker is required")

    start, size = text[4], text[5]
    if size == 0 or start + size > len(data):
        fail("invalid .text bounds")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data[start : start + size])
    print(f"Extracted {size} bytes of relocation-free .text to {destination}")


if __name__ == "__main__":
    main()
