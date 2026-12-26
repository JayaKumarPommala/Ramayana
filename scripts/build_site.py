"""Refresh published data from the canonical research files. Run at repo root."""
from pathlib import Path
import csv,json,shutil,re,gzip
ROOT=Path(__file__).resolve().parents[1]
dest=ROOT/'docs/data';dest.mkdir(parents=True,exist_ok=True)
reg=ROOT/'data/verse-register'
research=ROOT/'research'
def readtsv(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t'))
def dump(p,data):p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
ledger=research/'Ramayana_Kalpabheda_Research_Ledger.md'
charts=research/'three_layer/charts.md'
files={}
for p in sorted(reg.iterdir()):
 if p.suffix in ('.json','.py','.txt','.tsv','.md') and ('clock' in p.stem or 'coverage' in p.stem or 'calendar' in p.stem or 'bala_' in p.stem or 'obliquity' in p.stem or 'outer_layer' in p.stem or p.name=='README.md' or p.name=='manifest.json'):
  files[p.name]=p.read_text(encoding='utf-8')
for name in ('constraints.json','results.json','engine.py','README.md'):
 p=research/'three_layer'/name
 if p.exists(): files['three_layer/'+name]=p.read_text(encoding='utf-8')
data={'births':readtsv(reg/'individual_birth_register.tsv'),'facts':readtsv(reg/'event_facts.tsv'),'aliases':readtsv(reg/'character_aliases.tsv'),'ledger':ledger.read_text(encoding='utf-8'),'charts':charts.read_text(encoding='utf-8'),'audits':files}
(dest/'research.json.gz').write_bytes(gzip.compress(json.dumps(data,ensure_ascii=False,separators=(",",":")).encode(),mtime=0))
print(f"{len(data['births'])} birth records; {len(data['facts'])} reviewed event records; {len(files)} research files")
