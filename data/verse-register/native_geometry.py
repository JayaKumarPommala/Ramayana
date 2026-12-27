"""v1.32 complete lexical screen of indexed Sanskrit collections; targeted contextual adjudication.
No imported astronomical constants or year search. Geometry uses only circle mathematics."""
import csv,gzip,io,json,re,hashlib,math
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent;D=P.parents[1]/'docs/data'
S=json.loads((D/'sources.json').read_text())
terms={
 'geometry':r'meru|मेरु|mānasottar|मानसोत्तर|udaya|उदय|astaṃ|अस्तं|astācal|अस्ताचल|paridhi|परिधि|vyāsa|व्यास|maṇḍal|मण्डल|मंडल|kakṣā|कक्षा|samavartul|समवर्तुल|puṣkaradvīp|पुष्करद्वीप|lokālok|लोकालोक',
 'time':r'nimeṣ|निमेष|nimeś|निमेश|unmeṣ|उन्मेष|muhūrt|मुहूर्त|muhurt|मुहुर्त|ghaṭik|घटिक|ghaṭī|घटी|dhaṭī|धटी|nāḍik|नाडिक|nāḍī|नाडी|nāḍī|नाड़ी|yāma|याम|prahara|प्रहर|kāṣṭhā|काष्ठा|kalā|कला|ahorātr|अहोरात्र|pala|पल',
 'period':r'parikram|परिक्रम|pradakṣiṇ|प्रदक्षिण|bhramaṇ|भ्रमण|parivart|परिवर्त|āvart|आवर्त|saṃvatsar|संवत्सर|saṁvatsar|parigam|परिगम|nityam|नित्यम्|dinadin|दिनदिन',
 'orbit':r'vikṣep|विक्षेप|krānti|क्रान्ति|क्रांति|kakṣā|कक्षा|kakṣyā|कक्ष्या|grahamārga|ग्रहमार्ग|paridhi|परिधि|vyāsa|व्यास|antarā|अन्तरा|dūra|दूर|yojan|योजन|ūrdhva|ऊर्ध्व|adhast|अधस्त|śara|शर',
 'limits':r'uttarāya|उत्तराय|dakṣiṇāya|दक्षिणाय|viṣuv|विषुव|saṃkrānti|संक्रान्ति|संक्रांति|sakrānti|सक्रान्ति|uttareṇa|उत्तरेण|dakṣiṇena|दक्षिणेन|uttarāṃ|उत्तरां|dakṣiṇāṃ|दक्षिणां|antaka|अन्तक|yāmyā|याम्या|hemanta|हेमन्त|śarad|शरद|visūry|विसूर्य|abhāskar|अभास्कर|makara|मकर',
 'celestial':r'sūry|सूर्य|ravi|रवि|bhānu|भानु|āditya|आदित्य|divākar|दिवाकर|dinakar|दिनकर|arka|अर्क|graha|ग्रह|nakṣatra|नक्षत्र|jyoti|ज्योति|tārā|तारा|candra|चन्द्र|चंद्र|śaśi|शशि|soma|सोम|bhāskar|भास्कर|vivasvat|विवस्वत|ṛkṣa|ऋक्ष|lohitāṅga|लोहिताङ्ग|bṛhaspati|बृहस्पति|śukra|शुक्र|budha|बुध|śanaiścar|शनैश्चर'
}
rx={k:re.compile(v,re.I) for k,v in terms.items()}
def witness(c):return 'VAL_CE' if c.startswith('ce-') else 'VAL_REC' if c.startswith('val') else 'ADH' if c.startswith('adh') else 'AN_SAT' if c.startswith('an') else 'AN_PR'
records={};hits=[];stats={}
for s in S:
 c=s['id'];w=witness(c);units=json.load(gzip.open(D/s['file']));stat=stats.setdefault(w,{'units':0,'collections':0,'candidate_units':0,'families':Counter()});stat['collections']+=1
 for i,(ch,r,t) in enumerate(units):
  records[c,r]=t;stat['units']+=1
  k={name for name,pat in rx.items() if pat.search(t)}
  # all terms in five families, including homonyms; no exclusion by context at candidate stage
  fam=k-{'celestial'}
  if fam:
   stat['candidate_units']+=1;stat['families'].update(fam)
   hits.append([w,c,ch,r,i+1,';'.join(sorted(fam)),'celestial' in k,t,units[i-1][2] if i and units[i-1][0]==ch else '',units[i+1][2] if i+1<len(units) and units[i+1][0]==ch else '',hashlib.sha256(t.encode()).hexdigest()])
def tswb(file,head,rows,compressed=False):
 b=io.StringIO();wr=csv.writer(b,delimiter='\t',lineterminator='\n');wr.writerow(head);wr.writerows(rows);data=b.getvalue().encode()
 file.write_bytes(gzip.compress(data,mtime=0) if compressed else data)
tswb(P/'native_geometry_candidates.tsv.gz',['witness','collection','chapter','native_ref','ordinal','families','celestial_hit','sanskrit','preceding_same_chapter','following_same_chapter','sha256'],hits,True)
# Targeted human adjudication of strong source-local statements, including controls.
review=[]
def add(c,r,topic,grade,claim,char='rama_dasharathi',event='native_geometry',reg=True):
 t=records[c,r];review.append(dict(id=f'NG{len(review)+1:02d}',witness=witness(c),collection=c,ref=r,topic=topic,grade=grade,claim=claim,characters=char,event=event,sanskrit=t.replace('\n',' / '),register=reg))
for c,refs in [('ce-4',['R_4.039.049','R_4.039.051','R_4.039.052','R_4.039.053','R_4.039.057','R_4.041.030','R_4.041.032','R_4.041.040','R_4.041.044','R_4.042.055','R_4.042.057']),('val-rec-4',['4.40.54','4.40.56','4.40.57','4.40.58','4.40.62','4.42.36','4.42.38','4.42.46','4.42.50','4.43.57','4.43.59'])]:
 claims=['Udaya mountain koṭi extent 100 yojanas, not solar diameter.','Saumanasa summit breadth 1, height 10 yojanas; local topography.','Viṣṇu steps from context of Saumanasa to Meru, not measured separation.','Sun goes round Jambūdvīpa by north; visibility at summit, no measured annual limit.','Eastern red twilight attributed to Sun and golden mountain (received extract may omit continuation).','60,000 golden mountains, count not distance.','Meru amid those mountains; relative position only.','Tree between Meru and Asta; no numerical bearing, chord or radius.','Sun dispels night darkness and proceeds to Asta; qualitative daily sequence.','Sunless territory illuminated by mountain radiance; not measured polar day.','Northern limit of expedition, not Sun’s maximum declination.']
 for r,a in zip(refs,claims):
  if c=='val-rec-4' and r in ['4.40.56','4.40.57','4.40.58','4.40.62']:a+=' Local extract is partial; missing continuation is not independently verified by this extract.'
  add(c,r,'Meru / solar limits','textual / cosmographic',a,'sugriva')
add('ce-2','R_2.022.003','time hierarchy','textual','Seasons, fortnights, months, years, nights, days and muhūrtas named together; no conversion ratios.','kausalya;rama_dasharathi')
add('val-rec-2','2.25.15','time hierarchy','textual','Six seasons; months, years, kalā and kāṣṭhā named, no arithmetic ladder; larger received blessing.','kausalya;rama_dasharathi')
add('val-rec-2','2.25.14','time hierarchy','textual','Day-night and two twilights named with stars and grahas; no duration ratio.','kausalya;rama_dasharathi')
add('adh-3','3.5.35','time hierarchy','native interval','Half prahara used as narrative battle duration; no conversion.','rama_dasharathi')
add('adh-6','6.9.57','time hierarchy','native interval','Three ahorātras in narrative; not prahara/day conversion.','laksmana')
add('adh-6','6.14.82','Meru / solar limits','simile','Rāma in aerial vehicle compared to Sun situated at Meru; no route or measure.','rama_dasharathi;bharata')
add('an-4','4.6.43@1:43','time hierarchy','native interval','One and a half yāmas of night elapsed; no total night length.')
add('an-2','2.4.6@1:6','time hierarchy','textual','Muhurta in first yāma with Puṣya; nested scheduling, no ratio.')
add('an-3','3.4.23@1:23','periods','textual','Nine grahas, six seasons and sixty saṃvatsaras invoked; no Jupiter or stellar period equation.')
add('pr-21-40','33.23','periods','OCR witness','Parallel nine grahas, six seasons, sixty saṃvatsaras; not a revolution table.')
add('an-vivaha','6.4.45@1:44','solar limits','ritual','Makara saṅkrānti listed among meritorious observances (OCR); does not equate sign entry with solstice.')
add('pr-vivaha','69.45','solar limits','OCR witness','Parallel damaged markarākhyā, ritual context; no angle or solstice identity.')
for r,a in [
 ('85.31','Circular Jambūdvīpa: length and breadth 100,000 yojanas.'),
 ('85.32','Eight directional cities on Meru summit.'),
 ('85.33','Eight individual cities have length/breadth 2,500 yojanas.'),
 ('85.34','Meru 100,000 total height, 32,000 summit width, 16,000 base width, 16,000 embedded, 84,000 above ground.'),
 ('85.35','Central Brahmā city length/breadth 10,000 yojanas.'),
 ('85.49','100,000-yojana Jambūdvīpa ditch-like surrounding interval crossed before Plakṣa.'),
 ('86.1','Plakṣa 200,000 yojanas.'),('86.19','Sugarcane ocean 200,000 yojanas.'),('86.20','Śālmalī 400,000 yojanas.'),('86.28','Suroda ocean 400,000 yojanas.'),('86.29','Kuśa 800,000 yojanas.'),('86.37','Ghṛta ocean 800,000 yojanas.'),('86.38','Krauñca twice Kuśa = 1,600,000 yojanas.'),('86.47','Milk ocean equal to Krauñca.'),('86.48','Śāka 3,200,000 yojanas.'),('86.57','Dadhimanda ocean 3,200,000 yojanas.'),('86.58','Puṣkara 6,400,000 yojanas; ring-like mountain in its middle.'),('86.59','Ring mountain Mānasottara; two varṣas.'),('86.64','East: Devadhānī, Indra.'),('86.65','South: Saṃyamanī, Yama.'),('86.66','West: Nimlocanī, Varuṇa; north: Vibhāvarī, Kubera.'),('86.68','General boundary mountains 2,000 yojanas wide; whether applied to Mānasottara is conditional.'),('86.69','Boundary mountains 10,000 height; fresh-water ocean equal to Puṣkara.'),('86.71','Outer land 15,750,000 in OCR numeral and verbal reading; not explicitly centerline.'),('86.73','Meru–Mānasottara interval 15,741,000 in Sanskrit OCR and parenthetic digits; endpoints unspecified.'),('86.74','Golden land extent 83,900,000 yojanas.'),('86.75','Lokāloka extent/elevation 125,000,000 yojanas, cosmographic enclosure.'),('86.79','Bhūgola 500,000,000, OCR no explicit unit or diameter here.'),('86.80','Interior land 250,000,000, OCR no explicit diameter/radius here.')]:
 add('pr-76-92',r,'Meru / ring geometry','OCR cosmography',a,'rama_dasharathi;sita')
# Known event facts used as independent rate/period/limit anchors (not duplicated in event_facts).
for c,r,topic,a in [('ce-4','R_4.041.037','solar speed','10,000 yojanas per half muhūrta'),('val-rec-4','4.42.43','solar speed','10,000 yojanas per half muhūrta'),('an_sat','1.10.1@1:100','periods','nityam: Sun and stellar/graha entourage circumambulate Meru; no numeric period'),('an_sat','1.10.4@1:103','solar speed','2,202 yojanas per half nimeṣa'),('pr-1-20','13.101','periods','Pradakṣiṇā daily/continual, sagraharkṣagaṇa; no distinct orbital periods'),('pr-1-20','13.104','solar speed','2,202 yojanas per half nimeṣa'),('pr-1-20','13.103','solar limits','Southern direction in obstructed course narrative; no extremum'),('ce-3','R_3.015.008','solar limits','Hemanta southern direction'),('ce-3','R_3.015.009','solar limits','dūrasūrya visual/seasonal description, no measured distance'),('val-rec-3','3.16.8','solar limits','Hemanta southward solar direction'),('val-rec-3','3.16.9','solar limits','dūrasūrya no numerical distance'),('pr-93-109','100.55','time hierarchy','30-ghaṭī night provisional OCR, future Kṛṣṇa narrative'),('pr-manohara','120.24','time hierarchy','Six ghaṭikās from sunrise ritual'),('adh-4','4.3.27','time hierarchy','Ghaṭīyantra simile, not a calibration')]:
 add(c,r,topic,'prior anchor / context',a,reg=False)
tswb(P/'native_geometry_reviewed.tsv',list(review[0]),[list(r.values()) for r in review])
# Rebuild only own new event facts in a repeatable way; existing fact ids stay fixed.
f=P/'event_facts.tsv'; old=list(csv.DictReader(f.open(encoding='utf8'),delimiter='\t')); old=[r for r in old if not r['fact_id'].startswith('NG')]
existing={(r['witness'],r['native_ref']) for r in old}
for a in review:
 if not a['register']:continue
 native=a['ref'] if not a['collection'].startswith('pr-') else a['collection']+' '+a['ref']
 source_witness={'an-2':'AN_SAT_YATRA','an-3':'AN_SAT_YAGA','an-4':'AN_SAT_VILASA','an-vivaha':'AN_VIV_SAT','pr-vivaha':'AN_VIV_PR','pr-76-92':'AN_PR_RAJYA','pr-21-40':'AN_PR_YAGA'}.get(a['collection'],a['witness'])
 # retain unique evidence id; distinct new assessment can be additional record
 old.append(dict(fact_id=a['id'],witness=source_witness,native_ref=native,event_id=a['event'],characters=a['characters'],category=a['topic'],original_sanskrit_key=a['sanskrit'],interpretation=a['claim'],status=a['grade']))
with f.open('w',encoding='utf8',newline='') as out:
 wr=csv.DictWriter(out,fieldnames=list(old[0]),delimiter='\t',lineterminator='\n');wr.writeheader();wr.writerows(old)
widths=[50000,100000,200000,200000,400000,400000,800000,800000,1600000,1600000,3200000,3200000,3200000]
R=sum(widths);gap=15741000;assert R-gap==8000+1000
result={'coverage':stats,'reviewed':len(review),'new_event_records':sum(a['register'] for a in review),'ring':{'component_widths':widths,'centerline_candidate':R,'stated_interval':gap,'difference':R-gap,'base_half_width':8000,'boundary_half_width':1000,'diameter_if_centerline':2*R,'circumference_if_circle':2*math.pi*R,'nimesa_per_circuit_if_constant_speed_and_solar_path':2*math.pi*R/4404,'gap_as_radius_alternative':{'diameter':2*gap,'circumference':2*math.pi*gap,'nimesa_per_circuit':2*math.pi*gap/4404}},'limitations':['Full lexical screen of available indexed units, not exhaustive manuscript or semantic coverage.','Mānasottara solar-path identification not explicit in passage. Ring dimensions are cosmographic.','Gap interpretation assumes Meru base edge and ring inner edge; width on Mānasottara conditional.','Meru circumambulation and rate in distinct Ānanda Sanskrit OCR passages; same-work modelling only, not natal.','No day-to-nimeṣa or yāma/prahara conversion, exact stellar/planet orbital period, inclination or obliquity.']}
(P/'native_geometry_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
