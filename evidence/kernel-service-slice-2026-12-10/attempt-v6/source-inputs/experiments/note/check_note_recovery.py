#!/usr/bin/env python3
"""New recovery/negotiation cases against the already-built private N-01a ELF; no rebuild."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys

from run_note import Guest, bank, descriptor, digest, payload, seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    stage = args.stage.resolve(strict=True)
    result = json.loads((stage / 'result.json').read_text())
    assert result['result'] == 'PASS'
    elf = stage / 'build/meilis.elf'; assert digest(elf) == result['elf_sha256']
    spec = importlib.util.spec_from_file_location('note_private_image', stage / 'source/image.py')
    image = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(stage / 'source')); spec.loader.exec_module(image)
    out = args.out.resolve(); out.mkdir(parents=True, exist_ok=False)
    completed = []
    for label in ['no-flush', 'damaged-new-bank', 'unknown-new', 'unknown-old', 'equal-generation',
                  'bad-payload-length']:
        case = out / label; case.mkdir()
        disk = case / 'namespace-transaction.raw'; seed(disk)
        raw = bytearray(disk.read_bytes())
        if label != 'no-flush':
            new = bank(payload(b'new', b'body', 1))
            raw[512:1024] = descriptor(2, new)
            raw[132 * 512:132 * 512 + len(new)] = new
            if label == 'damaged-new-bank':
                raw[132 * 512 + 1100] ^= 1
            elif label.startswith('unknown-'):
                data = bytearray(payload(b'future', b'', 1)); struct.pack_into('<I', data, 8, 2)
                unsupported = bank(data)
                slot = 1 if label.endswith('new') else 0
                start = (2 + slot * 130) * 512
                raw[start:start + len(unsupported)] = unsupported
                raw[slot * 512:(slot + 1) * 512] = descriptor(2 if slot else 1, unsupported)
            elif label == 'equal-generation':
                raw[512:1024] = descriptor(1, new)
            elif label == 'bad-payload-length':
                data = bytearray(payload(b'new', b'', 1)); struct.pack_into('<I', data, 40, 65)
                invalid = bank(data)
                raw[132 * 512:132 * 512 + len(invalid)] = invalid
                raw[512:1024] = descriptor(2, invalid)
            disk.write_bytes(raw)
        before = disk.read_bytes()
        guest = Guest(image, elf, case, label, disk,
                      device_options='config-wce=off,write-cache=off,x-enable-wce-if-config-wce=off'
                      if label == 'no-flush' else '')
        try:
            if label == 'damaged-new-bank':
                guest.command('note open', 'OPEN token=1 RECOVERED_READ_ONLY')
                guest.show(1, b'', b'', 0)
                guest.command('note title 1 61', 'DRAFT_ONLY')
                guest.command('note save 1 0', 'REJECTED_BEFORE_IO')
            else:
                guest.command('note open', 'OPEN_REFUSED')
                guest.command('note save 1 0', 'REJECTED_BEFORE_IO')
                if label == 'no-flush':
                    guest.command('disk', 'experiment needs explicit virtio-blk FLUSH')
            assert disk.read_bytes() == before, label
            completed.append(label)
        finally:
            guest.close()
    assert digest(elf) == result['elf_sha256']
    (out / 'result.json').write_text(json.dumps({'result': 'PASS', 'cases': completed,
                                              'elf_sha256': digest(elf)}, indent=2) + '\n')
    print('PASS new QEMU refusal/recovery cases:', ', '.join(completed))


if __name__ == '__main__':
    main()
