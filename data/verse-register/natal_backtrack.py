"""Joint birth/wedding/coronation inverse, exact fractions, original register only.
No birth epoch, planetary rates, or changed constants. Calendar scenarios conditional.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import combinations
import json,sys,csv,hashlib
P=Path(__file__).resolve().parent
R=F(67,62); N=F(603,610)*F(40,3)
B=(F(80),F(280,3)); W=(F(440,3),F(160)); C=(F(280,3),F(320,3)); FC=(F(520,3),F(200))
A=1-1/R
MONTHS=[('Caitra',(13,14)),('Vaisakha',(15,)),('Jyestha',(17,)),('Asadha',(19,20)),('Sravana',(21,)),('Bhadrapada',(24,25)),('Asvina',(0,)),('Karttika',(2,)),('Margasirsa',(4,)),('Pausa',(7,)),('Magha',(9,)),('Phalguna',(10,11))]
def ser(a):return [str(x) for x in a]
def inter(a,b):
 x,y=max(a[0],b[0]),min(a[1],b[1]);return (x,y) if x<y else None
def span(a):return min(a),max(a)
def shift(a,d):return (a[0]+d,a[1]+d)
def clip(poly,a,b,c):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  u=a*p[0]+b*p[1]-c;v=a*q[0]+b*q[1]-c
  if u<=0:out.append(p)
  if u*v<0:
   t=u/(u-v);out.append(tuple(x+t*(y-x) for x,y in zip(p,q)))
 return out
def poly(full,moon,phase,ref=180):
 # variables F and M: phase=H+(M-F)/r
 p=[(full[0],moon[0]),(full[1],moon[0]),(full[1],moon[1]),(full[0],moon[1])]
 p=clip(clip(p,-1,1,R*(phase[1]-ref)),1,-1,R*(ref-phase[0]))
 return p if len(p)>2 and sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))!=0 else []
def rays(p,ref=180):
 E=[ref+(m-f)/R for f,m in p]; M=[m for f,m in p]; S=[m-e for m,e in zip(M,E)]
 return dict(moon=ser(span(M)),sun_signed=ser(span(S)),phase=ser(span(E)),tithis=[i for i in range(1,31) if inter(span(E),(F(12*(i-1)),F(12*i)))])
def band(ids):return F(40*min(ids),3),F(40*(max(ids)+1),3)
def wraps(a):
 return [ser(q) for k in range(-3,4) if (q:=inter(shift(a,360*k),(F(0),F(360))))]
def schedule_pairs(years,idx):
 # birth slot 0 (Caitra), coronation 12*years (Caitra); wedding backwards from it
 end=12*years; w=end-(144+(-idx)%12)
 assert w>=0 and w%12==idx
 cnt=Counter()
 for a,b in combinations(range(60),2):
  if a//12==b//12:continue
  def n(x,y):return y-x+sum((x+i)%60 in (a,b) for i in range(y-x))
  cnt[(n(0,end),n(w,end))]+=1
 assert sum(cnt.values())==1440
 return cnt
def vertices3(ineq):
 # Exact intersection of 3 active planes; closure extrema only; require full-dimensional interior.
 def det(t):
  a,b,c=t
  return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
 pts=set()
 for rows in combinations(ineq,3):
  mat=[x[:3] for x in rows];rhs=[x[3] for x in rows];D=det(mat)
  if not D:continue
  pt=tuple(det([tuple(rhs[i] if j==k else mat[i][j] for j in range(3)) for i in range(3)])/D for k in range(3))
  if all(sum(a*x for a,x in zip(row[:3],pt))<=row[3] for row in ineq):pts.add(pt)
 if len(pts)<4:return []
 mid=tuple(sum(p[i] for p in pts)/len(pts) for i in range(3))
 return sorted(pts) if all(sum(a*x for a,x in zip(row[:3],mid))<row[3] for row in ineq) else []
def sunrise_joint(base,db,g):
 out=[]
 for branch in g['branches']:
  for sl,sh in branch['sign_domains']['Sun']:
   for ml,mh in branch['sign_domains']['Moon']:
    for j in (0,1):
     # variables F, M, d. solar birth signed = F/r + A*M - 180.
     # Sun sign window lift by zero (birth sun signed ~ -13..-2 plus d);
     # also consider negative lift for late solar signs near 360 with d near zero.
     for k in (-1,0):
      def bound(co,lo,hi):
       return [(*co,F(hi)),(*[-x for x in co],-F(lo))]
      cons=bound((F(1),F(0),F(0)),*base)+bound((F(0),F(1),F(0)),*B)+bound((F(0),F(0),F(1)),0,360)
      cons+=bound((-F(1),F(1),F(0)),R*(96-180),R*(108-180))
      cons+=bound((1/R,A,F(1)),F(sl)+360*k+180,F(sh)+360*k+180)
      cons+=bound((F(0),F(1),F(1)),F(ml)+360*j,F(mh)+360*j)
      # There exists M_cor in C whose Sun sign is 90..120 at exact geometric sunrise.
      cons+=bound((1/R,F(0),F(1)),270-db/R-A*C[1],300-db/R-A*C[0])
      pts=vertices3(cons)
      if pts:
       d=span([v[2] for v in pts]);sun=span([v[0]/R+A*v[1]-180+v[2] for v in pts])
       out.append(dict(members=branch['members'],offset=ser(d),sun_sign=ser(sun),birth_full=ser(span([v[0] for v in pts])),mars_stellar=wraps((270-d[1],300-d[0])),mercury_stellar=wraps((150-d[1],180-d[0])) if 'Mercury' in branch['members'] else None))
 return out
def main():
 if '--fail-test' in sys.argv:raise RuntimeError('intentional invalid fixture')
 prior=json.load(open(P/'marriage_exile_inverse_results.json'))
 base=tuple(F(x) for x in prior['received_birth_full'])
 rows=[]
 for age in (24,25):
  for idx,(month,stars) in enumerate(MONTHS):
   accepted=[]
   for (kb,kw),count in sorted(schedule_pairs(age,idx).items()):
    db=(360*R*kb+180)%360-180
    if not (f:=inter(base,shift(FC,-db))):continue
    dw=(360*R*kw)%360
    for winding in range(-1,3):
     # F_c=F_b+db; F_w=F_c-dw+360*winding
     q=db-dw+360*winding
     if not (fb:=inter(f,shift(band(stars),-q))):continue
     for name,H,lim in [('bright',180,(F(0),F(180))),('dark_amanta',180,(F(180),F(360))),('dark_purnimanta',540,(F(180),F(360)))]:
      for j in range(-1,3):
       wp=poly(shift(fb,q+360*j),W,lim,H)
       if not wp:continue
       f2=shift(span([x for x,y in wp]),-q-360*j)
       bp=poly(f2,B,(F(96),F(108)));cp=poly(shift(f2,db),C,(F(0),F(180)))
       if not bp or not cp:continue
       # common F_b projected; these constraints all nonempty for each interior F_b
       common=inter(span([x for x,y in bp]),shift(span([x for x,y in cp]),-db))
       if not common:continue
       bp=poly(common,B,(F(96),F(108)));cp=poly(shift(common,db),C,(F(0),F(180)));wp=poly(shift(common,q+360*j),W,lim,H)
       assert bp and cp and wp
       accepted.append(dict(k_birth=kb,k_wedding=kw,schedules=count,shift_birth=str(db),fortnight=name,wedding_full_winding=j,birth_full=ser(common),birth=rays(bp),wedding=rays(wp,H),coronation=rays(cp)))
   rows.append(dict(age_completed_hypothesis=age,month=month,branches=accepted))
 # Conditional adjacent birth passage: derive both earlier natal base and birth+coronation families
 # from exact shared full moon; no invented sibling timing. No full lunar circuit between them.
 brothers=[]
 for name,m in [('Rama',B),('Bharata',C),('Laksmana',(F(320,3),F(120))),('Satrughna',(F(320,3),F(120)))]:
  p=poly(base,m,(F(0),F(180)))
  if name=='Rama':p=poly(base,m,(F(96),F(108)))
  r=rays(p);r['name']=name
  r['days_from_rama']=ser((max(F(0),(m[0]-B[1])/N),(m[1]-B[0])/N)) if name!='Rama' else ['0','0']
  brothers.append(r)
 # Endpoint displacement rather than motion model: stellar envelopes from prior comparator.
 # Independent received battle association, NOT same-day with war tithi advice.
 prior_g=json.load(open(P/'all_layers_inverse_results.json'))
 g=next(x for x in prior_g['cases'] if x['id']=='received_bright_free_offset')
 targets={'Mercury':(F(40),F(160,3)),'Mars':(F(200),F(640,3))}
 delta=[]
 for b in g['branches']:
  motions={}
  for body,tar in targets.items():
   arcs=[]
   for lo,hi in b['stellar_envelopes'][body]:
    arcs+=wraps((tar[0]-F(hi),tar[1]-F(lo)))
   # merge modulo intervals; lifted endpoint difference may permit any number of turns
   u=[]
   for l,h in sorted((F(x),F(y)) for x,y in arcs):
    if u and l<=u[-1][1]:u[-1]=(u[-1][0],max(h,u[-1][1]))
    else:u.append((l,h))
   motions[body]=[ser(q) for q in u]
  delta.append(dict(members=b['members'],endpoint_displacements_mod360=motions))
 sunrise=[dict(k_birth=k,branches=sunrise_joint(base if k==310 else inter(base,shift(FC,-F(360,31))),F(0) if k==310 else F(360,31),g)) for k in (298,310)]
 assert all(len(x['branches'])==1 and 'Mercury' in x['branches'][0]['members'] for x in sunrise)
 for x in sunrise:
  b=x['branches'][0]; dl,dh=map(F,b['offset'])
  b['stellar_graha_domains']={name:wraps((F(l)-dh,F(h)-dl)) for name,l,h in [('Mars',270,300),('Mercury',150,180),('Jupiter',90,120),('Venus',330,360),('Saturn',180,210)]}
  b['stellar_graha_domains']['Moon']=[ser(B)]
  b['stellar_graha_domains']['Sun']=wraps(tuple(F(y) for y in brothers[0]['sun_signed']))
  b['battle_endpoint_delta_signed']={name:ser((tar[0]-F(b['stellar_graha_domains'][name][0][1]),tar[1]-F(b['stellar_graha_domains'][name][0][0]))) for name,tar in targets.items()}
 assert {r['month'] for r in rows if not r['branches']}=={'Sravana','Pausa'}
 assert brothers[1]['tithis']==[9,10] and brothers[2]['tithis']==[10,11]
 facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
 refs=['R03','R04','R05','ME10','ME12','ME13','ME14','ME15','ME16','ME17','G49','G50','G51','G22','G23','G24','G35','G36','G55','G56','CI15','CI16','CI20','CI23','CI24','CI28']
 assert len(rows)==24 and all(x['branches'] for x in rows if x['month']=='Caitra')
 result=dict(version='1.52',ratio=str(R),moon_rate=str(N),birth_base_full=ser(base),rows=rows,brothers=brothers,planet_endpoint_delta=delta,sunrise_joint=sunrise,refs=[facts[x] for x in refs],blocked={'VAL_CE':'Birth horoscope absent from CE main text; cannot transfer received birth.', 'ADH':'No quantified birth-to-later named planet/star bridge.', 'ANANDA':'Earlier Sāra march to birth conditional §59; no planetary rates or timed natal bridge; Manohara only internal conditional reconciliation.'},changed=0,errors=0)
 (P/'natal_backtrack_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 return result
try:r=main()
except Exception as e:
 l=dict(stage='run',level='ERROR',event='UNEXPECTED_EXCEPTION',detail=repr(e))
 if '--fail-test' in sys.argv:print(json.dumps(l))
 else:(P/'natal_backtrack.log.jsonl').write_text(json.dumps(l)+'\n')
 raise
else:
 logs=[dict(stage='source',level='INFO',event='REUSED',detail='26 reviewed source contexts; no invented observations'),dict(stage='inverse',level='INFO',event='PASS',detail='24 joint age/month scenarios; 1440 common schedules each; rational lunar/solar projection'),dict(stage='graha',level='INFO',event='EXPECTED_UNRESOLVED',detail='Endpoint displacement modulo only, unknown planetary rate and winding; no natal solution'),dict(stage='run',level='INFO',event='COMPLETE',detail='No changed natal fields or constants')]
 (P/'natal_backtrack.log.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in logs))
