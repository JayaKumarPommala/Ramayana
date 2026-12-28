"""Run from repo root with a cache directory. Python 3, curl. No source text is redistributed.
python data/verse-register/ramayana_survey.py /tmp --fetch
Search a defined edition sample. Always review candidates in context.
"""
import tarfile,json,hashlib,re,subprocess,sys,unicodedata
from pathlib import Path
base=Path(sys.argv[1]);base.mkdir(parents=True,exist_ok=True)
out=Path(__file__).parent
files='agnipurANa bhAgavatapurANa brahmANDapurANa brahmapurANa-1-246 garuDapurANa kUrmapurANa liGgapurANa1-108 mArkaNDeyapurANa1-93 matsyapurANa1-176 nAradapurANa narasiMhapurANa revAkhANDa-of-the-vAyupurANa-rkv skandapurANa-revAkhaNDa-rks vAmanapurANa1-69 vAmanapurANasaromAhAtmya viSNupurANa-crit viSNupurANa zivapurANabooks-1-and-7 harivaMza viSNudharma atharvavedapariziSTas gopathabrAhmaNa kauSItakibrAhmaNa paJcaviMzabrAhmaNa zaGkhAyana-AraNyaka paippalAdasaMhitA RgvedakhilAni'.split()
def read(p,url):
 if '--fetch' in sys.argv and not p.exists():
  p.parent.mkdir(parents=True,exist_ok=True)
  subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(p)],check=True)
 return p.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub('[\u0951-\u0954\u1cd0-\u1cff\ua8e0-\ua8ff]','',unicodedata.normalize('NFC',s))
a=re.compile('रामायण|रामोपाख्यान|रामकथा|रामचरित|रामाख्यान|रामगाथा|rāmāyaṇ|rāmopākhyān|rāmakath|rāmacarit|rāmākhyān|rāmagāth',re.I)
b=re.compile('दाशरथ|दशरथ|राघव|हनु[मू]|हनूम|रावण|जानकी|लक्ष्मण|रामचन्द्र|सीतायाः|dāśarath|daśarath|rāghav|hanum|hanūm|(?<![śi])rāvaṇ|jānakī|lakṣmaṇ|rāmacandra|sītāyāḥ',re.I)
def test(rows):
 return dict(units=len(rows),title_hits=[i for i,s in rows if a.search(s)],context_hits=[i for i,s in rows if b.search(s)])
data={'sources':[],'pattern_title':a.pattern,'pattern_context':b.pattern,'scope':'Lexical screen. XML locators are body line numbers. JSON locators are data paths. An occurrence may be an invocation or homonym. No automatic identification.'}
for name in ['rigveda','yajurveda','samaveda','atharvaveda','upanishads']:
 url='https://codeload.github.com/vedicscriptures/'+name+'/tar.gz/refs/heads/main';path=base/(name+'.tar.gz');raw=read(path,url)
 groups={}
 with tarfile.open(path) as z:
  for m in z:
   if not m.isfile() or '/data/' not in m.name or not m.name.endswith('/index.json'):continue
   x=json.load(z.extractfile(m))
   if not isinstance(x,dict) or not x.get('text'):continue
   key=m.name.split('/data/')[1].split('/index.json')[0];work=key.split('/')[0] if name=='upanishads' else name
   groups.setdefault(work,[]).append((key,norm(x['text'])))
 if name=='upanishads':assert len(groups)==108
 data['sources'].append(dict(name=name,source=url,sha256=sha(raw),works={k:test(v) for k,v in sorted(groups.items())}))
for f in files:
 url='https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_'+f+'.xml';raw=read(base/'rc'/(f+'.xml'),url);s=raw.decode()
 body=re.split('<body[^>]*>',s)[1].split('</body>')[0]
 rows=[(i,norm(re.sub('<[^>]*>','',v)).strip()) for i,v in enumerate(body.splitlines(),1)]
 data['sources'].append(dict(name=f,source=url,sha256=sha(raw),works={f:test([(i,t) for i,t in rows if t])}))
for s in data['sources']:
 print(s['name'],len(s['works']),*[sum(len(x[k]) if k!='units' else x[k] for x in s['works'].values()) for k in ['units','title_hits','context_hits']])
url='https://codeload.github.com/cltk/sanskrit_text_wikisource/tar.gz/refs/heads/master'
path=base/'wiki.tar.gz';raw=read(path,url); groups={}
with tarfile.open(path) as z:
 for m in z:
  if not m.isfile() or '/wiki_documents/puranas/' not in m.name:continue
  key=m.name.split('/wiki_documents/puranas/')[1]
  groups.setdefault(key.split('/')[0],[]).append((key,norm(z.extractfile(m).read().decode())))
data['sources'].append(dict(name='Wikisource Sanskrit Purāṇas via CLTK',source=url,sha256=sha(raw),works={k:test(v) for k,v in sorted(groups.items())}))
print('CLTK chapter files',sum(len(v) for v in groups.values()))
import urllib.parse,html
rows=[]; urls=[]
for n in [188,*range(190,212)]:
 key='भविष्यपुराणम्_/पर्व_१_(ब्राह्मपर्व)/अध्यायः_'+str(n).translate(str.maketrans('0123456789','०१२३४५६७८९'))
 url='https://sa.wikisource.org/wiki/'+urllib.parse.quote(key,safe='/:()')
 if '--fetch' in sys.argv:
  s=read(base/('bhav-'+str(n)+'.html'),url).decode()
  t=re.sub('<[^>]*>',' ',s.split('mw-parser-output',1)[1].split('printfooter')[0])
  t=re.sub(r'\s+',' ',html.unescape(t))
 elif (base/('bhav-'+str(n)+'.html')).exists():
  s=(base/('bhav-'+str(n)+'.html')).read_text()
  t=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]*>',' ',s.split('mw-parser-output',1)[1].split('printfooter')[0])))
 else:t=dict(json.loads((base/'bhav.json').read_text()))[key]
 assert len(t)>500
 rows.append((str(n),norm(t)));urls.append(url)
data['sources'].append(dict(name='Bhaviṣya • Brāhmaparvan',source=urls[0],urls=urls,sha256=sha(json.dumps(rows).encode()),works={'Bhaviṣya':test(rows)}))
print('Bhaviṣya',test(rows))
(out/'ramayana_survey.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
