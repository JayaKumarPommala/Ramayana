"""Rebuild the public ancient mūla corpus from the 29 indexed source chunks.
Modern editorial material, translations, notes and facsimiles are not republished.
Use --raw-dir with downloaded source Markdown files named 01.md ... 29.md.
"""
import argparse, gzip, hashlib, json, re
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/data'
REG=ROOT/'data/verse-register'
BASE='https://raw.githubusercontent.com/vishvAsa/rAmAyaNam/content/kAvyam/pramANa-sankalanam/upajivya_bhusundiramayana/sarva-prastutiH/'
WEB='https://vishvasa.github.io/rAmAyaNam/kAvyam/pramANa-sankalanam/upajivya_bhusundiramayana/sarva-prastutiH/'
DIGITS=str.maketrans('०१२३४५६७८९','0123456789')
RX=re.compile(r'सारस्वत|कल्प|मन्वन्?तर|वैवस्वत|स्वायम्भुव|सावर्ण|श्राद्धदेव|चतुर्युग|महायुग|युग|पर्यय|नक्षत्र|पुनर्वसु|अभिजि|नवम|चैत्र|ग्रह|लग्न|तिथि|अयन|ध्रुव|सप्तर्षि|अगस्त्य|राहु|केतु|सूर्य|चन्द्र|शशि|इन्दु|बुध|मङ्गल|शनैश्चर|बृहस्पति|शुक्र')
def run(raw):
 manifest=[]; candidates=[]; metas=[]; total=0
 for i in range(1,30):
  name=f'{i:02d}'; b=(raw/(name+'.md')).read_bytes(); s=b.decode()
  parts=re.split(r'^## (.+)\n',s,flags=re.M); rows=[]
  for j in range(1,len(parts),2):
   ref=parts[j]; m=re.search(r'<details[^>]*><summary>मूलम्</summary>\s*(.*?)\s*</details>',parts[j+1],re.S)
   if not m: raise ValueError(f'Missing mūla {name}/{ref}')
   t=m[1].strip(); ch=ref.translate(DIGITS).split('.')[0]; rows.append([ch,ref,t])
   if RX.search(t): candidates.append({'chunk':name,'ref':ref,'matches':sorted(set(RX.findall(t)))})
  assert len(rows)==(400 if i<29 else 97),(name,len(rows))
  file='bhu-'+name+'.json.gz'; payload=gzip.compress(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)
  (DEST/file).write_bytes(payload)
  chapters=list(dict.fromkeys(r[0] for r in rows)); total+=len(rows)
  metas.append({'id':'bhu-'+name,'title':'Bhūśuṇḍi · Pūrvakhaṇḍa digital chunk '+name,'scope':'Ancient Sanskrit mūla blocks only; digital locators and OCR/editorial marker noise retained; not a handwritten manuscript.','count':len(rows),'file':file,'source':WEB+name+'/','chapters':chapters})
  manifest.append({'chunk':name,'source':BASE+name+'.md','raw_sha256':hashlib.sha256(b).hexdigest(),'published_sha256':hashlib.sha256(payload).hexdigest(),'count':len(rows),'first':rows[0][1],'last':rows[-1][1]})
 assert total==11297
 current=json.loads((DEST/'sources.json').read_text()); current=[x for x in current if not x['id'].startswith('bhu-')]+metas
 (DEST/'sources.json').write_text(json.dumps(current,ensure_ascii=False,indent=2)+'\n')
 (REG/'bhusundi_source_manifest.json').write_text(json.dumps({'source_family':'1975 Singh printed edition / Pramāṇa / Viśvāsa','chunks':manifest,'total':total,'lexical_matches':len(candidates),'scope':'All 29 indexed digital chunks, not all four kāṇḍas or independent manuscript witnesses.','scans':['https://archive.org/details/wg632','https://archive.org/details/wg633','https://archive.org/details/wg634']},ensure_ascii=False,indent=2)+'\n')
 (REG/'bhusundi_candidates.json.gz').write_bytes(gzip.compress(json.dumps(candidates,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
 print('PASS:',total,'mūla groups;',len(candidates),'lexical candidates; 29 chunks')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--raw-dir',type=Path,required=True);run(p.parse_args().raw_dir)
