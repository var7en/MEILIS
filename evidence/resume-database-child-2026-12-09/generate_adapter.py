"""Generate a reusable exact-method test adapter after the reproduced defect."""
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];p=r/'OS-BUILDER/src-tauri/src/builders/resume_child_tests.rs';assert not p.exists()
def method(text,name):
 start=text.index('    '+name+'(');rest=text[start:];return rest[:rest.index('\n    }\n')+6]
text=(r/'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs').read_text();methods=[method(text,n) for n in ['fn open_saved','fn open_saved_then','pub fn resume']];adapter=(s/'resume_child_tests.template').read_text().replace('// EXACT_PRODUCTION_METHODS','\n\n'.join(methods));p.write_text(adapter);(s/'resume_child_tests.rs').write_text(adapter);print('Generated exact-body Unix adapter; start/unpack/root are fixture backends')
