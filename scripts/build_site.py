"""Refresh the published atlas, including the frozen Astronomical research hub.
Every research run regenerates this manifest from the canonical registers and ledger.
"""
from pathlib import Path
import csv,json,shutil,re,gzip,hashlib
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
dest=ROOT/'docs/data';dest.mkdir(parents=True,exist_ok=True)
reg=ROOT/'data/verse-register'
research=ROOT/'research'
def readtsv(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t'))
ledger=research/'Ramayana_Kalpabheda_Research_Ledger.md'
charts=research/'three_layer/charts.md'
ledger_text=ledger.read_text(encoding='utf-8')
chart_text=charts.read_text(encoding='utf-8')
# Automatically index every canonical textual artifact, rather than a filename allowlist.
text_types={'.json','.jsonl','.py','.txt','.tsv','.md','.csv','.svg','.html','.js','.css','.yml','.yaml'}
files={}; inventory=[]
for base,prefix in [(reg,''),(research,'')]:
 for p in sorted(base.rglob('*')):
  if not p.is_file() or '__pycache__' in p.parts or p in (ledger,charts):continue
  relative=p.relative_to(base).as_posix()
  key=prefix+relative
  if p.suffix in text_types:
   if key in files: key='research/'+key
   files[key]=p.read_text(encoding='utf-8')
   inventory.append({'name':key,'kind':'text','bytes':p.stat().st_size,'path':p.relative_to(ROOT).as_posix()})
  elif p.name.endswith('.tsv.gz') or p.name.endswith('.csv.gz'):
   # Canonical candidate registers are copied by the build, not manually each run.
   target=dest/p.name
   if target.resolve()!=p.resolve():shutil.copyfile(p,target)
   inventory.append({'name':p.name,'kind':'compressed register','bytes':p.stat().st_size,'path':p.relative_to(ROOT).as_posix(),'download':p.name})
births=readtsv(reg/'individual_birth_register.tsv')
facts=readtsv(reg/'event_facts.tsv')
aliases=readtsv(reg/'character_aliases.tsv')
sources=json.loads((dest/'sources.json').read_text(encoding='utf-8'))
sections=[]
for i,part in enumerate(re.split(r'(?=^## )',ledger_text,flags=re.M)):
 m=re.match(r'## (\d+)\. ([^\n]+)',part)
 if m:sections.append({'number':int(m[1]),'title':m[2],'index':i})
assert len({x['number'] for x in sections})==len(sections), 'duplicate ledger section'
assert len({r['fact_id'] for r in facts})==len(facts),'duplicate evidence ids'
patterns=json.loads((reg/'patterns.json').read_text(encoding='utf-8'))
assert len({p['id'] for p in patterns})==len(patterns),'duplicate pattern IDs'
for p in patterns:
 assert p['category'] in {'observed','derived','conditional','variants','excluded','unresolved'},p['id']
 assert p['refs'] and set(p['refs'])<={f['fact_id'] for f in facts},(p['id'],p['refs'])
 assert p['sections'] and set(map(int,p['sections']))<={s['number'] for s in sections},p['id']
 assert all(p[k] for k in ['topic','title','claim','limit']),p['id']
assert all((dest/s['file']).is_file() for s in sources),'source data missing'
version=re.search(r'\*\*Version:\*\*\s*([\d.]+)',ledger_text)
assert version,'ledger version missing'
manifest={'version':version[1],'sections':sections,'counts':{'births':len(births),'patterns':len(patterns),'facts':len(facts),'sources':len(sources),'units':sum(s['count'] for s in sources),'audit_texts':len(files),'compressed_registers':sum(x['kind']=='compressed register' for x in inventory)},'fact_categories':dict(sorted(Counter(r['category'] for r in facts).items())),'inventory':inventory,'ledger_sha256':hashlib.sha256(ledger_text.encode()).hexdigest(),'chart_sha256':hashlib.sha256(chart_text.encode()).hexdigest(),'frozen_rule':'Every research run updates the Astronomical research hub from canonical source-local ledger, records, charts, calculations and unresolved findings.'}
assert 'Astronomical research' in (ROOT/'docs/index.html').read_text()
data={'births':births,'facts':facts,'aliases':aliases,'ledger':ledger_text,'charts':chart_text,'audits':files,'astronomy':manifest}
(dest/'research.json.gz').write_bytes(gzip.compress(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
print(f"v{manifest['version']}: {len(births)} birth records; {len(facts)} reviewed event records; {len(files)} research files; {len(sections)} ledger sections; {manifest['counts']['compressed_registers']} compressed registers")
