"""v1.30 native quantitative motion audit. No external unit conversion, epochs or star constants."""
from pathlib import Path
import csv,gzip,json,re,hashlib,collections,math,io,unicodedata
P=Path(__file__).resolve().parent;D=P.parents[1]/'docs/data'
sources=json.loads((D/'sources.json').read_text())
def witness(c):
 return 'Vālmīki CE' if c.startswith('ce-') else 'Vālmīki received' if c.startswith('val') else 'Adhyātma' if c.startswith('adh') else 'Ānanda SAT' if c.startswith('an') else 'Ānanda print/OCR'
# Lexical stems, not an exhaustive semantic or metrological search.
terms={
'celestial':r'सूर्य|रवि|भानु|भास्कर|अर्क|आदित्य|चन्द्र|चंद्र|शशि|शशाङ्क|इन्दु|नक्षत्र|तारा|ज्योतिष|दिवाकर|दिनकर|sūry|ravi|bhānu|bhāskar|arka|āditya|candra|śaśi|śaśāṅk|indu|nakṣatr|tārā|jyoti|divākar|dinakar',
'duration':r'मुहूर्त|muhūrt|निमेष|nimeṣ|घटिक|घटी|ghaṭik|ghaṭī|नाडिक|नाडी|nāḍik|nāḍī|यामार्ध|यामत्रय|यामद्वय|यामचतुर्|पूर्वयाम|yāmārdh|yāmatray|yāmadvay|yāmacatur|pūrvayām|प्रहरद्वय|चतुर्थप्रहर|praharadvay|caturthaprahar|अर्धरात्र|ardharātr',
'length':r'योजन|yojan|क्रोश|kroś|अङ्गुल|अंगुल|aṅgul|aṃgul|हस्त|hasta',
'turning':r'विषुव|viṣuv|उत्तरायण|दक्षिणायन|uttarāyaṇ|dakṣiṇāyan|वृद्धतरायाम|vṛddhatarāyām|दिवसार्ध|दिनार्ध|divasārdh|dinārdh|दिवामान|रात्रिमान|दिनमान|divāmān|rātrimān|dinamān',
'shadow':r'छाया|च्छाया|chāyā|cchāyā|शङ्कु|शंकु|śaṅku|śaṃku|मध्याह्न|madhyāhn',
'clock':r'घटिक|घटी|ghaṭik|ghaṭī|dhaṭīmayī|नाडिक|नाडी|nāḍik|nāḍī|यामद्वय|yāmadvay|प्रहरद्वय|praharadvay|चतुर्थप्रहर|caturthaprahar'}
rx={k:re.compile(v,re.I) for k,v in terms.items()}
records={};stats={};hits=[]
for s in sources:
 c=s['id'];w=witness(c); st=stats.setdefault(w,{'units':0,'candidates':0,'families':collections.Counter()})
 for ordinal,(ch,r,t) in enumerate(json.load(gzip.open(D/s['file'])),1):
  records[c,r]=t;st['units']+=1
  f={k for k,p in rx.items() if p.search(unicodedata.normalize('NFC',t))}
  fam=[]
  if {'celestial','duration'}<=f:fam.append('celestial_time')
  if {'length','duration'}<=f:fam.append('distance_time')
  if {'shadow','length'}<=f:fam.append('shadow_length_or_homonym')
  if 'turning' in f:fam.append('turning_or_duration')
  if 'clock' in f:fam.append('clock_terms')
  if fam:
   st['candidates']+=1;st['families'].update(fam);hits.append([w,c,ch,r,ordinal,';'.join(fam),t.replace('\n',' / '),hashlib.sha256(t.encode()).hexdigest()])
out=io.StringIO();wr=csv.writer(out,delimiter='\t',lineterminator='\n');wr.writerow(['witness','collection','chapter','native_ref','ordinal','lexical_families','original_sanskrit','sha256']);wr.writerows(hits)
(P/'quantitative_motion_candidates.tsv.gz').write_bytes(gzip.compress(out.getvalue().encode(),mtime=0))
rows=[]
def add(c,r,event,people,kind,grade,a,register=False):
 t=records[c,r];rows.append(dict(id=f'QM{len(rows)+1:02d}',witness=witness(c),collection=c,ref=r,event=event,characters=people,kind=kind,grade=grade,sanskrit=t.replace('\n',' / '),assessment=a,sha256=hashlib.sha256(t.encode()).hexdigest(),register=register))
for c,refs in [('ce-4',[f'R_4.041.{i:03d}' for i in (35,36,37,38)]),('val-rec-4',[f'4.42.{i}' for i in (41,42,43,44)])]:
 for i,(r,a) in enumerate(zip(refs,['Western twilight and Meru; ritual homage context.','Sun becomes invisible and goes to setting mountain.','10,000 yojanas per half muhūrta; text-local linear interval and rate, not angular speed.','Mountain summit dwelling; no orbital radius or calibrated arc.'])):
  add(c,r,'west_search_solar_motion','sugriva','solar motion','native distance-time' if i==2 else 'cosmographic context',a,True)
for c,refs in [('an_sat',[f'1.10.{i}@1:{100+i-1}' for i in (1,2,3,4,5,6,7,8)] + ['1.10.18@1:117','1.10.19@1:118']),('pr-1-20',[f'13.{i}' for i in (101,102,103,104,105,106,107,108)])]:
 for i,r in enumerate(refs):
  a=['Daily/continual Meru circumambulation of Sun with stellar entourage; no angular radius.',
     'Vindhya grows, obstructs path; mythic cause, not observed solar station.',
     'Sun rises in Yama/southern direction, finds route obstructed; no angle.',
     'Two thousands + two hundreds + two yojanas in half a nimeṣa, subject Sun in context; normal motion, not ray propagation.',
     'Eastern and northern people afflicted by fierce rays after unspecified time.',
     'Western and southern people sleepy; sky with stars and grahas. Regional contrast, no duration or latitudes.',
     'Daily ritual disrupted; narrative consequence, not a time ladder.',
     'Gods call Agastya; narrative response, not astronometric.'][i] if i<8 else ['Aruṇa urges horses; course resumes.','World regains normality with Sun motion as before.'][i-8]
  add(c,r,'vindhya_solar_obstruction','agastya','solar motion / direction','native distance-time' if i==3 else 'mythic cosmographic context',a.strip(),i in (0,3,4,5,8,9))
for c,refs in [('ce-3',[f'R_3.015.{i:03d}' for i in (1,8,10,12,19)]),('val-rec-3',[f'3.16.{i}' for i in (1,8,10,12,19)])]:
 for i,(r,a) in enumerate(zip(refs,['Hemanta begins after Śarad.','Sun serves southern quarter; northern quarter lacks radiance.','Noon sunlight pleasant; shade/water unpleasant, thermal not gnomon.','Nights have longer watches; triyāmā is night wording, not a numerical measured duration.','Morning weak, noon pleasant, pale-red sunlight; thermal and visual rather than altitude.'])):
  add(c,r,'hemanta_season','rama_dasharathi;laksmana','season / day-night','qualitative',a,i in (2,4))
for c,r in [('ce-5','R_5.001.069'),('val-rec-5','5.1.76')]:
 add(c,r,'hanuman_ocean_crossing','hanuman','shadow footprint','native dimensions','10 yojanas wide and 30 long footprint on water. 3:1 aspect, not gnomon height-to-shadow ratio; orientation not stated.')
for c,r,a in [('adh-4','4.3.27','Ghaṭīyantra simile for repeated rebirth; no clock calibration or stated astronomy instrument.'),('adh-4','4.5.9','Śarad seen, search delayed; seasonal label only, no solstitial date.')]:
 add(c,r,'season_or_device','rama_dasharathi','device / season','simile / qualitative',a,True)
for c,r,a in [('an-2','2.4.6@1:6','Puṣya election in pūrvayāma; no measured starting clock or angular position.'),('pr-21-40','23.6','Same first-watch election in printed/OCR witness; independent reading.'),('an-2','2.4.57@1:57','Two yāmas of night elapsed during music/dance, then sleep; no total night duration.'),('pr-21-40','23.58','Grouped OCR verse 57 included; two yāmas of night, no measured night length.'),('an-3','3.6.48@1:47','Fourth prahara assembly; no stated conversion or endpoint.'),('an-3','3.6.50@1:49','Two night praharas elapsed during narration; no total night duration.'),('pr-21-40','35.48','Fourth prahara assembly; printed root.'),('pr-21-40','35.50','Two night praharas elapsed, printed root.'),('an-2','2.5.74@1:74','Ghaṭīyantra among entertainments in hall; no instrument specification.'),('an-2','2.8.31@1:31','Sound from ghaṭīyantra with instruments and bells; no clock reading.'),('pr-21-40','24.74','Ghaṭīyantra among hall entertainments; OCR.'),('pr-21-40','27.31','Ghaṭīyantra sound; OCR.'),('pr-manohara','120.23','Caitra tīrtha-deities at water, religious practice.'),('pr-manohara','120.24','Sunrise until six ghaṭikās ritual window; no stated end azimuth, day length, or unit ladder.'),('pr-132-154','141.10','11 days, 11 ghaṭikās and 11 palas of reign; mixed-duration statement, not conversion.'),('pr-132-154','148.44','11 months, days, nāḍīs and palas; mixed duration, not interchangeability or conversion.')]:
 add(c,r,'ananda_timekeeping','','timekeeping','ritual / narrative timing',a,True)
# Finish the focused candidate concordance (selected context rows also remain).
residual=[
('ce-1','R_1.059.018','Triśaṅku falls in myth; śaṅku is part of personal name.'),
('ce-2','R_2.074.016','Auspicious unnamed nakṣatras/muhūrtas for encampment.'),
('ce-2','R_2.110.011','Rohiṇī–Moon association in fidelity speech; CE affirmative dṛśyate vs received negative, not a measured interval.'),
('ce-3','R_3.042.007','Disappearing/reappearing deer compared with Moon through clouds; muhūrta applies to deer.'),
('ce-4','R_4.012.004','Arrow travel, no solar distance.'),
('ce-4','R_4.052.010','Vānara exit from cavern in a nimeṣa-like instant, not stellar timing.'),
('ce-4','R_4.059.017','Sage leaves hermitage after muhūrta, no sky interval.'),
('ce-6','R_6.004.003','Vijaya muhūrta and Sun at middle; no measured solar altitude or interval.'),
('ce-6','R_6.008.008','Battle promise within muhūrta; no astronomical motion.'),
('val_rec','1.66.8','Nimi in genealogy, OCR false time match.'),
('an_sat','1.4.6@1:6','Auspicious muhūrta and royal journey; no metric.'),
('an_sat','1.7.3@1:100','Shadow Sītā and extended hand, not geometric shadow.'),
('an_sat','1.12.144@1:143','Six ghaṭikās threshold for discourse, not celestial motion.'),
('adh-4','4.2.48','Vāli unconscious for muhūrta, hasta hand, no sky interval.'),
('an-janma','5.6.22@1:22','Chariot kept a krośa away, midday arrival, not solar altitude.'),
('an-janma','5.8.58@1:58','Silence for muhūrta at Sītā earth-entry, not stellar timing.'),
('pr-janma','59.22','Krośa and midday narrative; no celestial measurement.'),
('pr-janma','62.58','Silence for muhūrta, no angular displacement.'),
('pr-vivaha','71.39','Wedding election service, no quantitative motion.'),
('pr-vivaha','71.40','Within year electional search; no annual solar arc or measured epoch.'),
('val-rec-2','2.14.25','Sunrise, auspicious unnamed nakṣatra/muhūrta, no angular position.'),
('val-rec-2','2.80.17','Encampment election, no measured interval.'),
('val-rec-2','2.118.11','Rohiṇī not seen without Moon even a muhūrta; rhetorical fidelity context and CE variant, not continuous observational test.'),
('val-rec-4','4.12.4','Arrow travel, no solar motion.'),
('val-rec-4','4.53.10','Cavern exit in instant, no astronometric measurement.'),
('val-rec-4','4.60.17','Sage exits after muhūrta.'),
('val-rec-6','6.4.3','Vijaya muhūrta and Sun at middle, no measured transit altitude.'),
('val-rec-6','6.8.8','Battle promise, not celestial motion.'),
('val-rec-6','6.68.3','Kumbhakarṇa burns/ceases in battle; no measured solar rate.'),
('val-rec-6','6.120.25','Divine closing/opening eyes correspond to night/day in praise; not terrestrial unit conversion.'),
('pr-1-20','16.144','Six ghaṭikās discourse threshold; no astronomical measurement.'),
('pr-21-40','23.9','Election to depart with Sītā, not measured time interval.'),
('pr-21-40','30.5','Auspicious election, no metric.'),
('pr-41-52','48.6','Domestic interval, not sky motion.'),
('pr-93-109','98.25','Physician examines nāḍī (pulse), not time unit.'),
('pr-93-109','100.54','Narrative house visits per ghaṭikā; no sky angle; next line gives nominal night length.'),
('pr-93-109','100.55','triṃśaddhaṭīmayī rātri: apparent 30-ghaṭī night (OCR dhaṭī; preceding ghaṭikā supports reading); future Kṛṣṇa narrative, not measured seasonal night.'),
('pr-132-154','145.60','Twelfth ghaṭikā departure narrative, no sky position.')]
for c,r,a in residual:
 add(c,r,'quantitative_screen','','candidate adjudication','nonmetric / contextual',a,r in ('100.55','100.54'))
add('pr-93-109','100.58','krishna_future_narrative','krishna','night duration context','source-local context','Explicit Dvāpara Kṛṣṇa manifestation; not Rāma lifetime or natal event.',True)
add('pr-93-109','100.56','krishna_future_narrative','krishna','night duration context','source-local context','Desire for night extension to permit sleep: nominal clock in narrative, no seasonal anchor.',True)
add('ce-6','R_6.105.022','divine_body_praise','rama_dasharathi','time metaphor','not a unit ladder','Divine closing/opening eyes as night/day; no definition of ordinary terrestrial nimeṣa.',True)
covered={(x['collection'],x['ref']) for x in rows}
assert all((x[1],x[3]) in covered for x in hits),[(x[1],x[3]) for x in hits if (x[1],x[3]) not in covered]
# Model only: v=L/T; R unknown. Arc θ=L/R, or straight chord θ=2 asin(L/(2R)).
# Hypothetical normalized radii in units of the observed distance, not physical radii.
geom=[]
for ratio in (1,2,10,100):
 geom.append(dict(radius_over_distance=ratio,arc_deg=math.degrees(1/ratio),chord_deg=math.degrees(2*math.asin(1/(2*ratio)))))
assert geom[0]['arc_deg']>geom[-1]['arc_deg']
# Native unit arithmetic, no inter-work conversion or equality.
rates=[dict(work='Vālmīki CE / received',distance=10000,interval='1/2 muhūrta',rate=20000,unit='yojana/muhūrta',conditional_circumference='20000 × M yojana (M = muhūrtas per assumed uniform circuit)'),
       dict(work='Ānanda SAT / print',distance=2202,interval='1/2 nimeṣa',rate=4404,unit='yojana/nimeṣa',conditional_circumference='4404 × N yojana (N = nimeṣas per assumed uniform circuit)')]
assert rates[0]['rate']==2*rates[0]['distance'] and rates[1]['rate']==2*rates[1]['distance']
fp=P/'event_facts.tsv';old=list(csv.DictReader(fp.open(encoding='utf-8'),delimiter='\t'));keys=list(old[0]);old=[x for x in old if not re.fullmatch(r'QM\d+',x['fact_id'])]
ws={'Vālmīki CE':'VAL_CE','Vālmīki received':'VAL_REC','Adhyātma':'ADH','Ānanda SAT':'AN_SAT','Ānanda print/OCR':'AN_PR'}
existing={(x['witness'],x['native_ref']) for x in old};new=[]
for x in rows:
 pair=(ws[x['witness']],x['ref'])
 if not x['register'] or pair in existing:continue
 existing.add(pair);new.append(dict(fact_id=x['id'],witness=pair[0],native_ref=pair[1],event_id=x['event'],characters=x['characters'],category='quantitative_motion_context',original_sanskrit_key=x['sanskrit'],interpretation=x['assessment'],status=x['grade']))
with fp.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(old+new)
res=dict(version='1.30',units=sum(v['units'] for v in stats.values()),collections=len(sources),candidates=len(hits),reviewed=len(rows),coverage=stats,rows=rows,new_event_records=len(new),total_event_records=len(old)+len(new),native_rates=rates,geometry=geom,all_candidates_reviewed=True,night_clock={'ref':'Ānanda print/OCR 100.55','night_ghati_candidate':30,'literal':'triṃśaddhaṭīmayī','status':'OCR, contextual future Kṛṣṇa narrative, no season/day total','formula':'tan φ tan δ = cos(π × 30 / G), if G is total equal-length ghaṭīs in a full day and ideal horizon; G not supplied here.'},metric_angular_inputs=0,birth_delta='No change to any of the 50 natal entries.')
(P/'quantitative_motion_results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
with (P/'quantitative_motion_reviewed.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
print({k:res[k] for k in ['units','collections','candidates','reviewed','new_event_records','total_event_records','metric_angular_inputs']})
print(stats)
