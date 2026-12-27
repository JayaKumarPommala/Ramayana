"""One-run exact diagnostic inverse, no epoch, no new corpus search, no fitted constants."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import csv,json,math,logging,hashlib,sys,traceback
P=Path(__file__).resolve().parent
FIXTURE='--failure-fixture' in sys.argv
LOG=Path(sys.argv[sys.argv.index('--failure-fixture')+1]) if FIXTURE else P/'p0_p6_inverse.log.jsonl'
logger=logging.getLogger('ramayana.inverse');logger.setLevel(logging.INFO);logger.handlers.clear()
class JsonFormatter(logging.Formatter):
 def format(self,r):return json.dumps(dict(level=r.levelname,stage=getattr(r,'stage','RUN'),event=r.getMessage(),detail=getattr(r,'detail',{})),ensure_ascii=False,default=str)
h=logging.FileHandler(LOG,mode='w',encoding='utf-8');h.setFormatter(JsonFormatter());logger.addHandler(h)
def log(stage,event,**detail):logger.info(event,extra=dict(stage=stage,detail=detail))
checks=[]
def check(ok,name):
 if not ok:raise AssertionError(name)
 checks.append(name);log('TEST','PASS',name=name)
def rect(lo,hi,dlo,dhi):return [(F(lo),F(dlo)),(F(hi),F(dlo)),(F(hi),F(dhi)),(F(lo),F(dhi))]
def clip(poly,a,b,c):
 if not poly:return []
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  x=a*p[0]+b*p[1]-c;y=a*q[0]+b*q[1]-c
  if x<=0:out.append(p)
  if x*y<0:
   t=x/(x-y);out.append(tuple(p[i]+t*(q[i]-p[i]) for i in (0,1)))
 return out
def area(p):return abs(sum(x[0]*y[1]-y[0]*x[1] for x,y in zip(p,p[1:]+p[:1])))/2 if len(p)>2 else F(0)
def strip(poly,a,b,lo,hi):
 return clip(clip(poly,a,b,F(hi)),-a,-b,-F(lo))
def periodic(p,a,b,lo,hi,shifts=range(-2,4)):
 return [q for k in shifts if area(q:=strip(p,a,b,F(lo)+360*k,F(hi)+360*k))>0]
def bounds(v):return [str(min(v)),str(max(v))]
def load(n):return json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def degrees(v):return math.degrees(v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(dot(a,a))
def ray(l,b):l,b=map(math.radians,(l,b));return math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b)
def angle(a,b):return degrees(math.atan2(norm(cross(a,b)),dot(a,b)))
def rank(A):
 A=[list(map(F,row)) for row in A];n=0
 if not A:return 0
 for c in range(len(A[0])):
  pivot=next((i for i in range(n,len(A)) if A[i][c]),None)
  if pivot is None:continue
  A[n],A[pivot]=A[pivot],A[n];v=A[n][c];A[n]=[x/v for x in A[n]]
  for i in range(len(A)):
   if i!=n:
    v=A[i][c];A[i]=[x-v*y for x,y in zip(A[i],A[n])]
  n+=1
  if n==len(A):break
 return n
def main():
 inputs=['event_facts.tsv','individual_birth_register.tsv','ucca_semantic_audit_results.json','corising_geometry_results.json','multi_graha_inverse_results.json','stellar_horizon_inverse_results.json','native_panchanga_results.json']
 hashes={n:sha(P/n) for n in inputs};log('RUN','START',inputs=hashes,scope='Existing Sanskrit root register; no scan, year, ephemeris, fitted constant')
 facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
 refs=['R03','D02','G35','G36','M01','G55','G56','G57','A01','G44','G45','G22','G23','G24','G49','G50','G51','SF10','SH05','G03','G04']
 check(all(r in facts for r in refs),'All source references exist')
 birth=list(csv.DictReader((P/'individual_birth_register.tsv').open(),delimiter='\t'))
 check(len(birth)==50,'All 50 source-local birth records retained')
 # P0 offset projections from source-local independent natal and royal rows.
 pun=(F(80),F(280,3));push=(F(280,3),F(320,3))
 def offset(m,s):return [str(s[0]-m[1]),str(s[1]-m[0])]
 d0=offset(pun,(96,138));d1=offset(pun,(96,120));dr=offset(push,(90,120))
 check(d0==['8/3','58'] and d1==['8/3','40'] and dr==['-50/3','80/3'],'P0 exact diagnostic offset envelopes')
 p0=dict(adh=d0,manohara9=d0,extra_moon_karka=d1,royal=dr,physical_offset=None,limitation='Open bounds; no actual d adopted. Manohara bright paksha conditional; extra Karka Moon premise not native.')
 log('P0','CONDITIONAL_BOUNDS',**p0)
 # P1 all 21 five-member sets under comparative seven-body sign table; exact joint constraints, not merely per-body candidate union.
 names=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']
 sets=list(combinations(names,5))
 def members(solar,phase,moon=None):
  base=rect(*solar,*phase); survive=[]
  for subset in sets:
   pp=[base]
   for body in subset:
    # S = x, elongation = y. Moon x+y. Inferior inner-orbit solar windows derived from exaltation sign ±90.
    windows={'Sun':(1,0,0,30),'Moon':(1,1,30,60),'Mercury':(1,0,60,270),'Venus':(1,0,240,450)}
    if body in windows:pp=[q for p in pp for q in periodic(p,*windows[body])]
   if moon:pp=[q for p in pp for q in periodic(p,1,1,*moon)]
   if pp:survive.append(list(subset))
  return survive
 bright=(96,108);dark=(276,288)
 p1={}
 for key,sol,phase,moon in [('adh_bright_mesha',(0,30),bright,None),('an_manohara9_bright_mesha',(0,30),bright,None),('received_bright_shared_grid',(0,360),bright,(90,F(280,3))),('received_dark_shared_grid',(0,360),dark,(90,F(280,3))),('received_bright_free_offset',(0,360),bright,None),('received_dark_free_offset',(0,360),dark,None),('manohara12_bright_free_offset',(0,360),bright,None)]:
  m=members(sol,phase,moon);p1[key]=dict(count=len(m),sets=m)
 check(len(sets)==21,'P1 seven-choose-five inventory')
 check(p1['adh_bright_mesha']['count']==p1['an_manohara9_bright_mesha']['count']==1,'P1 unique comparative set without Moon-Karka assumption')
 check(p1['received_bright_shared_grid']['count']==p1['received_dark_shared_grid']['count']==0,'P1 received shared-grid comparator contradiction')
 for k,v in p1.items():log('P1','MEMBERSHIP_ENUMERATION',case=k,count=v['count'])
 # P2 exact lunar envelopes (sign coordinate when S in Mesha; stellar coordinate if shared diagnostic sector).
 p2=dict(mesha_bright_moon=['96','138'],mesha_bright_moon_if_karka=['96','120'],received_bright_sun=['342','1072/3'],received_dark_sun=['162','532/3'],actual_beta=None)
 # Royal constraint cores: enumerated ALL 32 subsets of five inputs, not merely leave-one-out.
 fields=['Dasami','Pusya','Karka','Aindra','Bava']
 def royal(sub):
  lo,hi=F(0),F(360)
  if 'Pusya' in sub:lo,hi=max(lo,push[0]),min(hi,push[1])
  if 'Karka' in sub:lo,hi=max(lo,F(90)),min(hi,F(120))
  cnt=0
  for j in range(60):
   if 'Dasami' in sub and j not in (18,19):continue
   if 'Bava' in sub and j not in (1,8,15,22,29,36,43,50):continue
   p=rect(lo,hi,j*6,(j+1)*6)
   if 'Aindra' in sub:cnt+=len(periodic(p,2,-1,F(1000,3),F(1040,3)))
   elif area(p):cnt+=1
  return cnt
 allsub={frozenset(x):royal(x) for i in range(6) for x in combinations(fields,i)}
 cores=[sorted(s) for s,n in allsub.items() if n==0 and all(allsub[s-{k}]>0 for k in s)]
 check(len(allsub)==32 and allsub[frozenset(fields)]==0,'P2 royal full subset enumeration')
 check(cores==[['Bava','Dasami'],['Aindra','Dasami','Pusya'],['Aindra','Dasami','Karka']],'P2 exact minimal conflict cores')
 # Karka/Pusya triple are independent cores; Karka remains if stellar grid dropped.
 p2['royal_minimal_conflict_cores']=cores;p2['royal_subsets']=[dict(fields=sorted(s),positive_cells=n) for s,n in allsub.items()]
 p2['royal_minimal_repairs']=[sorted(s) for i in range(6) for s in map(frozenset,combinations(fields,i)) if allsub[frozenset(fields)-s]>0 and all(allsub[frozenset(fields)-(s-{k})]==0 for k in s)]
 log('P2','EXPECTED_MODEL_CONTRADICTION',cores=cores,minimal_repairs=p2['royal_minimal_repairs'])
 # P3 Correct prior overly broad claim: with Sun on ecliptic, a longitude lower bound below 90 also bounds actual sky separation.
 mg=load('multi_graha_inverse_results.json')['comparator'];b=F(mg['minimum_mars_sun'])
 check(b==F(170,3),'P3 prior battle lower bound preserved')
 tested=0
 for delta in [float(b)+.001,60,89,90,91,120,180]:
  for beta in [-89,-65,-5,0,5,65,89]:
   g=angle(ray(0,0),ray(delta,beta));check_local=g>float(b)-1e-10
   if not check_local:raise AssertionError('P3 spherical lower bound violated')
   tested+=1
 check(tested==49,'P3 49 spherical geometry checks')
 p3=dict(sun_mars_short_longitude_lower=str(b),sun_mars_sky_lower=str(b),upper='180',fixtures=tested,physical_angle=None,correction='Conditional solar latitude zero implies cosγ=cosβ cosΔ; if |Δ|<90, γ≥|Δ|; if |Δ|≥90, γ≥90. Thus >56°40′ also bounds spherical angle, independent of Mars β.')
 log('P3','CORRECTED_GEOMETRIC_BOUND',**p3)
 # P4 exact rank audit of metric fixed-star equations after qualitative-only admission.
 p4=dict(actual_metric_pole_rows=0,rank=rank([]),unknown_pole_components=3,unit_sphere_freedom=2,synthetic_track_rank=rank([(1,0,0),(0,1,0)]),limitation='Three measured directions yield two independent differences; their normal gives pole axis up to sign. No numeric direction in admitted source.')
 check(p4['rank']==0 and p4['synthetic_track_rank']==2,'P4 source vs fixture rank')
 log('P4','UNDERDETERMINED',**p4)
 # P5 exhibit continuum in simplified frame: exact relative ecliptic constraints unchanged when p varies. Not a complete native horizon model.
 e=(0,0,1);s=ray(10,0);mo=ray(112,3)
 p5={'actual_obliquity':None,'fixtures':[],'proof':'With ecliptic directions fixed, P=(sin ε,0,cos ε) yields any acute tilt, without changing planet/star relative directions. This only proves tilt-unidentifiability of the admitted non-horizon angular subset; not a full historical sky.'}
 g=angle(s,mo)
 for eps in (1,15,30,60,89):
  p=ray(0,90-eps);a=angle(e,p)
  check(abs(a-eps)<1e-10 and abs(angle(s,mo)-g)<1e-10,'P5 free obliquity fixture '+str(eps))
  p5['fixtures'].append(dict(test_epsilon=eps,recovered_tilt=a,unchanged_sun_moon_angle=g))
 log('P5','UNDERDETERMINED',fixtures=len(p5['fixtures']))
 # P6 per chart row audit, no values added. Source references resolve as atomic IDs or known composite mapping.
 chart_delta=[dict(witness=r['witness'],person=r['person'],record_refs=r['refs'],delta='none',numeric_coordinates=None) for r in birth]
 check(sha(P/'individual_birth_register.tsv')==hashes['individual_birth_register.tsv'],'P6 baseline byte integrity')
 p6=dict(records=len(chart_delta),changed=0,rows=chart_delta)
 log('P6','PRESERVED',records=len(chart_delta),changed=0)
 check(area(rect(0,1,0,1))==1 and area(clip(rect(0,1,0,1),1,0,F(1,2)))==F(1,2),'Polygon clipping exact area')
 check(not periodic(rect(0,1,0,1),1,0,1,2),'Boundary-only boxes rejected')
 check(rank([(1,2,3),(2,4,6)])==1,'Rank dependent rows')
 check(all(sha(P/n)==v for n,v in hashes.items()),'All baseline input hashes unchanged')
 stages=[dict(id='P0',status='conditional bounds; physical grid unknown',result='Relative-zero interval only; no native origin'),dict(id='P1',status='conditional discrimination',result='Unique five-member comparator for explicit Meṣa + bright Navamī; no native identity'),dict(id='P2',status='conditional bounds / model rejected',result='Three minimal royal conflict cores; no lunar latitude'),dict(id='P3',status='conditional bound strengthened',result='Sun–Mars spherical angle >56°40′ under same hypotheses'),dict(id='P4',status='underdetermined',result='No admitted metric pole rows'),dict(id='P5',status='underdetermined',result='Tilt unconstrained by relative angular subset'),dict(id='P6',status='preserved, not solved',result='50 natal rows unchanged')]
 out=dict(stages=stages,P0=p0,P1=p1,P2=p2,P3=p3,P4=p4,P5=p5,P6=p6,checks=checks,baseline_hashes=hashes,sources=[facts[r] for r in refs],errors=0,scope='Exact rational diagnostic constraints and synthetic geometry only; positive-area cells; no native model assumption, dates or changed constants.')
 (P/'p0_p6_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 log('RUN','COMPLETE',checks=len(checks),errors=0,expected_conflict_cores=len(cores))
 print('P0–P6',len(checks),'checks; cores',cores,'repairs',p2['royal_minimal_repairs'],'membership counts',{k:v['count'] for k,v in p1.items()})
if __name__=='__main__':
 try:
  if FIXTURE:raise RuntimeError("Injected failure fixture; not production research")
  main()
 except Exception:
  logger.exception('UNEXPECTED_ERROR',extra=dict(stage='RUN',detail={'traceback':traceback.format_exc()}));raise
