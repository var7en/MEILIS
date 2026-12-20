#!/usr/bin/env python3
"""New controller boundary cases using the private ELF; no old-suite replay/rebuild."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

from run_note import Guest, digest, exact_disk, seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    stage = args.stage.resolve(strict=True)
    result = json.loads((stage / 'result.json').read_text()); assert result['result'] == 'PASS'
    elf = stage / 'build/meilis.elf'; assert digest(elf) == result['elf_sha256']
    sys.path.insert(0, str(stage / 'source'))
    spec = importlib.util.spec_from_file_location('note_private_image', stage / 'source/image.py')
    image = importlib.util.module_from_spec(spec); spec.loader.exec_module(image)
    out = args.out.resolve(); out.mkdir(parents=True, exist_ok=False)
    disk = out / 'namespace-transaction.raw'; seed(disk)
    title = ('Я' * 32).encode(); body = b'x' * 254 + b'\n\t'
    guest = Guest(image, elf, out, 'boundaries', disk)
    try:
        guest.command('note open', 'OPEN token=1')
        before = disk.read_bytes()
        guest.command('note title 1 ' + title.hex(), 'DRAFT_ONLY')
        guest.command('note body 1 ' + body.hex(), 'DRAFT_ONLY')
        for command in ['note title 1 ' + (title + b'a').hex(),
                        'note body 1 ' + (body + b'a').hex(),
                        'note title 1 0a', 'note title 1 c080', 'note body 1 eda080',
                        'note body 1 f4908080', 'note body 1 00', 'note title 1 f',
                        'note title 1 zz', 'note title 0 61',
                        'note title 4294967296 61', 'note save 1 18446744073709551616',
                        'note home 1 extra', 'note save 1 0 extra']:
            text = guest.command(command)
            assert 'DRAFT_ONLY' not in text and 'ACKNOWLEDGED' not in text and 'HOME_DRAFT' not in text
            guest.show(1, title, body, 0, dirty=1)
            assert disk.read_bytes() == before
        guest.command('note save 1 0', 'note: ACKNOWLEDGED')
        guest.command('note close 1', 'CLOSED_SESSION_WIPED')
    finally:
        guest.close()
    exact_disk(disk, title, body, 1)
    guest = Guest(image, elf, out, 'cold-boundaries', disk)
    before = disk.read_bytes()
    try:
        guest.command('note open', 'OPEN token=1'); guest.show(1, title, body, 1)
        guest.command('note body 1', 'DRAFT_ONLY')
        guest.show(1, title, b'', 1, dirty=1)
        guest.command('note discard 1', 'CLOSED_SESSION_WIPED')
        guest.command('note open', 'OPEN token=2'); guest.show(2, title, body, 1)
        assert disk.read_bytes() == before
        guest.command('note body 2', 'DRAFT_ONLY')
        guest.command('note save 2 1', 'note: ACKNOWLEDGED')
    finally:
        guest.close()
    exact_disk(disk, title, b'', 2)
    assert digest(elf) == result['elf_sha256']
    (out / 'result.json').write_text(json.dumps({'result': 'PASS', 'elf_sha256': digest(elf),
        'cases': 'UTF-8 maximums, LF/tab, malformed framing/text, token/revision bounds, empty body, discard'},
        indent=2) + '\n')
    print('PASS new controller boundaries and cold exact payload checks')


if __name__ == '__main__':
    main()
