"""Select and verify reviewed source-local Sanskrit rows; no inference of historical constants."""
import csv,gzip,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2]; D=R/'docs/data'; V=R/'data/verse-register'
# collection, exact native locator, witness, characters, category, adjudication, status
spec=[
('ce-3','R_3.015.001','VAL_CE','rama_dasharathi;laksmana','season','Hemanta after autumn, narrative frame for Lakshmana speech.','direct'),
('ce-3','R_3.015.008','VAL_CE','rama_dasharathi;laksmana','solar_direction','Sun serves Antaka direction; north not bright. Qualitative southern solar excursion; not observed declination angle or exact turning.','qualitative'),
('val-rec-3','3.16.8','VAL_REC','rama_dasharathi;laksmana','solar_direction','Received parallel to CE 3.15.8; southern solar direction, no angle.','qualitative'),
('ce-3','R_3.015.012','VAL_CE','rama_dasharathi;laksmana','night_duration','Lengthened watches, Puṣya-associated winter nights; no measured duration, no exact Puṣya longitude.','qualitative'),
('val-rec-3','3.16.12','VAL_REC','rama_dasharathi;laksmana','night_duration','Received parallel, qualitative night lengthening.','qualitative'),
('ce-3','R_3.015.010','VAL_CE','rama_dasharathi;laksmana','shadow_noon','Midday warmth and unpleasant shadow/water; no shadow length.','not_quantitative'),
('ce-3','R_3.015.019','VAL_CE','rama_dasharathi;laksmana','shadow_noon','Midday warmth and pale sunlight; no solar altitude.','not_quantitative'),
('ce-6','R_6.004.043','VAL_CE','rama_dasharathi;laksmana','pole_reference','Sages shine around Dhruva, plausible polar reference; no angular separation or star identification.','qualitative'),
('val-rec-6','6.4.49','VAL_REC','rama_dasharathi;laksmana','pole_reference','Received parallel to CE 6.4.43; Dhruva and sages.','qualitative'),
('ce-1','R_1.059.020','VAL_CE','visvamitra;trishanku','southern_stars','Creation of another seven sages on southern course; cosmographic narrative not an angular observation.','cosmographic'),
('ce-1','R_1.059.021','VAL_CE','visvamitra;trishanku','southern_stars','Another nakṣatra series created in southern direction.','cosmographic'),
('ce-1','R_1.059.030','VAL_CE','visvamitra;trishanku','stellar_path','New stars outside vaiśvānarapatha; not independently equated to ecliptic.','cosmographic'),
('val_rec','1.60.21','VAL_REC','visvamitra;trishanku','southern_stars','Received parallel southern seven sages and star series.','cosmographic'),
('ce-4','R_4.039.053','VAL_CE','sugriva','solar_direction','Sun circles Jambūdvīpa northward in directional cosmography; no measured solar extremum.','cosmographic'),
('ce-4','R_4.042.035','VAL_CE','sugriva','polar_day_candidate','Region without moon, sun or stars; not observational polar-day proof.','cosmographic'),
('ce-4','R_4.042.055','VAL_CE','sugriva','polar_day_candidate','Sunless region lit by mountain brilliance, not duration or latitude.','cosmographic'),
('ce-5','R_5.001.069','VAL_CE','hanuman','shadow_dimensions','Shadow on water breadth 10 and length 30 yojanas; ratio 3:1 between horizontal extents, not vertical gnomon.','direct_not_invertible'),
('val-rec-5','5.1.76','VAL_REC','hanuman','shadow_dimensions','Received parallel 10 by 30 yojana shadow; geometry underdetermined.','direct_not_invertible'),
('adh','1.3.14','ADH','rama_dasharathi','natal_reference','Madhu, bright Navamī, Karkaṭa, Punarvasu, five ucca; angular frame uncalibrated.','direct'),
('adh','1.3.15','ADH','rama_dasharathi','natal_reference','Pūṣan in Meṣa; named sign only, not tropical reference or declination.','direct'),
('adh-3','3.3.1','ADH','rama_dasharathi;sita;laksmana;sutiksna;agastya','noon','Arrival at Agastya brother hermitage at noon; no star or shadow measurement.','direct_not_invertible'),
('adh-5','5.1.34','ADH','hanuman','shadow','Shadow seized by shadow-grasper; no dimensions or instrument.','not_quantitative'),
('an_sat','1.5.22@1:22','AN_SAT','dhruva_uttanapada','pole_reference','Son of Uttānapāda granted dhruvatva; status, not pole altitude or stellar identity.','cosmographic'),
('pr-1-20','5.22','AN_PR','dhruva_uttanapada','pole_reference','OCR parallel grant of dhruvatva, not measured angular position.','cosmographic'),
('an_sat','1.10.1@1:100','AN_SAT','vindhya;meru','solar_circuit','Sun and star/graha group circle Meru in Vindhya reasoning; imperfect numbering/OCR.','cosmographic'),
('pr-1-20','13.101','AN_PR','vindhya;meru','solar_circuit','Vindhya considers why Sun with graha/star assembly circles Meru; optative, not angular measurement.','cosmographic'),
('an-vivaha','6.4.45@1:44','AN_VIV_SAT','rama_dasharathi','calendar_boundary','Makara saṅkrānti named festival; no assertion of solar turning or equality with solstice.','direct_not_invertible'),
('pr-vivaha','69.45','AN_VIV_PR','rama_dasharathi','calendar_boundary','OCR parallel markarākhyā; festival list; no measured solstice.','direct_not_invertible'),
('pr-manohara','110.39','AN_MAN_PR','rama_dasharathi;krishna','natal_noon','Rāghava at midday bright Caitra Navamī; midday fixes local meridian only in ideal model.','direct_not_invertible'),
('pr-manohara','121.5','AN_MAN_PR','rama_dasharathi','natal_noon','Śrīrāma manifested at midday in royal palace; no altitude or latitude.','direct_not_invertible'),
('pr-manohara','118.100','AN_MAN_PR','rama_dasharathi','ritual_noon','Navamī with noon praised for observance; not natal sky measurement.','ritual'),
('pr-manohara','113.49','AN_MAN_PR','arundhati','ritual_direction','Arundhatī invoked northwest in ritual; not observed stellar azimuth.','ritual'),
('pr-manohara','113.10','AN_MAN_PR','dhruva_vasu','ritual_deity','Dhruva identified in eight Vasu invocation; not observed pole.','ritual'),
]
out=[]; cache={}
for i,(coll,ref,wit,people,cat,interp,status) in enumerate(spec,1):
 if coll not in cache:cache[coll]=json.load(gzip.open(D/(coll+'.json.gz'),'rt'))
 matches=[r for r in cache[coll] if r[1]==ref]; assert len(matches)==1,(coll,ref,len(matches))
 s=matches[0][2]; out.append([f'O{i:02}',wit,coll,ref,people,cat,s.replace('\n',' / '),interp,status,hashlib.sha256(s.encode()).hexdigest()])
with (V/'obliquity_evidence.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['fact_id','witness','collection','native_ref','characters','category','original_sanskrit','interpretation','status','sha256']);w.writerows(out)
# Idempotent merge into common event register.
p=V/'event_facts.tsv'; existing=list(csv.reader(p.open(),delimiter='\t')); existing=[r for r in existing if not (r[0].startswith('O') and r[0][1:].isdigit())]
for id,wit,coll,ref,people,cat,s,interp,status,h in out:
 existing.append([id,wit,ref,id.lower()+'_obliquity',people,cat,s,interp,status])
with p.open('w') as f:csv.writer(f,delimiter='\t',lineterminator='\n').writerows(existing)
print(len(out),'reviewed source rows;',len(existing)-1,'total event facts')
