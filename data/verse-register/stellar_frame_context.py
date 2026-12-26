"""Focused four-lead semantic/context closure, v1.28. Original Sanskrit only.
Exact root references from the existing indexed witnesses. No astronomical constants."""
from pathlib import Path
import csv,gzip,json,hashlib,collections,io,re
P=Path(__file__).resolve().parent; D=P.parents[1]/'docs/data'
source=json.loads((D/'sources.json').read_text())
corpus={}
for s in source:
 for _,r,t in json.load(gzip.open(D/s['file'])):corpus[s['id'],r]=t
def work(c):
 return 'Vālmīki CE' if c.startswith('ce-') else 'Vālmīki received' if c=='val_rec' or c.startswith('val-rec-') else 'Adhyātma' if c.startswith('adh') else 'Ānanda SAT' if c.startswith('an') else 'Ānanda print/OCR'
# Complete adjudication of lexical hits carrying any of the five selected labels, not all star names.
labels={'Svātī','Abhijit','Punarvasu','Viśākhā','Brahmarāśi'}
candidate=[x for x in csv.DictReader(gzip.open(P/'stellar_sequence_candidates.tsv.gz','rt'),delimiter='\t') if labels.intersection(x['lexical_labels'].split(';'))]
judgments={}
def j(c,refs,lead,grade,claim):
 for r in refs.split():judgments[c,r]=(lead,grade,claim)
j('ce-1','R_1.013.035','Abhijit','ritual homonym','Abhijit/Viśvajit named alongside sacrifices; not a direction.')
j('val_rec','1.14.40','Abhijit','ritual homonym','Received sacrifice enumeration; not a star bearing.')
j('ce-4','R_4.062.015','Abhijit','contextual direction','Direction toward Abhijit in southern search campaign; stellar/time/victory referent unresolved.')
j('val-rec-4','4.63.15','Abhijit','contextual direction','Independent received southern search campaign; referent unresolved.')
for c,refs in [('ce-6','R_6.015.022'),('val-rec-6','6.22.72')]:
 j(c,refs,'Svātīpatha','path simile','Nala’s terrestrial bridge compared to a celestial path; not a measured curve or ecliptic identification.')
for c,refs in [('ce-5','R_5.055.002'),('val-rec-5','5.57.2')]:
 j(c,refs,'Svātīpatha / pairs','poetic catalogue','Sky-ocean stanza makes Punarvasu fish and Svātī swan; no sequence or orbital path.')
for c,refs in [('ce-2','R_2.004.021'),('val-rec-2','2.4.21')]:
 j(c,refs,'Punarvasu','temporal prediction','Punarvasu before Puṣya, predicted tomorrow; no angle or measured elapsed interval.')
for c,refs in [('ce-6','R_6.059.023'),('val-rec-6','6.71.24')]:
 j(c,refs,'Punarvasu pair','interior simile','Face between earrings compared to full lunar disk within Punarvasu; no actual timed lunar placement.')
j('val_rec','1.29.25','Punarvasu','simile','Viśvāmitra compared with Moon associated with Punarvasu; no sighting.')
for c,refs in [('ce-2','R_2.036.011'),('val-rec-2','2.41.12')]:
 j(c,refs,'Viśākhā','omen description','Smoky Viśākhās at departure; contrast with clear dual at march; no angular motion or quantified interval.')
for c,refs in [('ce-6','R_6.004.045'),('val-rec-6','6.4.51')]:
 j(c,refs,'Viśākhā pair','dual description','vimale/prakāśete/viśākhe are dual; supports two linked members, no distances.')
for c,refs in [('ce-6','R_6.090.030'),('val-rec-battle-supp','6.103.33')]:
 j(c,refs,'Viśākhā','graha association','Mars stands after encroaching on Viśākhā (Indrāgni deity); no angle.')
j('val-rec-6','6.76.14','Viśākhā pair','interior simile','Aṅgada amid two opponents compared to full Moon between Viśākhās.')
for c,refs in [('ce-6','R_6.004.043'),('val-rec-6','6.4.49')]:
 j(c,refs,'Dhruva','polar candidate','prakāśante is shining, pradakṣiṇam rightward/circumambulatory; dhruvam may be nominal or adverbial. No measured diurnal track.')
j('adh','1.3.14','Punarvasu','natal label','Independent Adhyātma natal Punarvasu; not a pair measurement.')
j('adh-7','7.8.10','Svātīpatha','false segmentation','nivedayasva atibalasya (nivedayasvātibalasya); not Svātī.')
j('pr-manohara','114.3','Punarvasu','ritual preference','Rāghava’s favored mansion; not a timed observation.')
j('pr-manohara','118.95','Punarvasu','ritual prescription','Caitra bright Aṣṭamī and Budha combination in observance instruction; not natal time.')
j('pr-manohara','118.99','Punarvasu','conditional ritual','Caitra bright Navamī if accompanied by Punarvasu; ritual condition not guaranteed birth observation.')
j('pr-manohara','118.136','Viśākhā','deity homonym','Viśākha among deities to worship on tithis, masculine viśākhaḥ; not Viśākhā sky pair.')
j('pr-manohara','121.4','Punarvasu','natal label','Independent Manohara 12 natal event; no angle.')
j('val-rec-7','7.98.5','Punarvasu','false segmentation','punar vasudhātalāt, again from the ground, not Punarvasu.')
assert {(x['collection'],x['native_ref']) for x in candidate}==set(judgments), ({(x['collection'],x['native_ref']) for x in candidate}-set(judgments),set(judgments)-{(x['collection'],x['native_ref']) for x in candidate})
rows=[]
def row(c,r,lead,grade,claim,event='',chars=''):
 t=corpus[c,r]
 return dict(witness=work(c),collection=c,ref=r,lead=lead,grade=grade,assessment=claim,event=event,characters=chars,sanskrit=t.replace('\n',' / '),sha256=hashlib.sha256(t.encode()).hexdigest())
for x in candidate:rows.append(row(x['collection'],x['native_ref'],*judgments[x['collection'],x['native_ref']]))
# Context support and selected newly registered source-local evidence.
context=[]
def ctx(c,r,lead,grade,claim,event,chars,register=False):
 x=row(c,r,lead,grade,claim,event,chars);x['register']=register;context.append(x)
for c,refs in [('ce-4',['R_4.040.001','R_4.057.023','R_4.063.004']),('val-rec-4',['4.41.1','4.58.25','4.64.4'])]:
 for r,claim in zip(refs,['Sugrīva dispatches selected vānaras south (dakṣiṇām).','Sampāti directs them to the southern shore across the ocean; terrestrial, not stellar bearing.','Party reaches north shore of southern ocean; this does not assert motion north.']):
  ctx(c,r,'Abhijit','terrestrial direction',claim,'southern_search','hanuman;angada;sugriva',True)
for c,r,claim,reg in [('ce-6','R_6.015.020','Bridge 10 yojanas wide, 100 long; terrestrial ratio 10:1 already registered.',False),('val-rec-6','6.22.74','Received same 10 by 100 dimensions; not angular scale.',False),('ce-6','R_6.015.026','Bridge like a sīmanta (parting/line) in ocean; independent shape analogy, supports elongated visual form.',True),('val-rec-6','6.22.78','Received sīmanta analogy; no angle or identification with solar path.',True)]:
 ctx(c,r,'Svātīpatha','terrestrial form',claim,'bridge_simile','nala',reg)
for c,rs in [('ce-6',['R_6.059.022','R_6.059.024','R_6.059.025','R_6.059.026']),('val-rec-6',['6.71.23','6.71.25','6.71.26','6.71.27'])]:
 for r,claim in zip(rs,['Paired arms compared to mountain peaks, establishing the surrounding simile sequence.','Rāma asks identity of rākṣasa; not a sky report.','Vibhīṣaṇa answers Rāma.','Rākṣasa identified as Daśagrīva Rāvaṇa.']):
  ctx(c,r,'Punarvasu pair','narrative context',claim,'battle_simile','rama_dasharathi;vibhisana;ravana')
for c,r,claim in [('val-rec-6','6.76.13','Opponent pair in battle.'),('val-rec-6','6.76.15','Aṅgada guarded by Mainda and Dvivida; Moon analogy in prior verse is the battlefield comparison.')]:
 ctx(c,r,'Viśākhā pair','narrative context',claim,'battle_simile','angada;mainda;dvivid a'.replace(' ',''))
for c,r,claim in [('ce-6','R_6.004.040','Lakṣmaṇa explicitly introduces nimittāni in sky and earth: omen speech.'),('val-rec-6','6.4.46','Received explicit omen speech.'),('ce-6','R_6.004.042','Clear directions and Sun, Uśanas following Rāma; no angular separation.'),('val-rec-6','6.4.48','Uśanas follows Rāma, no angle.'),('ce-6','R_6.004.044','Triśaṅku with priest, no identified second star.'),('val-rec-6','6.4.50','Triśaṅku with priest; received wording retains provenance.'),('ce-1','R_1.059.027','dhruvāṇi agrees with plural nakṣatrāṇi, permanence not a named pole.'),('val_rec','1.60.28','Received same adjectival permanence.'),('ce-4','R_4.064.015','Pradakṣiṇīkṛtaḥ in Jāmbavān’s ritual circumambulation account; confirms ordinary circumambulation vocabulary, not astronomical axis.'),('val-rec-4','4.65.15','Received ritual parallel, not astronomical.')]:
 ctx(c,r,'Dhruva','context discriminator',claim,'march_sky' if c.endswith('6') else 'cosmography_context','laksmana' if c.endswith('6') else 'visvamitra' if c in ('ce-1','val_rec') else 'jambavan',r in ['R_6.004.040','6.4.46','R_4.064.015','4.65.15'])
for i,x in enumerate(rows+context,1):x['id']=f'FC{i:02}'
# Exact source integrity validation for all selected verse rows.
assert len({(x['collection'],x['ref']) for x in rows+context})==len(rows+context)
for x in rows+context:assert x['sha256']==hashlib.sha256(corpus[x['collection'],x['ref']].encode()).hexdigest()
# Constructive counterexamples: distinct axes yield identical within-track distances.
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def gram(a):return [[dot(x,y) for y in a] for x in a]
def axis(a):return cross(sub(a[1],a[0]),sub(a[2],a[0]))
a=[(1,0,0),(0,1,0),(-1,0,0)];b=[(1,0,0),(0,0,1),(-1,0,0)]
assert gram(a)==gram(b) and axis(a)!=axis(b)
cases=[
 {'lead':'Svātīpatha','result':'Elongated visible path analogy; terrestrial ratio 10:1','equation':'L/W = 100/10 = 10 (bridge only)','unlocked':'Shape category only','missing':'Angular arc, width, projection, orientation, physical identification'},
 {'lead':'Abhijit','result':'Southern search context established; star identification not established','equation':'IF due south at upper transit: δ < φ; h = 90° − |φ−δ|','unlocked':'Geographic context, not observed star bearing','missing':'Identified celestial referent, exact bearing, transit, latitude, altitude'},
 {'lead':'Punarvasu / Viśākhā','result':'Paired/interior morphology, not timed lunar sighting','equation':'IF full disk lies between points on a common shortest arc: separation ≥ 2ρ','unlocked':'Conditional dimensionless lower bound relative to lunar radius ρ only (not asserted by root)','missing':'Actual measured disk/angular radius, alignment, epoch, separation'},
 {'lead':'Dhruva / Brahmarāśi','result':'Possible common polar reference; shining/rightward wording, not sampled orbit','equation':'P·(u₁−u₀)=P·(u₂−u₀)=0; P ∥ (u₁−u₀)×(u₂−u₀)','unlocked':'Formula only, no measured vectors','missing':'Three noncollinear measured directions of same star on diurnal circle; sign/order and solar cross-frame metric'}]
# Register only explicitly new context records, retaining same event/source provenance.
fp=P/'event_facts.tsv';old=list(csv.DictReader(fp.open(encoding='utf-8'),delimiter='\t'));keys=list(old[0]);old=[x for x in old if not re.fullmatch(r'FC\d+',x['fact_id'])]
ws={'Vālmīki CE':'VAL_CE','Vālmīki received':'VAL_REC','Adhyātma':'ADH','Ānanda SAT':'AN_SAT','Ānanda print/OCR':'AN_PR'}
new=[x for x in context if x['register']]
existing={(x['witness'],x['native_ref']) for x in old}
assert all((ws[x['witness']],x['ref']) not in existing for x in new)
for x in new:old.append(dict(fact_id=x['id'],witness=ws[x['witness']],native_ref=x['ref'],event_id=x['event'],characters=x['characters'],category='stellar_frame_context',original_sanskrit_key=x['sanskrit'],interpretation=x['assessment'],status=x['grade']))
with fp.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(old)
out=dict(version='1.28',units=sum(s['count'] for s in source),collections=len(source),focused_hits=len(rows),context_rows=len(context),reviewed=len(rows)+len(context),new_event_records=len(new),total_event_records=len(old),metric_inputs=0,counts=dict(collections.Counter(x['witness'] for x in rows)),cases=cases,rows=rows+context,geometry_test={'a':a,'b':b,'axis_a':axis(a),'axis_b':axis(b),'gram':gram(a),'note':'Synthetic unit vectors for rotation invariance only; not Rāmāyaṇa stellar positions.'},birth_delta='None; all 50 independent birth records retained.')
(P/'stellar_frame_context_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (P/'stellar_frame_context_reviewed.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])+['register'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows+context)
print('focused',len(rows),'context',len(context),'new',len(new),'total',len(old),'metric inputs',0)
