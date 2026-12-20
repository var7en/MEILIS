"""Fresh output, only three remaining mutants; first five accepted v1 not replayed."""
from pathlib import Path
p=Path(__file__).resolve().parent/'mutations.py';text=p.read_text()
changes=[("out=s/'mutations-v1'", "out=s/'mutations-v2'"),
("m.append(('skip-file-write',body.replace(write,''),'success_commits_row_files_and_one_log','assertion'))", "m.append(('skip-file-write',body.replace(write,''),'project_manager::manifest_tests::maximum_writer_input_fits_limit_and_roundtrips','assertion'))"),
("records=[]\nfor name,mutated,test,expected in m:", "m=m[5:]\nrecords=[]\nfor name,mutated,test,expected in m:"),
("'project_manager::update_tests::'+test", "(test if '::' in test else 'project_manager::update_tests::'+test)")]
for old,new in changes:assert text.count(old)==1;text=text.replace(old,new)
exec(compile(text,str(Path(__file__).resolve()),'exec'))
