"""Source-local four-clue audit, Sanskrit roots only. No epoch/rate fitting."""
import re,csv,gzip,json,hashlib,unicodedata
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
P=Path(__file__).resolve().parent;src=P.parents[1]/'docs/data'
meta=json.loads((src/'sources.json').read_text())
raw={s['id']:json.load(gzip.open(src/s['file'])) for s in meta}
corpus={k:{r:t for _,r,t in rows} for k,rows in raw.items()}
patterns={
 'pole':r'dhruv|त्रिश[ङं]क|त्रिशङ्क|triśa[ṅṃ]k|saptarṣ|sapta[ -]ṛṣ|brahmarāś|vaiśvānarapath|ध्रुव|सप्तर्ष|सप्तऋष|ब्रह्मराश|वैश्वानरपथ',
 'agastya':r'agast(?:ya|i)|अगस्त|ku[ṃm]bhayoni|कुम्भयोन|maitrāvaruṇ|मैत्रावरुण',
 'winter':r'hemant|हेमन्त|हेमंत|puṣya|पुष्य|pauṣ|पौष|(?<![a-zāīūṛṅñṭḍṇśṣṃḥ])tiṣya|तिष्य|vṛddhatarayām|वृद्धतरायाम|paurṇamāsy|पौर्णमास',
 'contact':r'aparvaṇ|parvakāl|svarbhānu|rāhu|dhūmaketu|uparāg|grahapīḍ|समाक्रम्य|samākramya|ākramyāṅgārak|आक्रम्याङ्गारक|राहु|स्वर्भानु|धूमकेतु|उपराग|अपर्वण|पर्वकाल|ग्रहपीड|graheṇāṅgārak|ग्रहेणाङ्गारक|sūryagrahaṇ|सूर्यग्रहण'
}
rx={k:re.compile(v,re.I) for k,v in patterns.items()}
rows=[];cov=[]
for s in meta:
 counts=Counter()
 for i,(ch,r,t) in enumerate(raw[s['id']],1):
  hits=[k for k,p in rx.items() if p.search(unicodedata.normalize('NFC',t))]
  if hits:counts.update(hits);rows.append([s['id'],ch,r,i,';'.join(hits),t.replace('\n',' / '),hashlib.sha256(t.encode()).hexdigest()])
 cov.append(dict(collection=s['id'],units=len(raw[s['id']]),categories=dict(counts)))
spec=[]
def batch(w,c,clue,event,people,details):
 for r,status,note in details:spec.append((w,c,r,clue,event,people,status,note))
batch('VAL_CE','ce-1','pole','trishanku_creation','visvamitra;trishanku',[
 ('R_1.059.020','cosmography','Explicit other seven sages (aparān saptarṣīn), dwelling in southern course; not the march paramarṣis by necessity.'),
 ('R_1.059.021','cosmography','Another nakṣatra series in southern direction; no stellar longitude/latitude.'),
 ('R_1.059.027','lexical','dhruvāṇi is neuter plural adjective of nakṣatrāṇi; permanence, not name of pole star.'),
 ('R_1.059.030','cosmography','Stars beyond vaiśvānarapatha; path is named but no independent definition equating it to ecliptic.'),
 ('R_1.059.031','cosmography','Triśaṅku shines head downward amidst those stars; orientation is literary, not measured star pattern.')])
batch('VAL_REC','val_rec','pole','trishanku_creation','visvamitra;trishanku',[
 ('1.60.21','cosmography','Other southern seven sages and another series of nakṣatras, independently attested.'),
 ('1.60.28','lexical','dhruvāṇi describes nakṣatrāṇi, not an identified pole star.'),
 ('1.60.31','cosmography','Outside vaiśvānarapatha; snapshot lacks explicit inverted Triśaṅku pāda.'),
 ('1.60.32','incomplete','Only following-stars pāda present locally; fuller received root has inverted Triśaṅku; preserve gap.')])
for w,c,refs in [('VAL_CE','ce-6',['R_6.004.043','R_6.004.044','R_6.004.045']),('VAL_REC','val-rec-6',['6.4.49','6.4.50','6.4.51'])]:
 batch(w,c,'pole','march_stars','rama_dasharathi;laksmana;trishanku',list(zip(refs,['ambiguous','qualitative','qualitative'],[
 'brahmarāśi plus paramarṣayaḥ (not explicitly seven), dhruvaṃ may name object of pradakṣiṇam or act adverbially; no measured pole, rotation rate, or viewpoint.',
 'Triśaṅku shines sapurohitaḥ; companion/priest motif no named second physical star or angular link to Dhruva.',
 'Viśākhā pair shines clear, Ikṣvāku star label, no measured link to Triśaṅku or Dhruva.'])))
for w,c,r in [('VAL_CE','ce-2','R_2.036.010'),('VAL_REC','val-rec-2','2.41.11')]:
 batch(w,c,'pole','exile_omen','rama_dasharathi;trishanku',[(r,'omen','Triśaṅku, Mars, Jupiter, Mercury named with approaching Soma; no angular tolerance; collective graha wording does not establish physical stellar class.')])
batch('VAL_CE','ce-2','pole','exile_blessing','kausalya;rama_dasharathi',[('R_2.022.005','ritual','Named seven sages, Nāradā and all stars/grahas invoked for protection; no observed relative positions.')])
batch('VAL_REC','val-rec-2','pole','exile_blessing','kausalya;rama_dasharathi',[('2.25.11','ritual','Seven sages with Skanda, Soma, Bṛhaspati and Nārada in blessing; not observed alignment.')])
batch('VAL_CE','ce-3','agastya','agastya_visit','rama_dasharathi;laksmana;sita;agastya;vindhya',[
 ('R_3.010.077','human_sage','Named hermitage visible; human sage.'),
 ('R_3.010.079','geography','South made safe by sage; not stellar rise.'),
 ('R_3.010.082','geography','South called by his name/associated with him; no exact azimuth.'),
 ('R_3.010.083','cosmography','Vindhya ceases growth on sage instruction, having sought to obstruct Sun path; no measured angular change.'),
 ('R_3.010.084','human_sage','Hermitage follows directional cosmography explicitly.')])
batch('VAL_REC','val-rec-3','agastya','agastya_visit','rama_dasharathi;laksmana;sita;agastya;vindhya',[
 ('3.11.80','human_sage','Named hermitage.'),('3.11.82','geography','Southern district in which rākṣasas fear sage.'),('3.11.84','geography','Southern direction associated with name of sage.'),('3.11.85','cosmography','Vindhya ceases growing after aspiring to block solar path.'),('3.11.86','human_sage','Agastya hermitage; no star.')])
for w,c,r in [('VAL_CE','ce-4','R_4.040.016'),('VAL_REC','val-rec-4','4.41.16')]:
 batch(w,c,'agastya','southern_search','sugriva;hanuman;agastya',[(r,'simile','Agastya seated on Malaya, ādityasaṃkāśa (Sun-like); named sage not measured stellar altitude.')])
batch('VAL_CE','ce-4','agastya','southern_search','hanuman;angada;agastya',[('R_4.044.005','geography','Hanumān goes in south traversed by Agastya; not a heliacal rise.')])
batch('VAL_REC','val-rec-4','agastya','southern_search','hanuman;angada;agastya',[('4.52.7','geography','South guarded by Yama, traversed by sage; no angular direction for physical star.')])
for w,c,refs in [('VAL_CE','ce-3',['R_3.015.008','R_3.015.012','R_3.015.013','R_3.015.014','R_3.015.018','R_3.015.025','R_3.015.027']),('VAL_REC','val-rec-3',['3.16.8','3.16.12','3.16.13','3.16.14','3.16.18','3.16.25','3.16.27'])]:
 batch(w,c,'winter','hemanta_godavari','rama_dasharathi;laksmana;sita;bharata',list(zip(refs,['qualitative','ambiguous','qualitative','conditional','simile','narrative','conjecture'],[
 'Sun serves Antaka direction, north does not shine; winter solar direction qualitative.',
 'Puṣyanītā and extended watches of cold nights; month/season association possible, no explicit Moon-in-Puṣya or duration number.',
 'ravisaṃkrāntasaubhāgya is compound modifying Moon; transferred splendour and frost; not explicit zodiacal ingress.',
 'paurṇamāsyām full-moon context in same seasonal speech; generic seasonal description, no assertion of same-day Puṣya lunar placement.',
 'Sun risen far, frost/mist, Moon-like appearance; no measured solar altitude.',
 'Bharata austerity same season, no directly observed sky at his site.',
 'nūnam marks inference about Bharata at Sarayū, not simultaneous independent observation.'])))
for w,c,refs in [('VAL_CE','ce-6',['R_6.004.046','R_6.004.047','R_6.090.026','R_6.090.027','R_6.090.029','R_6.090.030']),('VAL_REC','val-rec-6',['6.4.52','6.4.53'])]:
 notes=[('omen','Mūla touched/smoked by Dhūmaketu (mūlavatā); Sanskrit names contact but not disk overlap, angular gap or Ketu identity.'),('omen','Star grahapīḍita in omen context; no measured occultation.')]
 if w=='VAL_CE':notes += [('simile','Rāma–Moon seized by Rāvaṇa–Rāhu metaphor; not observed lunar eclipse.'),('direct_association','Mercury samākramya Rohiṇī and stood; named sector association, no separation/contact times.'),('omen','Sun associated with Dhūmaketu; not same body/event as Mūla without proof.'),('direct_association','Mars ākramya Viśākhā and stood; no measured disk overlap or retrograde.')]
 batch(w,c,'contact','march_contacts','rama_dasharathi;laksmana',[(r,a,b) for r,(a,b) in zip(refs[:2],notes[:2])])
 if w=='VAL_CE':batch(w,c,'contact','battle_contacts','rama_dasharathi;ravana',[(r,a,b) for r,(a,b) in zip(refs[2:],notes[2:])])
batch('VAL_REC','val-rec-battle-supp','contact','battle_contacts','rama_dasharathi;ravana',[
 ('6.103.29','simile','Rāma–Moon seized by Rāvaṇa–Rāhu; adjacent Rohiṇī pada is next planetary statement.'),
 ('6.103.30','direct_association','Budha stands after approaching Rohiṇī, joined by prior pāda; not timed occultation.'),
 ('6.103.32','omen','Sun associated with Dhūmaketu, no proven continuity from march.'),
 ('6.103.33','direct_association','Aṅgāraka stands after approaching Viśākhā; no disk overlap.')])
for w,c,refs in [('VAL_CE','ce-5',['R_5.013.021','R_5.035.026','R_5.055.004']),('VAL_REC','val-rec-5',['5.15.22','5.57.5'])]:
 ns=[('simile','Sītā compared with Rohiṇī afflicted by Aṅgāraka; no actual Mars position.')]
 if w=='VAL_CE':ns+=[('simile','Rohiṇī–Moon yoga models Sītā–Rāma reunion, not observed conjunction.')]
 ns+=[('simile','Hanumān as if swallowing sky and scratching Moon; explicit iva, not occultation.')]
 batch(w,c,'contact','hanuman_sita_simile','hanuman;sita',[(r,a,b) for r,(a,b) in zip(refs,ns)])
for w,c,r in [('VAL_CE','ce-2','R_2.004.018'),('VAL_REC','val-rec-2','2.4.18')]:
 batch(w,c,'contact','dasaratha_omen','dasharatha;rama_dasharathi',[(r,'reported_omen','Sun, Mars, Rāhu afflict unnamed Daśaratha star per astrologers. No exact common longitude or natal placement.')])
batch('ADH','adh-7','pole','sage_assembly','rama_dasharathi;agastya',[
 ('7.1.6','human_sages','Visiting sages bow to Rāma after coronation.'),
 ('7.1.7','human_sages','Human named sages and seven sages, no stellar group position.'),
 ('7.1.8','human_sage','Agastya with disciples at doorway; human narrative, not polar/stellar relation.')])
batch('ADH','adh-3','agastya','agastya_visit','rama_dasharathi;laksmana;sita;sutiksna;agastya',[
 ('3.3.1','narrative','Arrive at Agastya brother at midday, no gnomon/altitude.'),
 ('3.3.2','narrative','Depart next morning for Agastya maṇḍala; earthly hermitage.'),
 ('3.3.3','geography','All-season fruits and flowers, not specific Hemanta timestamp.'),
 ('3.3.8','human_sage','Agastya teaching disciples mantra; no star.')])
batch('ADH','adh-6','contact','battle_simile','rama_dasharathi',[
 ('6.8.25','simile','Rāhu rushing upon Moon is simile (yathā), not measured eclipse.')])
batch('ADH','adh-4','winter','rain_autumn_clock','rama_dasharathi;laksmana;sugriva',[
 ('4.5.9','qualitative','Autumn named but no Puṣya/Hemanta coupling in this passage.')])
for w,c,r in [('AN_SAT','an_sat','1.5.22@1:22'),('AN_PR','pr-1-20','5.22')]:
 batch(w,c,'pole','dhruva_grant','dhruva_uttanapada',[(r,'theological','Uttānapāda son established in dhruvatva; status, not star coordinates or pole identity.')])
for w,c,r in [('AN_SAT','an_sat','1.1.17@1:17'),('AN_PR','pr-1-20','1.17')]:
 batch(w,c,'pole','solar_genealogy','trishanku',[(r,'genealogy','Satyavrata identified with Triśaṅku, king genealogy; no stellar positions.')])
for w,c,r in [('AN_SAT','an_sat','1.10.9@1:108'),('AN_PR','pr-1-20','13.110')]:
 batch(w,c,'agastya','vindhya_solar_block','agastya;vindhya',[(r,'cosmography','Agastya sent south to bind Vindhya; direction of person, not star rise.')])
batch('AN_PR','pr-1-20','agastya','setu_temple_layout','agastya',[
 ('13.194','ritual','Āgneyī (southeast) Agastya/Agastī in Rāmeśvara temple layout; not measured celestial azimuth; OCR compound uncertain.')])
for w,c,r in [('AN_VIV_SAT','an-vivaha','6.3.13@1:12'),('AN_VIV_PR','pr-vivaha','68.13')]:
 batch(w,c,'winter','marriage_winter','',[(r,'season_ritual','Hemanta bathing/play in heated water at Brahmatīrtha; no Puṣya coupling or solar measurement.')])
for w,c,refs in [('AN_SAT','an-2',['2.4.6@1:6','2.4.8@1:8']),('AN_PR','pr-21-40',['23.6','23.8'])]:
 batch(w,c,'winter','pilgrimage','rama_dasharathi',[(refs[0],'election','Puṣya election in first watch; not winter timestamp.'),(refs[1],'ritual','Puṣya praise against yoga/lagna/tārā/candra/guru/Rāhu factors; difficult OCR, no simultaneous planet positions.')])
for w,c,refs in [('AN_SAT','an_sat',['1.13.180@1:179','1.13.181@1:180','1.13.182@1:181','1.13.183@1:182','1.13.184@1:183']),('AN_PR','pr-1-20',['18.180','18.181','18.182','18.183','18.184'])]:
 batch(w,c,'contact','hanuman_eclipse_explanation','hanuman;agastya;rahu',list(zip(refs,['narrative','narrative','ritual','ritual','narrative'],[
 'Agastya explicitly speaks of Rāhu as eighth graha, not physical node geometry.',
 'Sun and Soma assigned to Rāhu by gods; doctrine.',
 'Uparāga and release from Rāhu; no measured times/angles.',
 'Release through ritual propitiation; not observed contact durations.',
 'Etiological explanation of uparāga alongside Hanumān birth/deeds; OCR aparāga/uparāga variant; no numeric geometry.'])))
batch('AN_MAN_PR','pr-manohara','pole','vasu_invocation','dhruva_vasu',[('113.10','ritual','Dhruva invoked among eight Vasus; not polar star or epoch.')])
# store exact quotations/hash; references repeated across past audits represent new adjudications not new unique events
records=[]
for i,(w,c,r,clue,e,pp,st,note) in enumerate(spec,1):
 t=corpus[c][r];records.append(dict(fact_id=f'SF{i:02}',witness=w,collection=c,native_ref=r,clue=clue,event=e,characters=pp,status=st,original_sanskrit=t.replace('\n',' / '),interpretation=note,sha256=hashlib.sha256(t.encode()).hexdigest()))
with (P/'outer_layer_four_clues.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(records)
facts=P/'event_facts.tsv'
with facts.open(encoding='utf-8') as f: old=list(csv.DictReader(f,delimiter='\t'))
keys=list(old[0]);old=[r for r in old if not re.fullmatch(r'SF\d+',r['fact_id'])]
for r in records:old.append(dict(fact_id=r['fact_id'],witness=r['witness'],native_ref=r['native_ref'],event_id=r['event'],characters=r['characters'],category='four_clues_'+r['clue'],original_sanskrit_key=r['original_sanskrit'],interpretation=r['interpretation'],status=r['status']))
with facts.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(old)
# Existing v1.22 shared-zero equal 27 sectors, no physical epoch. Puṣya index 7.
width=F(40,3);moon=(7*width,8*width)
exact=(moon[0]+180,moon[1]+180);purnima=(moon[0]-180+360,moon[1]-168+360)
names=['Aśvinī','Bharaṇī','Kṛttikā','Rohiṇī','Mṛgaśiras','Ārdrā','Punarvasu','Puṣya','Āśleṣā','Maghā','Pūrva Phalgunī','Uttara Phalgunī','Hasta','Citrā','Svātī','Viśākhā','Anurādhā','Jyeṣṭhā','Mūla','Pūrva Āṣāḍhā','Uttara Āṣāḍhā','Śravaṇa','Dhaniṣṭhā','Śatabhiṣaj','Pūrva Bhādrapadā','Uttara Bhādrapadā','Revatī']
def sectors(a):return [n for i,n in enumerate(names) if max(a[0],i*width)<min(a[1],(i+1)*width)]
assert exact==(F(820,3),F(860,3)) and sectors(exact)==['Uttara Āṣāḍhā','Śravaṇa']
assert purnima==(F(820,3),F(896,3)) and sectors(purnima)==['Uttara Āṣāḍhā','Śravaṇa','Dhaniṣṭhā']
assert all(F(270)<=x<=300 for x in (*exact,*purnima))
scenario=dict(moon_interval=list(map(str,moon)),exact_opposition=list(map(str,exact)),exact_stars=sectors(exact),purnima_interval=list(map(str,purnima)),purnima_stars=sectors(purnima),sun_sign='Makara (conditional)',caveat='Only if Moon really occupies Puṣya and the phase reference is the same event. Root does not establish either equivalence. Neither exact opposition nor adopted tithi grid is an observation. No physical zero or obliquity.')
result=dict(scope='four candidate lexical families, manually selected source rows plus context; not exhaustive semantic or manuscript collation',all_units=sum(x['units'] for x in cov),candidate_units=len(rows),category_hits=dict(Counter(k for row in rows for k in row[4].split(';'))),collections=cov,records=records,reviewed=len(records),facts=len(old),scenarios=[dict(witness='VAL_CE',ref='3.15.12–14',**scenario),dict(witness='VAL_REC',ref='3.16.12–14',**scenario)],charts=[
 {'witness':'Vālmīki CE','pole':'Other southern Saptarṣi and Triśaṅku outside vaiśvānarapatha; march dhruvaṃ ambiguous','agastya':'Human sage marks south; Vindhya narrative','winter':'Hemanta + Puṣyanītā + winter full-Moon description; conditional solar envelope only','contact':'Mercury/Rohiṇī and Mars/Viśākhā; Dhūmaketu/Mūla association; no measured occultation'},
 {'witness':'Vālmīki received','pole':'Same textual categories independently; truncated inverted-Triśaṅku pāda; no exact position','agastya':'South traversed by sage; Vindhya does not grow','winter':'Independent 3.16.12–14 conditional envelope only','contact':'Received full battle supplement supports independent associations; no measured disk overlap'},
 {'witness':'Adhyātma','pole':'Named human sages and Saptarṣi assembly only in reviewed passage','agastya':'Hermitage and visiting teacher; noon/next morning not elevation','winter':'Rain→autumn; no authenticated Hemanta–Puṣya pair','contact':'Rāhu–Moon simile; no measured occultation'},
 {'witness':'Ānanda Sāra (SAT / OCR)','pole':'Dhruvatva theological; Triśaṅku genealogy','agastya':'Vindhya blocked Sun restored; southward human journey','winter':'Separate Puṣya election and Hemanta bathing, not co-event','contact':'Agastya explains uparāga, Rāhu eighth graha; no angular contacts'},
 {'witness':'Ānanda Manohara (9, 12 retained separately)','pole':'Dhruva as Vasu in ritual; no star altitude','agastya':'Ritual ṛṣi, not astronomical observation','winter':'No winter Puṣya co-event validated','contact':'No timed occultation established'}])
assert result['all_units']==63704 and len(records)==len({x['fact_id'] for x in records})
(P/'outer_layer_four_clues_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
# Deterministic gzip for repeatable build
import io
buf=io.StringIO(newline='');w=csv.writer(buf,delimiter='\t',lineterminator='\n');w.writerow(['collection','chapter','native_ref','ordinal','clues','original_sanskrit','sha256']);w.writerows(rows)
(P/'outer_layer_four_clues_candidates.tsv.gz').write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
print('units',result['all_units'],'candidates',len(rows),'category hits',result['category_hits'],'reviewed',len(records),'facts',len(old))
