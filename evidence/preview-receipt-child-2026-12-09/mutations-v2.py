from pathlib import Path
p=Path(__file__).resolve().parent/'mutations.py';text=p.read_text();text=text.replace("o=s/'mutations-v1'","o=s/'mutations-v2'")
old='p=work/n;text=p.read_text();assert text.count(old)==1,(name,n);p.write_text(text.replace(old,new));mutated[n]=sha(p)'
new='p=work/n;text=p.read_text();start=text.index("    fn open_saved(");end=text.index("\\n    }\\n",start)+6;body=text[start:end];assert body.count(old)==1,(name,n);p.write_text(text[:start]+body.replace(old,new)+text[end:]);mutated[n]=sha(p)'
assert old in text;text=text.replace(old,new);text=text.replace("or 'successful handoff killed its owned child' in text","or 'successful handoff killed its owned child' in text or \"panicked at\" in text and \"wrong receipt error\" in text")
exec(compile(text,str(Path(__file__).resolve()),'exec'))
