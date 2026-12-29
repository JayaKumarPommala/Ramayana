"""Verify §84 local positions and the optional monthly repetition hypothesis."""
from pathlib import Path
import csv,json,sys
D=Path(__file__).resolve().parents[2]/'data/verse-register'
def log(stage,data,level='info'):print(json.dumps(dict(stage=stage,level=level,detail=data),ensure_ascii=False))
def check(b,s):
 if not b:raise ValueError(s)
def slot(n):
 check(n>0,'day must be positive')
 return (n-1)%30+1
def run():
 if '--invalid' in sys.argv:slot(0)
 d=json.loads((D/'kalpa_review.json').read_text())
 facts={x['fact_id']:x for x in csv.DictReader(open(D/'event_facts.tsv'),delimiter='\t')}
 names={x['candidate_id'] for x in csv.DictReader(open(D/'character_aliases.tsv'),delimiter='\t')}
 for x in d['sources']:
  rec=facts[x['id']]
  check(rec['original_sanskrit_key']==x['sa'] and set(rec['characters'].split(';'))<=names,x['id'])
 for r in d['rows']+d['tests']:check(set(r[-1].split())<=facts.keys(),r[0])
 for w,n in [('Matsya',30),('Vāyu',33)]:
  rows=[r for r in d['rows'] if r[0]==w]
  check([r[1] for r in rows]==list(range(1,n+1)),w)
  log('positions',[w,n])
 m=[r[2] for r in d['rows'][:30]]
 check([m[i-1] for i in d['changed']]==['Deva','Tamas','Samāna','Soma','Mānava','Pumān','Vaikuṇṭha','Lakṣmī','Sāvitrī','Ghora','Vārāha'],'readings')
 check(d['rows'][-1][2]=='Viśvarūpa' and 'त्रयस्त्रिंशत्तमो' in facts['KT31']['original_sanskrit_key'],'endpoint')
 check('प्रथमः' in facts['KA10']['original_sanskrit_key'],'Padma')
 n=50*360
 check([slot(n),slot(n+1)]==[30,1] and m[24]=='Ghora','conditional')
 log('fixed month hypothesis',[[i,slot(i),m[slot(i)-1]] for i in [n,n+1]])
 check(len(list(csv.DictReader(open(D/'individual_birth_register.tsv'),delimiter='\t')))==55,'births')
 try:slot(0)
 except ValueError:log('expected rejection',0)
 else:raise ValueError('day zero')
 log('complete',dict(sharedOrigin=False,months=n//30,ordinal=n+1,birthChanges=0))
if __name__=='__main__':
 try:run()
 except Exception as e:log('failure',str(e),'error');sys.exit(1)
