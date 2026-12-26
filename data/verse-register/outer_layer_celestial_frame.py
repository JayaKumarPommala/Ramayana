"""Original Sanskrit snapshot concordance and frame identifiability audit.
No epoch, astronomical rates, current obliquity, catalogue coordinates, or commentary.
"""
import csv,gzip,hashlib,json,re,unicodedata
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent; root=P.parents[1]; src=root/'docs/data'
meta=json.loads((src/'sources.json').read_text())
corpus={s['id']:{r:t for _,r,t in json.load(gzip.open(src/s['file']))} for s in meta}
patterns={
 'turning':r'uttarāya[ṇn]|dakṣiṇāya[nṇ]|viṣuva|उत्तरायण|उत्तरायन|दक्षिणायन|विषुव',
 'obscuration':r'svarbhānu|svar-bhānu|aparvaṇ|parvakāl|sūryagrahaṇ|candragrahaṇ|uparāg|स्वर्भानु|अपर्वण|पर्वकाल|सूर्यग्रह|चन्द्रग्रह|चंद्रग्रह|उपराग',
 'direction':r'diśi yāmy|uttareṇa parikram|pūrvā.*saṃdhyā|paścimāṃ saṃdhyā|दिशि याम्य|उत्तरेण परिक्रम|पश्चिमां सन्ध्या|पूर्वा.*सन्ध्या',
 'star_pair':r'rohiṇī.{0,25}(?:candra|śaś)|(?:candra|śaś).{0,25}rohiṇī|रोहिणी.{0,25}(?:चन्द्र|शश)|(?:चन्द्र|शश).{0,25}रोहिणी',
 'season_sky':r'śāradīṃ rajan|śaradguṇa|prauṣṭhapad|āṣāḍhīm|शारदीं रजनी|शरद्गुण|प्रोष्ठपद|आषाढी',
}
rx={k:re.compile(v,re.I|re.S) for k,v in patterns.items()}
coverage=[]; candidates=[]
for s in meta:
 rows=json.load(gzip.open(src/s['file'])); count=Counter()
 for i,(ch,ref,t) in enumerate(rows,1):
  hits=[k for k,p in rx.items() if p.search(unicodedata.normalize('NFC',t))]
  if hits: count.update(hits);candidates.append([s['id'],ch,ref,i,';'.join(hits),t.replace('\n',' / ')])
 coverage.append(dict(collection=s['id'],units=len(rows),hits=dict(count)))
# source-local observations, not transposed between works/editions
spec=[]
def add(w,c,ref,event,people,kind,status,meaning):spec.append((w,c,ref,event,people,kind,status,meaning))
for c,w,refs in [('ce-3','VAL_CE',['R_3.022.003','R_3.022.009','R_3.022.011','R_3.022.012','R_3.022.018']),('val-rec-3','VAL_REC',['3.23.3','3.23.9','3.23.12','3.23.13','3.23.18'])]:
 meanings=['Solar halo obscuration; no measured disk geometry.','Red twilight-like glow explicitly outside twilight; not a clock reading.','Svarbhānu seizes Sun aparvaṇi: non-parvan exceptional omen. Do not impose ordinary eclipse.','Daytime darkness or stars visible; no named stellar identification or duration.','Context labels phenomena mahāutpāta, portent, not observational log.']
 for r,m in zip(refs,meanings):add(w,c,r,'khara_omen','khara;rama_dasharathi;laksmana','obscuration','omen',m)
for c,w,refs in [('ce-7','VAL_CE',['R_7.035.021','R_7.035.023','R_7.035.031','R_7.035.035']),('val-rec-7','VAL_REC',['7.35.21','7.35.23','7.35.31','7.35.35'])]:
 for r,m in zip(refs,['Birth narrated before mother leaves; no exact age or tithi supplied.','Infant sees rising Sun; no azimuth or named star.','Rāhu seeks Sun on same day as leap, not necessarily day of birth.','Parvakāla explicitly reported by Rāhu; intended solar seizure, no observed contact times.']):
  add(w,c,r,'hanuman_infancy','hanuman;anjana;rahu','solar_phase','narrative',m)
for c,w,refs in [('ce-2','VAL_CE',['R_2.110.011']),('val-rec-2','VAL_REC',['2.118.11'])]:
 add(w,c,refs[0],'anasuya_rohini','anasuya;sita','star_pair','variant_non_observation','CE ca vs received na changes polarity of Moon-without-Rohiṇī statement. Ethical illustration, no timed observation or continuous conjunction.')
add('VAL_CE','ce-2','R_2.043.008','exile_route','rama_dasharathi;sita;laksmana;agastya','direction','geographic','Agastya-inhabited direction describes travel, not the azimuth or altitude of a star.')
for c,w,refs in [('ce-4','VAL_CE',['R_4.027.034','R_4.027.035','R_4.029.002']),('val-rec-4','VAL_REC',['4.28.54','4.28.55','4.30.2'])]:
 for r,m in zip(refs,['Prauṣṭhapada named during rainy-season speech; no exact lunar longitude.','Bharata has reached Āṣāḍhī; report not a simultaneous measured lunar phase; calendrical interval unresolved.','Clear Moon in autumn night; no full Moon word, named star or azimuth.']):
  add(w,c,r,'rain_autumn_clock','rama_dasharathi;laksmana;bharata;sugriva','season','qualitative',m)
for c,w,refs in [('ce-4','VAL_CE',['R_4.039.048','R_4.039.057','R_4.041.035','R_4.041.036','R_4.041.037']),('val-rec-4','VAL_REC',['4.40.62','4.40.63','4.42.41','4.42.42'])]:
 messages=(['East contains Udaya mountain; directional cosmography.','Red eastern twilight; no measured solar azimuth.','Western twilight at Meru in cosmographic narrative.','Sun becomes invisible, goes to Asta mountain; no measured altitude.','Distance and half-muhūrta in cosmography, not observed angular motion.'] if w=='VAL_CE' else ['Truncated eastern mountain/Sun pāda; no direction imported from CE.','Truncated eastern gateway pāda; full received root elsewhere, see ledger.','Western twilight at Meru in received passage.','Sun goes to Asta mountain; no measured altitude.'])
 for r,m in zip(refs,messages):add(w,c,r,'sugriva_directions','sugriva','horizon','cosmography',m)
for r,m in [('4.3.49','Rainy days explicitly planned; duration not quantified here.'),('4.5.1','Niśāmukha, onset of night; no precise time.'),('4.5.6','Moon shines like Sun in Rama’s lament; metaphor, no phase or position.'),('4.5.7','Moon addressed as shining on Sita and Rama; no angle.'),('4.5.9','Śarad explicitly arrived; no solar extremum or lunar mansion.')]:
 add('ADH','adh-4',r,'rain_autumn_clock','rama_dasharathi;laksmana;sita;sugriva','season','qualitative',m)
add('ADH','adh-6','6.1.37','journey_simile','rama_dasharathi;laksmana','stars','simile','Sun and Moon attended by stars are a simile, not a conjunction.')
add('ADH','adh-7','7.1.7','sage_assembly','rama_dasharathi','stars','human_sages','Named visiting sages called saptarṣayaḥ; not a stellar observation.')
add('ADH','adh-2','2.1.14','divine_pair','rama_dasharathi;sita','star_pair','metaphor','Rama identified with Moon and Sita with Rohiṇī; theology, no actual conjunction.')
for c,w,refs in [('an_sat','AN_SAT',['1.10.2@1:101','1.10.3@1:102','1.10.5@1:104','1.10.6@1:105','1.10.9@1:108']),('pr-1-20','AN_PR',['13.102','13.103','13.105','13.106','13.110'])]:
 for r,m in zip(refs,['Vindhya obstructs Sun path in narrative.','Sun rises in direction of Yama at dawn (south); mythic blockage, not measured seasonal sunrise.','East and north suffer prolonged solar heat; abnormal day/night narrative.','West and south see sky with stars/grahas; no identities or time interval.','Agastya directed south; human sage, not measured stellar rise.']):
  add(w,c,r,'vindhya_solar_block','vindhya;agastya','solar_direction','cosmography',m)
add('AN_SAT','an_sat','1.3.55@1:251','videha_land_grant','janaka;sita','obscuration','narrative','Land granted at solar eclipse before furrow discovery; no date, phase or star; not Sita birth eclipse.')
add('AN_SAT','an_sat','1.3.56@1:252','videha_land_grant','janaka;sita','interval','qualitative','Repeated annual search for muhūrta over long time; eclipse grant cannot be equated with later emergence.')
add('AN_SAT','an_sat','1.3.57@1:253','sita_emergence','sita;janaka','birth_context','narrative','Plough produces casket after later chosen muhūrta; no measured interval or natal stellar placement.')
add('AN_SAT','an-3','3.9.24@1:24','pilgrimage_merit','rama_dasharathi','obscuration','ritual','Solar eclipse at Kurukṣetra is ritual merit comparison; not observed event.')
add('AN_SAT','an_sat','1.10.19@1:118','vindhya_solar_block','vindhya;agastya','solar_direction','cosmography','Solar courses return to normal; explicitly marks prior directional conditions as a disruption, not recurring solstice.')
add('AN_PR','pr-1-20','13.119','vindhya_solar_block','vindhya;agastya','solar_direction','cosmography','Independent OCR parallel: normal solar courses restored, no seasonal turning point.')
# Authoritative source rows; use exact locators and store full text + hash.
records=[]
for i,(w,c,r,e,people,kind,status,m) in enumerate(spec,1):
 t=corpus[c][r]; records.append(dict(fact_id=f'CF{i:02}',witness=w,collection=c,native_ref=r,event=e,characters=people,category=kind,status=status,original_sanskrit=t.replace('\n',' / '),interpretation=m,sha256=hashlib.sha256(t.encode()).hexdigest()))
with (P/'outer_layer_celestial_frame.tsv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(records[0]),delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(records)
# Append idempotently without overwriting existing facts.
facts=P/'event_facts.tsv'
with facts.open(encoding='utf-8') as f: old=list(csv.DictReader(f,delimiter='\t'))
keys=list(old[0]); old=[row for row in old if not re.fullmatch(r'CF\d+',row['fact_id'])]
for x in records:old.append(dict(fact_id=x['fact_id'],witness=x['witness'],native_ref=x['native_ref'],event_id=x['event'],characters=x['characters'],category=x['category'],original_sanskrit_key=x['original_sanskrit'],interpretation=x['interpretation'],status=x['status']))
with facts.open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(old)
# No quantitative equations for the physical frame emerge in these witnesses.
# Model: sin(delta)=sin(epsilon)*sin(lambda-theta) for Sun on ideal ecliptic.
# Sunrise at h=0: cos(A)=sin(delta)/cos(phi), A from north.
# An azimuth sign only gives an inequality; all relative-longitude differences
# invariant under a shared rotation. No measured frame parameters estimated.
frames=[
 {'witness':'Vālmīki CE','anchors':'Dhruva/sages, paired nakṣatra/graha, west/east qualitative, seasonal southern Sun, parvakāla and exceptional aparvaṇi','physical_frame':'qualitative compass and polar association only','unresolved':'physical pole, equinox-to-stellar zero, obliquity, site latitude, all absolute star coordinates'},
 {'witness':'Vālmīki received','anchors':'independent Dhruva and graha-star pairs, solar east/west, rainy/autumn clock, parvakāla and exceptional aparvaṇi','physical_frame':'qualitative compass and polar association only','unresolved':'same types of measurements missing; Rohiṇī ca/na variant independently preserved'},
 {'witness':'Adhyātma','anchors':'own Meṣa/Punarvasu birth labels, rainy → autumn sequence, Moon at dusk in lament, sage names','physical_frame':'calendar and local night reference only','unresolved':'no measured pole, equinox, obliquity, site latitude, named stellar direction'},
 {'witness':'Ānanda (Sāra / SAT, Pr OCR)','anchors':'Meru circuit, south dawn in Vindhya narrative, east/north heat, west/south starry sky; separate eclipse grant','physical_frame':'qualitative directional cosmography only','unresolved':'not an observed solstice, no exact azimuth, pole altitude, star catalogue or obliquity'},
 {'witness':'Ānanda Manohara 9 and 12 (separate passage charts)','anchors':'own natal labels, midday, ritual northwest Arundhatī; no measured stellar direction','physical_frame':'local meridian only under ideal midday, ritual direction not sky coordinate','unresolved':'no frame calibration; no transfer from Sāra'}]
result=dict(scope='targeted scan of existing Sanskrit snapshots; not manuscript collation or exhaustive manual review',all_units=sum(x['units'] for x in coverage),collections=coverage,candidate_units=len(candidates),category_hits=dict(Counter(z for row in candidates for z in row[4].split(';'))),reviewed=len(records),frames=frames,records=records,identifiability={'absolute_reference_equations':0,'numeric_obliquity_constraints':0,'measured_azimuths':0,'measured_occultation_contacts':0,'numeric_frame_solution':None,'proof':'Relative longitudes are invariant under a common rotation. Qualitative southward declination is compatible with every positive epsilon below 90 degrees by choosing an appropriate seasonal phase; no observation supplies magnitude. Even an exact direction E/W at h=0 gives delta=0, not epsilon. A named Dhruva without physical catalogue identity or altitude does not determine equatorial pole orientation.'})
assert len(records)==len(set(x['fact_id'] for x in records))
assert result['all_units']==63704
(P/'outer_layer_celestial_frame_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with gzip.open(P/'outer_layer_celestial_frame_candidates.tsv.gz','wt',encoding='utf-8',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['collection','chapter','native_ref','ordinal','categories','original_sanskrit']);w.writerows(candidates)
print('units',result['all_units'],'candidates',len(candidates),'reviewed',len(records),'facts',len(old),result['category_hits'])
