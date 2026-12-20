from pathlib import Path
p=Path(__file__).resolve().parent/'run_host.py';text=p.read_text()
for old,new in [("'baseline-v1'","'baseline-v2'"),("mod receipt_child_tests;\\n'","#[path = \\\"receipt_child_tests.rs\\\"]\\nmod receipt_child_tests;\\n'")]:
 assert old in text;text=text.replace(old,new)
exec(compile(text,str(Path(__file__).resolve()),'exec'))
