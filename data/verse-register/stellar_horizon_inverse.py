"""Five targeted clue families; source-local ray matching and rank tests, no epoch."""
from pathlib import Path
import json,gzip,re,hashlib,math as m,csv
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
sources=json.loads((D/'sources.json').read_text())
units={}; meta={}
for s in sources:
 a=json.load(gzip.open(D/s['file']));meta[s['id']]=s
 units[s['id']]={r:(ch,t) for ch,r,t in a}
# Native lookups: declared exact source locators, no commentary.
# Each tuple is a targeted contextual review, not necessarily a new observation.
selected=[
 ('CE','ce-4','R_4.062.015',1,'Abhijit direction ambiguous; southern search, not star rising azimuth','ST06'),
 ('CE','ce-6','R_6.004.043',2,'Circumambulatory radiance, no measured north/polar altitude','SF10'),
 ('CE','ce-6','R_6.090.027',3,'Budha/Rohiṇī association, not exact contact angle or Moon placement','G22'),
 ('CE','ce-6','R_6.090.030',3,'Mars/Viśākhā association, no measured β or exact angular gap','G24'),
 ('CE','ce-2','R_2.004.021',4,'Today/tomorrow Moon sector progression; no rising interval','G03'),
 ('CE','ce-6','R_6.022.017',1,'Rāma at southern sea shore as Sun sets; south modifies shore, not solar bearing','SH12'),
 ('CE','ce-7','R_7.031.025',5,'Narmadā episode: Sun at middle of sky; no observed altitude','SH01'),
 ('CE','ce-3','R_3.015.008',2,'Hemanta solar southward qualitative, not extremum','O02'),
 ('REC','val-rec-4','4.40.41',1,'Daily sunrise in Mandeha cosmography, no azimuth','SH04'),
 ('REC','val-rec-6','6.4.49',2,'Dhruva/circumambulatory wording, no measured declination','SH05'),
 ('REC','val-rec-battle-supp','6.103.30',3,'Mercury encroaches; read with preceding Rohiṇī; no latitude','G49'),
 ('REC','val-rec-battle-supp','6.103.33',3,'Mars encroaches Viśākhā; no latitude','G51'),
 ('REC','val-rec-6','6.4.51',2,'Viśākhā dual bright; no orientation or angular measurement','SH06'),
 ('REC','val-rec-2','2.4.21',4,'Today/tomorrow Moon prediction not measured rise interval','G04'),
 ('REC','val-rec-7','7.31.27',5,'Sun middle/half of sky, local received variant; noon-like only','SH02'),
 ('REC','val-rec-7','7.31.28',5,'Candrāyati with divākara as subject; not a separate lunar direction','SH03'),
 ('ADH','adh-3','3.3.1',5,'Arrival at Agastya brother site at midday, not measured meridian altitude','O21'),
 ('ADH','adh-3','3.3.2',4,'Next morning departure; human travel, no time difference between celestial risings','SH07'),
 ('ADH','adh-6','6.10.4',3,'Śukra approached by Rāvaṇa; next verse establishes personal teacher, not Venus direction','SH08'),
 ('ADH','adh-6','6.10.5',3,'Rāvaṇa addresses Śukra as Bhagavan; confirms personal referent','SH09'),
 ('ADH','adh','1.3.14',3,'Punarvasu natal label, no Moon noun or measured ray','G35'),
 ('ADH','adh','1.3.15',1,'Pūṣan in Meṣa, sign not horizon azimuth','G36'),
 ('ADH','adh-5','5.2.1',4,'Hanumān nocturnal entry, not a measured graha rising interval','HM34'),
 ('AN_SAT','an_sat','1.10.15@1:114',2,'Agastya travels south, not a named star southern declination','SH10'),
 ('AN_SAT','an_sat','1.13.164@1:163',1,'Infant Hanumān sees rising Sun, direction not quantified','G60'),
 ('AN_SAT','an_sat','1.13.165@1:164',3,'Rāhu approaches Sun on Darśa, no measured β or impact angle','G61'),
 ('AN_SAT','an-vivaha','6.4.45@1:44',2,'Makara saṅkrānti in festive list; no explicit solstitial azimuth','O27'),
 ('AN_PR','pr-21-40','23.6',4,'Puṣya and earlier watch in Rāma journey election, no rising-time difference','G40'),
 ('AN_PR','pr-93-109','98.32',3,'Puṣya and bright Daśamī at royal day (not birth)','G44'),
 ('AN_PR','pr-93-109','98.33',3,'Moon in Karka same royal day, not stellar yogatārā alignment','G45'),
 ('AN_PR','pr-manohara','118.97',1,'Manohara 9 rising expression uncertain; Sun Meṣa, no azimuth','G55'),
 ('AN_PR','pr-manohara','118.100',5,'Festival rule madhyāhnayogena, not an additional natal noon','SH11'),
 ('AN_PR','pr-manohara','121.5',5,'Manohara 12 natal midday; no Sun meridian height','G57'),
 ('AN_PR','pr-1-20','13.194',2,'Agastya named at temple in southeast direction; context is shrine geography, not sky','SH13'),
 ('AN_PR','pr-vivaha','69.45',2,'Print OCR saṃkrānti markarākhyā; ritual date label','O28'),
]
# Repair collection identifiers using exact repository inventory, without silently changing reference.
if 'val-rec-2' in units and '2.4.21' not in units['val-rec-2']:raise RuntimeError('received locator missing')
rows=[]
for w,c,r,k,n,f in selected:
 ch,t=units[c][r]
 rows.append(dict(witness=w,collection=c,ref=r,category=k,assessment=n,fact=f,sanskrit=t,sha256=hashlib.sha256(t.encode()).hexdigest(),source=meta[c]['source']))
# All five families: co-occurrence screen (not semantic absence).
star=r'(?:dhruv|saptarṣi|agast|triśaṅk|nakṣatr|tārā|punarvas|puṣy|tiṣy|viśākh|rohiṇ|śravaṇ|abhij|svāt|ध्रुव|सप्तर्षि|अगस्त|त्रिशङ्क|नक्षत्र|तारा|पुनर्वस|पुष्य|तिष्य|विशाख|रोहिण|श्रवण|अभिजि|स्वाति)'
graha=r'(?:sūry|divākar|bhānu|ravi|candr|śaś|indu|grah|budh|śukr|aṅgārak|bṛhaspat|rāhu|सूर्य|दिवाकर|भानु|रवि|चन्द्र|शशि|इन्दु|ग्रह|बुध|शुक्र|अङ्गारक|बृहस्पति|राहु)'
rise=r'(?:uday|udyant|udgacch|uttiṣṭh|astam|astaṃ|उदय|उद्यंत|उद्गच्छ|उत्तिष्ठ|अस्तम्|अस्तं)'
direction=r'(?:prāc|paścim|pratīc|dakṣiṇ|uttar|udīc|diś|dik|प्राच|पश्चिम|प्रतीच|दक्षिण|उत्तर|उदीच|दिश|दिक्)'
time=r'(?:muhūrt|ghaṭ|yāma|prahara|nimeṣ|madhyāhn|ardharātr|śvaḥ|adya|पहर|मुहूर्त|घट|याम|प्रहर|निमेष|मध्याह्न|अर्धरात्र|श्वः|अद्य)'
latitude=r'(?:vikṣep|krānti|akṣāṃś|akṣabhā|viṣuv|palabhā|विक्षेप|क्रान्ति|अक्षांश|अक्षभा|विषुव|पलभा)'
meridian=r'(?:madhyāhn|madhyandin|nabhaso madhy|nabhaso .?rdh|śaṅkucchā|मध्याह्न|मध्यन्दिन|नभसो मध्यम|नभसो .?र्ध|शङ्कुच्छा)'
families=[(f'({star}|{graha})',rise,direction),(star,direction),(graha,latitude),(f'({star}|{graha})',rise,time),(f'({star}|{graha})',meridian)]
regs=[[re.compile(x,re.I) for x in f] for f in families]
def group(c):
 if c.startswith('ce-'):return 'CE'
 if c.startswith('val'):return 'REC'
 if c.startswith('adh'):return 'ADH'
 if c.startswith('pr-'):return 'AN_PR'
 return 'AN_SAT'
counts={g:[0]*5 for g in ('CE','REC','ADH','AN_SAT','AN_PR')};candidates=[]
for c,vs in units.items():
 for r,(ch,t) in vs.items():
  ks=[j+1 for j,f in enumerate(regs) if all(x.search(t) for x in f)]
  if ks:
   candidates.append(dict(collection=c,ref=r,families=ks,sanskrit=t))
   for k in ks:counts[group(c)][k-1]+=1
# Manual review of each hit in deterministic source order (no new coordinates).
labels=[
 'southern mythical star creation','sage geography','human awakening and river crossing','sage geography','non-astral brother speech',
 'Tārā person','Tārā person','clear sky and directions, not individual bearing','western cosmography and tree, no star',
 'sage geography / personal Tārā','sage geography','ambiguous Abhijit direction','polar wording no measured altitude',
 'southern shore at sunset, no solar bearing','Tārā personal relationship / gate direction','flight / direction homonym','sage simile','Sun at middle of sky, no altitude',
 'southern mythical star creation','sage travels south','human arrival at noon','Śukra teacher in next verse',
 'falling stars omen and dusty directions','falling stars omen and dusty directions','śravaṇa hearing, non-astronomical',
 'noon ritual worship of Rāmacandra','festival midday rule','Sītā-Rāghava devotional month','non-astral dialogue, substring contamination',
 'falling stars omen and dusty directions','falling stars omen and dusty directions','darkness/absence of grahas and stars, no bearings',
 'human awakening and river crossing','non-astral brother speech','Tārā person','clear sky and directions, no measured bearing',
 'sage geography / Tārā person','sage geography','ambiguous Abhijit direction','polar wording no measured altitude',
 'Tārā personal relationship / gate direction','weapons/flight homonym','sage simile','Sun at half of sky, no altitude',
 'devotional icon directions / Tārā son','falling stars omen','sage geography','temple shrine geography','Śravaṇa narrative person',
 'Bāli/Śravaṇa narrative persons','midday worship of Brahmin']
assert len(labels)==len(candidates)==51
for r,n in zip(candidates,labels):r['adjudication']=n
# TSV is indexed in the atlas; original candidate Sanskrit kept intact.
import io
buf=io.StringIO()
wr=csv.writer(buf,delimiter='\t',lineterminator='\n');wr.writerow(['collection','ref','families','sanskrit','adjudication'])
for r in candidates:wr.writerow([r['collection'],r['ref'],','.join(map(str,r['families'])),r['sanskrit'],r['adjudication']])
(P/'stellar_horizon_candidates.tsv.gz').write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))

# Existing event graph retained verbatim for current angular admission audit.
g=json.loads((P/'outer_layers.json').read_text())
events=[]
for x in g['events']:
 links=[e for e in x['edges'] if e['source'] in x['grahas'] and e['target'] in x['stars']]
 events.append(dict(id=x['id'],title=x['title'],links=links,placements=x.get('placements',{}),exact_ray_matches=0,reason='No numeric common-frame planetary vector and named stellar point coincidence established by these records. Labels/contact/predictions retained.'))
# Geometric solver, using deliberately invented fixture angles, not adopted physical constants.
dot=lambda a,b:sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return m.sqrt(dot(a,a))
def unit(a):return tuple(x/norm(a) for x in a)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(x,a):return tuple(x*y for y in a)
def ray(l,b):
 l,b=map(m.radians,(l,b))
 return (m.cos(b)*m.cos(l),m.cos(b)*m.sin(l),m.sin(b))
def separation(a,b):return m.degrees(m.atan2(norm(cross(a,b)),dot(a,b)))
def basis(a,b):
 x=unit(a);y=unit(sub(b,scale(dot(b,x),x)));return (x,y,cross(x,y))
def rotate(a,A,B):return tuple(sum(dot(a,A[j])*B[j][i] for j in range(3)) for i in range(3))
# Match exact two non-collinear pairs iff their dot products agree. Build proper rotation.
u,v=ray(20,0),ray(105,12)
t=m.radians(37)
def fixture_rotation(a):return (a[0],m.cos(t)*a[1]-m.sin(t)*a[2],m.sin(t)*a[1]+m.cos(t)*a[2])
s1,s2=fixture_rotation(u),fixture_rotation(v)
A,B=basis(u,v),basis(s1,s2)
assert max(separation(rotate(a,A,B),b) for a,b in ((u,s1),(v,s2)))<1e-10
assert abs(separation(u,v)-separation(s1,s2))<1e-10
# Synthetic mismatched pair rejected invariantly; one aligned pair retains one rotational degree of freedom.
bad=ray(120,0); bad_residual=abs(separation(u,v)-separation(s1,bad));assert bad_residual>1
# A fixed-star sequence in one horizon coordinate system recovers pole from differences.
p=unit((0,3,2));a=unit(cross(p,(1,0,0)));b=cross(p,a)
def track(theta):
 t=m.radians(theta);return add(scale(.4,p),scale(m.sqrt(1-.4**2),add(scale(m.cos(t),a),scale(m.sin(t),b))))
x,y,z=[track(q) for q in (10,40,100)]
pole=unit(cross(sub(y,x),sub(z,x)))
assert min(separation(p,pole),separation(scale(-1,p),pole))<1e-10
# Planet/Sun direction in same frame vs a star point, 3D angular distance distinct from longitude.
fixed_cases=[]
for d in (96,102,108):
 for beta in (0,3,10):
  fixed_cases.append(dict(longitude_difference=d,lunar_latitude_fixture=beta,sky_separation=separation(ray(0,0),ray(d,beta))))
assert abs(fixed_cases[4]['sky_separation']-102)>0.001
out=dict(scope='39 indexed root snapshots; five lexical families + selected contextual reviews; no new manuscript collation, no year or adopted constants',units=sum(s['count'] for s in sources),source_count=len(sources),candidates=len(candidates),counts=counts,reviewed=rows,candidate_reviews=candidates,events=events,fixture=dict(planet_pair_angle=separation(u,v),matched_star_pair_angle=separation(s1,s2),wrong_pair_residual=bad_residual,exact_two_pair_rotation_residual=max(separation(rotate(a,A,B),b) for a,b in ((u,s1),(v,s2))),three_track_pole_error=min(separation(p,pole),separation(scale(-1,p),pole)),sun_moon_examples=fixed_cases))
(P/'stellar_horizon_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out['units'],out['source_count'],len(candidates),counts,len(rows),len(events),out['fixture'])
