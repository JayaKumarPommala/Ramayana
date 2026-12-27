"""Source-specific horizon geometry; no adopted astronomical constants or epoch."""
from pathlib import Path
import json,gzip,re,math as m
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
rx=re.compile(r'sahoday|samoday|prodyamān|prodyamāṇ|udayamān|udaye guru|gurugaur|सहोदय|समोदय|प्रोद्यमान|उदयमान|उदये गुरु|गुरुगौर|vikṣep|विक्षेप|udayāsu|उदयासु|krāntijy|क्रान्तिज्य',re.I)
hits=[];units=0
for s in json.loads((D/'sources.json').read_text()):
 a=json.load(gzip.open(D/s['file']));units+=len(a)
 for j,(ch,r,t) in enumerate(a):
  if rx.search(t):
   status='non-astronomical lexical hit'
   if s['id']=='val_rec' and r=='1.18.10':status='natal rising participle; read with previous verse'
   elif s['id']=='pr-manohara' and r=='118.97':status='natal rising expression; e-text uncertain compound, printed reading separately collated'
   hits.append(dict(collection=s['id'],ref=r,sanskrit=t,context=[x[1:] for x in a[max(0,j-1):j+2] if x[0]==ch],adjudication=status))
assert units==63704 and len(hits)==15
sin=lambda x:m.sin(m.radians(x))
cos=lambda x:m.cos(m.radians(x))
tan=lambda x:m.tan(m.radians(x))
atan=lambda x:m.degrees(m.atan(x))
def beta(i,d):return atan(tan(i)*sin(d))
def vec(l,b):return (cos(b)*cos(l),cos(b)*sin(l),sin(b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
# Test fixture only, no inference about actual latitude or obliquity.
L=95;i=10;eps=5;M=112
n=(sin(i)*sin(L),-sin(i)*cos(L),cos(i))
p=(0,sin(eps),cos(eps))
b=beta(i,M-L)
uJ,uM=vec(L,0),vec(M,b)
h=[dot(n,u) for u in (uJ,uM)]
v=[dot(cross(p,n),u) for u in (uJ,uM)]
assert max(map(abs,h))<1e-14 and min(v)>0 and 96<=M-10<108
# arbitrary illustrative values, not inputs to real chart.
rows=[dict(plane_tilt=i,required_abs_beta_at_11=beta(i,11),required_abs_beta_at_23_limit=beta(i,23)) for i in (5,10,15,30,45,60)]
bounds=[dict(hypothetical_B=B,delta=d,maximum_plane_tilt=atan(tan(B)/sin(d)),minimum_abs_phi_plus_eps=90-atan(tan(B)/sin(d))) for B in (1,3,5) for d in (11,23)]
out=dict(units=units,hits=hits,formula='a cos(beta) sin(lambda-L)+b sin(beta)=0',common_horizon='tan(beta)=k sin(lambda-L), k=-a/b',tables=rows,bounds=bounds,synthetic=dict(sun=10,jupiter=L,moon=M,moon_beta=b,tilt=i,epsilon_fixture=eps,latitude_fixture=m.degrees(m.asin(dot(p,n))),horizon_residuals=h,rising_derivatives_per_radian=v,tithi=(M-10)//12+1),scope='Hypothetical exact-point comparator from §50, not an adopted astronomical model. No actual latitude, obliquity, longitude or latitude inferred. Geometric center, no refraction/parallax; fixed directions for instantaneous diurnal derivative.')
(P/'corising_geometry_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('units',units,'hits',len(hits),'synthetic',out['synthetic'],'bounds',bounds[-2:])
