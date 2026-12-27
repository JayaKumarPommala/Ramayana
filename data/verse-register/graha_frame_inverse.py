"""Exact sign-domain projection + synthetic horizon identifiability; Sanskrit register only."""
import csv, json, hashlib, math, itertools, sys, traceback
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent
fixture='--failure-fixture' in sys.argv
logpath=Path(sys.argv[sys.argv.index('--failure-fixture')+1]) if fixture else P/'graha_frame_inverse.log.jsonl'
logpath.write_text('')
checks=[]
def log(stage,event,level='INFO',**detail):
 with logpath.open('a') as f:f.write(json.dumps(dict(level=level,stage=stage,event=event,detail=detail),ensure_ascii=False)+'\n')
def check(ok,msg):
 if not ok:raise AssertionError(msg)
 checks.append(msg);log('TEST','PASS',name=msg)
def load(n):return json.loads((P/n).read_text())
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
def rect(a,b,c,d):return [(F(a),F(c)),(F(b),F(c)),(F(b),F(d)),(F(a),F(d))]
def area(p):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2 if len(p)>2 else F(0)
def clip(poly,a,b,c):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  x=a*p[0]+b*p[1]-c;y=a*q[0]+b*q[1]-c
  if x<=0:out.append(p)
  if x*y<0:
   t=x/(x-y);out.append(tuple(p[i]+t*(q[i]-p[i]) for i in (0,1)))
 return out
def strips(p,a,b,windows):
 return [q for l,h in windows for k in range(-2,4) if area(q:=clip(clip(p,a,b,F(h)+360*k),-a,-b,-F(l)-360*k))>0]
def union(arcs):
 out=[]
 for l,h in sorted(arcs):
  if h<=l:continue
  if out and l<=out[-1][1]:out[-1]=(out[-1][0],max(h,out[-1][1]))
  else:out.append((l,h))
 return out
def wrap(l,h):return [(max(F(0),l-360*k),min(F(360),h-360*k)) for k in range(-3,4) if max(F(0),l-360*k)<min(F(360),h-360*k)]
def inter(a,b):return union([(max(l,x),min(h,y)) for l,h in a for x,y in b])
def encoded(a):return [[str(l),str(h)] for l,h in union(a)]
names=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']
dignity=dict(zip(names,[0,30,270,150,90,330,180]))
def domain(body,subset,exclusive):
 l=F(dignity[body]);h=l+30
 if body in subset:return [(l,h)]
 return union([(F(0),l),(h,F(360))]) if exclusive else [(F(0),F(360))]
def project(sol,phase,moon,exclusive):
 result=[]
 for sub in itertools.combinations(names,5):
  ps=[rect(*sol,*phase)]
  for body,a,b in [('Sun',1,0),('Moon',1,1)]:
   ps=[q for p in ps for q in strips(p,a,b,domain(body,sub,exclusive))]
  if moon:ps=[q for p in ps for q in strips(p,1,1,[moon])]
  for body in ['Mercury','Venus']:
   # Explicit inner orbit -> shortest elongation <90; a permitted interval must overlap its solar hemisphere.
   windows=[(l-90,h+90) for l,h in domain(body,sub,exclusive)]
   ps=[q for p in ps for q in strips(p,1,0,windows)]
  if not ps:continue
  projection={b:[] for b in names}
  for p in ps:
   sx=[x for x,y in p];my=[x+y for x,y in p]
   projection['Sun']+=wrap(min(sx),max(sx));projection['Moon']+=wrap(min(my),max(my))
   for b in names[2:]:
    d=domain(b,sub,exclusive)
    projection[b]+=inter(d,wrap(min(sx)-90,max(sx)+90)) if b in ['Mercury','Venus'] else d
  result.append(dict(members=list(sub),domains={b:encoded(v) for b,v in projection.items()},cells=len(ps)))
 return result
def combined(rows):return {b:encoded([(F(l),F(h)) for r in rows for l,h in r['domains'][b]]) for b in names}
def rad(x):return math.radians(x)
def ray(l,b=0):l,b=rad(l),rad(b);return math.cos(b)*math.cos(l), math.cos(b)*math.sin(l),math.sin(b)
def rx(v,e):x,y,z=v;c,s=math.cos(rad(e)),math.sin(rad(e));return x,y*c-z*s,y*s+z*c
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def vec(l,b=0):return ray(l,b)
def asc_fixture(e,solar=5,lagna=107,noon=True):
 sun=rx(ray(solar),e); rising=rx(ray(lagna),e)
 alpha=math.atan2(sun[1],sun[0]); ar=math.atan2(rising[1],rising[0]); dec=math.asin(rising[2])
 if noon:
  theta=alpha;phi=math.atan(-math.cos(dec)*math.cos(theta-ar)/math.sin(dec))
 else:
  theta=ar-math.pi/2;phi=0
 zen=(math.cos(phi)*math.cos(theta),math.cos(phi)*math.sin(theta),math.sin(phi))
 dz=(-math.cos(phi)*math.sin(theta),math.cos(phi)*math.cos(theta),0)
 h=dot(zen,rising);dr=dot(dz,rising)
 check(abs(h)<1e-12 and dr>0,'Horizon fixture epsilon='+str(e)+' noon='+str(noon))
 return dict(epsilon=e,site_latitude=math.degrees(phi),sun_longitude=solar,lagna_longitude=lagna,moon_longitude=lagna,jupiter_longitude=lagna,solar_hour_angle=0 if noon else math.degrees(theta-alpha),horizon_residual=h,rising_derivative=dr,stellar_offset=20,stellar_moon=lagna-20)
def main():
 inputs=['event_facts.tsv','individual_birth_register.tsv','p0_p6_inverse_results.json','stellar_horizon_inverse_results.json']
 hashes={n:sha(n) for n in inputs};log('RUN','START',inputs=hashes)
 facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
 refs=['R03','R04','R05','G35','G36','A01','G55','G56','G57','A15','A16','G44','G45','G22','G23','G24','G49','G50','G51','G03','G04']
 check(all(r in facts for r in refs),'Source references present')
 bright=(96,108);dark=(276,288);whole=(0,360)
 specs=[('adh_bright_mesha','Adhyātma Rāma', (0,30),bright,None,['G35','G36']),('an_manohara9_bright_mesha','Ānanda Manohara 9 (bright conditional)',(0,30),bright,None,['G55']),('received_bright_free_offset','Vālmīki received bright, free offset',whole,bright,None,['R03']),('received_dark_free_offset','Vālmīki received dark, free offset',whole,dark,None,['R03']),('manohara12_bright_free_offset','Ānanda Manohara 12 bright, free offset',whole,bright,None,['G56','G57']),('received_bright_shared_grid','Vālmīki received bright, extra Moon-Karka shared grid',whole,bright,(90,F(280,3)),['R03']),('received_dark_shared_grid','Vālmīki received dark, extra Moon-Karka shared grid',whole,dark,(90,F(280,3)),['R03'])]
 prior=load('p0_p6_inverse_results.json')['P1'];cases=[]
 for key,title,s,t,m,source in specs:
  loose=project(s,t,m,False);exact=project(s,t,m,True)
  check([r['members'] for r in loose]==prior[key]['sets'],key+' prior subset parity')
  check(set(tuple(r['members']) for r in exact)<=set(tuple(r['members']) for r in loose),key+' exact-five subset monotonicity')
  for r in exact:
   check(all(r['domains'][b] for b in names),key+' nonempty graha envelopes '+','.join(r['members']))
  cases.append(dict(id=key,title=title,refs=source,loose=loose,exclusive=exact,union=combined(exact) if exact else {},historical_coordinates=None))
  log('GRAHA','PROJECTED' if exact else 'EXPECTED_REJECTION',case=key,at_least_five=len(loose),exact_five=len(exact))
 a=cases[0]['union'];check(a['Mercury']==[['0','120'],['270','360']],'Mercury envelope unique comparator');check(a['Moon']==[['96','138']],'Moon envelope unique comparator')
 check(cases[0]['union']==cases[1]['union'],'Identical conditional inputs, independently evaluated')
 # Invariant memberships across all surviving cases, not an authenticated list.
 def must(rows):return sorted(set.intersection(*(set(r['members']) for r in rows))) if rows else []
 invariants={r['id']:must(r['exclusive']) for r in cases}
 inv_received=sorted(set(invariants['received_bright_free_offset'])&set(invariants['received_dark_free_offset']))
 check(inv_received==['Jupiter','Mars','Saturn'],'Received common memberships across both fortnight branches')
 check(invariants['manohara12_bright_free_offset']==['Jupiter','Mars','Saturn','Venus'],'Manohara 12 common memberships')
 # Sāra has no identified planet/star; no comparator membership assumed.
 # Independent battle source-local angular results; no transfer to natal charts.
 battle=[dict(witness=w,refs=r,mercury=['40','160/3'],mars=['200','640/3'],sun=[['0','430/3'],['310','360']],sun_mars_spherical_lower='170/3',actual_latitudes=None) for w,r in [('Vālmīki CE',['G22','G23','G24']),('Vālmīki received',['G49','G50','G51'])]]
 # Spherical bounds follow from cos gamma = cos beta cos delta, not assuming beta=0 for planets.
 pairs=[dict(body='Moon',longitude='96–108° directed',sky='90° < γ ≤ 108°'),dict(body='Mercury',longitude='shortest <90°',sky='γ <90°'),dict(body='Venus',longitude='shortest <60°',sky='γ <90° (interior premise)'),dict(body='Mars',longitude='60° < Δ <120°',sky='γ >60°'),dict(body='Jupiter',longitude='60° < Δ <120°',sky='γ >60°'),dict(body='Saturn',longitude='150° < Δ ≤180°',sky='γ >90° (nonpolar)')]
 # For nonpolar bodies in the obtuse hemisphere, latitudes can make angle arbitrarily close to 90°.
 for s in (0.001,15,29.999):
  for b in (-89.9,-30,0,30,89.9):
   for x,lo,hi in [('Mars',270,300),('Jupiter',90,120),('Saturn',180,210),('Moon',s+96,s+108)]:
    for l in (lo+.001,(lo+hi)/2,hi-.001):
     g=math.degrees(math.acos(max(-1,min(1,dot(ray(s),ray(l,b))))))
     assert g>(90 if x in ('Moon','Saturn') else 60)
     if x=='Moon':assert g<=108
 log('GEOMETRY','PASS',fixtures=180)
 # Independently test horizon non-identifiability. Manohara 9+12 comparison explicitly conditional only.
 tilts=[1,15,30,60,89]
 frame=[]
 for label,noon in [('Vālmīki received co-rising (conditional comparator)',False),('Adhyātma Karka lagna (provisional)',False),('Ānanda Manohara 9 + 12 internal reconciliation (conditional noon and co-rise)',True)]:
  f=[asc_fixture(e,noon=noon) for e in tilts]
  check(all(96<=r['moon_longitude']-r['sun_longitude']<108 and 80<=r['stellar_moon']<280/3 for r in f),label+' phase and stellar sector fixtures')
  frame.append(dict(witness=label,fixtures=f,identified_epsilon=None,rank=0,limitation='Synthetic free site/phase; not a recovered historical location, stellar offset, or tilt.'))
  log('FRAME','UNDERDETERMINED',witness=label,fixtures=len(f))
 births=list(csv.DictReader((P/'individual_birth_register.tsv').open(),delimiter='\t'))
 check(len(births)==50 and hashes=={n:sha(n) for n in inputs},'Baseline 50 natal records and source hashes preserved')
 out=dict(scope='Existing Sanskrit source-local records, conditional seven-body sign table, equal sectors, interior orbits and no numerical orbit ratios. All interval endpoints are limiting envelopes, not exact actual positions or full joint solutions.',cases=cases,invariants=invariants,received_both_fortnights=inv_received,pairs=pairs,battle=battle,frame=frame,unconstrained=['Vālmīki CE main natal','Ānanda Sāra natal','Rāhu','Ketu','All physical graha latitudes','All physical obliquities'],sources=[facts[x] for x in refs],checks=checks,baseline_hashes=hashes,birth_rows=len(births),changed=0,errors=0)
 (P/'graha_frame_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 log('RUN','COMPLETE',checks=len(checks),errors=0,expected_rejections=sum(not r['exclusive'] for r in cases))
 print(len(checks),'checks;',[(r['id'],len(r['exclusive'])) for r in cases])
if __name__=='__main__':
 try:
  if fixture:raise RuntimeError('Injected failure fixture only')
  main()
 except Exception:
  log('RUN','UNEXPECTED_ERROR','ERROR',traceback=traceback.format_exc());raise
