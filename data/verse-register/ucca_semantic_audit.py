"""Native lexical comparison and conditional interval tests, no epoch or fitted constants."""
from pathlib import Path
from fractions import Fraction as F
import json,gzip,re,itertools
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
rx=re.compile(r'(?:svocc|paramocc|atyucc|proccasth|uccasth|uccasaṃsth|uccasamsth|uccagṛh|uccarāś|uccabal|mandocc|śīghrocc|tuṅgagṛh|tuṅgasth|nīcocc|स्वोच्च|परमोच्च|अत्युच्च|प्रोच्चस्थ|उच्चस्थ|उच्चसंस्थ|उच्चगृह|उच्चराश|उच्चबल|मन्दोच्च|मंदोच्च|शीघ्रोच्च|तुङ्गगृह|तुंगगृह|तुङ्गस्थ|तुंगस्थ|नीचोच्च)',re.I)
labels={'R_5.007.021':'Architectural height: pillars, atyuccaiḥ, not planets',
'1.18.9':'Received natal five, svocca, no sign/point table',
'1.3.14':'Adhyātma natal five, ucca, no individual membership',
'118.97':'Manohara 9 natal five, svocca, uncertain rising compound',
'121.4':'Manohara 12 natal five, procca, no peak degree',
'11.81':'Unrelated uccair intensifier, battle context',
'98.62':'Elevated place for sages, not planetary exaltation'}
hits=[];units=0;counts={}
for s in json.loads((D/'sources.json').read_text()):
 a=json.load(gzip.open(D/s['file']));units+=len(a)
 for i,(ch,r,t) in enumerate(a):
  if rx.search(t):
   hits.append(dict(collection=s['id'],ref=r,sanskrit=t,context=[x[1:] for x in a[max(0,i-1):i+2] if x[0]==ch],adjudication=labels[r]))
assert units==63704 and len(hits)==7
# Horoscope comparator only: fixed sign intervals and source-listed paramocca points.
signs={'Sun':0,'Moon':30,'Mars':270,'Mercury':150,'Jupiter':90,'Venus':330,'Saturn':180}
points=dict(zip(signs,[10,33,298,165,95,357,200]))
def gap(a,b):return min((a-b)%360,(b-a)%360)
# minimum circular separation between interval closures; no elongation constant imported.
def mingap(a,b):
 return min(max(F(0),a[0]-b[1]-360*k,b[0]+360*k-a[1]) for k in (-1,0,1))
def maxcount(solar,moon,kind):
 candidates=[];excluded={}
 for g,k in signs.items():
  pos=(F(k),F(k+30)) if kind=='sign' else (F(points[g]),F(points[g]))
  if g in ('Sun','Moon'):
   target=solar if g=='Sun' else moon
   if max(pos[0],target[0])>min(pos[1],target[1]) or (kind=='sign' and max(pos[0],target[0])==min(pos[1],target[1])):
    excluded[g]='dignity outside allowed interval';continue
  if g in ('Mercury','Venus') and mingap(solar,pos)>=90:
   excluded[g]='minimum separation ≥ 90°; inferior-orbit hypothesis excludes';continue
  candidates.append(g)
 return dict(kind=kind,solar=[str(x) for x in solar],moon=[str(x) for x in moon],candidates=candidates,excluded=excluded,upper_bound=len(candidates),five_sets=[list(x) for x in itertools.combinations(candidates,5)])
# prior comparator R03 conditional Moon exactly ascending ecliptic in Karka/Punarvasu.
cases=[]
for name,s,m in [('Received bright shared grid',(F(342),F(1072,3)),(F(90),F(280,3))),
('Received dark shared grid',(F(162),F(532,3)),(F(90),F(280,3))),
('Explicit Meṣa Sun + conditional Karka Moon',(F(0),F(30)),(F(90),F(120)))]:
 cases.append(dict(case=name,**maxcount(s,m,'sign')))
assert [x['upper_bound'] for x in cases]==[4,4,5]
# Exact Sun and exact Jupiter under additional exact longitude equality of Moon/Jupiter.
delta=(points['Jupiter']-points['Sun'])%360
assert delta==85 and delta//12+1==8
moon_range=(points['Sun']+96,points['Sun']+108)
assert moon_range==(106,118)
out=dict(units=units,hits=hits,points=points,cases=cases,exact=dict(sun=10,jupiter=95,moon_if_equal=95,elongation=85,tithi=8,bright_navami_moon=[106,118],moon_east_of_jupiter=[11,23]),scope='Independent diagnostic scenarios; no ephemeris, orbital parameter, physical zero, star calibration or natal field adopted.')
(P/'ucca_semantic_audit_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(units,len(hits),[(c['case'],c['upper_bound'],c['candidates']) for c in cases],out['exact'])
