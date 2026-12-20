"""One-shot U-04 baseline; verify frozen organizer before any runtime edits."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

stage = Path(__file__).resolve().parent
root = stage.parents[1]
prior = root / 'evidence/organizer-ui-2026-12-08'
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
p = prior / 'final-verification.json'
m = json.loads(p.read_text())
assert h(p) == 'f7fde295cd459960608df88aad7bd143b0bc1c519a25638b8766d51ec710c099'
for key, base in [('source_hashes', root), ('evidence_hashes', prior)]:
    assert all((base/n).is_file() and h(base/n)==v for n,v in m[key].items()), key
assert not (stage/'baseline.json').exists()
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n')
for name in m['source_hashes']:
    if (root/name).suffix in {'.md','.h','.c','.py','.rs'}:
        dst=stage/'before'/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(root/name,dst)
production=Path.home()/'Library/Application Support/org.meilis.osbuilder'
observed={str(p.relative_to(production)):h(p) for p in sorted(production.rglob('*')) if p.is_file() and not p.is_symlink()}
(stage/'production-observed.json').write_text(json.dumps(observed,indent=2)+'\n')
(stage/'checkpoint.json').write_text(json.dumps({'at_utc':datetime.now(timezone.utc).isoformat(),'prior_manifest_sha256':h(p),'prior_source_count':len(m['source_hashes']),'prior_evidence_count':len(m['evidence_hashes']),'production_observed_count':len(observed),'scope':'U-04 RAM-only groups; isolated builds; no format migration/publication/install'},indent=2)+'\n')
print('PASS frozen organizer; baseline/backups + observed production saved')
