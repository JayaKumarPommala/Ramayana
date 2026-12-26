"""Import received Vālmīki books 2–7 and additional Ānanda Sanskrit source pages.
Usage: python scripts/extend_obliquity_sources.py /path/to/retrieved_sources
Source URLs are recorded with the generated collections. Only shloka_text and
Sanskrit-designated root paragraphs are extracted, not translations/commentaries.
"""
from pathlib import Path
import re,json,gzip,unicodedata as ud,sys
from collections import defaultdict
from lxml import html
D=Path(sys.argv[1]);ROOT=Path(__file__).resolve().parents[1]; dst=ROOT/'docs/data'
meta=json.loads((dst/'sources.json').read_text())
N=lambda t:ud.normalize('NFC',re.sub(r'\s+',' ',t)).strip()
def save(id,title,rows,source,scope):
 p=dst/(id+'.json.gz');p.write_bytes(gzip.compress(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
 meta[:]=[m for m in meta if m['id']!=id]
 meta.append(dict(id=id,title=title,count=len(rows),file=p.name,source=source,scope=scope,chapters=list(dict.fromkeys(r[0] for r in rows))))
mark=re.compile(r'(?<!\d)(\d+)\s*\.\s*(\d+)\s*\.\s*(\d+)(?!\d)')
names=['Bāla','Ayodhyā','Araṇya','Kiṣkindhā','Sundara','Yuddha','Uttara']
for k in range(2,8):
 p=D/f'v_rec_{k}.json'
 if not p.exists():continue
 data=json.loads(p.read_text());by=defaultdict(set);fallback={}
 valid={(k,int(y['sarga']),int(y['shloka'])) for y in data}
 for y in data:
  ref=(k,int(y['sarga']),int(y['shloka']));t=N(y['shloka_text']);found=[];start=0
  for m in mark.finditer(t):
   idx=tuple(map(int,m.groups()));seg=t[start:m.start()].strip('।| .')
   if idx in valid and seg:by[idx].add(seg);found.append(idx)
   start=m.end()
  if ref not in found:fallback[ref]=t
 rows=[]
 for ref in sorted(valid):
  t=' || '.join(sorted(by[ref])) if by.get(ref) else fallback.get(ref,'')
  if t:rows.append([f'{k}.{ref[1]}','.'.join(map(str,ref)),t])
 for ref,t in fallback.items():
  if ref in by and not any(N(v)==N(t) for v in by[ref]):rows.append([f'{k}.{ref[1]}','.'.join(map(str,ref))+'@fallback',t])
 save(f'val-rec-{k}',f'Vālmīki received · {names[k-1]}',rows,'https://github.com/lakshaykumar-smartdata/Valmiki_Ramayan_Dataset/tree/main/data/kandas','Received dataset root-text extraction; grouped source records/variants and fallback rows retained, not independent manuscript collation.')
dev=str.maketrans('०१२३४५६७८९','0123456789')
for k,label in [(2,'Yātrā'),(3,'Yāga'),(4,'Vilāsa')]:
 rows=[]
 for p in sorted(D.glob(f'an_{k:02}_*.html')):
  c=int(p.stem.split('_')[-1]);h=html.fromstring(p.read_bytes())
  for j,node in enumerate(h.xpath('//div[@class="shl"]'),1):
   t=node.text_content();pos=0
   for n,m in enumerate(re.finditer(r'॥\s*([०-९0-9]+)\s*॥',t),1):
    v=m[1].translate(dev);seg=N(t[pos:m.start()]);pos=m.end()
    if seg and not re.search(r'इति\s+श्री[\s\S]{0,160}(सर्गः|अध्यायः)',seg):rows.append([f'{k}.{c}',f'{k}.{c}.{v}@{j}:{n}',seg])
 if rows:save(f'an-{k}',f'Ānanda · {label}',rows,f'https://satsangdhara.net/anand/anand-{k:02}-01.htm','Numbered Sanskrit segments in available chapter pages; colophons excluded.')
for lo,hi in [(1,20),(21,40),(41,52),(76,92),(93,109),(132,154)]:
 rows=[];covered=[]
 for n in range(lo,hi+1):
  p=D/f'an_pram_{n}.html'
  if not p.exists():continue
  covered.append(n);d=html.fromstring(p.read_bytes())
  for sec in d.xpath('//*[@id="pre"]//section'):
   ref=sec.get('id','')
   if not re.fullmatch(r'\d+\.\d+[a-z]?',ref):continue
   t=N(' '.join(' '.join(x.itertext()) for x in sec.xpath('./p[@lang="sa-Latn"]')))
   if t and not re.search(r'ayodhyāmeṃ|kī mahimākā|hindī|kā janma|kā upanayana|ke āśrama|kā punar|kā upavana|kā sītā',t,re.I):rows.append([str(n),ref,t])
 if rows:save(f'pr-{lo}-{hi}',f'Ānanda · Pramāṇa {lo}–{hi}',rows,f'https://indike.org/pramana/in.lit.ramayana.upajivya.ananda.{lo}','Visible numbered Sanskrit-designated OCR sections from '+str(len(covered))+' parent paths; some paths are truncated or contain missing/merged verse labels; not a complete edition.')
(dst/'sources.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')))
print('collections',len(meta),'units',sum(m['count'] for m in meta))
