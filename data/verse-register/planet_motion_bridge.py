"""Source-local departure motion gate; exact interval sensitivity, no new rates."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import csv,gzip,json,sys,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
R=F(67,62); T=F(62,61); O=12*T
B=(F(80),F(280,3)); C=(F(280,3),F(320,3)); FC=(F(520,3),F(200))
A=1-1/R
def ser(p):return [str(x) for x in p]
def span(p):return min(p),max(p)
def inter(a,b):
 l,h=max(a[0],b[0]),min(a[1],b[1]);return (l,h) if l<h else None
def clip(poly,a,b,c):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  u=a*p[0]+b*p[1]-c;v=a*q[0]+b*q[1]-c
  if u<=0:out.append(p)
  if u*v<0:
   t=u/(u-v);out.append(tuple(x+t*(y-x) for x,y in zip(p,q)))
 return out
def birth_poly(full):
 p=[(full[0],B[0]),(full[1],B[0]),(full[1],B[1]),(full[0],B[1])]
 return clip(clip(p,-1,1,R*(108-180)),1,-1,R*(180-96))
def natal(full):
 p=birth_poly(full)
 m=span([y for x,y in p]); e=span([180+(y-x)/R for x,y in p]); s=span([x/R+A*y-180 for x,y in p])
 return dict(moon=ser(m),phase=ser(e),sun_signed=ser(s),padas=[i for i in range(1,5) if inter(m,(80+F(10,3)*(i-1),80+F(10,3)*i))])
def vertices3(ineq):
 def det(t):
  a,b,c=t;return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
 pts=set()
 for rows in combinations(ineq,3):
  mat=[x[:3] for x in rows];rhs=[x[3] for x in rows];D=det(mat)
  if not D:continue
  pt=tuple(det([tuple(rhs[i] if j==k else mat[i][j] for j in range(3)) for i in range(3)])/D for k in range(3))
  if all(sum(a*x for a,x in zip(row[:3],pt))<=row[3] for row in ineq):pts.add(pt)
 return sorted(pts)
def moon_jupiter_joint(base,db):
 # same 3D surviving comparator cell §62, Sun Gemini, Moon Virgo/Libra domain (156..198).
 def bound(co,l,h):return [(*co,F(h)),(*[-x for x in co],-F(l))]
 con=bound((F(1),F(0),F(0)),*base)+bound((F(0),F(1),F(0)),*B)+bound((F(0),F(0),F(1)),0,360)
 con+=bound((-F(1),F(1),F(0)),R*(96-180),R*(108-180))
 con+=bound((1/R,A,F(1)),240,270)
 con+=bound((F(0),F(1),F(1)),156,198)
 con+=bound((1/R,F(0),F(1)),270-db/R-A*C[1],300-db/R-A*C[0])
 pts=vertices3(con);assert pts
 m=span([y+d for f,y,d in pts]);d=span([d for f,y,d in pts])
 # Jupiter sign 90..120; longitude difference smaller than 180 throughout.
 gap=(m[0]-120,m[1]-90)
 assert 0<gap[0]<gap[1]<180
 return dict(moon_sign=ser(m),offset=ser(d),moon_minus_jupiter=ser(gap),zero_latitude_corise_nondegenerate=False)
def main():
 if '--fail-test' in sys.argv:raise RuntimeError('intentional invalid fixture')
 prior=json.load(open(P/'natal_backtrack_results.json'));base=tuple(map(F,prior['birth_base_full']))
 assert R==F(prior['ratio'])
 contexts=[]
 for file,w,refs in [('ce-2','VAL_CE',['R_2.036.001','R_2.036.009','R_2.036.010','R_2.036.011','R_2.036.014','R_2.037.001']),('val-rec-2','VAL_REC',['2.41.1','2.41.9','2.41.11','2.41.12','2.41.14','2.41.18'])]:
  d={r[1]:r[2].replace('\n',' / ') for r in json.load(gzip.open(ROOT/'docs/data'/f'{file}.json.gz'))}
  for ref in refs:contexts.append(dict(witness=w,source=file,ref=ref,sanskrit=d[ref],status='departure lament / omen; not timed angular observation'))
 results=[]
 for k,db in [(298,F(360,31)),(310,F(0))]:
  f=inter(base,(FC[0]-db,FC[1]-db));assert f
  fc=(f[0]+db,f[1]+db)
  e=(180+(C[0]-fc[1])/R,180+(C[1]-fc[0])/R)
  # t since Puṣya dawn; strictly interior Mercury => |lambda_Mercury-lambda_Sun|<90.
  # If Mercury longitude exactly equals lunar longitude, then E(t)<90 in tested interval.
  tmax=(90-e[0])/O
  tests=[]
  for t in (F(0),F(1,4),F(1,2),F(1)):
   et=tuple(x+O*t for x in e);assert et[1]<180
   # exact coincidence requires F_b > C_min+r*(90+O*t)-db.
   threshold=C[0]+R*(90+O*t)-db
   hit=inter(f,(threshold,f[1]+1))
   tests.append(dict(t_days=str(t),departure_phase=ser(et),min_longitude_gap_infimum=str(max(F(0),et[0]-90)),solar_conjunction_possible=False,exact_mercury_moon_possible=bool(hit),birth_full=ser(hit) if hit else None,birth=natal(hit) if hit else None))
  results.append(dict(k_birth=k,coronation_phase=ser(e),max_elapsed_days_exact_mercury=str(tmax) if tmax>0 else None,tests=tests,corise=moon_jupiter_joint(f,db)))
 # CE/received without birth-age hypothesis: generic Caitra Puṣya comparator independently from §60.
 generic=[]
 for w in ('VAL_CE','VAL_REC'):
  e=(180+(C[0]-FC[1])/R,180+(C[1]-FC[0])/R)
  generic.append(dict(witness=w,coronation_phase=ser(e),max_elapsed_days_exact_mercury=str((90-e[0])/O),no_exact_solar_conjunction=True))
 assert [t['exact_mercury_moon_possible'] for t in results[0]['tests']]==[True,True,False,False]
 assert not any(t['exact_mercury_moon_possible'] for t in results[1]['tests'])
 assert results[0]['tests'][0]['birth']['padas']==[3,4] and results[0]['tests'][1]['birth']['padas']==[4]
 facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
 ids=['R03','G07','G08','G10','SF16','SF17','SF65','SF66','ST11','ST22','LC01','LC02','LC07','LC08','ME17','G22','G24','G49','G51','SF60','SF63','G35','G36','CI20','G55','G56']
 out=dict(version='1.53',rate=str(O),ratio=str(R),contexts=contexts,refs=[facts[i] for i in ids],generic=generic,families=results,blocked={'VAL_CE':'No natal anchor in constituted main text; only conditional departure phase.', 'ADH':'No timed later planet-star bridge.', 'ANANDA':'No equivalent exile Mercury-Moon observation; earlier Śravaṇa anchor only within own narrative.'},changed=0,errors=0)
 (P/'planet_motion_bridge_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');return out
try:out=main()
except Exception as e:
 l=dict(stage='run',level='ERROR',event='UNEXPECTED_EXCEPTION',detail=repr(e))
 if '--fail-test' in sys.argv:print(json.dumps(l))
 else:(P/'planet_motion_bridge.log.jsonl').write_text(json.dumps(l)+'\n')
 raise
else:
 logs=[dict(stage='source',level='INFO',event='REVIEWED',detail='12 original departure context verses; no new quantitative observation'),dict(stage='inverse',level='INFO',event='PASS',detail='Exact time/phase, inner-Mercury boundary and natal projection; 298 partial, 310 exact-contact rejected'),dict(stage='geometry',level='INFO',event='EXPECTED_REJECTION',detail='Zero-ecliptic-latitude birth co-rise in noncoincident planes incompatible with surviving optional sunrise/dignity cell; no physical latitude assumed'),dict(stage='run',level='INFO',event='COMPLETE',detail='No actual planetary rate, natal value or constant changed')]
 (P/'planet_motion_bridge.log.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in logs))
