"""Build source-local graha/star graph. All slots symbolic; no invented angles or cross-event joins."""
import csv,gzip,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'docs/data'; V=R/'data/verse-register'
# event, source, native verse, bodies, stars, kind, meaning, character IDs
spec=[
('VAL_REC_birth','val_rec','1.18.9','Jupiter;Moon','Punarvasu','conditional','Aditi-deity birth star identified by earlier independent Vedic mapping; Guru with Indu at rising; not explicitly exact conjunction.','rama_dasharathi;kausalya'),
('VAL_REC_birth','val_rec','1.18.10','Jupiter;Moon','','context','Rising grammar continues prior verse; no exact angular distance.','rama_dasharathi;kausalya'),
('VAL_CE_coronation','ce-2','R_2.004.021','Moon','Punarvasu;Puṣya','direct_motion','Today Moon reaches Punarvasu, before Puṣya; tomorrow Puṣya yoga predicted; two ordered named locations, not a measured angular rate.','rama_dasharathi;dasharatha'),
('VAL_REC_coronation','val-rec-2','2.4.21','Moon','Punarvasu;Puṣya','direct_motion','Received parallel: today Punarvasu, tomorrow Puṣya yoga.','rama_dasharathi;dasharatha'),
('VAL_CE_dasaratha_omen','ce-2','R_2.004.018','Sun;Mars;Rahu','Unnamed Daśaratha star','omen','Three named grahas afflict unnamed star, reported by astrologers. No exact co-location or proof of eclipse.','dasharatha;rama_dasharathi'),
('VAL_REC_dasaratha_omen','val-rec-2','2.4.18','Sun;Mars;Rahu','Unnamed Daśaratha star','omen','Received parallel; not natal graha positions.','dasharatha;rama_dasharathi'),
('VAL_CE_exile','ce-2','R_2.036.010','Mars;Jupiter;Mercury;Moon','Triśaṅku','omen','Lohitāṅga, Bṛhaspati, Budha and Triśaṅku approach Soma; all grahas stand ominously. Qualitative approach, not common longitude or observed speed.','rama_dasharathi;dasharatha'),
('VAL_CE_exile','ce-2','R_2.036.011','','Viśākhā','omen','Stars/grahas lose lustre, Viśākhā smoky. Not a planet coordinate.','rama_dasharathi;dasharatha'),
('VAL_REC_exile','val-rec-2','2.41.11','Mars;Jupiter;Mercury;Moon','Triśaṅku','omen','Received parallel approach to Soma; no angular measure.','rama_dasharathi;dasharatha'),
('VAL_REC_exile','val-rec-2','2.41.12','','Viśākhā','omen','Received parallel smoky Viśākhā.','rama_dasharathi;dasharatha'),
('VAL_CE_march','ce-6','R_6.004.042','Sun;Venus','','direction','Sun clear; Uśanas/Bhārgava follows Rāma with clear rays, not measured elongation or east/west relative to Sun.','rama_dasharathi;laksmana'),
('VAL_CE_march','ce-6','R_6.004.043','','Dhruva;Sages','pole','Sages around Dhruva, qualitative stellar frame.','rama_dasharathi;laksmana'),
('VAL_CE_march','ce-6','R_6.004.044','','Triśaṅku','visibility','Triśaṅku appears clear, no catalogue identity.','rama_dasharathi;laksmana'),
('VAL_CE_march','ce-6','R_6.004.045','','Viśākhā','visibility','Twin Viśākhā stars clear, Ikṣvāku family star.','rama_dasharathi;laksmana'),
('VAL_CE_march','ce-6','R_6.004.046','Dhūmaketu','Mūla','omen','Mūla touched/afflicted by Dhūmaketu; retain independent transient label, not Ketu node.','rama_dasharathi;laksmana'),
('VAL_REC_march','val-rec-6','6.4.5','Moon','Uttara Phalgunī;Hasta','conditional_motion','Today Uttara Phalgunī, tomorrow Hasta; Moon not explicitly named as agent in this line, calendar reading conditional.','rama_dasharathi;sugriva'),
('VAL_REC_march','val-rec-6','6.4.48','Venus','','direction','Received parallel Uśanas follows Rāma.','rama_dasharathi;laksmana'),
('VAL_REC_march','val-rec-6','6.4.49','','Dhruva;Sages','pole','Received parallel.','rama_dasharathi;laksmana'),
('VAL_REC_march','val-rec-6','6.4.50','','Triśaṅku','visibility','Received parallel.','rama_dasharathi;laksmana'),
('VAL_REC_march','val-rec-6','6.4.51','','Viśākhā','visibility','Received parallel.','rama_dasharathi;laksmana'),
('VAL_REC_march','val-rec-6','6.4.52','Dhūmaketu','Mūla','omen','Received parallel; no node identification.','rama_dasharathi;laksmana'),
('VAL_CE_battle','ce-6','R_6.090.027','Mercury','Rohiṇī','direct_placement','Budha stands after encroaching on Rohiṇī. Moon beloved epithet not a Moon placement.','rama_dasharathi;ravana'),
('VAL_CE_battle','ce-6','R_6.090.029','Sun;Dhūmaketu','','contact','Sun described in association with Dhūmaketu; no exact angular separation or physical identity.','rama_dasharathi;ravana'),
('VAL_CE_battle','ce-6','R_6.090.030','Mars','Viśākhā','direct_placement','Aṅgāraka encroaches on Viśākhā in sky, deity Indra-Agni named. No pāda or retrograde stated.','rama_dasharathi;ravana'),
('VAL_REC_battle','val-rec-6','6.103.33','','Rohiṇī','incomplete','Local received extraction truncated; missing Budha action, do not infer from CE. Alternate received locator 6.102.26 independently checked.','rama_dasharathi;ravana'),
('VAL_REC_battle','val-rec-6','6.103.36','','Viśākhā','incomplete','Local received extraction truncated; only Indra-Agni star half-line; no Mars action in this row.','rama_dasharathi;ravana'),
('VAL_CE_return','ce-6','R_6.114.045','','Puṣya','election','Expected meeting tomorrow in Puṣya yoga; not explicit measured Moon longitude.','rama_dasharathi;bharata;hanuman'),
('VAL_CE_hanuman_sky','ce-5','R_5.055.001','Moon;Sun','Tiṣya;Śravaṇa','poetic','Sky-as-ocean catalogue; no direction/relative position.','hanuman'),
('VAL_CE_hanuman_sky','ce-5','R_5.055.002','Mars','Punarvasu;Svātī;Airāvata','poetic','Sky-as-ocean catalogue; Airāvata identity uncalibrated.','hanuman'),
('VAL_REC_hanuman_sky','val-rec-5','5.57.1','Moon;Sun','Tiṣya;Śravaṇa','poetic','Received poetic catalogue; no coordinate.','hanuman'),
('VAL_REC_hanuman_sky','val-rec-5','5.57.2','Mars','Punarvasu;Svātī;Airāvata','poetic','Received poetic catalogue, not conjunction.','hanuman'),
('VAL_CE_sita_simile','ce-3','R_3.044.009','Saturn','Citrā','simile','Rāvaṇa approaches Sītā as Śanaiścara approaches Citrā; not timed planetary observation.','sita;ravana'),
('VAL_CE_sita_simile','ce-3','R_3.047.015','Mercury','Rohiṇī','simile','Rāvaṇa seizes Sītā as Budha Rohiṇī; distinguish simile from battle placement.','sita;ravana'),
('VAL_REC_sita_simile','val-rec-5','5.15.22','Mars','Rohiṇī','simile','Sītā metaphorically afflicted like Rohiṇī by Mars; no actual Mars location.','sita;hanuman'),
('ADH_birth','adh','1.3.14','','Punarvasu','natal_label','Bright Navamī, Punarvasu, Karkaṭa, five ucca unnamed; no explicit Moon noun.','rama_dasharathi;kausalya'),
('ADH_birth','adh','1.3.15','Sun','','direct_sign','Pūṣan enters Meṣa; named sign, not numeric angle.','rama_dasharathi;kausalya'),
('AN_sara_hanuman','an_sat','1.13.180@1:179','Rahu','','classification','Rāhu explicitly eighth graha in this narrative.','hanuman;agastya'),
('AN_sara_hanuman','an_sat','1.13.181@1:180','Sun;Moon;Rahu','','eclipse_story','Sun and Soma assigned to Rāhu in eclipse account; not measured timing or node separation.','hanuman;agastya'),
('AN_sara_hanuman','an_sat','1.13.182@1:181','Sun;Moon;Rahu','','eclipse_story','Release from Rāhu during uparāga; no angular position.','hanuman;agastya'),
('AN_pilgrimage','pr-21-40','23.6','','Puṣya','election','Early watch travel election in Puṣya; unnamed lunar body in line.','rama_dasharathi;sita'),
('AN_pilgrimage','pr-21-40','23.8','Moon;Jupiter;Rahu','Puṣya','ritual','Puṣya election praised despite other factors; no positions for these grahas.','rama_dasharathi;sita'),
('AN_pilgrimage','an-2','2.4.8@1:8','Moon;Jupiter;Rahu','Puṣya','ritual','Satsangdhara parallel source wording; not an actual placement.','rama_dasharathi;sita'),
('AN_royal_day','pr-93-109','98.30','Sun;Moon;Mars;Mercury;Jupiter;Venus;Saturn;Rahu;Ketu','','catalogue','Nine grahas listed in benediction; not positions.','rama_dasharathi'),
('AN_royal_day','pr-93-109','98.32','','Puṣya','calendar','Bright Daśamī, Sunday, Puṣya today, reported by gaṇaka.','rama_dasharathi'),
('AN_royal_day','pr-93-109','98.33','Moon','Puṣya','direct_placement','Moon in Karka; same reported pañcāṅga preceding Puṣya, Aindra yoga and Bava karaṇa; dvitīyas te relative reference unresolved.','rama_dasharathi'),
('AN_royal_day','pr-93-109','98.34','','','calendar','Caitra, Vasanta. Royal daily routine during reign, not birth.','rama_dasharathi'),
('AN_deity_catalogue','pr-93-109','105.40','Sun;Moon;Mercury;Jupiter;Venus;Saturn;Rahu;Ketu;Mars','Dhruva','catalogue','Named nine grahas and Dhruva in deity list; not sky locations.','rama_dasharathi'),
('VAL_REC_battle_full','val-rec-battle-supp','6.103.29','','Rohiṇī','context','Full received root supplement names Rohiṇī; Rāma/Rāhu metaphor is not a real eclipse.','rama_dasharathi;ravana'),
('VAL_REC_battle_full','val-rec-battle-supp','6.103.30','Mercury','Rohiṇī','direct_placement','Following previous pāda: Budha encroaches and stands; independent received witness.','rama_dasharathi;ravana'),
('VAL_REC_battle_full','val-rec-battle-supp','6.103.32','Sun;Dhūmaketu','','contact','Sun associated with Dhūmaketu; no physical identity or angle.','rama_dasharathi;ravana'),
('VAL_REC_battle_full','val-rec-battle-supp','6.103.33','Mars','Viśākhā','direct_placement','Aṅgāraka stands after encroaching on Viśākhā, independently checked received root.','rama_dasharathi;ravana'),
('VAL_REC_bharata_birth','val_rec','1.18.14','','Puṣya','natal_label','Bharata born in Puṣya and Mīna lagna; unnamed planetary positions.','bharata;kaikeyi'),
('VAL_REC_twins_birth','val-rec-twins-supp','1.18.15a','Sun','Āśleṣā','natal_label','Twins born at Sun risen, serpent-deity star mapped to Āśleṣā, Kulīra rāśi/lagna convention; no numerical positions.','laksmana;satrughna;sumitra'),
('AN_sara_birth','an_sat','1.2.4@1:4','Sun','','natal_label','Caitra Navamī, uncertain madhage ravau; no star placement in Sāra.','rama_dasharathi;kausalya'),
('AN_manohara_9','pr-manohara','118.97','Sun;Jupiter','','direct_sign','Meṣa Sun, Karkaṭaka lagna, five ucca; Guru + gaurāṃgyoḥ OCR uncertain, white-rayed body not confirmed.','rama_dasharathi;kausalya'),
('AN_manohara_12','pr-manohara','121.4','','Punarvasu','natal_label','Caitra bright Navamī, Punarvasu, five ucca unnamed.','rama_dasharathi;kausalya'),
('AN_manohara_12','pr-manohara','121.5','','','natal_label','Midday appearance, no solar longitude.','rama_dasharathi;kausalya'),
('AN_hanuman_birth_A','an_sat','1.13.162@1:161','','Maghā','natal_label','Caitra bright Hari-day Maghā; independent variant A, not lunar placement explicitly.','hanuman;anjana'),
('AN_hanuman_birth_B','an_sat','1.13.163@1:162','Moon','','phase','Mahācaitrī full-moon alternate Kalpabheda variant B; no named star, not combined with A.','hanuman;anjana'),
('AN_hanuman_leap','an_sat','1.13.164@1:163','Sun','','direction','Infant sees rising Sun; separate from birth.','hanuman'),
('AN_hanuman_leap','an_sat','1.13.165@1:164','Sun;Rahu','','eclipse_story','Rāhu approaches Sun on Darśa, separate infant event; no exact degree.','hanuman;rahu'),

('AN_manohara_9','pr-manohara','118.96','','Punarvasu','natal_label','Caitra Navamī prākpakṣa, daylight, Punarvasu; natal appearance continues 118.97–98.','rama_dasharathi;kausalya'),
('VAL_CE_march','ce-6','R_6.004.003','Sun','','direction','Vijaya muhūrta, Sun has reached middle; local midday, no altitude.','rama_dasharathi;sugriva'),
('VAL_CE_march','ce-6','R_6.004.004','Moon','Uttara Phalgunī;Hasta','conditional_motion','Today Uttara Phalgunī, tomorrow Hasta; conditional Moon agent, no angular rate.','rama_dasharathi;sugriva'),
('VAL_REC_march','val-rec-6','6.4.4','Sun','','direction','Sun reached middle; local meridian time, not altitude.','rama_dasharathi;sugriva'),

('VAL_CE_suvela','ce-6','R_6.029.017','Sun;Moon','','phase','Sun sets, twilight, night illumined by full Moon; visual phase not exact measured 180 degrees or named nakṣatra.','rama_dasharathi;laksmana;sugriva;vibhisana'),
('VAL_CE_suvela','ce-6','R_6.029.018','','','context','Rāma and company rest on Suvela; fixes phase report to this event.','rama_dasharathi;laksmana;sugriva;vibhisana'),
('VAL_CE_suvela','ce-6','R_6.030.001','','','duration','After that night on Suvela, see Laṅkā; next narrative dawn, not numbered war day.','rama_dasharathi;laksmana'),
('VAL_REC_suvela','val-rec-suvela-supp','6.38.19','Sun;Moon','','phase','Gita Press complete mūla: sunset and full-moon-lit night; different numbering from truncated local dataset.','rama_dasharathi;laksmana;sugriva;vibhisana'),
('VAL_REC_suvela','val-rec-6','6.38.18','Sun','','incomplete','Truncated sunset pāda, printed pūryaḥ typo; full Moon omitted in snapshot.','rama_dasharathi'),
('VAL_REC_suvela','val-rec-6','6.38.19','','','context','Rest at Suvela in local received extraction, different verse number from Gita Press supplement.','rama_dasharathi;laksmana;vibhisana'),
('VAL_CE_lanka_arrival','ce-5','R_5.002.046','Sun','','direction','Hanumān waits for sunset; no measured azimuth.','hanuman'),
('VAL_CE_lanka_arrival','ce-5','R_5.002.047','','','duration','Pradoṣa entry to city; no quantified elapsed duration.','hanuman'),
('VAL_CE_lanka_arrival','ce-5','R_5.002.054','Moon','','direction','Moon rises amid stars, no particular stellar group or measured azimuth.','hanuman'),
('VAL_CE_lanka_arrival','ce-5','R_5.002.055','Moon','','direction','Hanumān sees rising Moon, not stated full-moon tithi.','hanuman'),
('VAL_CE_lanka_arrival','ce-5','R_5.004.005','Moon','','phase_qualitative','Paripūrṇaśṛṅga describes Moon whose horns are filled/complete; near-full candidate not a numerical tithi.','hanuman'),
('VAL_REC_lanka_arrival','val-rec-5','5.2.49','Sun','','direction','Sun has set, Hanumān shrinks body; night.','hanuman'),
('VAL_REC_lanka_arrival','val-rec-5','5.2.50','','','duration','Pradoṣa city entry.','hanuman'),
('VAL_REC_lanka_arrival','val-rec-5','5.2.57','Moon','','direction','Moon rises among stars.','hanuman'),
('VAL_REC_lanka_arrival','val-rec-5','5.2.58','Moon','','direction','Rising Moon actually seen by Hanumān.','hanuman'),
('VAL_REC_lanka_arrival','val-rec-5','5.5.5','Moon','','phase_qualitative','Paripūrṇaśṛṅga parallel; no named star or exact elongation.','hanuman'),
('VAL_CE_bridge_sequence','ce-6','R_6.014.001','','','duration','Three nights elapsed at shore with Rāma observing vow.','rama_dasharathi'),
('VAL_CE_bridge_sequence','ce-6','R_6.015.020','','','duration_limit','Bridge dimensions only; CE passage supplies no five-day construction duration.','rama_dasharathi;nala'),
('VAL_REC_bridge_sequence','val-rec-6','6.21.10','','','duration','Three nights passed at shore.','rama_dasharathi'),
('VAL_REC_bridge_sequence','val-rec-6','6.22.66','','','duration','First construction day, fourteen yojanas.','rama_dasharathi;nala'),
('VAL_REC_bridge_sequence','val-rec-6','6.22.67','','','duration','Second construction day, twenty yojanas.','rama_dasharathi;nala'),
('VAL_REC_bridge_sequence','val-rec-6','6.22.68','','','duration','Third construction day, 21 yojanas.','rama_dasharathi;nala'),
('VAL_REC_bridge_sequence','val-rec-6','6.22.69','','','duration','Fourth construction day, 22 yojanas.','rama_dasharathi;nala'),
('VAL_REC_bridge_sequence','val-rec-6','6.22.70','','','duration','Fifth construction day, 23 yojanas; narrative day count not 5 exact 24h intervals.','rama_dasharathi;nala'),

]
# Resolve rows exactly, retain full Sanskrit and hash.
cache={}; records=[]
for i,(event,coll,ref,bodies,stars,kind,note,people) in enumerate(spec,1):
 if coll not in cache:cache[coll]=json.load(gzip.open(D/(coll+'.json.gz'),'rt'))
 rows=[r for r in cache[coll] if r[1]==ref];assert len(rows)==1,(coll,ref,len(rows))
 t=rows[0][2];records.append(dict(id=f'G{i:02}',event=event,collection=coll,ref=ref,bodies=bodies.split(';') if bodies else [],stars=stars.split(';') if stars else [],kind=kind,note=note,people=people,sanskrit=t.replace('\n',' / '),sha256=hashlib.sha256(t.encode()).hexdigest()))
# Graph groups are time-local. Slots indicate label layout, never angular coordinates.
titles={'VAL_REC_birth':'Received — Rāma birth','VAL_CE_coronation':'CE — coronation preparation','VAL_REC_coronation':'Received — coronation preparation','VAL_CE_dasaratha_omen':'CE — Daśaratha omen','VAL_REC_dasaratha_omen':'Received — Daśaratha omen','VAL_CE_exile':'CE — exile departure','VAL_REC_exile':'Received — exile departure','VAL_CE_march':'CE — march south','VAL_REC_march':'Received — march south','VAL_CE_battle':'CE — Rāma–Rāvaṇa battle','VAL_REC_battle':'Received snapshot — battle (truncated)','VAL_CE_return':'CE — return','VAL_CE_hanuman_sky':'CE — Hanumān sky catalogue','VAL_REC_hanuman_sky':'Received — Hanumān sky catalogue','VAL_CE_sita_simile':'CE — Sītā similes','VAL_REC_sita_simile':'Received — Sītā simile','ADH_birth':'Adhyātma — Rāma birth','AN_sara_hanuman':'Ānanda Sāra — eclipse narrative','AN_pilgrimage':'Ānanda — pilgrimage election','AN_royal_day':'Ānanda — royal daily pañcāṅga','AN_deity_catalogue':'Ānanda — deity catalogue'}
titles.update({'VAL_REC_battle_full':'Received — battle (complete root supplement)','VAL_REC_bharata_birth':'Received — Bharata birth','VAL_REC_twins_birth':'Received — Lakṣmaṇa and Śatrughna birth','AN_sara_birth':'Ānanda Sāra — Rāma birth','AN_manohara_9':'Ānanda Manohara 9 — Rāma birth','AN_manohara_12':'Ānanda Manohara 12 / flattened 121 — Rāma birth','AN_hanuman_birth_A':'Ānanda — Hanumān birth A','AN_hanuman_birth_B':'Ānanda — Hanumān birth B','AN_hanuman_leap':'Ānanda — Hanumān infant leap'})
titles.update({'VAL_CE_suvela':'CE — Suvela full Moon','VAL_REC_suvela':'Received — Suvela full Moon','VAL_CE_lanka_arrival':'CE — Hanumān arrival at Laṅkā','VAL_REC_lanka_arrival':'Received — Hanumān arrival at Laṅkā','VAL_CE_bridge_sequence':'CE — shore and bridge sequence','VAL_REC_bridge_sequence':'Received — shore and bridge sequence'})
# No Cartesian product of body and star names: explicit semantic edges only.
edge_specs={
'VAL_REC_birth':[('Jupiter','Moon','rising with','conditional'),('Moon','Punarvasu','birth-star convention','conditional')],
'VAL_CE_coronation':[('Moon','Punarvasu','today','direct_motion'),('Moon','Puṣya','tomorrow predicted','direct_motion')],
'VAL_REC_coronation':[('Moon','Punarvasu','today','direct_motion'),('Moon','Puṣya','tomorrow predicted','direct_motion')],
'VAL_CE_dasaratha_omen':[(b,'Unnamed Daśaratha star','afflicts','omen') for b in ('Sun','Mars','Rahu')],
'VAL_REC_dasaratha_omen':[(b,'Unnamed Daśaratha star','afflicts','omen') for b in ('Sun','Mars','Rahu')],
'VAL_CE_exile':[(b,'Moon','approaches','omen') for b in ('Mars','Jupiter','Mercury','Triśaṅku')],
'VAL_REC_exile':[(b,'Moon','approaches','omen') for b in ('Mars','Jupiter','Mercury','Triśaṅku')],
'VAL_CE_march':[('Moon','Uttara Phalgunī','today (conditional agent)','conditional_motion'),('Moon','Hasta','tomorrow (conditional agent)','conditional_motion'),('Dhūmaketu','Mūla','touches/afflicts','omen'),('Sages','Dhruva','circles','pole')],
'VAL_REC_march':[('Moon','Uttara Phalgunī','today (conditional agent)','conditional_motion'),('Moon','Hasta','tomorrow (conditional agent)','conditional_motion'),('Dhūmaketu','Mūla','touches/afflicts','omen'),('Sages','Dhruva','circles','pole')],
'VAL_CE_battle':[('Mercury','Rohiṇī','encroaches/stands','direct_placement'),('Mars','Viśākhā','encroaches/stands','direct_placement'),('Sun','Dhūmaketu','associated','contact')],
'VAL_REC_battle_full':[('Mercury','Rohiṇī','encroaches/stands','direct_placement'),('Mars','Viśākhā','encroaches/stands','direct_placement'),('Sun','Dhūmaketu','associated','contact')],
'AN_hanuman_leap':[('Rahu','Sun','approaches on Darśa','eclipse_story')],
'VAL_CE_suvela':[('Sun','Moon','sunset, full-moon-lit night; approximate opposition','phase_qualitative')],
'VAL_REC_suvela':[('Sun','Moon','sunset, full-moon-lit night; approximate opposition','phase_qualitative')],
'VAL_CE_lanka_arrival':[('Sun','Moon','sunset then moonrise in narrative; no measured time gap','phase_qualitative')],
'VAL_REC_lanka_arrival':[('Sun','Moon','sunset then moonrise in narrative; no measured time gap','phase_qualitative')],
'AN_royal_day':[('Moon','Puṣya','same pañcāṅga; Karka sign explicit','direct_placement')],
}
placements={'VAL_REC_birth':{'Lagna':'Karkaṭa','ucca_count':5},'VAL_REC_bharata_birth':{'Lagna':'Mīna','birth_star':'Puṣya'},'VAL_REC_twins_birth':{'Lagna':'Kulīra / Karkaṭa','birth_star':'Āśleṣā','Sun':'rising'},'ADH_birth':{'Sun':'Meṣa','birth_star':'Punarvasu','Karkaṭa':'lagna suggested','ucca_count':5},'AN_sara_birth':{'Sun':'madhage ravau (uncertain)'},'AN_manohara_9':{'Sun':'Meṣa','birth_star':'Punarvasu','Lagna':'Karkaṭa','ucca_count':5,'rising pair':'OCR unresolved'},'AN_manohara_12':{'birth_star':'Punarvasu','time':'midday','ucca_count':5},'AN_royal_day':{'Moon':'Karkaṭa','tithi':'bright Daśamī','weekday':'Sunday','yoga':'Aindra','karaṇa':'Bava','month':'Caitra','season':'Vasanta'},'AN_hanuman_birth_A':{'birth_star':'Maghā','phase':'bright'},'AN_hanuman_birth_B':{'phase':'Mahācaitrī full moon'}}
events=[]
all_g=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu','Ketu']
for e,title in titles.items():
 rr=[r for r in records if r['event']==e]; known=sorted({b for r in rr for b in r['bodies']}); stars=sorted({s for r in rr for s in r['stars']})
 edges=[dict(source=a,target=b,relation=c,grade=d) for a,b,c,d in edge_specs.get(e,[])]
 assert all(x['source'] in known+stars and x['target'] in known+stars for x in edges)
 events.append(dict(id=e,title=title,grahas=known,stars=stars,edges=edges,unknown_grahas=[b for b in all_g if b not in known],placements=placements.get(e,{}),coordinates='unknown; label geometry only',records=rr))
result={'schema':'outer_layers_v1','warning':'Every event is separate. Node slots are not measured celestial coordinates. Mention is not position. No modern star mapping, epoch, rates or constants imported.','events':events}
(V/'outer_layers.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (V/'outer_layer_evidence.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['fact_id','event','collection','native_ref','grahas','stars','kind','original_sanskrit','interpretation','sha256'])
 for r in records:w.writerow([r['id'],r['event'],r['collection'],r['ref'],';'.join(r['bodies']),';'.join(r['stars']),r['kind'],r['sanskrit'],r['note'],r['sha256']])
# Merge new reviewed evidence with existing register. Frozen individual birth register untouched.
p=V/'event_facts.tsv'; old=list(csv.reader(p.open(),delimiter='\t')); old=[r for r in old if not(r[0].startswith('G') and r[0][1:].isdigit())]
for r in records:
 c=r['collection'];wit='VAL_CE' if c.startswith('ce-') else 'VAL_REC' if c.startswith('val') else 'ADH' if c.startswith('adh') else 'AN_SAT' if c.startswith('an') else 'AN_PR'
 old.append([r['id'],wit,r['ref'],r['event'],r['people'],'outer_layer_'+r['kind'],r['sanskrit'],r['note'],r['kind']])
with p.open('w') as f:csv.writer(f,delimiter='\t',lineterminator='\n').writerows(old)
print(len(records),'evidence rows;',len(events),'event graphs;',sum(len(x['edges']) for x in events),'semantic edges;',len(old)-1,'total register')
