"""Version2: seed_state can be optimized away; do not inject guest probes."""
from pathlib import Path
p=Path(__file__).resolve().parent/'pointer-worker.py';text=p.read_text()
for old,new in [
 ('assert len(symbols)==13,symbols;','assert len(symbols) in [12,13] and set(symbols)==(set([\'games\',\'history\',\'saved_moves\',\'draft_mode\',\'inverted\',\'menu_open\',\'player\',\'game_mode\',\'nodes\',\'level\',\'visited\',\'search_kind\']) | ({\'seed_state\'} if \'seed_state\' in symbols else set())),symbols;'),
 ("shared=['nodes','level','visited','seed_state','search_kind']","shared=[n for n in ['nodes','level','visited','seed_state','search_kind'] if n in symbols]"),
 ("QMP_physical_RAM_read_only=True)","QMP_physical_RAM_read_only=True,compiler_eliminated_globals=[n for n in ['seed_state'] if n not in symbols])")]:
 assert text.count(old)==1;text=text.replace(old,new)
exec(compile(text,str(Path(__file__).resolve()),'exec'))
