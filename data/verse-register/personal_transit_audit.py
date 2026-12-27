"""Exact diagnostic geometry and character-specific transit screen, no natal propagation."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import csv,json,gzip,re
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
def rows(name):return list(csv.DictReader((P/name).open(),delimiter='\t'))
def clip(poly,a,b,c):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  x=a*p[0]+b*p[1]-c;y=a*q[0]+b*q[1]-c
  if x<=0:out.append(p)
  if x*y<0:
   t=x/(x-y);out.append(tuple(p[i]+t*(q[i]-p[i]) for i in (0,1)))
 return out
def area(p):return abs(sum(x[0]*y[1]-x[1]*y[0] for x,y in zip(p,p[1:]+p[:1])))/2 if len(p)>2 else 0
def span(v):return [str(min(v)),str(max(v))] if v else []
geom=[]
for j in (18,19):
 a,b=F(280,3),F(320,3);c,d=F(j*6),F((j+1)*6)
 box=[(a,c),(b,c),(b,d),(a,d)]
 for idx in (7,26):
  poly=clip(clip(box,2,-1,F(idx*40,3)),-2,1,-F((idx-1)*40,3))
  # upper boundaries are open; positive area only, spans are closure
  full=clip(clip(poly,1,-F(67,62),F(560,3)-180*F(67,62)),-1,F(67,62),180*F(67,62)-F(520,3))
  geom.append(dict(half=j,yoga=idx,area=str(area(poly)),moon=span([m for m,d in poly]),sun=span([m-d for m,d in poly]),elongation=span([d for m,d in poly]),citra_full_moon_area=str(area(full)),karana={18:'Taitila',19:'Gara'}[j],bava=False))
assert all(F(x['area'])>0 for x in geom if x['yoga']==7)
assert all(F(x['area'])==0 for x in geom if x['yoga']==26)
rx=re.compile(r'\b(?:me|te|mama|tava|tasya|svasya|asmākam|kośalānāṃ|kosalānāṃ|nairṛtānāṃ|ikṣvākūṇāṃ|rāmasya|rāvaṇasya)\b.{0,38}nakṣatr|nakṣatr.{0,38}\b(?:me|te|mama|tava|tasya|svasya|asmākam|kośalānāṃ|kosalānāṃ|nairṛtānāṃ|ikṣvākūṇāṃ|rāmasya|rāvaṇasya)\b|(?:मे|ते|मम|तव|तस्य|स्वस्य|अस्माकं|कोसलानां|नैरृतानां|इक्ष्वाकूणां).{0,18}नक्षत्र|नक्षत्र.{0,18}(?:मे|ते|मम|तव|तस्य|स्वस्य|अस्माकं|कोसलानां|नैरृतानां|इक्ष्वाकूणां)|janmarāś|janmarkṣ|janmanakṣatr|tārābal|candrab(al|ala)|चन्द्रबल|चंद्रबल|ताराबल|जन्मराश|जन्मनक्षत्र|जन्मर्क्ष|dvitīyaste|द्वितीयस्ते',re.I)
labels={
'R_2.004.018':'Daśaratha personal unnamed star; Sun/Mars/Rāhu reported affliction; Rāma addressee',
'2.4.18':'Daśaratha personal unnamed star; received parallel',
'R_6.004.045':'Ikṣvāku collective Viśākhā, untroubled',
'R_6.004.046':'Nairṛta collective Mūla afflicted, no Rāvaṇa natal identity',
'6.4.52':'Nairṛta collective Mūla afflicted, received parallel',
'R_6.090.030':'Kosala collective Viśākhā; Mars, not individual natal sign',
'6.103.36':'Kosala collective star; partial received line',
'6.103.33':'Kosala collective Viśākhā; Mars, received supplement',
'1.3.17@1:311':'General ritual strength formula, Kāśīpati, not personal placement',
'5.9.93@1:92':'Initiation ritual formula, distinct tārābala/candrabala, no values',
'63.93':'Initiation ritual formula, distinct tārābala/candrabala, no values',
'6.4.2@1:2':'Marriage ritual prayer, not placements',
'69.3':'Marriage ritual prayer, not placements',
'2.4.8@1:8':'Puṣya election rule, not natal transit; OCR compound uncertain',
'98.33':'Rāma personal relative Moon, second reference unstated',
'2.14.25':'Auspicious election, not a personal star',
'2.80.17':'Bharata encampment election, not natal star',
'2.119.9':'Sītā addressee; Moon rising, no personal relation',
'3.9.42':'Divine body metaphor, no astronomical position',
'6.1.37':'Sun–Moon comparison to brothers, no actual placements',
'3.52.28':'Flower-shower comparison to star garland, not natal',
'5.1.177':'Hanumān flight sky description, no personal placement',
'5.15.37':'Sītā comparison, no personal placement',
'6.41.19':'General celestial omen, no personal relation',
'7.5.34':'Sukeśa sons marriage at Bhaga-deity star, not births',
'1.60.31':'Created stars, false personal relation'}
hits=[];units=0
for s in json.loads((D/'sources.json').read_text()):
 a=json.load(gzip.open(D/s['file']));units+=len(a)
 for i,(ch,r,t) in enumerate(a):
  if rx.search(t):
   hits.append(dict(collection=s['id'],ref=r,sanskrit=t,context=[x[1:] for x in a[max(0,i-1):i+2] if x[0]==ch],adjudication=labels[r]))
assert units==63704 and len(hits)==26
facts=rows('event_facts.tsv');aliases=rows('character_aliases.tsv');births=rows('individual_birth_register.tsv')
def family(w):return 'VAL_CE' if w.startswith('VAL_CE') else 'VAL_REC' if w.startswith('VAL_REC') else 'ADH' if w.startswith('ADH') else 'AN' if w.startswith('AN') else 'OTHER'
def personal(work,p):
 if p=='dasharatha' and work in ('VAL_CE','VAL_REC'):return 'Personal unnamed star; reported affliction (G05 or G06)'
 if p=='rama_dasharathi' and work=='AN':return 'Rājya-only relative Moon (AY01/NP02); no natal transfer'
 return 'No personal relative transit authenticated in this targeted pass'
register=[]
for w in ('VAL_CE','VAL_REC','ADH','AN'):
 for a in aliases:
  p=a['candidate_id'];matches=[f['fact_id'] for f in facts if any(family(x)==w for x in f['witness'].split(';')) and p in f['characters'].split(';')]
  register.append(dict(work=w,person=p,related_facts=matches,personal=personal(w,p)))
birth=[dict(witness=b['witness'],person=b['person'],nakshatra=b['nakshatra'],lagna=b['lagna'],status=personal(family(b['witness']),b['person']),natal_delta='none') for b in births]
out=dict(units=units,hits=hits,geometry=geom,aliases=len(aliases),character_index=register,births=birth,
 references=[['Natal lunar rāśi','Mithuna; Punarvasu pādas 1–3 only under equal-sector grid','Conditional, not proven'],['Natal nakṣatra','Punarvasu → Puṣya = second inclusively; all four pādas remain possible','Conditional, not proven'],['Natal ascendant Karka','Karka → Karka = first','Rejected for Manohara 9 if labels comparable; no transfer'],['Other reference (including current ascendant)','Mithuna if rāśi counting; epoch unknown','Unresolved']])
(P/'personal_transit_audit_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(units,len(hits),len(aliases),len(birth),geom)
