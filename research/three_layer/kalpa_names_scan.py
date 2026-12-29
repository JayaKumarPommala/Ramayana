"""Search original-language witnesses. Run from the repository root.
python -B research/three_layer/kalpa_names_scan.py wiki.jsonl select.json g/ purANam/ OUT
wiki.jsonl is [title, revision id, text] per nonredirect main page containing पुराण
in the title, from the dump identified in mantra_survey.py. select.json maps file
paths in purana_scan.ROOTS to arrays of whitespace-normalized मूलम् blocks in file
order at purana_scan.REV. g/ contains the GRETIL Sanskrit HTML files in the manifest.
"""
import json,hashlib,sys,re,html,collections,unicodedata
from pathlib import Path
from mantra_survey import TITLES,units,DUMP,REV
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wiki(p):
 for line in p.open():
  t,i,b=json.loads(line)
  w=TITLES.get(t.split('पुराण')[0])
  if w and not re.search('हिन्दी|अनुवाद|व्याख्या|टीका',t):
   yield w,i,list(units(b))
def blocks(p):
 for f,b in json.loads(p.read_text()).items():
  parts=f.split('/')
  yield 'Mūla · '+parts[int(parts[0] in ('shaivam','shAktam'))],f,b
def gretil(p):
 for f in sorted(p.glob('sa_*.htm')):
  b=html.unescape(re.sub('<[^>]*>','',f.read_text().replace('<br/>','\n')))
  yield 'GRETIL · '+f.stem[3:],f.name,[s.strip() for s in b.splitlines() if s.strip()]
def supplemental(corpus):
 # A fixed list of root texts. Exclude files with named commentary layers.
 files=[*sorted((corpus/'saura-purANam').glob('[0-9]*.md')),*sorted((corpus/'upapurANam').glob('[a-z]*.md'))]
 prefixes='jati_mallapurana jati_modhapurana saiva_kedarapurana saiva_nandi saiva_parasara saiva_saura saiva_sivapuranabrhat saiva_sivapuranauttarakhanda sakta_ambikakhanda sakta_brhaddharma sakta_devi sakta_devirahasyapurana surya_mudgala surya_samba surya_vinayakapurana'.split()
 for prefix in prefixes:
  files.extend(sorted((corpus/'upapurANam/pramANa-sankalanam'/prefix).rglob('[0-9]*.md')))
 for prefix in 'vayu_narmadamahatmya vayu_prakriyapada vayu_revakhanda skanda_revakhanda skanda_maheshvarakhanda skanda_nagarakhanda skanda_vaisnavakhanda padma_patalakhanda padma_ramasvamedha kurma_brahmisamhita'.split():
  files.extend(sorted((corpus/'mahApurANa-TIkAH-khaNDAshcha'/prefix).rglob('[0-9]*.md')))
 for p in files:
  b=p.read_text()
  # Take only the source block in duplicated presentations.
  if '<summary>मूलम्</summary>' in b:
   b='\n'.join(re.findall(r'<summary>मूलम्</summary>(.*?)</details>',b,re.S))
  b=re.sub(r'\+\+\+.*?\+\+\+|<summary>.*?</summary>|<[^>]*>|\[\^.*?\]', ' ', b,flags=re.S)
  ls=[x.strip() for x in re.split(r'[\r\n]+|(?<=॥)',b) if re.search('[क-ह]',x)]
  if ls: yield 'Supplement · '+(p.parent.name if p.parent.name!='upapurANam' else p.stem).replace('sarva-prastutiH',p.parent.parent.name),p.relative_to(corpus).as_posix(),ls

def run(wfile,mfile,gfolder,corpus,out):
 out.mkdir(parents=True,exist_ok=True)
 stats={};manifest={'dump':DUMP,'revision':REV,'inputs':{p.name:digest(p) for p in [wfile,mfile,*sorted(gfolder.glob('sa_*.htm'))]}}
 patterns=[
 ('month','मास|मासि|प्रतिमास|प्रत्यह|मासानु|mās|pratyaha'),
 ('cycle','पुनःपुन|पुनस्ते|पुनरेव|आवर्त|आवृत्त|प्रतिकल्प|कल्पेकल्पे|यथाक्रम|यथापूर्व|punar|āvart|āvṛtt|kalpekalpe|yathākrama|yathāpūrva'),
 ('naming','नाम|संज्ञ|आख्य|अभिध|कीर्त|कथ्य|उच्य|स्मृत|nāma|saṃjñ|ākhy|abhidh|kīrt|kathy|ucya|smṛt'),
 ('pair','(?:पाद्म|पद्म|घोर).{0,105}(?:वाराह|वराह)|(?:वाराह|वराह).{0,105}(?:पाद्म|पद्म|घोर)|(?:pādma|padma|ghora).{0,105}v[āa]rāh|v[āa]rāh.{0,105}(?:pādma|padma|ghora)'),
 ('alias','नामान्तर|नामांतर|अन्यन्नाम|नामद्व|द्विनाम|नामभिः|नामानि|नानानाम|अपरंनाम|पर्याय|nāmāntar|nāmani|nāmāni|nāmadva|paryāy'),
 ('thirty','त्रिंश|त्रिशद|त्रिंस|त्रिंष|त्रिंशत|triṃś|triśad')]
 rx=[(k,re.compile(v)) for k,v in patterns]
 with (out/'hits.tsv').open('w') as fh:
  for feed in (wiki(wfile),blocks(mfile),gretil(gfolder),supplemental(corpus)):
   for name,id,ls in feed:
    r=stats.setdefault(name,[0]*9);r[0]+=1;r[1]+=len(ls)
    for j,x in enumerate(ls):
     if 'कल्प' not in x and 'kalp' not in x:continue
     r[2]+=1
     window=' '.join(' '.join(ls[max(0,j-3):j+4]).split())
     key=re.sub(r'[\s\d/।॥.,_\u200c\u200d]','',unicodedata.normalize('NFC',window))
     tags=[]
     for i,(k,pat) in enumerate(rx):
      if pat.search(key):r[3+i]+=1;tags.append(k)
     print(name,id,j+1,','.join(tags),' '.join(x.split()),window,sep='\t',file=fh)
 manifest.update(columns=['source','files','units','kalpa substrings',*[k for k,_ in patterns]],stats=stats,hitsSHA256=digest(out/'hits.tsv'))
 (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'stage':'index','families':len(stats),'totals':[sum(c) for c in zip(*stats.values())]}))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
