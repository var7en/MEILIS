"""Pack the image-local, read-only initial file set."""

import re
import struct


HEADER = struct.Struct("<4sIII")
ENTRY = struct.Struct("<16sIII")


def pack(files):
    if not 0 < len(files) <= 8:
        raise ValueError("initial image needs 1–8 files")
    table = bytearray()
    payload = bytearray()
    offset = HEADER.size + ENTRY.size * len(files)
    names = set()
    for name, kind, data in files:
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,14}", name) or name in names:
            raise ValueError(f"invalid or duplicate file name: {name!r}")
        names.add(name)
        if kind == 1:
            if not 0 < len(data) <= 1024 or not re.fullmatch(r"[\n -~А-Яа-яЁё]+", data.decode("utf8")):
                raise ValueError(f"invalid text payload: {name}")
        elif kind != 2 or not 0 < len(data) <= 4096 or len(data) % 4:
            raise ValueError(f"invalid executable payload: {name}")
        table.extend(ENTRY.pack(name.encode("ascii"), kind, offset + len(payload), len(data)))
        payload.extend(data)
    size = offset + len(payload)
    if size > 16384:
        raise ValueError("initial image exceeds 16 KiB")
    return HEADER.pack(b"MINI", 0, size, len(files)) + table + payload


def test_image(image, variant):
    """Known invalid copies used only as inputs to guest validation tests."""
    if variant is None:
        return image
    if variant == "INIT_TRUNCATED":
        return image[:-1]
    damaged = bytearray(image)
    if variant == "INIT_BAD_RANGE":
        struct.pack_into("<I", damaged, HEADER.size + 20, 0xFFFFFFFC)
    elif variant == "INIT_OVERSIZE_FILE":
        struct.pack_into("<I", damaged, HEADER.size + 24, 0xFFFFFFFF)
    elif variant == "INIT_OVERLAP":
        first_offset = struct.unpack_from("<I", image, HEADER.size + 20)[0]
        struct.pack_into("<I", damaged, HEADER.size + ENTRY.size + 20, first_offset)
    elif variant == "INIT_DUPLICATE":
        damaged[HEADER.size + ENTRY.size:HEADER.size + ENTRY.size + 16] = damaged[HEADER.size:HEADER.size + 16]
    else:
        raise ValueError(f"unknown test variant: {variant}")
    return bytes(damaged)
