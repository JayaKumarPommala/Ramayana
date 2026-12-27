"""v1.35 targeted Sanskrit screen and exact comparator leave-one-field-out inverse.
No constants changed; diagnostic only. No textual emendation or epoch search."""
import json,gzip,re,csv
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
P=Path(__file__).resolve().parent;D=P.parents[1]/'docs/data'
patterns={
 'calendar':r'pañcā[ṅṃ]g|paṃcā[ṅṃ]g|प[ञं]्चा[ङं]ग|पंचांग|पञ्चाङ्ग|पञ्चांग|पंचाङ्ग|aindrayog|ऐन्द्रयोग|indrayog|इन्द्रयोग|bavākhy|बवाख्य|बवाख्|karaṇ.*tithi|tithi.*karaṇ|करण.*तिथि|तिथि.*करण|yog.*tithi|tithi.*yog|योग.*तिथि|तिथि.*योग|nityayog|नित्ययोग|yogakaraṇ|योगकरण|karaṇayog|करणयोग|viṣkambhayog|विष्कम्भयोग|vyatīpāt|व्यतीपात|vaidhṛt|वैधृति|विधृति|nāgakaraṇ|नागकरण|śakunikaraṇ|शकुनिकरण|catuṣpadakaraṇ|चतुष्पदकरण|kiṃstughn|किंस्तुघ्न|किंस्तुघ्न|किस्तुघ्न|vanijakaraṇ|वणिज्करण|taitil|तैतिल|garakaraṇ|गरकरण|balavakaraṇ|बालवकरण|kaulavakaraṇ|कौलवकरण|viṣṭikaraṇ|विष्टिकरण',
 'meru':r'meru|मेरु|mānasottar|मानसोत्तर',
 'solar':r'sūry|ravi|bhānu|divākar|bhāskar|āditya|arka|savit|सूर्य|रवि|भानु|दिवाकर|भास्कर|आदित्य|अर्क|सवित',
 'frame':r'viṣuv|विषुव|uttarāyaṇ|उत्तरायण|dakṣiṇāyaṇ|दक्षिणायण|krāntivṛtt|क्रान्तिवृत्त|क्रांतिवृत्त|viṣuvad|विषुवद्|dhruvākṣ|ध्रुवाक्ष'}
rx={k:re.compile(v,re.I) for k,v in patterns.items()}
hits=[];counts=Counter();units=0;totals=Counter()
def work(c):return 'VAL_CE' if c.startswith('ce-') else 'VAL_REC' if c.startswith('val') else 'ADH' if c.startswith('adh') else 'AN_SAT' if c.startswith('an') else 'AN_PR'
for s in json.loads((D/'sources.json').read_text()):
 a=json.load(gzip.open(D/s['file']));units+=len(a);totals[work(s['id'])]+=len(a)
 for i,(ch,r,t) in enumerate(a):
  for f,b in [('calendar',rx['calendar'].search(t)),('solar-meru',rx['meru'].search(t) and rx['solar'].search(t)),('frame',rx['frame'].search(t))]:
   if b:
    counts[work(s['id']),f]+=1;hits.append(dict(witness=work(s['id']),collection=s['id'],ref=r,family=f,sanskrit=t,context=[x[1:] for x in a[max(i-1,0):i+2] if x[0]==ch]))
# Full narrow screen ranked by exact locators, manual adjudications of all hits.
cal={
 'R_6.064.002':'pañcāṅgula, five-finger measure, not pañcāṅga',
 '6.14.2':'pañcāṅguli, serpent analogy, not pañcāṅga',
 '6.77.2':'pañcāṅgula, weapon measure, not pañcāṅga',
 '6.7.12':'Indrayoga in Kālanemi Śiva worship; technical calendrical identity unproved',
 '1.9.69@1:168':'Rāvaṇa claims Brahmā as pañcāṅga reader; no rule',
 '11.169':'Parallel boast; no rule',
 '63.72':'Pañcāṅga consulted for Kuśa/Lava initiation; guru-śukra strength context, no positions',
 '23.5':'Pañcāṅga consulted for pilgrimage; Puṣya, favorable time; no rule',
 '98.29':'Written pañcāṅga sheet read by gaṇaka',
 '98.31':'Five limbs and benefits, not numerical definition',
 '98.33':'Actual named yoga and karaṇa; print confirmed',
 '98.36':'Pañcāṅga report concluded',
 '105.93':'False substring: nirākaraṇīya and atithi (guest), not karaṇa or tithi'}
for h in hits:
 if h['family']=='calendar':
  h['adjudication']=cal[h['ref']]
 elif h['family']=='solar-meru':
  h['adjudication']='Direct cosmographic solar circuit phrasing (optative); no radius or period' if h['ref'] in ('13.101','1.10.1@1:100') else 'Contextual simile, boon, names, terrestrial Meru description, or substring; no solar path radius, plane or clock established'
 else:h['adjudication']='Candidate only; review required'
assert len([h for h in hits if h['family']=='calendar'])==len(cal)
# Exact convex clipping of rectangle (M, Δ) by Aindra lower/upper sum.
# Positive area excludes boundary-only solutions. All rational values.
def clip(poly,a,b,c):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  x=a*p[0]+b*p[1]-c;y=a*q[0]+b*q[1]-c
  if x<=0:out.append(p)
  if (x<0<y) or (y<0<x):
   t=x/(x-y);out.append(tuple(p[i]+t*(q[i]-p[i]) for i in (0,1)))
 return out
def area(p):return abs(sum(x[0]*y[1]-y[0]*x[1] for x,y in zip(p,p[1:]+p[:1])))/2 if len(p)>2 else 0
def karana(j):
 if j==0:return 'Kiṃstughna'
 if j>=57:return ['Śakuni','Catuṣpada','Nāga'][j-57]
 return ['Bava','Bālava','Kaulava','Taitila','Gara','Vaṇij','Viṣṭi'][(j-1)%7]
# IMPORTANT: fixed three start at j=57 (bright? dark 14 second half), not Bava.
# Bava j=1,8,15,22,29,36,43,50 only.
def bounds(v):return [str(min(v)),str(max(v))]
def candidates(mlo,mhi,require_bava=True,require_yoga=True,only_dasami=False):
 rows=[]
 for j in range(60):
  if require_bava and karana(j)!='Bava':continue
  if only_dasami and j not in [18,19]:continue
  d0,d1=F(j*6),F((j+1)*6);p=[(mlo,d0),(mhi,d0),(mhi,d1),(mlo,d1)]
  for yog in ([25] if require_yoga else range(27)):
   for k in [-1,0,1]:
    y0=F(40*yog,3)+360*k;y1=y0+F(40,3)
    q=clip(clip(p,2,-1,y1),-2,1,-y0)
    if area(q):
     rows.append(dict(half_index=j,tithi=j//2+1,half=j%2+1,karana=karana(j),yoga_index=yog+1,moon=bounds([m for m,d in q]),elongation=bounds([d for m,d in q]),sun_unwrapped=bounds([m-d for m,d in q])))
 return rows
p=candidates(F(280,3),F(320,3));k=candidates(F(90),F(120));actual=candidates(F(280,3),F(320,3),True,True,True)
assert len(p)==1 and p[0]['half_index']==36 and p[0]['tithi']==19
assert [x['half_index'] for x in k]==[36,43] and not actual
fixed_tithi=candidates(F(280,3),F(320,3),False,False,True)
assert {x['yoga_index'] for x in fixed_tithi}=={6,7,8}
assert {x['karana'] for x in fixed_tithi}=={'Taitila','Gara'}
out=dict(units=units,collections=len(json.loads((D/'sources.json').read_text())),coverage={w:dict(units=n,**{f:counts[w,f] for f in ('calendar','solar-meru','frame')}) for w,n in totals.items()},hits=hits,scan_pages=['https://sarvakosh.com/api/scan/6a906dc975440fbf28c4668f','https://sarvakosh.com/api/scan/6a906dc975440fbf28c46690'],actual=actual,leave_tithi_out_pushya=p,leave_tithi_out_karka_only=k,keep_dasami=fixed_tithi,limitations=['Unknown historical definitions; positive area cells under previous comparator only','No text substitution, no month or weekday validation, no birth year','No physical angular inputs, no imported constants, no chart changes'])
(P/'native_panchanga_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(units,out['coverage']);print(p,k);print(fixed_tithi)
