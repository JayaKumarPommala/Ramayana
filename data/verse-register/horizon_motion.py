"""v1.29: independent horizon/visibility/diurnal event audit.
Script only uses indexed Sanskrit as evidence; synthetic angles test identifiability.
"""
from pathlib import Path
import csv,gzip,json,hashlib,re,math,collections,unicodedata
P=Path(__file__).resolve().parent; D=P.parents[1]/'docs/data'
sources=json.loads((D/'sources.json').read_text())
def witness(c):
 return 'Vālmīki CE' if c.startswith('ce-') else 'Vālmīki received' if c.startswith('val') else 'Adhyātma' if c.startswith('adh') else 'Ānanda SAT' if c.startswith('an') else 'Ānanda print/OCR'
cel=r'सूर्य|रवि|भानु|अर्क|आदित्य|चन्द्र|चंद्र|शशि|शशाङ्क|शशांक|इन्दु|इंदु|नक्षत्र|तारक|तारा|ज्योतिष|sūry|ravi|bhānu|arka|āditya|candra|śaśi|śaśāṅk|indu|nakṣatr|tārak|tārā|jyoti|niśākar|निशाकर|दिवाकर|divākar|śītāṃśu|शीतांशु'
rise=r'उदय|उदित|उद्य|उत्तिष्ठ|उद्गच्छ|अस्तम|अस्तं|अस्ताच|अस्ताद्र|अस्तग|uday|udit|udya|uttiṣṭh|udgacch|astam|astaṃ|astāc|astādr|astag'
time=r'सन्ध्या|संध्या|प्रदोष|प्रभात|अरुण|अर्धरात्र|निशीथ|saṃdhy|sandhy|pradoṣ|prabhāt|aruṇ|ardharātr|niśīth'
direction=r'पूर्व|पश्चिम|प्राची|प्राच्य|उदीची|दक्षिण|उत्तर|प्रतीची|याम्य|दिश|दिग्|pūrv|paścim|prāc|udīc|dakṣiṇ|uttar|pratīc|yāmy|diś|dig'
measure=r'छाया|च्छाया|chāyā|cchāyā|शङ्कु|शंकु|śaṅku|śaṃku|मध्याह्न|madhyāhn|दिवसार्ध|दिनार्ध|divasārdh|dinārdh|दिवामान|रात्रिमान|दिनमान|rātrimān|dinamān|divāmān|विषुव|viṣuv|उत्तरायण|दक्षिणायन|uttarāyaṇ|dakṣiṇāyan|वृद्धतरायाम|vṛddhatarāyām'
visibility=r'प्रविरल|pravirala|विरलतार|viralatār|नक्षत्रतारा|nakṣatratārā|उन्मीलिततार|unmīlitatār|अनक्षत्र|anakṣatr|विसूर्य|visūry|नष्टचन्द्र|naṣṭacandra'
patterns={k:re.compile(v,re.I) for k,v in [('celestial',cel),('rise_set',rise),('clock',time),('direction',direction),('measure',measure),('visibility',visibility)]}
records={};stats={};candidates=[]
for source in sources:
 c=source['id'];w=witness(c); st=stats.setdefault(w,{'units':0,'candidates':0,'families':collections.Counter()})
 for i,(ch,r,t) in enumerate(json.load(gzip.open(D/source['file'])),1):
  records[c,r]=t;st['units']+=1
  f={k for k,p in patterns.items() if p.search(unicodedata.normalize('NFC',t))}
  fam=[]
  if 'celestial' in f and 'rise_set' in f:fam.append('celestial_rise_set')
  if 'celestial' in f and 'clock' in f:fam.append('celestial_clock')
  if {'celestial','rise_set','direction'}<=f:fam.append('directional_rise_set')
  if 'measure' in f:fam.append('shadow_duration_or_turning_stem')
  if 'visibility' in f:fam.append('visibility')
  if fam:
   st['candidates']+=1;st['families'].update(fam)
   candidates.append([w,c,ch,r,i,';'.join(fam),t.replace('\n',' / '),hashlib.sha256(t.encode()).hexdigest()])
import io
buf=io.StringIO();writer=csv.writer(buf,delimiter='\t',lineterminator='\n');writer.writerow(['witness','collection','chapter','native_ref','ordinal','lexical_families','original_sanskrit','sha256']);writer.writerows(candidates)
(P/'horizon_motion_candidates.tsv.gz').write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
rows=[]
def add(c,r,event,people,kind,grade,assessment,register=False):
 t=records[c,r];rows.append(dict(id=f'HM{len(rows)+1:02d}',witness=witness(c),collection=c,ref=r,event=event,characters=people,kind=kind,grade=grade,sanskrit=t.replace('\n',' / '),assessment=assessment,sha256=hashlib.sha256(t.encode()).hexdigest(),register=register))
for c,refs in [('ce-1',[f'R_1.033.{i:03d}' for i in range(14,18)]),('val_rec',[f'1.34.{i}' for i in range(14,18)])]:
 for r,k,g,a in zip(refs,['clock','darkness','visibility','moonrise'],['direct wording','direct wording','visibility description','rise wording'],['Midnight has passed (gato ardhārātraḥ); no numerical clock.','Directions covered by nocturnal darkness, vegetation and animals quiet.','Twilight gradually separates; sky dense with stars. This is stellar visibility, not measured rise of each star.','Moon rises/is up; no azimuth, phase or interval. Relation to midnight and twilight must remain conditional.']):
  add(c,r,'visvamitra_night','visvamitra;rama_dasharathi;laksmana',k,g,a,register=k=='visibility')
for c,refs in [('ce-5',['R_5.002.046','R_5.002.047','R_5.002.054','R_5.002.055','R_5.004.001','R_5.004.002','R_5.004.005']),('val-rec-5',['5.2.49','5.2.50','5.2.57','5.2.58','5.5.1','5.5.2','5.5.5'])]:
 for i,(r,k,g,a) in enumerate(zip(refs,['sunset','evening entry','moonrise','moonrise','middle sky','approach','lunar shape'],['narrative','narrative','direct wording','direct wording','ambiguous geometry','qualitative motion','shape imagery'],['CE awaits sunset; received explicitly Sun set. Do not infer measured setting direction.','Entry at pradoṣa.','Moon among stars rises/stands up.','Moon described rising, observed by Hanumān; no time difference relative to sunset.','Later madhyaṃ gatam; no explicitly named meridian, zenith or measured altitude.','Moon approaches/moves; no angular rate or signed trajectory.','paripūrṇaśṛṅgaḥ, full horns; no explicit tithi number or calibrated illuminated fraction.'])):
  add(c,r,'hanuman_lanka_entry','hanuman',k,g,a,register=i in (4,5))
add('val-rec-4','4.30.45','autumn_evening','rama_dasharathi;laksmana','visibility','poetic observation','Red twilight departs and stars become visible with lunar radiance. Not observed stellar horizon crossings.',True)
add('val-rec-7','7.59.23','rama_narration_dawn','rama_dasharathi','visibility','poetic observation','Stars sparser; eastern quarter red with aruṇa rays. No individual star setting or measured solar azimuth. No CE match established.',True)
for c,refs in [('ce-4',['R_4.042.035','R_4.042.036','R_4.042.053','R_4.042.055']),('val-rec-4',['4.43.37','4.43.38','4.43.55','4.43.57'])]:
 for i,(r,a) in enumerate(zip(refs,['Sky without Sun, Moon or stellar groups in northern itinerary. No duration.','Region lit by self-radiant ascetic beings; cosmographic context.','Beyond this region lies northern ocean with golden Somagiri.','Sunless land illuminated by mountain radiance; not a solar altitude or duration.'])):
  add(c,r,'north_search_cosmography','sugriva','northern cosmography','not a polar observation',a,register=(c=='val-rec-4' or i in (1,2)))
for c,r in [('adh-5','5.1.42'),('adh-5','5.2.1'),('an_sat','1.9.17@1:17'),('pr-1-20','11.17')]:
 add(c,r,'hanuman_lanka_entry','hanuman','night entry','direct night label','Night entry or intended search. No lunar rising, phase, azimuth or meridian in this root unit.',True)
# A measured horizon pair of one star fixes symmetry, not polar altitude.
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def u(A):a=math.radians(A);return [math.sin(a),math.cos(a),0.]
def pole(phi):p=math.radians(phi);return [0.,math.cos(p),math.sin(p)]
def degacos(x):return math.degrees(math.acos(max(-1.,min(1.,x))))
# Generic synthetic examples, not physical astronomical constants or text observations.
hpair=[u(60),u(300)]
axes=[]
for phi in (0,30,60):
 x=pole(phi);vals=[dot(x,y) for y in hpair];assert abs(vals[0]-vals[1])<1e-12
 axes.append(dict(phi=phi,axis=x,declination=math.degrees(math.asin(vals[0])),equal_declination=True))
pairs=[]
for s,m in [(270,90),(240,100),(300,60)]:
 pairs.append(dict(sun_azimuth=s,moon_azimuth=m,elongation=round(degacos(dot(u(s),u(m))),9)))
assert len({x['elongation'] for x in pairs})==3
# Update idempotently; no new fact if exact witness/reference already present.
fp=P/'event_facts.tsv';old=list(csv.DictReader(fp.open(encoding='utf-8'),delimiter='\t'));keys=list(old[0]);old=[x for x in old if not re.fullmatch(r'HM\d+',x['fact_id'])]
ws={'Vālmīki CE':'VAL_CE','Vālmīki received':'VAL_REC','Adhyātma':'ADH','Ānanda SAT':'AN_SAT','Ānanda print/OCR':'AN_PR'}
existing={(x['witness'],x['native_ref']) for x in old};new=[]
for x in rows:
 pair=(ws[x['witness']],x['ref'])
 if not x['register'] or pair in existing:continue
 existing.add(pair);new.append(dict(fact_id=x['id'],witness=pair[0],native_ref=pair[1],event_id=x['event'],characters=x['characters'],category='horizon_motion_context',original_sanskrit_key=x['sanskrit'],interpretation=x['assessment'],status=x['grade']))
with fp.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(old+new)
cases=[
{'witness':'Vālmīki CE','event':'Viśvāmitra night','sequence':'Midnight passed → darkness → twilight fading / stars visible → Moon rises','limit':'Narrative ordering; midnight and twilight tension; not exact elapsed time or a tithi.'},
{'witness':'Vālmīki received','event':'Viśvāmitra night','sequence':'Midnight passed → darkness → twilight fading / stars visible → Moon rises','limit':'Same tension independently; no imposed local clock.'},
{'witness':'Vālmīki CE','event':'Hanumān entry','sequence':'Sunset awaited → pradoṣa → Moon rising among stars → middle sky / filled horns','limit':'No measured intervals, horizon bearings, or meridian transit.'},
{'witness':'Vālmīki received','event':'Hanumān entry','sequence':'Sun set → pradoṣa → Moon rising among stars → middle sky / filled horns','limit':'No measured intervals, horizon bearings, or meridian transit.'},
{'witness':'Vālmīki received','event':'Autumn evening / separate dawn','sequence':'Twilight fades with stars appearing; separate dawn eastern red and stars sparse','limit':'Visibility vs physical horizon crossing; never align dates.'},
{'witness':'Adhyātma','event':'Hanumān entry','sequence':'Night intended → night entry','limit':'No inherited lunar sequence.'},
{'witness':'Ānanda SAT','event':'Hanumān entry','sequence':'Night entry only','limit':'No inherited lunar sequence.'},
{'witness':'Ānanda print/OCR','event':'Hanumān entry','sequence':'Night entry only','limit':'No inherited lunar sequence.'}]
result=dict(version='1.29',units=sum(x['units'] for x in stats.values()),collections=len(sources),candidates=len(candidates),coverage=stats,reviewed=len(rows),rows=rows,cases=cases,new_event_records=len(new),total_event_records=len(old)+len(new),metric_inputs=0,birth_delta='No change; 50 source-local birth records retain all unknowns.',geometry={'horizon_pair_azimuths':[60,300],'pole_family_examples':axes,'simultaneous_horizon_examples':pairs,'note':'Synthetic geometric counterexamples only. No epoch, site or star coordinates adopted.'})
(P/'horizon_motion_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (P/'horizon_motion_reviewed.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
print({k:result[k] for k in ['units','collections','candidates','reviewed','new_event_records','total_event_records','metric_inputs']})
print(stats)
