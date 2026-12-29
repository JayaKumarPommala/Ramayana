"""Recheck the ordinal readings. --wiki takes [title,revision,wikitext] JSON lines
from the Sanskrit Wikisource dump, extracted without redirects in namespace 0.
The default check uses the compact chapter/term index included in this release."""
from pathlib import Path
import hashlib,json,re,sys,csv,argparse
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
reg=root/'data/verse-register'
def need(x,label):
 if not x:raise ValueError(label)
def index(path):
 hits=[]
 for s in open(path,encoding='utf-8'):
  t,r,b=json.loads(s)
  if not t.startswith('पद्मपुराणम्/खण्डः ') or not t.split()[-1].isnumeric():continue
  text=re.sub(r'\s+','',b.replace('ँश','ंश').replace('म्श','ंश'))
  find=['सप्तवि[ंङञ]?श|सप्ताविंश|सप्ताधिकविं?श|सप्तोत्तरविं?श|सप्तविंष|सप्तविस|सप्तविंस','चाक्षुष','त्रेता','राम','कल्पभेद']
  hits.append([int(t.split()[1]),int(t.split()[-1]),r,hashlib.sha256(b.encode()).hexdigest(),*[len(re.findall(p,text)) for p in find]])
 return sorted(hits)
def count(m,t):
 need(1<=m<=14 and 1<=t<=71,'outside numbered Tretās')
 return 71*(m-1)+t
def main():
 arg=argparse.ArgumentParser();arg.add_argument('--wiki');arg.add_argument('--invalid',action='store_true');arg.add_argument('--build',action='store_true')
 p=arg.parse_args()
 if p.invalid:count(7,72)
 path=reg/'padma_term_index.json'
 if p.build:
  need(p.wiki,'--wiki required')
  path.write_text(json.dumps(index(p.wiki),separators=(',',':'))+'\n')
 rows=json.loads(path.read_text())
 if p.wiki:need(rows==index(p.wiki),'chapter / revision mismatch')
 need(len(rows)==len(set(x[2] for x in rows))==695 and len(set(tuple(x[:2]) for x in rows))==693,'chapter coverage')
 sizes=[sum(r[0]==k for r in rows) for k in range(1,8)]
 hits=[x for x in rows if x[4]]
 log('search',{'counts':sizes,'27 chapters':[r[:3] for r in hits]})
 need([r[:2] for r in hits if r[5]]==[[2,27]],'review Cākṣuṣa occurrences')
 data=json.loads((reg/'treta_evidence.json').read_text())
 need(set(data['review'])=={r[2] for r in hits},'unreviewed hit')
 facts={x['fact_id']:x for x in csv.DictReader(open(reg/'event_facts.tsv'),delimiter='\t')}
 aliases={x['candidate_id'] for x in csv.DictReader(open(reg/'character_aliases.tsv'),delimiter='\t')}
 src={s['id']:s for s in data['sources']}
 for key,s in src.items():
  need(facts[key]['original_sanskrit_key']==s['sa'] and s['sa'] and s['url'].startswith('https://'),'missing evidence '+key)
  need(set(facts[key]['characters'].split(';'))<=aliases,key+' alias')
 for row in data['series']+data['cases']+data['counts']:
  need(set(row[-1].split())<=set(src),'source key '+row[0])
 need(len(data['series'])==10 and len(data['counts'])==4,'lists')
 for k,v in [('PA03','सप्तविंशतिके'),('PA03','त्रेताख्ये'),('PA09','वर्षे'),('PA10','द्वापराख्यं'),('MA04','prathame'),('VA04','दशमे'),('BR04','daśame'),('LB01','caturviṃśe caturyuge'),('YV73D','षोडशं जन्म')]:
  need(v in src[k]['sa'],k)
 need(all(w not in src['PA03']['sa'] for w in ('चाक्षुष','वैवस्वत','दशरथ','वाराह')),'new identifying term')
 log('sources',{'records':len(src),'rows':10,'works':len(data['charts'])})
 for m,t in [(7,72),(6,0),(15,1)]:
  try:count(m,t)
  except ValueError:log('expected rejection',[m,t])
  else:raise ValueError('range')
 slots=[count(7,24),count(6,27),count(7,27)]
 need(slots==[450,382,453],'ordinal')
 births=list(csv.DictReader(open(reg/'individual_birth_register.tsv'),delimiter='\t'))
 need(len(births)==55 and len(data['charts'])==7,'chart coverage')
 log('complete',{'conditional':slots,'births':len(births),'changes':0,'assignedManuForPA03':None})
 if p.build:(out/'treta_log.jsonl').write_text(''.join(x+'\n' for x in logs))
logs=[]
def log(stage,detail,level='info'):
 x=json.dumps(dict(stage=stage,level=level,detail=detail),ensure_ascii=False);logs.append(x);print(x,flush=True)
if __name__=='__main__':
 try: main()
 except Exception as e:log('validation',str(e),'error');sys.exit(1)
