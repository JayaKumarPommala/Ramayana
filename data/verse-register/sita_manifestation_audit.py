"""Source-local Sītā continuity ledger. No chronological or physical constants fitted."""
import gzip,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
ROOT=R.parents[1]
def refs(a,b):return [f'{a}.{i}' for i in b]
def sat(a,b,c):return [f'{a}.{i}@1:{j}' for i,j in zip(b,c)]
S=[
('SM01','ce-7','VAL_CE', [f'R_7.017.{i:03}' for i in [7,8,25,26,27,28,29,30,31]],'Vedavatī → Sītā; Kṛta → Tretā; Kuśadhvaja son of Bṛhaspati. No named Kalpa or cycle ordinal.'),
('SM02','val-rec-7','VAL_REC',refs('7.17',[7,8,25,26,27,28,35,36,37,38,39,42,43]),'Received lotus-born intermediary and sea episode, absent from CE constituted main text; intermediary Yuga unknown.'),
('SM03','adh-2','ADH',refs('2.4',[75,76,77,78]),'Sītā recalls hearing many Rāmāyaṇas repeatedly from Brahmins, not personal memories; no title, Kalpa, count or Yuga for them.'),
('SM04','adh-5','ADH',refs('5.1',[48,49,50,51,52,53,54]),'Laṅkinī: this Rāma and Yogamāyā Sītā in Tretā of 28th recurrence, named Kalpa/Manu unresolved.'),
('SM05','adh-3','ADH',refs('3.7',[1,2,3,4,5]),'Māyā-Sītā substitute and authentic Sītā in Agni for a year; concurrent identities, not two births.'),
('SM06','adh-6','ADH',refs('6.12',[67,75,83,84]),'Māyā-Sītā made for the task; Agni episode, same narrative.'),
('SM07','an_sat','AN_SAT',sat('1.3',[88,94,95,96],[184,190,191,192])+sat('1.3',[8,9,18,23,31,44,45,46,52,53,55,56,57],[204,205,214,219,227,240,241,242,248,249,251,252,253])+['1.3.270@1:266','1.3.74@1:270','1.3.76@1:272'],'Padmākṣa daughter Padma from citron → fire → jewel box → Mithilā plough discovery → Sītā. Solar eclipse land grant before discovery, jātaka arranged but no chart given. No ordinal.'),
('SM08','pr-1-20','AN_PR',refs('3',range(188,197)),'Print witness corroborates Padmākṣa and citron origin; OCR retained.'),
('SM09','an_sat','AN_SAT',sat('1.9',range(88,96),range(87,95)),'Sītā herself calls childhood box visit first, abduction second, predicts third and fourth returns to Laṅkā; visit ordinals not avatāra/Kalpa ordinals.'),
('SM10','pr-1-20','AN_PR',refs('11',[88,89,90,91,92,93,95]),'Print witness of four visits, including prophecy about Pauṇḍraka/hundred-headed Rāvaṇa and Mūlakāsura.'),
('SM11','pr-76-92','AN_PR',refs('81',[74,78])+refs('82',[1,5,6,7,8,9,10]),'Sītā projects shadow/Chaṇḍikā against Mūlakāsura; Rāma and Sītā witness from Puṣpaka; distinct local shadow episode.'),
('SM12','pr-manohara','AN_MAN_PR',refs('116',range(61,71)),'Catalogue of Rāmāyaṇas and statement thousands of Rāma narratives; not dated and not identified as the ones Sītā heard. OCR segmentation retained.'),
('SM13','pr-manohara','AN_MAN_PR',refs('126',[6,38]),'Padmākṣasutā, Mātuluṅgī, Janakajā, Avanijā and Mūlakāsuraghātinī epithets; no independent births.'),
]
# External sources, original Sanskrit only; quoted key pādas, not a reconstructed edition.
E=[
('SM14','DEVIBHAGAVATA','9.16.52–53','https://eternalraga.com/en/scriptures/puranas/devi-bhagavatam/9/16','कृते युगे वेदवती कुशध्वजसुता शुभा । त्रेतायां रामपत्नी च सीतेति जनकात्मजा ॥ तच्छाया द्रौपदी देवी द्वापरे द्रुपदात्मजा । त्रिहायणी च सा प्रोक्ता विद्यमाना युगत्रये ॥','Vedavatī in Kṛta, true Sītā in Tretā, her shadow as Draupadī in Dvāpara; no ordinal or named Kalpa.'),
('SM15','DEVIBHAGAVATA','9.16.2–5,19,21–23,34,49–51,62','https://eternalraga.com/en/scriptures/puranas/devi-bhagavatam/9/16','इत्युक्त्वा सा च योगेन देहत्यागं चकार ह । गङ्गायां तां च संन्यस्य स्वगृहं रावणो ययौ','Kuśadhvaja and Mālavati; Vedavatī relinquishes body by yoga, Gaṅgā disposal; Agni shadow, Puṣkara divine 300,000 years, Svargalakṣmī then Draupadī; real Sītā returns to Kamalā.'),
('SM16','DEVIBHAGAVATA','9.15.7–10,46–50','https://www.hindi.satsangdhara.net/deviP/deviP-09-15.htm','कालोऽतियातो दैवेन युगानामेकविंशतिः','Dakṣa-sāvarṇi to Indra-sāvarṇi paternal genealogy, Vṛṣadhvaja, Ratha-dhvaja, Dharma-dhvaja/Kuśadhvaja; 21 yugas elapsed (class unspecified). Not ruling-Manu assignment.'),
('SM17','BRAHMAVAIVARTA','2.14.3,19,21–22,31–34,48–54,63','https://dharmasthan.in/books/brahma-vaivarta-purana/prakriti-khanda/adhyaya-14','कृते युगे वेदवती कुशध्वजसुता शुभा । त्रेतायां रामपत्नी च सीतेति जनकात्मजा । तच्छाया द्रौपदी देवी द्वापरे द्रुपदात्मजा । त्रिहायणीति सा प्रोक्ता विद्यमाना युगत्रये','Parallel Kṛta→Tretā→Dvāpara true/shadow chain; 300,000 divine years and Svargalakṣmī before Draupadī; no ordinal. Parallel wording not independent astronomical observation.'),
('SM18','BRAHMAVAIVARTA','4.116.15–24','https://indike.org/pramana/in.purana.brahmavaivarta.4.116','kṛtayuge vedavatī tretāyāṃ janakātmajā / dvāpare draupadī chāyā tena kṛṣṇā trihāyaṇī','Alternative shadow account: Nārāyaṇasarovara, 100 divine years, present Pāṇḍavas, future Svargalakṣmī. Do not merge with 2.14.'),
('SM19','KURMA','2.34.125–139','https://sanskritdocuments.org/doc_z_misc_general/tIrthamAhAtmyamkUrmapurANe.html','chāyā','Agni substitution; shadow consumed in fire, true Sītā restored. Conflicts with shadow survival in other Purāṇas. No local ordinal.'),
('SM20','ADBHUTA','8.34–39','https://vedpuran.net/wp-content/uploads/2021/05/adbhut-ramayan-hindi.pdf#page=105','विमानवरमारुह्य कुरुक्षेत्रं जगाम सा । तत्र गर्भं विनिक्षिप्य निश्चखान भुवस्तले ॥','Mandodarī deposits embryo in Kurukṣetra, Janaka plough discovery; different conception narrative, no ordinal or named Kalpa.'),
('SM21','PADMA','5.116 colophon','https://www.wisdomlib.org/hinduism/book/padma-purana-sanskrit/d/doc428054.html','purākalpīyarāmāyaṇakathana','Former-Kalpa narrative; no specific name, Manu, Yuga or one-to-one match to Sītā’s heard stories.'),
('SM22','BRAHMAVAIVARTA','2.13.7–10','https://indike.org/pramana/in.purana.brahmavaivarta.2.13','dakṣasāvarṇi','Different paternal genealogy from Devībhāgavata; no contemporary Manu assigned to Sītā.'),
]
TRACKS=[
['VAL_CE','Vedavatī → Janaka’s Sītā','Kṛta → Tretā','Unknown','Unknown','SM01'],
['VAL_REC','Vedavatī → lotus maiden → Janaka’s Sītā','Kṛta → unknown intermediary → Tretā','Unknown','Unknown','SM02'],
['ADH','Sītā ↔ concurrent Māyā-Sītā; earlier heard narratives unassigned','28th Tretā recurrence (this story only)','Unknown','Unknown','SM03–06'],
['AN_SAT','Padma → box → Sītā; four visits to Laṅkā (first two narrated, latter two predicted)','Tretā (Sāra 1.6.1); ordinal unknown','Unknown','Vaivasvata lineage only','SM07,09'],
['AN_PR','Padma → Sītā; projected Chaṇḍikā','Ordinal unknown','Unknown','Unknown','SM08,10–11'],
['AN_MAN_PR','Same-source named epithets and catalogue','Unknown','Unknown','Unknown','SM12–13'],
['DEVIBHAGAVATA','Vedavatī → true Sītā → Kamalā; shadow → Svargalakṣmī → Draupadī','Kṛta → Tretā → Dvāpara (shadow)','Unknown','Genealogy only','SM14–16'],
['BRAHMAVAIVARTA','2.14: shadow → Svargalakṣmī → Draupadī; 4.116: shadow → Draupadī → future Svargalakṣmī','Kṛta → Tretā → Dvāpara; ordinal unknown','Unknown','Genealogy only','SM17–18,22'],
['KURMA','True Sītā restored; shadow consumed','Unknown','Unknown','Unknown','SM19'],
['ADBHUTA','Mandodarī embryo → Kurukṣetra → Janaka’s Sītā','Unknown','Unknown','Unknown','SM20'],
['PADMA','Former-Kalpa Rāmāyaṇa','Unknown','Former, unnamed','Unknown','SM21'],
]
def main():
 log=[]
 try:
  if '--fail-test' in sys.argv: raise ValueError('deliberate missing-source fixture')
  records=[]
  for id,src,w,rs,claim in S:
   d={r:t for _,r,t in json.load(gzip.open(ROOT/'docs/data'/f'{src}.json.gz','rt'))}
   records.append(dict(id=id,source=src,witness=w,refs=rs,verses=[dict(ref=r,sanskrit=d[r]) for r in rs],claim=claim,evidence='local digital root'))
  for id,w,ref,url,sa,claim in E:
   records.append(dict(id=id,source=url,witness=w,refs=[ref],verses=[dict(ref=ref,sanskrit=sa)],claim=claim,evidence='external Sanskrit edition; key excerpt only'))
  assert len({r['id'] for r in records})==len(records)
  log.append(dict(event='SOURCE_CHECK',local=len(S),external=len(E),local_units=sum(len(r['verses']) for r in records[:len(S)])))
  assert 300000//100==3000
  out=dict(version='1.57',records=records,tracks=TRACKS,duration_raw_ratio=3000,actual_obliquity=None,birth_year=None,natal_changes=0,earlier_heard_titles=None,earlier_heard_kalpas=None)
  (R/'sita_manifestation_audit_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
  log.append(dict(event='COMPLETE',tracks=len(TRACKS),natal_changes=0,raw_duration_ratio=3000))
 except Exception as e:
  print(json.dumps(dict(event='ERROR',detail=str(e))))
  raise
 (R/'sita_manifestation_audit.log.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in log))
if __name__=='__main__':main()
