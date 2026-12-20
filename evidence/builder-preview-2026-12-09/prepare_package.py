"""Keep as-built bundle intact; verify and sign only a separate test copy."""
from pathlib import Path
import hashlib
import json
import plistlib
import re
import shutil
import subprocess

stage = Path(__file__).resolve().parent
root = stage.parents[1]
asbuilt = stage / 'builder-target/release/bundle/macos/MEILIS OS Builder Preview 20261209.app'
def inventory(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob('*')) if p.is_file() and not p.is_symlink()}
manifest = inventory(asbuilt)
(stage / 'builder-as-built-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
app = stage / 'MEILIS OS Builder Preview 20261209.app'
assert not app.exists()
shutil.copytree(asbuilt, app, symlinks=True)
initial = subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(asbuilt)], capture_output=True, text=True)
(stage / 'as-built-signature.log').write_text(initial.stdout + initial.stderr)
signing = subprocess.run(['/usr/bin/codesign', '--force', '--deep', '--sign', '-', str(app)], capture_output=True, text=True)
(stage / 'preview-local-signing.log').write_text(signing.stdout + signing.stderr)
signing.check_returncode()
subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(app)], check=True)
assert inventory(asbuilt) == manifest
info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier'] == 'org.meilis.osbuilder.preview20261209'
assert info['CFBundleShortVersionString'] == '0.3.2'
source_root = root / 'system/virt-armv7'
array = (root / 'OS-BUILDER/src-tauri/build.rs').read_text().split('let files = [', 1)[1].split('];', 1)[0]
names = re.findall(r'"([^"]+)"', array)
assert len(names) == 57
source_hashes = {n: hashlib.sha256((source_root/n).read_bytes()).hexdigest() for n in names}
for name in ['ui/text_entry.h', 'ui/organizer_ui.h', 'ui/tile_groups.h', 'ui/tile_groups_ui.h']:
    assert name in names, name
result = {'identifier': info['CFBundleIdentifier'], 'version': info['CFBundleShortVersionString'],
          'binary_sha256': hashlib.sha256((app/'Contents/MacOS'/info['CFBundleExecutable']).read_bytes()).hexdigest(),
          'as_built_signature_exit': initial.returncode,
          'test_copy_signature': 'ad-hoc local integrity only; not notarized, no publisher trust claim',
          'embedded_source_hashes': source_hashes, 'test_copy_files': inventory(app)}
(stage / 'package-result.json').write_text(json.dumps(result, indent=2) + '\n')
print('PASS distinct 20261209 identifier/version; 57-source inventory; preserved as-built bundle; ad-hoc copy signature integrity')
