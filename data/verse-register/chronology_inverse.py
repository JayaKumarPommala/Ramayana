"""Exact epoch-free interval inverse using the already frozen Lagadha test clock.
All calendar scheduling and equal-sector assumptions are diagnostic, not text facts.
"""
from fractions import Fraction as F
from itertools import combinations
from collections import Counter
from pathlib import Path
import json,gzip,sys
P=Path(__file__).resolve().parent; ROOT=P.parents[1]
N,T=F(603,610),F(62,61); R=N*F(40,3)/(T*12)
LOG=P/'chronology_inverse.log.jsonl'; OUT=P/'chronology_inverse_results.json'
logs=[]
def log(stage,event,detail='',level='INFO'):logs.append(dict(stage=stage,level=level,event=event,detail=detail))
def arc(lo,hi):
    assert lo<=hi
    a=lo%360; b=a+hi-lo
    return [[str(a),str(min(b,360))]]+([[str(F(0)),str(b-360)]] if b>360 else [])
def label(a):return [[round(float(F(x)),6) for x in pair] for pair in a]
def phase(t):return F(12*(t-1)),F(12*t)
def domain(k,e,star=(F(280),F(880,3)),anchor=phase(10)):
    # signed lunation difference target - anchor; measurable branch inside interval.
    low=star[0]+R*(360*k-anchor[1]); high=star[1]+R*(360*k-anchor[0])
    m=(low+R*e[0],high+R*e[1]); s=(low+(R-1)*e[0],high+(R-1)*e[1])
    return {'moon':arc(*m),'sun':arc(*s),'phase':[str(x) for x in e]}
def polygon(k,e,star=(F(80),F(280,3))):
    # M-E polygon for natal Punarvasu extra constraint: c=M-R E.
    # polygon clipping on each unwrapped branch; closed limiting hull, open boundary caveat.
    lo=F(280)+R*(360*k-120); hi=F(880,3)+R*(360*k-108)
    out=[]
    for j in range(-1000,1001):
        a,b=lo-360*j,hi-360*j
        if b+R*e[1]<star[0] or a+R*e[0]>star[1]:continue
        poly=[(star[0],e[0]),(star[1],e[0]),(star[1],e[1]),(star[0],e[1])]
        for sg,v in [(1,a),(-1,b)]:
            def q(p):return sg*(p[0]-R*p[1]-v)
            z=[]
            for l,h in zip(poly,poly[1:]+poly[:1]):
                ql,qh=q(l),q(h)
                if ql>=0:z.append(l)
                if (ql<0<qh) or (qh<0<ql):
                    f=ql/(ql-qh);z.append(tuple(x+f*(y-x) for x,y in zip(l,h)))
            poly=z
        if len(poly)>=3:
            area=abs(sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1])))/2
            if area>0:out.append(poly)
    if not out:return None
    p=[pt for poly in out for pt in poly]
    return {'moon':arc(min(x for x,y in p),max(x for x,y in p)),'sun':arc(min(x-y for x,y in p),max(x-y for x,y in p)),'phase':[str(min(y for x,y in p)),str(max(y for x,y in p))],'polygon':[[[str(x),str(y)] for x,y in poly] for poly in out]}
def schedules(years):
    # 60 ordinary month slots, exactly two intercalary months after regular months
    # in distinct Caitra-indexed years; repeat. No epoch/actual placement.
    D=years*12+10; A=D+168; M=A-4
    c=Counter()
    for a,b in combinations(range(60),2):
        if a//12==b//12:continue
        def n(x,y):return y-x+sum(i%60 in (a,b) for i in range(x,y))
        c[(n(0,D),n(D,A),n(M,A),n(0,M))]+=1
    return c
SPECS=[
('ce-6','R_6.080.055','VAL_CE','battle_advice','ravana;suparsva','Dark Caturdaśī today, Amāvāsyā future instruction; not measured lunar contact'),
('ce-6','R_6.080.057','VAL_CE','battle_advice','ravana','Accepts counsel; no tithi confirmation'),
('ce-6','R_6.081.005','VAL_CE','battle_advice','ravana','Tomorrow in speech; future claim'),
('ce-6','R_6.081.007','VAL_CE','battle_dawn','rama_dasharathi;ravana','Battle at sunrise; no explicit tithi stated'),
('ce-6','R_6.096.030','VAL_CE','final_battle','rama_dasharathi;ravana','Battle continues all night; no start or end tithi'),
('ce-6','R_6.109.001','VAL_CE','return','rama_dasharathi;vibhisana','Stayed that night; next morning'),
('ce-6','R_6.109.008','VAL_CE','return','rama_dasharathi;vibhisana','One day travel promise; not measured duration'),
('ce-6','R_6.112.001','VAL_CE','return','rama_dasharathi;bharadvaja','Pañcamī at end of 14 years; fortnight unspecified'),
('val-rec-6','6.93.66','VAL_REC','battle_advice','ravana;suparsva','Dark Caturdaśī / Amāvāsyā instruction; indexed line truncated, IITK full root supplement'),
('val-rec-6','6.94.5','VAL_REC','battle_advice','ravana','Tomorrow in speech; no astronomical observation'),
('val-rec-6','6.124.1','VAL_REC','return','rama_dasharathi;vibhisana','Overnight stay'),
('val-rec-6','6.127.1','VAL_REC','return','rama_dasharathi;bharadvaja','Pañcamī, fortnight unexpressed'),
('adh-6','6.14.15','ADH','return','rama_dasharathi;laksmana;bharadvaja','Fourteenth year complete; Pañcamī, no pakṣa/month'),
('pr-1-20','2.4','AN_PR','birth','rama_dasharathi;kausalya','Caitra Navamī; pakṣa unstated in this Sāra passage'),
('pr-1-20','7.72','AN_PR','exile','rama_dasharathi;sita;laksmana','Māgha bright Pañcamī'),
('pr-1-20','7.73','AN_PR','exile','rama_dasharathi','Eighteenth year reached; test 17 completed years and sensitivity 18'),
('pr-1-20','7.75','AN_PR','exile','rama_dasharathi;sita;laksmana;guha','Two overnight stays enumerated'),
('pr-1-20','10.100','AN_PR','search','hanuman;angada','Eighteen days in cave; external calendar bridge unproven'),
('pr-1-20','10.101','AN_PR','search','hanuman;angada','Elapsed days in darkness'),
('pr-1-20','13.15','AN_PR','march','rama_dasharathi;hanuman;sugriva','Āśvinī bright Daśamī Śravaṇa. Month Āśvina interpretation conditional'),
('pr-1-20','13.54','AN_PR','shore','rama_dasharathi;laksmana','Two days elapsed, third day'),
('pr-1-20','13.201','AN_PR','bridge','rama_dasharathi;nala','Bridge built in five days'),
('pr-1-20','16.61','AN_PR','return','rama_dasharathi;sita;bharadvaja','Māgha bright Caturthī; fourteen years complete'),
('pr-1-20','16.83','AN_PR','arrival','rama_dasharathi;bharata','Māgha bright Pañcamī at dawn, fifteenth year reached'),
('pr-1-20','5.131','AN_PR','marriage','rama_dasharathi;sita','Twelve years after marriage'),
('pr-1-20','5.132','AN_PR','yuga_time','rama_dasharathi;sita','Yuga time scaling passage context; do not apply to calendar count'),
('pr-1-20','5.133','AN_PR','yuga_time','rama_dasharathi;sita','Hundred in Tretā, ten in Dvāpara, zero reduction; semantics unresolved'),
('pr-manohara','121.4','AN_MAN_PR','birth','rama_dasharathi','Bright Navamī and Punarvasu; internal reconciliation test only')]
def main():
    if '--fail-test' in sys.argv:raise ValueError('intentional error fixture')
    assert R==F(67,62)
    sources={s['id']:s for s in json.loads((ROOT/'docs/data/sources.json').read_text())}; cache={}
    rows=[]
    for i,(s,ref,w,event,people,meaning) in enumerate(SPECS,1):
        if s not in cache:cache[s]={r[1]:r[2] for r in json.load(gzip.open(ROOT/'docs/data'/sources[s]['file']))}
        t=cache[s][ref].replace('\n',' / ')
        if s=='val-rec-6' and ref=='6.93.66':t='अभ्युत्थानंत्वमद्यैवकृष्णपक्षचतुर्धशीम् । कृत्वानिर्याह्यमावास्यांविजयायबलैर्वृतः ।'
        rows.append(dict(id=f'CI{i:02}',source=s,ref=ref,witness=w,event=event,people=people,sanskrit=t,meaning=meaning))
    log('source','VERIFIED',f'{len(rows)} Sanskrit locators including one full-root supplement')
    val=[]
    for w in ['VAL_CE','VAL_REC']:
        for start in [29,30]:
            for end in [5,20]:
                a,b=phase(start);c,d=phase(end)
                # First future occurrence, add 360; endpoints strict.
                delta=(360+c-b,360+d-a)
                val.append(dict(witness=w,start_tithi=start,end_tithi=end,phase_delta=[str(z) for z in delta],mean_days=[str(z/(12*T)) for z in delta],additional_lunations='add 30/T days each'))
    all_cal=[]
    for years in (17,18):
        c=schedules(years);assert sum(c.values())==1440
        groups=[]
        for (bd,dr,mr,bm),count in sorted(c.items()):
            assert bd+dr==bm+mr
            groups.append(dict(birth_departure=bd,departure_return=dr,march_return=mr,birth_march=bm,schedules=count,
            birth_bright=domain(-bm,phase(9)),birth_dark=domain(-bm,phase(24)),departure=domain(mr-dr,phase(5)),return4=domain(mr,phase(4)),arrival5=domain(mr,phase(5)),
            manohara_bright_test=polygon(-bm,phase(9))))
        assert sum(g['schedules'] for g in groups)==1440
        all_cal.append(dict(completed_years=years,groups=groups,manohara_compatible=sum(g['schedules'] for g in groups if g['manohara_bright_test']),schedules=1440))
    assert {g['departure_return'] for g in all_cal[0]['groups']}=={172,173,174}
    assert {g['birth_march'] for g in all_cal[0]['groups'] if g['manohara_bright_test']}=={390,391}
    assert all_cal[0]['manohara_compatible']==1368
    log('inverse','PASS','Exact rational arc propagation, 2880 schedule fixtures; no adopted constants')
    log('gate','EXPECTED_UNRESOLVED','Native calendar, count, stellar zero, graha rates and node/obliquity measurements not established')
    data=dict(version='1.49',rows=rows,rates={'N':str(N),'T':str(T),'R':str(R)},valmiki=val,ananda=all_cal,assumptions=['next Māgha after march; regular named months','Caitra to Māgha 10 ordinary month slots; Āśvina to Māgha 4','two intercalations in distinct Caitra years per 60 ordinary slots, repeated; no actual placement assumed','17 completed years primary age test, 18 sensitivity; 14 named years of exile','Sāra natal month and tithi; Manohara test conditional internal identity only','zero reference not physically calibrated; exact sector/tithi comparator only'],changed=0,errors=0)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    log('run','COMPLETE','28 roots; 2,880 schedule fixtures; 0 actual natal fields changed')
try:main()
except Exception as e:
    log('run','UNEXPECTED_EXCEPTION',repr(e),'ERROR')
    if '--fail-test' not in sys.argv:LOG.write_text(''.join(json.dumps(x)+'\n' for x in logs))
    else:print(json.dumps(logs[-1]))
    raise
else:LOG.write_text(''.join(json.dumps(x)+'\n' for x in logs))
