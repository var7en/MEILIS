"""Host sanitizers and independent reference corpora for private input/organizer models."""
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import random
import struct
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
source = Path(__file__).resolve().parent


def valid(data, multiline):
    try:
        text = data.decode('utf-8', errors='strict')
    except UnicodeDecodeError:
        return False
    return all(ord(c) >= 32 and ord(c) != 127 or multiline and c in '\n\t' for c in text)


rng = random.Random(20261208)
corpus = out / 'utf8.bin'
count = 0
with corpus.open('wb') as f:
    samples = [b'', *(bytes([i]) for i in range(256)), *(bytes([i, j]) for i in range(256) for j in range(256))]
    samples += [bytes(rng.randrange(256) for _ in range(rng.randrange(3, 5))) for _ in range(50000)]
    samples += [chr(cp).encode() for cp in [0x80, 0x7ff, 0x800, 0xd7ff, 0xe000, 0xffff, 0x10000, 0x10ffff]]
    samples += [b'\xed\xa0\x80', b'\xf4\x90\x80\x80', b'\xf0\x80\x80\x80', b'\xe0\x80\x80']
    for data in samples:
        f.write(bytes([len(data), valid(data, False), valid(data, True)]) + data.ljust(4, b'\0'))
        count += 1
print(f'Generated {count} independent Python UTF-8 oracle records', flush=True)

edits = out / 'edits.bin'
text = ''
cursor = anchor = 0
pieces = [b'a', 'Я'.encode(), '🙂'.encode(), b'\n', b'\t', b'\x80', b'\xc0\x80', b'\xed\xa0\x80', b'0123456789abcdef']
with edits.open('wb') as f:
    for _ in range(30000):
        op, a, b, n, data = rng.randrange(5), 0, 0, 0, b''
        ok = True
        if op == 0:
            a, b = rng.randrange(2), rng.randrange(2)
            if not b and cursor != anchor:
                cursor = max(cursor, anchor) if a else min(cursor, anchor)
            else:
                cursor = min(len(text), cursor + 1) if a else max(0, cursor - 1)
            if not b:
                anchor = cursor
        elif op == 1:
            a, b = rng.randrange(67), rng.randrange(67)
            boundaries = [len(text[:i].encode()) for i in range(len(text) + 1)]
            ok = a in boundaries and b in boundaries
            if ok:
                anchor, cursor = boundaries.index(a), boundaries.index(b)
        elif op in (2, 4):
            data = rng.choice(pieces)
            n = len(data)
            ok = op == 2 and valid(data, True)
            if ok:
                inserted = data.decode()
                start, end = sorted((cursor, anchor))
                result = text[:start] + inserted + text[end:]
                ok = len(result.encode()) < 65
                if ok:
                    text, cursor = result, start + len(inserted)
                    anchor = cursor
        else:
            a = rng.randrange(2)
            if cursor == anchor:
                cursor = min(len(text), cursor + 1) if a else max(0, cursor - 1)
            start, end = sorted((cursor, anchor))
            text = text[:start] + text[end:]
            cursor = anchor = start
        expected = text.encode()
        f.write(struct.pack('<8I16s65s', op, a, b, n, ok, len(expected), len(text[:cursor].encode()), len(text[:anchor].encode()), data, expected))
print('Generated 30000 independent Python string edit oracle transitions', flush=True)

dates = out / 'dates.bin'
with dates.open('wb') as f:
    current = datetime(1970, 1, 1, tzinfo=timezone.utc)
    end = datetime(2106, 1, 1, tzinfo=timezone.utc)
    count = 0
    while current < end:
        sample = current.replace(hour=rng.randrange(24), minute=rng.randrange(60), second=rng.randrange(60))
        f.write(struct.pack('<6IQ', sample.year, sample.month, sample.day, sample.hour, sample.minute, sample.second, int(sample.timestamp())))
        current += timedelta(days=1)
        count += 1
assert count == 49673
print(f'Generated {count} independent Python datetime UTC oracle records', flush=True)

for name, inputs in [('text_input', [corpus, edits]), ('organizer', [dates])]:
    binary = out / name
    argv = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-O1', '-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer', str(source / f'test_{name}.c'), '-o', str(binary)]
    print('$', ' '.join(argv), flush=True)
    subprocess.run(argv, check=True)
    subprocess.run([str(binary), *map(str, inputs)], check=True)

smoke = out / 'freestanding.c'
smoke.write_text('''#include "text_keyboard.h"
#include "organizer.h"
struct org_store store;
struct ti_field field;
struct org_change smoke(struct org_content *c, char *data) {
    store = org_empty();
    uint64_t token = ti_focus(&field, 1, data, 64, 0, false, false);
    ti_key(&field, token, TI_JCUKEN, false, 16);
    return org_save(&store, 0, 0, c);
}
''')
argv = ['clang', '--target=armv7-none-eabi', '-mcpu=cortex-a15', '-marm', '-mfloat-abi=soft', '-std=c11', '-ffreestanding', '-fno-builtin', '-Wall', '-Wextra', '-Werror', '-O2', '-I', str(source), '-c', str(smoke), '-o', str(out / 'freestanding.o')]
print('$', ' '.join(argv), flush=True)
subprocess.run(argv, check=True)
print('PASS ARMv7 A32 freestanding compile (not linked/booted or integrated into UI)', flush=True)
print('RESULT: isolated input/organizer models PASS; no persistence, delivery service or production security claim', flush=True)
