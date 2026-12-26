"""Stellar name inventory and source-local sequence candidates, v1.27.
Lexical coverage is not semantic authentication. No epoch, current stellar positions or constants."""
from pathlib import Path
import csv,gzip,json,hashlib,re,io,unicodedata,collections
P=Path(__file__).resolve().parent; D=P.parents[1]/'docs/data'
# Search labels only; dictionary ordering is NOT a reconstructed stellar sequence.
terms={
'Aśvinī/Āśvinī (month or star)':r'अश्विनी|अश्विनि|आश्विनी|[aā]śvin[īi]', 'Bharaṇī':'भरणी|भरणि|bharaṇ[īi]',
'Kṛttikā':'कृत्तिक|कृतिक|kṛttik|kṛtik','Rohiṇī':'रोहिण|रोहिन|rohiṇ|rohin',
'Mṛgaśīrṣa':'मृगशिर|मृगशीर्ष|mṛgaśir|mṛgaśīrṣ|mṛgaśīr', 'Ārdrā':'आर्द्रा|आर्द्र|ārdr',
'Punarvasu':r'पुनर्वसु|पुनर्वसू|पुनर्वस्व|punar\s*vas[uūv]', 'Puṣya/Tiṣya':'पुष्य|तिष्य|puṣy|tiṣy',
'Āśleṣā':'आश्लेष|अश्लेष|āśleṣ|aśleṣ','Maghā':'मघा|मघास्|मखा|maghā|makhā',
'Phalgunī (unspecified)':'फल्गुन|फाल्गुन|phalgun|phālgun',
'Pūrva Phalgunī':r'पूर्व[ाे]?\s*(?:फल्गुन|फाल्गुन)|pūrv[aāe]?\s*(?:phalgun|phālgun)',
'Uttara Phalgunī':r'उत्तर[ाे]?\s*(?:फल्गुन|फाल्गुन)|(?:फल्गुन|फाल्गुन)[^।॥]{0,18}उत्तर|uttar[aāe]?\s*(?:phalgun|phālgun)|(?:phalgun|phālgun)[^/|]{0,14}uttar',
'Hasta':'हस्त|hasta','Citrā':'चित्रा|citrā','Svātī':'स्वाति|स्वाती|svāt[iī]',
'Viśākhā':'विशाख|viśākh','Anurādhā':'अनुराध|अनूराध|anurādh|anūrādh',
'Jyeṣṭhā':'ज्येष्ठा|jyeṣṭhā','Mūla':'मूल|mūla',
'Āṣāḍhā (unspecified)':'आषाढ|आषाढ़|āṣāḍh','Pūrva Āṣāḍhā':r'पूर्व[ाे]?\s*आषाढ|pūrv[aāe]?\s*āṣāḍh','Uttara Āṣāḍhā':r'उत्तर[ाे]?\s*आषाढ|uttar[aāe]?\s*āṣāḍh',
'Abhijit':'अभिजि|abhiji','Śravaṇa':'श्रवण|śravaṇ','Dhaniṣṭhā':'धनिष्ठ|धनिष्|श्रविष्ठ|dhaniṣṭh|śraviṣṭh',
'Śatabhiṣaj':'शतभिष|शतभिषज|शततार|śatabhiṣ|śatatāra',
'Proṣṭhapadā/Bhādrapadā (unspecified)':'प्रोष्ठपद|प्रौष्ठपद|भाद्रपद|proṣṭhapad|prauṣṭhapad|bhādrapad',
'Pūrva Proṣṭhapadā':r'पूर्व[ाे]?\s*(?:प्रोष्ठपद|भाद्रपद)|pūrv[aāe]?\s*(?:proṣṭhapad|bhādrapad)',
'Uttara Proṣṭhapadā':r'उत्तर[ाे]?\s*(?:प्रोष्ठपद|भाद्रपद)|uttar[aāe]?\s*(?:proṣṭhapad|bhādrapad)',
'Revatī':'रेवती|रेवति|revat[iī]',
'Dhruva':'ध्रुव|dhruv','Saptarṣi':r'सप्तर्ष|सप्तऋष|saptarṣ|sapta\s*ṛṣ',
'Arundhatī':'अरुन्धत|अरुंधत|arundhat|aruṃdhat','Vasiṣṭha':'वसिष्ठ|वशिष्ठ|vasiṣṭh|vaśiṣṭh',
'Agastya':'अगस्त्य|अगस्ति|agast[yai]','Triśaṅku':'त्रिशङ्क|त्रिशंक|triśa[ṅṃ]k',
'Airāvata':'ऐरावत|airāvat','Brahmarāśi':'ब्रह्मराश|brahmarāś','Meru':'मेरु|meru',
'Aditi/sarpa/Bārhaspatya titles':r'अदितिदैवत|अदितिदैवत्य|सर्पदैवत|सार्प|बार्हस्पत|aditidaivat|sarpadaivat|sārpa|bārhaspat',
'Nakṣatra/ṛkṣa':'नक्षत्र|ऋक्ष|nakṣatra|ṛkṣa','Tārā/jyotis':'तारा|तारक|ज्योतिष|ज्योति|tārā|tārak|jyoti'
}
motion=r'अद्य|श्वः|श्वस्|तृतीये|पूर्वं|पूर्वम्|अनन्तर|उदय|उदित|अस्तम|प्रदक्षिण|परिक्रम|अनुग|अनुयास|आक्रम|अभ्येत्य|युज|योग|योक्ष्य|समन्वित|गत|चर|भाति|प्रकाश|स्पृष्ट|adya|śva[ḥs]|tṛtīye|pūrvam|pūrvaṃ|anantara|udaya|udita|astam|pradakṣiṇ|parikram|anuga|anuyās|ākrama|abhyetya|yuj|yoga|yokṣy|samanvit|gata|cara|bhāti|prakāś|spṛṣṭ'
rx={k:re.compile(v,re.I) for k,v in terms.items()}; mr=re.compile(motion,re.I)
src=json.loads((D/'sources.json').read_text()); records={}; hits=[]; stats={}
def work(c):
 return 'Vālmīki CE' if c.startswith('ce-') else 'Vālmīki received' if c=='val_rec' or c.startswith('val-rec-') else 'Adhyātma' if c.startswith('adh') else 'Ānanda SAT' if c.startswith('an') else 'Ānanda print/OCR'
for s in src:
 c=s['id']; w=work(c); stat=stats.setdefault(w,{'units':0,'candidates':0,'motion_cooccurrences':0,'names':collections.Counter()})
 rows=json.load(gzip.open(D/s['file'])); stat['units']+=len(rows)
 for i,(ch,r,t) in enumerate(rows,1):
  records[c,r]=t
  n=unicodedata.normalize('NFC',t); found=[k for k,v in rx.items() if v.search(n)]
  if not found:continue
  m=bool(mr.search(n));stat['candidates']+=1;stat['motion_cooccurrences']+=m;stat['names'].update(found)
  hits.append([w,c,ch,r,i,';'.join(found),str(m).lower(),t.replace('\n',' / '),hashlib.sha256(t.encode()).hexdigest()])
out=io.StringIO();cw=csv.writer(out,delimiter='\t',lineterminator='\n');cw.writerow(['witness','collection','chapter','native_ref','ordinal','lexical_labels','motion_or_time_cooccurrence','original_sanskrit','sha256']);cw.writerows(hits)
(P/'stellar_sequence_candidates.tsv.gz').write_bytes(gzip.compress(out.getvalue().encode(),mtime=0))
if __name__=='__main__' and __import__('sys').argv[1:]==['--candidates']:
 print('units',sum(x['units'] for x in stats.values()),'candidates',len(hits))
 for w,s in stats.items():print(w,s['candidates'],s['motion_cooccurrences'])
 for row in hits:
  names=set(row[5].split(';'))-{'Hasta','Mūla','Vasiṣṭha','Meru','Dhruva','Tārā/jyotis','Nakṣatra/ṛkṣa','Ārdrā','Jyeṣṭhā'}
  if len(names)>=3 or (len(names)>=2 and row[6]=='true'):print(row[1],row[3],';'.join(sorted(names)),row[7][:250])

# Selected high-specificity original records, including re-adjudications and new source-local leads.
# Each entry is a root snapshot, not a new observation merely by being listed.
spec=[]
def add(c,r,labels,kind,meaning,event,characters):
 spec.append((c,r,labels,kind,meaning,event,characters))
for c,r1,r2,r3,r4,r5,r6,r7,r8,r9,r10,r11 in [
 ('CE','R_1.070.024','R_2.004.021','R_6.004.004','R_6.059.023','R_6.015.022','R_4.062.015','R_5.055.001','R_5.055.002','R_6.004.043','R_1.036.028','R_2.023.008'),
 ('REC','1.71.24','2.4.21','6.4.5','6.71.24','6.22.72','4.63.15','5.57.1','5.57.2','6.4.49','1.37.28','2.26.9')]:
 a,b,d,e,f,g,h,i,j,k,l= ('ce-1','ce-2','ce-6','ce-6','ce-6','ce-4','ce-5','ce-5','ce-6','ce-1','ce-2') if c=='CE' else ('val_rec','val-rec-2','val-rec-6','val-rec-6','val-rec-6','val-rec-4','val-rec-5','val-rec-5','val-rec-6','val_rec','val-rec-2')
 add(a,r1,'Maghā;Uttara Phalgunī','ordered election','Today Maghā, third day Uttara Phalgunī. No intervening mansion explicitly named; inclusive ordinal or exact elapsed time not fixed.','wedding_election','rama_dasharathi;laksmana;bharata;satrughna')
 add(b,r2,'Punarvasu;Puṣya','ordered lunar prediction','Moon today Punarvasu before Puṣya; predicted Puṣya tomorrow. Named temporal order, no metric angle.','coronation_election','rama_dasharathi;dasharatha')
 add(d,r3,'Uttara Phalgunī;Hasta','ordered election','Today Uttara Phalgunī, tomorrow Hasta; lunar agent conditional, no observed angle.','lanka_departure','rama_dasharathi;sugriva')
 add(e,r4,'Punarvasu','pair geometry simile','Full Moon within Punarvasu compared with a rākṣasa face between earrings in dialogue of Rāma and Vibhīṣaṇa. Interior relation only; no observed Moon or separation.','battle_simile','rama_dasharathi;vibhisana')
 add(f,r5,'Svātī','path simile','Bridge compared to Svātīpatha in sky; no identification with ecliptic or equator.','bridge_simile','nala')
 add(g,r6,'Abhijit','direction ambiguity','abhijidabhimukhāṃ diśam: direction toward Abhijit, sense not resolved as star/time/victory. No bearing or star coordinates.','search_direction','hanuman;angada')
 add(h,r7,'Tiṣya;Śravaṇa','poetic catalogue','Sky as ocean; enumeration not an ordered stellar traversal.','hanuman_sky','hanuman')
 add(i,r8,'Punarvasu;Airāvata;Svātī','poetic catalogue','Sky as ocean; no physical order or modern Airāvata identity.','hanuman_sky','hanuman')
 add(j,r9,'Dhruva;paramarṣayaḥ;Brahmarāśi','circumambulation ambiguity','Steady/rightward shining around Dhruva plausible; paramarṣayaḥ not explicit seven; no pole altitude or rotation rate.','march_sky','laksmana')
 add(k,r10,'Kṛttikā','mythic group','Milk of Kṛttikās; CE explicitly six; received snapshot partial. No stellar angle or motions.','skanda_birth','skanda')
 add(l,r11,'Puṣya;Bārhaspatya','reported calendar variant','CE na / received anu reading; priestly report, not a direct timed Moon sighting or unambiguous Jupiter placement.','coronation_election','sita;rama_dasharathi')
add('val-rec-6','6.76.14','Viśākhā','pair geometry simile','Full Moon between two Viśākhās compared with monkey between Śoṇitākṣa and Prajaṅgha; no observed conjunction.','battle_simile','angada;sonitaksa;praj angha'.replace(' ',''))
add('ce-1','R_1.017.010','Proṣṭhapadā','birth simile','Princes compared to Proṣṭhapadās in radiance; not natal location.','royal_birth_simile','rama_dasharathi;laksmana;bharata;satrughna')
add('val-rec-7','7.15.16','Śukra;Proṣṭhapadā','ambiguous named attendants','Dhanādhyakṣa surrounded by Śukra and Prauṣṭhapadā pair / treasures; context not a measured sky observation.','kubera_scene','kubera')
add('val_rec','1.18.9','Aditi-daivatya','natal label','Aditi-deity star explicitly named by deity title; Punarvasu mapping conditional on prior external comparator.','rama_birth','rama_dasharathi')
add('val_rec','1.18.14','Puṣya','natal label','Bharata Puṣya birth; no coordinates.','bharata_birth','bharata')
add('adh','1.3.14','Punarvasu','natal label','Punarvasu and bright Navamī; independent natal constraint.','rama_birth','rama_dasharathi')
add('adh-7','7.1.7','Saptarṣi','human sages','Named human visitors, no celestial orbit.','sages_visit','rama_dasharathi')
add('an_sat','1.10.15@1:15','Śravaṇa;Aśvinī/Āśvinī','calendar anchor','Śukla Daśamī associated with Śravaṇa, Vijaya muhūrta in adjacent line; aśvinī vs āśvinī variant. Do not read two simultaneous nakṣatras.','lanka_departure','rama_dasharathi;sugriva;hanuman')
add('pr-1-20','13.15','Śravaṇa;Āśvinī','calendar anchor','Āśvinī qualifies bright Daśamī; likely month/adjectival date; Śravaṇa explicit ṛkṣa. Independent print witness, no source import.','lanka_departure','rama_dasharathi;sugriva;hanuman')
add('an_sat','1.13.162@1:161','Maghā','natal label','Hanumān Maghā birth alternative; not a second observation of departure.','hanuman_birth_A','hanuman')
add('pr-1-20','18.162','Maghā','natal label','Independent print textual witness of alternative.','hanuman_birth_A','hanuman')
add('an-2','2.4.6@1:6','Puṣya','travel election','Puṣya first-watch travel election, no relation to earlier Śravaṇa event assumed.','pilgrimage_election','rama_dasharathi')
add('pr-21-40','23.6','Puṣya','travel election','Independent print witness of Puṣya election.','pilgrimage_election','rama_dasharathi')
add('pr-manohara','118.96','Punarvasu','natal passage','Manohara 9 natal passage, prākpakṣa; independent chart.','rama_birth_manohara_9','rama_dasharathi')
add('pr-manohara','121.4','Punarvasu','natal passage','Manohara 12 independent natal passage.','rama_birth_manohara_12','rama_dasharathi')
add('pr-manohara','114.3','Punarvasu','ritual preference','Favourite nakṣatra of Rāghava; not a measured position.','ritual_preference','rama_dasharathi')
add('pr-93-109','98.32','Puṣya','calendar anchor','Royal daily pañcāṅga, bright Daśamī and Puṣya; distinct from Laṅkā departure.','royal_daily_clock','rama_dasharathi')
# Reuse independently attested non-sequence associations and directional contexts.
for c,r,labels,kind,meaning,event,chars in [
 ('ce-6','R_6.004.045','Viśākhā','paired stars','Dual Viśākhe prakāśete, unobscured pair; no angular distance.','march_sky','laksmana'),
 ('val-rec-6','6.4.51','Viśākhā','paired stars','Received dual paired Viśākhā, no angle.','march_sky','laksmana'),
 ('ce-6','R_6.090.027','Rohiṇī','graha association','Budha encroaches on Rohiṇī, not measured contact.','battle_omen','rama_dasharathi'),
 ('ce-6','R_6.090.030','Viśākhā','graha association','Mars stands after encroaching on Viśākhā.','battle_omen','rama_dasharathi'),
 ('val-rec-battle-supp','6.103.33','Viśākhā','graha association','Independent received Mars–Viśākhā.','battle_omen','rama_dasharathi'),
 ('ce-6','R_6.004.046','Mūla','graha association','Mūla touched by Dhūmaketu, no measured occultation.','march_sky','laksmana'),
 ('val-rec-6','6.4.52','Mūla','graha association','Received Mūla and Dhūmaketu, no measured gap.','march_sky','laksmana'),
 ('ce-1','R_1.059.020','Saptarṣi','cosmography','Other seven ṛṣis of southern course; no metric pole.','trishanku_creation','visvamitra;trishanku'),
 ('val_rec','1.60.21','Saptarṣi','cosmography','Independent southern sages.','trishanku_creation','visvamitra;trishanku'),
 ('ce-1','R_1.059.031','Triśaṅku','cosmography','Inverted Triśaṅku amidst lights, no coordinates.','trishanku_creation','visvamitra;trishanku'),
 ('val_rec','1.60.32','Triśaṅku','cosmography','Lights follow king; partial received verse, no rate.','trishanku_creation','visvamitra;trishanku'),
 ('pr-manohara','113.49','Arundhatī','ritual direction','Northwest invocation, not star azimuth.','ritual_invocation','arundhati'),
 ('ce-1','R_1.001.024','Rohiṇī','simile','Sītā follows Rāma as Rohiṇī follows Moon, no motion measurement.','exile_simile','sita;rama_dasharathi'),
 ('ce-3','R_3.044.009','Citrā','simile','Śanaiścara and Citrā used as comparison, no actual timed placement.','sita_abduction_simile','sita;ravana'),
 ('an_sat','1.5.22@1:22','Dhruva','theology','Dhruvatva granted to Uttānapāda son, no polar vector.','dhruva_story','dhruva'),
 ('pr-1-20','5.22','Dhruva','theology','Independent OCR Dhruvatva, no polar vector.','dhruva_story','dhruva')]:
 add(c,r,labels,kind,meaning,event,chars)
evidence=[]
for n,(c,r,labels,kind,meaning,event,chars) in enumerate(spec,1):
 t=records[c,r]
 evidence.append(dict(id=f'ST{n:02}',witness=work(c),collection=c,ref=r,stars=labels,kind=kind,assessment=meaning,event=event,characters=chars,sanskrit=t.replace('\n',' / '),sha256=hashlib.sha256(t.encode()).hexdigest()))
# Temporal constraints only (not a claim of metric adjacency). For a local non-wrapping
# comparison of labels, two chains supply three explicit edges (four ordered pairs after transitive closure).
import itertools
from fractions import Fraction as F
edges=[('Punarvasu','Puṣya'),('Maghā','Uttara Phalgunī'),('Uttara Phalgunī','Hasta')]
nodes=sorted(set(itertools.chain.from_iterable(edges)))
orders=[list(p) for p in itertools.permutations(nodes) if all(p.index(a)<p.index(b) for a,b in edges)]
assert len(orders)==10
graphs=[]
for w in ['Vālmīki CE','Vālmīki received']:
 es=[dict(source=a,target=b,ref=e['ref'],evidence=e['id'],grade=e['kind']) for a,b,e in zip([x[0] for x in edges],[x[1] for x in edges],[next(x for x in evidence if x['witness']==w and x['stars']==z) for z in ['Punarvasu;Puṣya','Maghā;Uttara Phalgunī','Uttara Phalgunī;Hasta']])]
 graphs.append(dict(witness=w,edges=es,linear_orders=orders,comment='Only under an additional shared non-wrapping local order assumption; temporal predictions do not prove global cyclic or angular adjacency.'))
# New conditional comparator reuses the existing 27 equal-sector, 30 equal-tithi hypothesis.
width=F(40,3); moon=(21*width,22*width); sun=(moon[0]-120,moon[1]-108)
assert moon==(F(280),F(880,3)) and sun==(F(160),F(556,3))
phase={'moon':['280','880/3'],'sun':['160','556/3'],'sun_display':'160°00′–185°20′','moon_display':'280°00′–293°20′','caveat':'Conditional standard equal sectors and Daśamī elongation [108°,120°); Śravaṇa must be Moon’s mansion. Not a measured Sun sector or a birth chart.'}
clues=[dict(x,source=e['ref'],witness=e['witness'],id=e['id']) for e in evidence if e['kind']=='calendar anchor' and e['event']=='lanka_departure' for x in [phase]]
coverage={w:dict(s,names=dict(s['names'])) for w,s in stats.items()}
result=dict(version='1.27',units=sum(x['units'] for x in stats.values()),collections=len(src),candidate_units=len(hits),coverage=coverage,labels=list(terms),reviewed=evidence,graphs=graphs,conditional_departure=clues,metric_inputs=0,stages=[
 ['Celestial equator','Not solved','Dhruva/paramarṣayaḥ possible pole, no measured altitude or equatorial circle.'],
 ['Solar path','Qualitative','Winter direction and Svātīpatha simile do not identify a calibrated great circle.'],
 ['Stellar–equinoctial frame','Partial order only','Two local temporal chains in each Vālmīki witness; no calibrated offset.'],
 ['Obliquity','Unknown','Rotations and variable tilt remain compatible; no metric observations.'],
 ['Graha/Nakṣatra coordinates','Conditional only','Śravaṇa–Daśamī co-event creates a new phase envelope, not actual coordinates.'],
 ['Independent birth charts','Unchanged','No new natal measurements; do not move departure position to birth.']])
(P/'stellar_sequence_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (P/'stellar_sequence_reviewed.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=evidence[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(evidence)
# Append only specific new verse/assessment records, not a duplicate of §31/34.
new_kinds={'pair geometry simile','path simile','direction ambiguity','reported calendar variant','ambiguous named attendants'}
new=[e for e in evidence if e['kind'] in new_kinds or (e['event']=='lanka_departure' and e['kind']=='calendar anchor')]
# source-local metadata for reviewed event register; idempotent rewrite
fp=P/'event_facts.tsv'
with fp.open(encoding='utf-8') as f: old=list(csv.DictReader(f,delimiter='\t'))
keys=list(old[0]);old=[x for x in old if not re.fullmatch(r'ST\d+',x['fact_id'])]
ws={'Vālmīki CE':'VAL_CE','Vālmīki received':'VAL_REC','Ānanda SAT':'AN_SAT','Ānanda print/OCR':'AN_PR','Adhyātma':'ADH'}
for e in new:
 old.append(dict(fact_id=e['id'],witness=ws[e['witness']],native_ref=e['ref'],event_id=e['event'],characters=e['characters'],category='stellar_sequence_'+e['kind'].replace(' ','_'),original_sanskrit_key=e['sanskrit'],interpretation=e['assessment'],status=e['kind']))
with fp.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(old)
result['new_event_records']=len(new);result['total_event_records']=len(old)
(P/'stellar_sequence_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('new event records',len(new), 'total',len(old))
print('units',result['units'],'candidates',len(hits),'selected root records',len(evidence),'motion/time candidates',sum(s['motion_cooccurrences'] for s in stats.values()),'orders',len(orders))
