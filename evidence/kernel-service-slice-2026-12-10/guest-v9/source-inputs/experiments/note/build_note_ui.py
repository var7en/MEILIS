#!/usr/bin/env python3
"""Build only a new copied graphical N-01 experiment; never rebuild N-01a evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def patch(work):
    console = work / 'console.c'; text = console.read_text()
    text = text.replace('enum { MAX_COMMAND = 63 };', 'enum { MAX_COMMAND = 600 };\nvoid note_command(const char *arguments);\nextern char svc_stack_top[];')
    text = text.replace('    char line[MAX_COMMAND + 1];', '    volatile uint32_t *stack_guard = (volatile uint32_t *)(svc_stack_top - 16384);\n    *stack_guard = 0x4e303161;\n    char line[MAX_COMMAND + 1];')
    text = text.replace('                dispatch(trimmed, record, pool, boot_ticks);', '                dispatch(trimmed, record, pool, boot_ticks);\n                if (*stack_guard != 0x4e303161) { console_line("note: STACK_GUARD_FAILED"); stop(); }')
    start = text.index('#ifdef MEILIS_PERSIST_EXPERIMENT\n    } else if (equal(command, "txn get"))')
    end = text.index('#endif', start) + len('#endif')
    text = text[:start] + '    } else if ((name = operand(command, "note"))) {\n        note_command(name);\n' + text[end:]
    text = text.replace('scratch experiments: persist get | persist set TEXT | txn get | txn cat NAME | txn set NAME TEXT', 'private N-01: graphical note plus text diagnostics')
    console.write_text(text)
    tools = work / 'ui/tools.h'; text = tools.read_text()
    text = text.replace('static struct te_editor editor = {.layout = TI_JCUKEN};', 'static struct te_editor editor = {.layout = TI_JCUKEN};\nstatic void organizer_preview(const char *,unsigned);\nstatic void organizer_text(void);\nstatic void type_keys(bool,unsigned,unsigned);\n#include "note_ui.h"')
    text = text.replace('        org_view ? (organizer.composing ? organizer.field : 0) :', '        org_view ? (organizer.kind==ORG_NOTE ?\n            (persistent_note.attempted&&persistent_note.composing ? persistent_note.field : 0) :\n            (organizer.composing ? organizer.field : 0)) :')
    text = text.replace('        char *data = id == TE_ORG_TITLE ? organizer.draft.title : organizer.draft.body;\n        size_t cap = id == TE_ORG_TITLE ? sizeof organizer.draft.title : sizeof organizer.draft.body;', '        char *data = id == TE_ORG_TITLE ?\n            (organizer.kind==ORG_NOTE ? persistent_note.store.draft.title : organizer.draft.title) :\n            (organizer.kind==ORG_NOTE ? persistent_note.store.draft.body : organizer.draft.body);\n        size_t cap = id == TE_ORG_TITLE ?\n            (organizer.kind==ORG_NOTE ? sizeof persistent_note.store.draft.title : sizeof organizer.draft.title) :\n            (organizer.kind==ORG_NOTE ? sizeof persistent_note.store.draft.body : sizeof organizer.draft.body);')
    text = text.replace('    if(id==WATCH||id==CALENDAR)ou_close(&organizer);', '    if(id==WATCH||id==CALENDAR){\n        if(organizer.active&&organizer.kind==ORG_NOTE){(void)nui_back();return;}\n        ou_close(&organizer);\n    }')
    tools.write_text(text)
    ui = work / 'ui/organizer_ui.h'; text = ui.read_text()
    text = text.replace('    if(!organizer.active||(view!=WATCH&&view!=CALENDAR))return false;\n    te_blur(&editor);', '    if(!organizer.active||(view!=WATCH&&view!=CALENDAR))return false;\n    if(organizer.kind==ORG_NOTE)return nui_back();\n    te_blur(&editor);')
    text = text.replace('    struct ou_state *s=&organizer;\n    struct org_item *d=&s->draft;', '    struct ou_state *s=&organizer;\n    if(s->kind==ORG_NOTE){nui_ui(render,x,y);return;}\n    struct org_item *d=&s->draft;')
    ui.write_text(text)
    ld = work / 'link.ld'; text = ld.read_text(); needle='. += 4096;\n        svc_stack_top'
    assert text.count(needle)==1; ld.write_text(text.replace(needle, '. += 16384;\n        svc_stack_top'))
    image = work / 'image.py'; text = image.read_text()
    text = text.replace('("experiments/persistence", "experiments/namespace_guest")', '("experiments/note/note_guest",)')
    text = text.replace('"diskfs", "experiments/namespace_guest"', '"diskfs", "experiments/note/note_guest"')
    image.write_text(text)

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--out',type=Path,required=True); args=parser.parse_args()
    out=args.out.resolve(); out.mkdir(parents=True,exist_ok=False)
    canonical=ROOT/'build/meilis.elf'; before=digest(canonical)
    work=out/'source'; shutil.copytree(ROOT,work,ignore=shutil.ignore_patterns('build','__pycache__','*.pyc','.DS_Store'))
    patch(work)
    (out/'copied-inputs.json').write_text(json.dumps({str(p.relative_to(work)):digest(p) for p in sorted(work.rglob('*')) if p.is_file()},indent=2)+'\n')
    build=out/'build'; build.mkdir()
    with (out/'build.log').open('w') as log:
        subprocess.run([sys.executable,'-c','from pathlib import Path; import image; image.build(Path(__import__("sys").argv[1]), persistence=True)',str(build)],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
    assert digest(canonical)==before
    result={'result':'BUILT','scope':'private graphical N-01 copied build; acceptance pending','elf_sha256':digest(build/'meilis.elf'),'canonical_sha256':before}
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
