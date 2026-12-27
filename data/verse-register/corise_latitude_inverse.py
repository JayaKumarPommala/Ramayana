"""Exact correlated natal cell and constructive spherical non-identifiability.
Source-local Sanskrit register only; no physical constants, epochs or site latitude adopted.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import math as m,json,sys,hashlib
P=Path(__file__).resolve().parent
R=F(67,62);A=1-1/R;O=F(744,61)
B=(F(80),F(280,3));C=(F(280,3),F(320,3))
def ser(p):return [str(x) for x in p]
def span(p):return min(p),max(p)
def det(t):
 a,b,c=t
 return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
def vertices3(ineq):
 pts=set()
 for rows in combinations(ineq,3):
  mat=[x[:3] for x in rows];rhs=[x[3] for x in rows];D=det(mat)
  if not D:continue
  pt=tuple(det([tuple(rhs[i] if j==k else mat[i][j] for j in range(3)) for i in range(3)])/D for k in range(3))
  if all(sum(a*x for a,x in zip(row[:3],pt))<=row[3] for row in ineq):pts.add(pt)
 if len(pts)<4:return []
 mid=tuple(sum(p[i] for p in pts)/len(pts) for i in range(3))
 return sorted(pts) if all(sum(a*x for a,x in zip(row[:3],mid))<row[3] for row in ineq) else []
def cell(base,k,t=None):
 db=F(360,31) if k==298 else F(0)
 def bound(co,l,h):return [(*co,F(h)),(*[-x for x in co],-F(l))]
 con=bound((F(1),F(0),F(0)),*base)+bound((F(0),F(1),F(0)),*B)+bound((F(0),F(0),F(1)),0,360)
 con+=bound((-F(1),F(1),F(0)),R*(96-180),R*(108-180))
 con+=bound((1/R,A,F(1)),240,270)
 con+=bound((F(0),F(1),F(1)),156,198)
 con+=bound((1/R,F(0),F(1)),270-db/R-A*C[1],300-db/R-A*C[0])
 if t is not None:
  # Shared M_c witness: min M_c=Clo, other lower from sunrise sign 90.
  # Upper exact contact F_b+db-R*(90+O*t).
  # Both lower bounds must be below this upper bound. Do not intersect unrelated marginals.
  con += [(-F(1),F(0),F(0),-(C[0]+R*(90+O*t)-db)),(-F(1),F(0),-F(1),-(270-db+(R-1)*(90+O*t)))]
 pts=vertices3(con)
 if not pts:return None
 msign=span([y+d for f,y,d in pts]);d=span([d for f,y,d in pts]);moon=span([y for f,y,d in pts]);sun=span([f/R+A*y-180+d for f,y,d in pts])
 delta=(msign[0]-120,msign[1]-90)
 assert 0<delta[0]<delta[1]<180
 c=min(m.sin(m.radians(float(x))) for x in delta)
 # if both rising at same instant while J and zodiac Cancer lagna share sign band, tan beta_M >= c*tan i, tan beta_J <= .5*tan i
 mid=tuple(sum(p[i] for p in pts)/len(pts) for i in range(3))
 return dict(k=k,t=str(t) if t is not None else None,offset=ser(d),stellar_moon=ser(moon),moon_sign=ser(msign),sun_sign=ser(sun),delta_from_lagna=ser(delta),sin_min=c,tan_ratio_lower=2*c,vertices=len(pts),sample=[str(x) for x in mid])
def sin(x):return m.sin(m.radians(x))
def cos(x):return m.cos(m.radians(x))
def tan(x):return m.tan(m.radians(x))
def atan(x):return m.degrees(m.atan(x))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def vec(l,b):return(cos(b)*cos(l),cos(b)*sin(l),sin(b))
def fixture(r,i,eps):
 f,M,d=map(F,r['sample']);l=115.;m0=float(M+d);delta=m0-l
 assert 0<delta<90
 beta=atan(tan(i)*sin(delta));n=(sin(i)*sin(l),-sin(i)*cos(l),cos(i))
 p=(-sin(eps)*sin(l),sin(eps)*cos(l),cos(eps))
 uJ,uM=vec(l,0),vec(m0,beta)
 h=[dot(n,u) for u in (uJ,uM)];v=[dot(cross(p,n),u) for u in (uJ,uM)]
 assert max(map(abs,h))<1e-12 and min(v)>0
 # Also construct the coronation sunrise at the same illustrative site and pole.
 db=F(360,31) if r['k']==298 else F(0)
 lo=max(C[0],(270-(f+db)/R-d)/A);hi=min(C[1],(300-(f+db)/R-d)/A)
 if r['t'] is not None:hi=min(hi,f+db-R*(90+O*F(r['t'])))
 assert lo<hi
 mc=(lo+hi)/2;sc=float(A*mc+(f+db)/R-180+d);assert 90<sc<120
 uS=vec(sc,0);ps=dot(p,uS);vper=tuple(x-ps*y for x,y in zip(p,uS));norm=m.sqrt(dot(vper,vper));pu=tuple(x/norm for x in vper)
 a=dot(p,n)/norm;assert abs(a)<1
 w=cross(uS,pu)
 nc=tuple(a*x+m.sqrt(1-a*a)*y for x,y in zip(pu,w))
 if dot(cross(p,nc),uS)<0:nc=tuple(a*x-m.sqrt(1-a*a)*y for x,y in zip(pu,w))
 assert abs(dot(nc,uS))<1e-12 and abs(dot(p,nc)-dot(p,n))<1e-12 and dot(cross(p,nc),uS)>0
 return dict(coronation_sun_sign=sc,coronation_moon_stellar=float(mc),coronation_sunrise_residual=dot(nc,uS),coronation_rising_derivative=dot(cross(p,nc),uS),epsilon=eps,latitude=m.degrees(m.asin(max(-1,min(1,dot(p,n))))),horizon_tilt=i,lagna=l,jupiter_longitude=l,moon_longitude=m0,moon_beta=beta,jupiter_beta=0,residuals=h,rising=v)
def main():
 if '--fail-test' in sys.argv:raise RuntimeError('intentional fixture')
 prior=json.load(open(P/'natal_backtrack_results.json'));motion=json.load(open(P/'planet_motion_bridge_results.json'))
 base=tuple(map(F,prior['birth_base_full']));out=[]
 for k in (298,310):
  for t in (None,F(0),F(1,4),F(1,2),F(1)):
   r=cell(base,k,t)
   if r is None:out.append(dict(k=k,t=str(t),compatible=False));continue
   r['compatible']=True
   r['tilt_tests']=[dict(tilt=i,min_abs_moon_beta=atan(tan(i)*r['sin_min']),max_abs_jupiter_beta=atan(tan(i)/2)) for i in (1,5,10,15,30,45)]
   r['latitude_caps']=[dict(cap=b,max_tilt=atan(tan(b)/r['sin_min']),min_abs_phi_plus_epsilon=90-atan(tan(b)/r['sin_min'])) for b in (1,3,5,10)]
   r['synthetic_fixtures']=[fixture(r,10,e) for e in (0,5,15,30,45,60,89.9)]
   out.append(r)
 for k in (298,310):
  r=next(x for x in out if x['k']==k and x['t'] is None)
  assert r['moon_sign']==next(x for x in motion['families'] if x['k_birth']==k)['corise']['moon_sign']
 r=next(x for x in out if x['k']==298 and x['t']=='1/4')
 assert r['compatible'] and F(r['stellar_moon'][0])>90
 assert all(not x['compatible'] for x in out if x['k']==310 and x['t'] is not None)
 # As tilt tends to zero, required beta tends to zero; no positive absolute beta lower bound.
 src=[{'witness':'VAL_REC','ref':'1.18.9–10','sanskrit':'नक्षत्रेऽदितिदैवत्ये स्वोच्चसंस्थेषु पञ्चसु। ग्रहेषु कर्कटे लग्ने वाक्पताविन्दुना सह । प्रोद्यमाने जगन्नाथं सर्वलोकनमस्कृतम्। कौसल्याऽजनयद्रामं सर्वलक्षणसंयुतम्','status':'rising relation, exact simultaneous horizon crossing extra premise'},
 {'witness':'AN_PR','ref':'118.97','sanskrit':'udaye gurugaurāṃgyoḥ svoccasthe grahapaṃcake | meṣe pūṣaṇi saṃprāpte lagne karkaṭakāhvaye','status':'uncertain OCR compound; no transfer of received co-rise cell'}]
 result=dict(version='1.54',formula='tan(beta)=tan(i) sin(lambda-L); |phi|+epsilon >= 90-i; n dot u=0; (P cross n) dot u>0',cases=out,sources=src,scope='Conditional sign/stellar comparator; no actual site, latitude cap, equinoctial registration or obliquity adopted.',blocked={'VAL_CE':'Constituted natal horoscope absent.','ADH':'No explicit Guru-Moon rising pair.','ANANDA':'Separate Manohara rising compound uncertain; no received-family transfer.'},actual_epsilon=None,actual_latitudes=None,changed=0,errors=0)
 (P/'corise_latitude_inverse_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 return result
try:r=main()
except Exception as e:
 l=dict(stage='run',level='ERROR',event='UNEXPECTED_EXCEPTION',detail=repr(e))
 if '--fail-test' in sys.argv:print(json.dumps(l))
 else:(P/'corise_latitude_inverse.log.jsonl').write_text(json.dumps(l)+'\n')
 raise
else:
 logs=[dict(stage='source',level='INFO',event='REUSED',detail='Received original rising clause and separate Manohara compound'),dict(stage='inverse',level='INFO',event='PASS',detail='Exact joint three-variable cell; shared coronation lunar coordinate; 298 contact sensitivity'),dict(stage='geometry',level='INFO',event='PASS',detail='Analytic free pole and site family; synthetic simultaneous rising fixtures validate residual and derivative'),dict(stage='gate',level='INFO',event='EXPECTED_UNRESOLVED',detail='No adopted latitude cap or equinoctial registration: no unique obliquity'),dict(stage='run',level='INFO',event='COMPLETE',detail='No actual natal field changed')]
 (P/'corise_latitude_inverse.log.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in logs))
