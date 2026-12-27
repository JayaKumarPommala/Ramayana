"""v1.36 exact symbolic rotations, alternative root-text rules and frozen clock comparison.
All are diagnostic, no change of native rules or constants."""
from fractions import Fraction as F
from pathlib import Path
import json, gzip, re
from collections import Counter
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
def clip(poly,a,b,c):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        x=a*p[0]+b*p[1]-c;y=a*q[0]+b*q[1]-c
        if x<=0:out.append(p)
        if x*y<0:
            t=x/(x-y);out.append(tuple(p[i]+t*(q[i]-p[i]) for i in (0,1)))
    return out
def area(p):
    return abs(sum(x[0]*y[1]-y[0]*x[1] for x,y in zip(p,p[1:]+p[:1])))/2 if len(p)>2 else 0
def span(vals):return [str(min(vals)),str(max(vals))]
def box(j):
    a,b=F(280,3),F(320,3);c,d=F(j*6),F((j+1)*6)
    return [(a,c),(b,c),(b,d),(a,d)]
rows=[]
for j in (18,19):
    for y in range(27):
        p=clip(clip(box(j),2,-1,F(40*(y+1),3)),-2,1,-F(40*y,3))
        if area(p):
            rows.append(dict(j=j,yoga_sector=y+1,**{f'yoga_shift_{o}':(25-sign*y)%27 for o,sign in [('forward',1),('reverse',-1)]},**{f'karana_shift_{o}':(-sign*(j-1))%7 for o,sign in [('forward',1),('reverse',-1)]}))
assert len(rows)==6 and len({(r['yoga_shift_forward'],r['karana_shift_forward']) for r in rows})==6
# Source-independent Atharva Jyotisha recurrences, day/night as schematic two halves only.
bava=[1,8,15,22,29,36,43,50]
assert all((x-1)%7==0 for x in bava)
# Previous frozen Lagadha comparator: dM/dD=67/62. Not applied to native astronomical chart.
ratio=F(67,62)
citra=(F(520,3),F(560,3));svati=(F(560,3),F(600,3))
def full(p,target):
    return span([m+(target-d)*ratio for m,d in p])
royal=box(18)+box(19)
q=clip(clip(box(36),2,-1,F(1040,3)-360),-2,1,-(F(1000,3)-360))
assert area(q)>0
actual=full(royal,180)
previous=full(q,180);nxt=full(q,540)
def intersects(a,b):
    return any(max(F(a[0])-360*k,b[0])<min(F(a[1])-360*k,b[1]) for k in range(-2,3))
assert intersects(actual,citra)
assert not any(intersects(x,y) for x in [previous,nxt] for y in [citra,svati])
# targeted weekday compounds with +-1 same-chapter context
rx=re.compile(r'(?:ravi|bhānu|arka|āditya|soma|candra|maṅgala|bhauma|budha|guru|bṛhaspati|śukra|bhṛgu|śani|manda)[ -]?(?:vāra|vāsara)|(?:रवि|भानु|अर्क|आदित्य|सोम|चन्द्र|मङ्गल|मंगल|भौम|बुध|गुरु|बृहस्पति|शुक्र|भृगु|शनि|मन्द)[ -]?(?:वार|वासर)',re.I)
hits=[];units=0;counts=Counter()
for s in json.loads((D/'sources.json').read_text()):
    a=json.load(gzip.open(D/s['file']));units+=len(a)
    for i,(ch,r,t) in enumerate(a):
        if rx.search(t):
            counts[s['id']]+=1
            hits.append(dict(collection=s['id'],ref=r,sanskrit=t,context=[x[1:] for x in a[max(0,i-1):i+2] if x[0]==ch]))
grades={'5.4.62@1:61':'Sītā leaves sleeping child with Vālmīki and goes to Tamasā on Āśvina Sunday; no tithi or star; non-natal','114.3':'Rāma preferences: bright pakṣa, Navamī, Sunday, Punarvasu; not contemporaneous birth record (M08)','6.63.23':'False compound segmentation: guru and following words; no weekday observation','98.32':'Royal calendrical observation, G44/NP01; not birth'}
for h in hits:h['adjudication']=grades[h['ref']]
assert len(hits)==4
result=dict(rotations=rows,forward_pairs=6,total_pairs_per_orientation=189,atharva_bava=bava,alternative_yoga='Śrīvatsa (Sunday + Puṣya, Ānandādi 8); Aindra not listed',nearest_bava_gap_degrees=12,lagadha_ratio=str(ratio),full_moon=dict(bright_dasami_next=actual,dark_caturthi_previous=previous,dark_caturthi_next_unwrapped=nxt,citra=[str(x) for x in citra],svati=[str(x) for x in svati]),units=units,weekday_hits=hits,weekday_counts=dict(counts))
(P/'panchanga_model_discrimination_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('rotations',rows,'full moon',result['full_moon'],'weekday',units,len(hits))
for h in hits:print(h['collection'],h['ref'],h['sanskrit'][:220])
