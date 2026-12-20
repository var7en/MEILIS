"""Inventory every directory entry without following links; hash first-party text separately."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat

stage = Path(__file__).resolve().parent
root = stage.parents[1]
parent = root.parent
excluded = {'target', 'node_modules', '.git', 'dist', 'build', '__pycache__', '.gradle', '.venv'}
text_ext = {'.md', '.txt', '.rs', '.c', '.h', '.S', '.py', '.sh', '.m', '.toml', '.json', '.tsx', '.ts', '.css', '.html', '.ld', '.yml', '.yaml'}
counts = Counter()
errors = []
instructions = []
hashes = {}
output = stage / 'inventory-before.jsonl'
assert not output.exists()
with output.open('x') as stream:
    for folder, dirs, files in os.walk(parent, followlinks=False, onerror=lambda e: errors.append(str(e))):
        dirs.sort(); files.sort()
        for name in dirs + files:
            path = Path(folder) / name
            try:
                info = path.lstat()
                kind = 'link' if stat.S_ISLNK(info.st_mode) else 'directory' if stat.S_ISDIR(info.st_mode) else 'file' if stat.S_ISREG(info.st_mode) else 'special'
                rel = path.relative_to(parent)
                record = {'path': str(rel), 'kind': kind, 'size': info.st_size, 'mtime_ns': info.st_mtime_ns}
                if kind == 'link': record['target'] = os.readlink(path)
                counts[kind] += 1
                stream.write(json.dumps(record, ensure_ascii=False) + '\n')
                if kind != 'file' or path == output: continue
                low = name.lower()
                if low in {'agents.md', 'claude.md', '.cursorrules', '.windsurfrules'} or 'instruction' in low or low.startswith(('handoff', 'recovery', 'resume')):
                    instructions.append(str(rel))
                if not path.is_relative_to(root): continue
                source_rel = path.relative_to(root)
                parts = source_rel.parts
                if 'evidence' in parts or any(p in excluded or p.endswith('.app') for p in parts): continue
                if parts[:2] == ('experiments', 'linux-boot'): continue
                if path.suffix not in text_ext or info.st_size > 4 * 1024 * 1024: continue
                data = path.read_bytes()
                data.decode('utf-8')
                hashes[str(source_rel)] = hashlib.sha256(data).hexdigest()
            except (OSError, UnicodeError) as error:
                errors.append({'path': str(path), 'error': str(error)})
(stage / 'source-before.json').write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + '\n')
summary = {'observed_at_utc': datetime.now(timezone.utc).isoformat(), 'root': str(parent), 'counts': dict(counts), 'errors': errors, 'instruction_candidates': instructions, 'first_party_text_files_hashed_and_utf8_checked': len(hashes), 'excluded_from_content_check': sorted(excluded) + ['evidence/', '*.app/', 'experiments/linux-boot/', 'binary files and text files above 4 MiB'], 'limits': 'Path/stat inventory is not semantic code review, binary verification or a point-in-time atomic snapshot. Symlinks not followed. Output being written is not self-hashed.'}
(stage / 'inventory-summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
for rel in ['system/virt-armv7/early.h', 'system/virt-armv7/keyboard.c', 'system/virt-armv7/ramfb.c', 'system/virt-armv7/ui/tools.h', 'system/virt-armv7/ui/phone.h', 'OS-BUILDER/src-tauri/build.rs', 'AGENTS.md', 'PROJECT_STATUS.md', 'WORKLOG.md', 'DAILY_PROGRESS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md']:
    dest = stage / 'before' / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes((root / rel).read_bytes())
print(json.dumps(summary, ensure_ascii=False, indent=2))
