"""v1.34 exact inverse constraint audit; no new physical constants, epochs or fitted values.
Existing comparator only: equal 27/12/30 sectors. Bounds are open limiting envelopes.
Angles in degrees, not measured coordinates; offsets diagnostic, never applied to charts.
"""
from fractions import Fraction as F
from pathlib import Path
import csv,json,math,hashlib
from collections import Counter
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/n).read_text())
def frac(x):return str(F(x))
def band(a,b):return [frac(a),frac(b)]
def cyclic(a,b):
 assert a<b and b-a<360
 a,b=F(a),F(b)
 while a<0:a+=360;b+=360
 while a>=360:a-=360;b-=360
 return [band(a,b)] if b<=360 else [band(a,360),band(0,b-360)]
def intersect(a,b):
 out=[]
 for x,y in a:
  for u,v in b:
   l=max(F(x),F(u));h=min(F(y),F(v))
   if l<h:out.append(band(l,h))
 return out
facts=list(csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t'))
births=list(csv.DictReader((P/'individual_birth_register.tsv').open(),delimiter='\t'))
refs={r['fact_id']:r for r in facts}
# Geometry: invert gap equation for width w at explicit endpoints.
r=load('native_geometry_results.json')['ring'];R=r['centerline_candidate'];g=r['stated_interval'];delta=R-g
wrows=[]
for site,m in [('centre',0),('base edge',8000),('summit edge',16000)]:
 for e,s in [('inner edge',-1),('centreline',0),('outer edge',1)]:
  w=None if s==0 else 2*(m-delta)*s
  wrows.append(dict(meru=site,ring=e,width=w,possible=w is not None and w>0 or s==0 and m==delta,match_2000=w==2000))
assert sum(v['match_2000'] for v in wrows)==1
assert sorted(v['width'] for v in wrows if v['possible'])==[2000,14000,18000]
# Reverse radial progression, where all terms are scalar multiples of the initial width B.
multipliers=[F(1,2),1,2,2,4,4,8,8,16,16,32,32,32]
coefficient=sum(multipliers); implied=F(g+8000+1000,1)/coefficient
assert implied==100000 and coefficient==F(315,2)
# Clock: assuming centreline circular path in one local civil day, 30 ghaṭīs night < day.
T=2*math.pi*R/4404
# Solar signs and stellar zero diagnostic, define d added to longitude in stellar index.
# Natal Punarvasu envelope [80, 280/3], tithi 9 bright [96,108].
moon=(F(80),F(280,3));t9=(96,108);s0=(moon[0]-t9[1],moon[1]-t9[0])
# d intersects sign [0,30): d > 0 - s0[1], d < 30 - s0[0].
d_birth=cyclic(-s0[1],30-s0[0])
assert d_birth==[['8/3','58']]
# Royal Moon explicitly in Karka; avoid dependence on a stellar grid for sum proof.
m_sign=(90,120);t10=(108,120);yoga=(F(1000,3),F(1040,3))
sum_from_sign=(2*m_sign[0]-t10[1],2*m_sign[1]-t10[0])
solar_from_sign=cyclic(m_sign[0]-t10[1],m_sign[1]-t10[0])
yoga_from_sign=cyclic(*sum_from_sign)
assert not intersect(yoga_from_sign,[band(*yoga)])
# offset of yoga origin relative to coordinate sum, not an adopted parameter.
yoga_offset=cyclic(yoga[0]-sum_from_sign[1],yoga[1]-sum_from_sign[0])
# Optional stellar/sign relative zero: Puṣya vs Karka.
pushya=(F(280,3),F(320,3));d_royal=cyclic(m_sign[0]-pushya[1],m_sign[1]-pushya[0])
d_joint=intersect(d_birth,d_royal)
assert d_joint==[['8/3','80/3']]
# If yoga origin is sign zero, d must also satisfy yoga sum from stellar coordinates + 2d.
q0=(2*pushya[0]-t10[1],2*pushya[1]-t10[0])
d_yoga=[]
for k in [-1,0,1]:
 a=(yoga[0]-q0[1]+360*k)/2;b=(yoga[1]-q0[0]+360*k)/2
 if b>0 and a<360:d_yoga.append(band(max(0,a),min(360,b)))
assert not intersect(d_yoga,d_royal)
# Vālmīki received: if both lights on ascending ecliptic at exact rise and lunar birth star,
# Moon lies in Cancer and Punarvasu intersection; no literal exact rise is asserted.
m_val=(max(moon[0],F(90)),min(moon[1],F(120)))
v_bright=cyclic(m_val[0]-108,m_val[1]-96);v_dark=cyclic(m_val[0]-288,m_val[1]-276)
assert v_bright==[['342','1072/3']] and v_dark==[['162','532/3']]
# Independent records traced, not repackaged as new observations.
keys=['R03','R04','R05','D02','A01','A15','A16','M01','M02','G44','G45','G46','RG03','RG02','NG38','NG51','NG52','QM22','QM93','QM07','NG23','NG26','NG27']
result=dict(scope='All 519 reviewed observations and 50 natal rows indexed; numerical inversions of selected constraint-bearing records; no claim of full semantic review of all 63,704 units.',counts=dict(facts=len(facts),births=len(births),facts_by_witness=dict(Counter(x['witness'] for x in facts)),births_by_witness=dict(Counter(x['witness'] for x in births))),hashes={n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ['event_facts.tsv','individual_birth_register.tsv']},evidence={k:refs[k] for k in keys},geometry=dict(R=R,gap=g,width_hypotheses=wrows,coefficient=frac(coefficient),implied_initial_width=frac(implied),T=T,clock_bound=T/30,angular_rate_if_circle=360/T),calendar=dict(natal_offset=d_birth,royal_moon_sign_offset=d_royal,joint_offset=d_joint,royal_solar_from_sign=solar_from_sign,royal_sum_from_sign=yoga_from_sign,aindra=[band(*yoga)],yoga_zero_offset=yoga_offset,shared_yoga_offset=d_yoga,shared_yoga_and_royal_moon=intersect(d_yoga,d_royal),karana='Bava cannot occur within bright Daśamī under unchanged conventional sequence; shifts preserve elongation'),valmiki=dict(moon=band(*m_val),bright=v_bright,dark=v_dark),layer=dict(rays='p_i = rho_i u_i; independently positive rho_i preserve direction and all angular constraints',required=['Two calibrated nonparallel plane normals, or calibrated pole and solar extremum','Measured parallax or distance ratio for each independent body','A verified angular displacement with native elapsed time','Source-local time or phase bridge between distinct events']),charts=[
 ['Vālmīki CE','Native segment rate only; winter qualitative tilt; no received birth grid imported'],
 ['Vālmīki received','Conditional tighter lunar/solar envelope if exact common rising ecliptic point; five unnamed'],
 ['Adhyātma','Diagnostic natal grid-offset interval only; no independent zero calibration'],
 ['Ānanda Sāra','Caitra Navamī no named birth star; Hanumān alternatives separate'],
 ['Ānanda Manohara 9','Diagnostic natal grid-offset interval, independently; not adopted'],
 ['Ānanda Manohara 12','No Meṣa Sun asserted here; no offset by birth alone'],
 ['Ānanda royal routine','Moon Karka and Daśamī reject Aindra shared-zero comparator even without Puṣya'],
 ['Ānanda Rājya','Three positive ring widths from inverse endpoints; one matches generic 2,000; conditional native speed']])
(P/'reverse_engineering_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['geometry','calendar','valmiki']},ensure_ascii=False,indent=2))
