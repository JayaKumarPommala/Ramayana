"""Event-local constraints, exact rational interval propagation, no adopted constants."""
from fractions import Fraction as F
from pathlib import Path
import json,csv,math as m
P=Path(__file__).resolve().parent
facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
def sect(i):return (F(i*40,3),F((i+1)*40,3))
def diff(a,b):return (a[0]-b[1],a[1]-b[0])
def fmt(q):return str(q)
def pair(a):return [fmt(x) for x in a]
R,V,Mula,Punar,Push=map(sect,(3,15,18,6,7))
# Previous 27 equal-sector comparator only; no physical zero, replacement constants or birth year.
d=diff(V,R)
# Inner orbit only as conditional: Sun at beta=0, Mercury Earth ray points into Sunward hemisphere.
# If Mercury heliocentric radius < Earth-Sun distance, sky elongation <90 and longitude distance <90.
sun=(R[0]-90,R[1]+90)
mars_sun=diff(V,sun)
minimum=min(mars_sun[0],360-mars_sun[1])
# No transfer of the march event: deliberately test the counterfactual of Sun in Mula at battle.
bad=diff(Mula,R)
bad_short=(360-bad[1],360-bad[0])
sun_mula_gap=min(sun[0]+360-Mula[1],Mula[0]-sun[1])
moon_step=diff(Push,Punar)
assert d==(F(440,3),F(520,3))
assert sun==(F(-50),F(430,3)) and minimum==F(170,3)
assert bad_short==(F(440,3),F(520,3)) and sun_mula_gap==F(170,3)
assert moon_step==(0,F(80,3))
# Independent event rows; no same-instant or birth transfer.
groups=[
 ('VAL_CE_battle','Vālmīki CE battle',['G22','G23','G24'],'Co-narrated cluster, no observed timestamp'),
 ('VAL_REC_battle','Vālmīki received battle',['G49','G50','G51'],'Separate textual witness; preceding Rohiṇī verse 6.103.29'),
 ('VAL_CE_coronation','Vālmīki CE coronation',['SF65','G03'],'Same speech; current report and tomorrow prediction, unnamed Daśaratha star'),
 ('VAL_REC_coronation','Vālmīki received coronation',['SF66','G04'],'Same speech; current report and tomorrow prediction, unnamed Daśaratha star'),
 ('VAL_REC_birth','Vālmīki received natal',['R03'],'Natal star convention, no battle link'),
 ('ADH_birth','Adhyātma natal',['G35','G36'],'Punarvasu label, Moon convention only; separate from Vālmīki'),
 ('AN_royal','Ānanda royal day',['G44','G45'],'Puṣya and Karka Moon on one reported pañcāṅga, not birth'),
 ('AN_manohara9','Ānanda Manohara 9',['M01','G55'],'Birth label, ambiguous rising expression, no royal-day transfer'),
 ('AN_manohara12','Ānanda Manohara 12',['G56','G57'],'Birth label and midday, no named solar sign'),
]
events=[dict(id=i,label=l,records=[facts[r] for r in ids],limit=lim) for i,l,ids,lim in groups]
out=dict(events=events,comparator=dict(rohini=pair(R),visakha=pair(V),mula=pair(Mula),punarvasu=pair(Punar),pusya=pair(Push),mars_minus_mercury=pair(d),solar_lift=pair(sun),solar_wrapped=[[310,360],[0,fmt(sun[1])]],mars_minus_sun_lift=pair(mars_sun),minimum_mars_sun=fmt(minimum),counterfactual_sun_mula_mercury_short=pair(bad_short),minimum_sun_mula=fmt(sun_mula_gap),moon_step=pair(moon_step)),scope='Equal-sector frozen comparator; inner-orbit geometry expressly conditional; no physical coordinates, time, latitude, or star zero inferred.')
(P/'multi_graha_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
# SVG technical figure, interval arcs with no point assignments. North/east style abstract longitude axes.
def xy(a,r):
 q=m.radians(float(a)-90)
 return 220+r*m.cos(q),205+r*m.sin(q)
def arc(a,b,r,c,w):
 x,y=xy(a,r); X,Y=xy(b,r)
 return f'<path d="M{x:.2f},{y:.2f} A{r},{r} 0 {int(b-a>180)} 1 {X:.2f},{Y:.2f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="butt"/>'
svg=['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Conditional battle interval diagram; no observed angles" viewBox="0 0 440 445">','<rect width="440" height="445" rx="12" fill="#f9f7ef"/>','<g font-family="system-ui,sans-serif" fill="#24334b" font-size="14">','<text x="220" y="23" text-anchor="middle" font-weight="bold">Battle · conditional longitude regions</text>','<circle cx="220" cy="205" r="145" fill="none" stroke="#b3bec9"/>','<circle cx="220" cy="205" r="117" fill="none" stroke="#b3bec9" stroke-dasharray="3 5"/>','<circle cx="220" cy="205" r="28" fill="#c7e2f5" stroke="#5681ad"/><text x="220" y="210" text-anchor="middle">Earth</text>']
for a in range(0,360,30):
 x,y=xy(a,147);X,Y=xy(a,160);tx,ty=xy(a,174)
 svg.append(f'<path d="M{x},{y} L{X},{Y}" stroke="#99a4ad"/><text x="{tx}" y="{ty+4}" text-anchor="middle" font-size="11">{a}°</text>')
svg.extend([arc(*R,145,'#3566a8',13),arc(*V,145,'#b65039',13),arc(*Mula,145,'#777777',8),arc(310,360,117,'#d49619',12),arc(0,sun[1],117,'#d49619',12),'<text x="20" y="390" fill="#3566a8">■ Mercury · Rohiṇī</text><text x="230" y="390" fill="#b65039">■ Mars · Viśākhā</text>','<text x="20" y="410" fill="#d49619">■ Possible Sun (conditional)</text><text x="230" y="410" fill="#666">■ Mūla (other event)</text>','<text x="220" y="432" font-size="11" text-anchor="middle">Equal-sector test only · Mūla not assigned to battle · no natal data</text></g></svg>'])
(P/'multi_graha_battle.svg').write_text(''.join(svg)+'\n')
print('exact bounds',out['comparator'],'event groups',len(events))
