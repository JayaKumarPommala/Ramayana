"""Non-propagating chronology audit: original Sanskrit, no dates or physical assumptions."""
import gzip,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parent
ROOT=R.parents[1]
# Each row is a reviewed source-local group, not a separate astronomical observation.
L=[
('KC01','ce-2','VAL_CE',['R_2.102.005','R_2.102.006'],'Vaivasvata → Ikṣvāku genealogy; not a statement of the ruling Manu.'),
('KC02','val-rec-2','VAL_REC',['2.110.6','2.110.7'],'Received genealogy independently names Vaivasvata; no Kalpa or ordinal.'),
('KC03','ce-7','VAL_CE',['R_7.017.031','R_7.065.019','R_7.065.020','R_7.065.023','R_7.067.018','R_7.068.001'],'Tretā Sītā; Dvāpara language in Śambūka debate and earlier Tretā story are contextual tensions, not a numbered date.'),
('KC04','val-rec-7','VAL_REC',['7.17.42','7.17.43','7.74.23','7.74.24','7.74.25','7.74.27','7.76.51'],'Tretā Sītā; Dvāpara discussion and earlier Tretā retained as variant/context, not assigned ordinal.'),
('KC05','adh-5','ADH',['5.1.48','5.1.49','5.1.50','5.1.51','5.1.52','5.1.53'],'28th recurrence explicitly applies to this Daśaratha Rāma, Sītā, abduction and Hanumān event; no named Kalpa or ruling Manu.'),
('KC06','adh-6','ADH',['6.10.46','6.10.47','6.10.48','6.10.49'],'Matsya rescues Vaivasvata in a former Kalpa; Varāha manifestation later listed but no current Kalpa named.'),
('KC07','adh-2','ADH',['2.2.29','2.5.14','2.5.15','2.4.77'],'Ikṣvāku lineage; older Matsya/Vaivasvata account and prior heard Rāmāyaṇas do not identify this ruling Manu.'),
('KC08','adh-4','ADH',['4.6.55','4.8.48'],'Independent in-work confirmations of Tretā, not additional ordinal evidence.'),
('KC09','an_sat','AN_SAT',['1.1.8@1:8','1.6.1@1:1','1.13.203@1:202'],'Śrāddhadeva Vaivasvata ancestry; Tretā Rāma and reign. No named Kalpa or ordinal.'),
('KC10','an-2','AN_SAT_YATRA',['2.1.3@1:3','2.1.4@1:4','2.1.8@1:8','2.4.81@1:81','2.4.82@1:82'],'Tretā reign, previous Vālmīki composition attribution and Manu as ancestor; attribution is not identity of every episode.'),
('KC11','an-janma','AN_JANMA',['5.8.94@1:94','5.8.95@1:95','5.8.96@1:96','5.8.97@1:97','5.8.98@1:98'],'Questions kasminkalpe and kalpabhedataḥ give reign variants, not Kalpa names. Last sarga ends without naming any.'),
('KC12','pr-janma','AN_PR',['62.94','62.95','62.96','62.97','62.98'],'Print witness confirms Kalpa questions, 62.97 saptadvīpavatīpālo versus SAT corruption; no named answer.'),
('KC13','an_sat','AN_SAT',['1.3.22@1:21','1.11.77@1:275','1.13.162@1:161','1.13.163@1:162'],'Explicit kalpabheda applies to curse variant, hundred-headed Rāvaṇa and Hanumān natal alternatives. No assignment to named Kalpas.'),
('KC14','an_sat','AN_SAT',['1.2.3@1:3','1.8.66@1:65','1.8.67@1:66','1.8.68@1:67','1.11.27@1:127'],'Mantharā→Kubjā, Vāli→hunter at Prabhāsa at Dvāpara end, and future Dvārakā spouse: relative future links only.'),
('KC15','an-4','AN_SAT',['4.8.1@1:1','4.8.41@1:40','4.8.42@1:41','4.8.47@1:46'],'Kṛta-end Devaśarman and later Dvāpara Satrājit/daughter recurrence; no numbered interval or same-cycle assertion.'),
('KC16','pr-76-92','AN_PR',['92.20','92.21','92.22','92.24','92.25','92.26','92.29','92.30','92.31'],'Jaya/Vijaya birth order and future Kṛṣṇa/Buddha: no adjacency in same four-yuga cycle specified.'),
('KC17','pr-1-20','AN_PR',['1.8','3.22','7.1'],'Print confirms Vaivasvata ancestry, alternative Kalpas and Tretā.'),
]
G='https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/4_rellit/vaisn/laghbh_u.htm'
B='https://vishvasa.github.io/rAmAyaNam/kAvyam/pramANa-sankalanam/upajivya_bhusundiramayana/sarva-prastutiH/'
E=[
('KC18','LAGHU_BHAGAVATAMRTA','1.3.78',G,'kauśalyāyāṃ daśarathān navadūrvādala-dyutiḥ / tretāyām āvirabhavat caturviṃśe caturyuge / bharatena sumitrāyā nandanābhyāṃ ca saṃyutaḥ','24th Caturyuga Tretā; family fingerprint matches Vālmīki; independent text, not direct epic assertion.'),
('KC19','LAGHU_BHAGAVATAMRTA','1.3.96–97',G,"aṣṭau vaivasvatīye'mī kathitā vāmanādayaḥ",'Vaivasvata assigned to the group including Rāghavendra.'),
('KC20','LAGHU_BHAGAVATAMRTA','1.4.28–32',G,"vṛttā brāhmādayaḥ kalpāḥ pādmāntās te sahasraśaḥ / vartamānas tu kalpo'yaṃ śveta-vārāha ucyate / prāyaḥ svāyambhuvādyākhyāḥ kalpe kalpe bhavanty amī",'Present Śveta-Vārāha; Manu names recur. Last pāda is 1.4.30, distinct verse.'),
('KC21','BRAHMANDA','2.8.54','https://vishvasa.github.io/purANam/brahmANDa-purANam/sarva-prastutiH/2/08/','त्रेतायुगे चतुर्विंशे रावणस्तपसः क्षयात् । रामं दाशरथिं प्राप्य सगणः क्षयमीयिवान्','24th Tretā, not 24th Kalpa; no explicit identification with Adhyātma.'),
('KC22','BHUSUNDI','7.32',B+'01/','आदिरामायणं दिव्यं ब्राह्मे कल्पे विनिर्मितम् । तच्छ्रूयतां सुराः सर्वे श्रीरामचरितं शुभम्','Brāhma Kalpa is literary composition, not necessarily manifestation.'),
('KC23','BHUSUNDI','8.4–5',B+'01/','भुवनस्य क्षयश्चापि नाधुनैव भविष्यति । कल्पं सारस्वतं नाम युगं त्रेताभिधं तथा । प्रायेणैषां विनाशाय द्विजधर्मत्रयीद्रुहाम् । भविष्यति स्वयं रामः प्रादुर्भूतः क्वचिद्भुवि','Predicted Sārasvata Kalpa and Tretā Yuga manifestation.'),
('KC24','BHUSUNDI','92.50–51',B+'11/','अथ दाशरथे गेहे सर्वसंपद्विभूषिते । भ्रातृभिः सहितो जातो रसिकेन्द्रशिखामणिः । कल्पं सारस्वतं प्राप्य साक्षात् पूर्णः शुभाकृतिः । मैथिलीनयनानन्ददायी पौरुषभूषणः','Explicit Daśaratha household with brothers, Sārasvata Kalpa; corroborates 8.4–5.'),
('KC25','BHUSUNDI','9.11,31',B+'01/','तस्य श्रीरघुवीरस्य चरितं मे निशामय । कल्पे कल्पे तु यज्जातं विदितं चैव यत्तव । अन्यदेवहि तद्वीर्यं कल्पे कल्पे युगे युगे','Repeated narratives and variation; not one absolute cycle chronology. Final line from 9.31.'),
('KC26','MATSYA','290.5–6,9–11','https://www.sanskritsahitya.org/matsyapuranam/290','तम एकादशः प्रोक्तः तथा सारस्वतः परः । त्रयोदश उदानस्तु गारुडोऽथ चतुर्दशः । चतुर्विंशतिमः प्रोक्तः सावित्री कल्पसंज्ञकः । पञ्चविंशस्ततो घोरो वाराहस्तु ततोऽपरः । इत्येवं ब्रह्मणो मासः सर्वपातकनाशनः','Sārasvata twelfth slot; Sāvitrī 24th, Vārāha 26th in monthly list. Not absolute Kalpa count, not an era identification.'),
('KC27','MATSYA','53.21','https://www.sanskritsahitya.org/matsyapuranam/53.21','सारस्वतस्य कल्पस्य मध्ये ये स्युर्नरोत्तमाः । तद्वृत्तान्तोद्भवं लोके तद्भागवतमुच्यते','Bhāgavata narrative classification linked to Sārasvata; cannot equate all Bhāgavata events to that Kalpa or override its internal Vārāha statement.'),
]
# Strictly separate internal and external coordinates: null means not given.
TRACKS=[
 dict(id='VAL_CE',name='Vālmīki CE',kalpa=None,manvantara=None,cycle=None,yuga='Tretā',ancestry='Vaivasvata',external='Śveta-Vārāha / Vaivasvata / 24th Tretā (family-match synthesis)',refs=['KC01','KC03','KC18','KC19','KC20','KC21']),
 dict(id='VAL_REC',name='Vālmīki received',kalpa=None,manvantara=None,cycle=None,yuga='Tretā',ancestry='Vaivasvata',external='Śveta-Vārāha / Vaivasvata / 24th Tretā (family-match synthesis)',refs=['KC02','KC04','KC18','KC19','KC20','KC21']),
 dict(id='ADH',name='Adhyātma',kalpa=None,manvantara=None,cycle=28,yuga='Tretā',ancestry='Ikṣvāku; earlier Matsya rescues Vaivasvata',external='No direct external identification; do not assign Vālmīki 24',refs=['KC05','KC06','KC07','KC08']),
 dict(id='ANANDA',name='Ānanda (witnesses retained)',kalpa=None,manvantara=None,cycle=None,yuga='Tretā',ancestry='Śrāddhadeva Vaivasvata',external='Explicit unnamed Kalpa alternatives; no specific mapping',refs=['KC09','KC10','KC11','KC12','KC13','KC14','KC15','KC16','KC17']),
 dict(id='BHUSUNDI',name='Bhūśuṇḍi (additional independent work)',kalpa='Sārasvata',manvantara=None,cycle=None,yuga='Tretā',ancestry=None,external='Brāhma is composition Kalpa, not event; Sārasvata 12th monthly slot in Matsya list only',refs=['KC22','KC23','KC24','KC25','KC26','KC27'])
]
def main():
 log=[]
 try:
  if '--fail-test' in sys.argv:raise ValueError('deliberate invalid coordinate fixture')
  data={}
  for p in sorted((ROOT/'docs/data').glob('*.json.gz')):
   if p.name=='research.json.gz':continue
   d=json.load(gzip.open(p,'rt'))
   if isinstance(d,list):data[p.name.removesuffix('.json.gz')]=d
  # Broad bilingual lexical pass; candidates retained, not automatically adjudicated.
  lex=re.compile(r'kalp|कल्प|manvantar|मन्वन्तर|मन्वंतर|vaivasvat|वैवस्वत|śrāddhadev|श्राद्धदेव|sāvarṇ|सावर्ण|tretā|त्रेता|kṛtayug|कृतयुग|dvāpar|द्वापर|kaliyug|कलियुग|caturyug|चतुर्युग|mahāyug|महायुग|aṣṭāviṃś|अष्टाविंश|caturviṃś|चतुर्विंश|paryay|पर्यय',re.I)
  candidates=[dict(source=s,ref=r,sanskrit=t) for s,ds in data.items() for _,r,t in ds if lex.search(t)]
  records=[]
  for id,s,w,rs,claim in L:
   d={r:t for _,r,t in data[s]}
   records.append(dict(id=id,source=s,witness=w,refs=rs,verses=[dict(ref=r,sanskrit=d[r]) for r in rs],claim=claim))
  for id,w,ref,url,sa,claim in E:
   records.append(dict(id=id,source=url,witness=w,refs=[ref],verses=[dict(ref=ref,sanskrit=sa)],claim=claim))
  assert len({r['id'] for r in records})==len(records)
  assert all(not t['manvantara'] for t in TRACKS)
  assert [t['cycle'] for t in TRACKS]==[None,None,28,None,None]
  assert [t['kalpa'] for t in TRACKS]==[None,None,None,None,'Sārasvata']
  # Symbolic countermodels, not claims of physical epochs.
  countermodels=[dict(label='Same Kalpa and Manu possible',val=['K₁','M₁',24],adh=['K₁','M₁',28],an=['K₁','M₁',24]),dict(label='Different Kalpa and Manu possible',val=['K₁','M₁',24],adh=['K₂','M₂',28],an=['K₃','M₃',None])]
  assert all(x['adh'][2]==28 for x in countermodels)
  out=dict(version='1.58',records=records,tracks=TRACKS,coverage=[dict(source=s,units=len(ds),candidates=sum(c['source']==s for c in candidates)) for s,ds in data.items()],candidates=len(candidates),countermodels=countermodels,natal_changes=0,constants_changed=0,absolute_birth_year=None,absolute_kalpa_ordinal=None)
  (R/'kalpa_coordinate_audit_candidates.json').write_text(json.dumps(candidates,ensure_ascii=False,indent=2)+'\n')
  (R/'kalpa_coordinate_audit_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
  log.append(dict(stage='source',level='INFO',event='LEXICAL_SCAN',sources=len(data),units=sum(len(x) for x in data.values()),candidates=len(candidates),reviewed_groups=len(records)))
  log.append(dict(stage='constraint',level='INFO',event='COMPLETE',tracks=len(TRACKS),natal_changes=0,unknowns_preserved=True,conditional_models=len(countermodels)))
 except Exception as e:
  print(json.dumps(dict(stage='failure',level='ERROR',event='ERROR',detail=str(e))))
  raise
 (R/'kalpa_coordinate_audit.log.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in log))
if __name__=='__main__':main()
