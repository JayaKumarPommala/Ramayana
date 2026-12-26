"""Reproducible dual-script lexical screen of atlas Sanskrit corpus snapshots.
Candidates are not observations; semantic adjudication separate. No epoch/constant fitting.
"""
import re,json,gzip,csv,hashlib,unicodedata as ud
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]; SRC=ROOT/'docs/data'; OUT=Path(__file__).resolve().parent
# Broad stems including untechnical words to avoid discarding narrative context.
P={
'declination':r'अपक्रम|अपक्रान्त|क्रान्ति|क्रांति|अयनांश|अयनांशु|अक्षांश|अक्षां|अक्षोन्नत|अक्षज्या|विक्षेप|apakrama|apakrānt|krānti|krāṃti|ayanāṃś|akṣāṃś|akṣonnat|akṣajyā|vikṣepa',
'ayana_equinox':r'उत्तरायण|उत्तरायन|दक्षिणायन|दक्षिणायन|उदगयन|उदयन|उदगयन|उदङ्गयन|दक्षिणायन|आयन|विषुव|विषुवत्|विषुवद्|सक्रान्त|संक्रान्त|सङ्क्रान्त|संक्रम|मकरस्थ|कर्कटस्थ|कर्किस्थ|uttarāyaṇa|uttarāyana|dakṣiṇāyan|udayana|udagayan|udaṅgayan|dakṣiṇāyana|dakṣiṇāyaṇa|āyana|viṣuva|viṣuvad|saṃkrānt|saṅkrānt|saṃkram|makarasth|karkaṭasth|karkisth',
'shadow_gnomon':r'शङ्कु|शंकु|छाया|च्छाया|छायां|छायाग्र|प्रतिछाय|प्रतिच्छाय|शङ्कुच्छाय|śaṅku|śaṃku|chāyā|cchāyā|praticchāy|pratichāy',
'day_night':r'दिनमान|दिनप्रमाण|दिनार्ध|दिवसार्ध|दिवार्ध|रात्रिमान|रात्रिप्रमाण|निशार्ध|रात्र्यर्ध|वृद्धतरयाम|त्रियामा|दीर्घयाम|दीर्घा निशा|रात्रिशेष|रात्रेः शेष|दीर्घरात्र|दीर्घदिन|दीर्घदिवस|ह्रस्वरात्र|समरात्र|समदिन|अहोरात्र|मध्याह्न|मध्यंदिन|मध्यन्दिन|मध्यदिवस|मध्यगे|मध्यगते|मध्यगत|मध्याह्ण|dinamāna|dinapramāṇa|dinārdha|divasārdha|divārdha|rātrimāna|rātripramāṇa|niśārdha|rātryardha|vṛddhatarayām|triyāmā|dīrghayām|rātriśeṣ|rātreḥ śeṣ|dīrgharātr|dīrghadin|dīrghadivas|hrasvarātr|samarātr|samadin|ahorātr|madhyāhn|madhyaṃdin|madhyandin|madhyadivas|madhyage|madhyagate|madhyagat|madhyāhṇ',
'pole_stars':r'ध्रुव|ध्रौव्य|सप्तर्षि|सप्तर्षी|सप्त ऋषि|सप्तऋषि|सप्तर्षी|सप्तरिषि|अरुन्धती|अरुंधती|वसिष्ठतारा|नक्षत्रचक्र|भचक्र|शिशुमार|शिंशुमार|अभिजित्|अभिजित|अगस्त्य|दक्षिणतार|उत्तरतार|dhruva|dhrauvya|saptarṣi|saptarṣī|sapta ṛṣi|saptaṛṣi|saptaṛṣi|saptarīṣi|arundhatī|aruṃdhatī|vasiṣṭhatār|nakṣatracakra|bhacakra|śiśumāra|śiṃśumāra|abhijit|agastya|dakṣiṇatār|uttaratār',
'orientation_season':r'उत्तरां दिश|उत्तरेण|दक्षिणां दिश|दक्षिणेन|उदग्दिश|दक्षिणतो|दक्षिणाभिमुख|उत्तराभिमुख|हेमन्त|हेमंत|शिशिर|शरद्|शरत्|ग्रीष्म|वसन्त|वसंत|वर्षासु|प्रावृष|प्रावृड्|uttarāṃ diś|uttareṇa|dakṣiṇāṃ diś|dakṣiṇena|udagdiś|dakṣiṇato|dakṣiṇābhimukh|uttarābhimukh|hemant|hemaṃt|śiśir|śarad|śarat|grīṣm|vasant|vasaṃt|varṣāsu|prāvṛṣ|prāvṛḍ',
}
rx={k:re.compile(v,re.I) for k,v in P.items()}
sun=re.compile(r'सूर्य|रवि|आदित्य|भास्कर|दिवाकर|अर्क|भानु|सवितृ|sūry|ravi|ādity|bhāskar|divākar|arka|bhānu|savit',re.I)
dirn=re.compile(r'उत्तर|दक्षिण|उदीच|प्राची|पश्चिम|अन्तकसेवित|उत्तरदिक्|उदग्|मध्यगे|uttar|dakṣiṇ|udīc|prāc|paścim|antakasevit|udag|madhyage',re.I)
dur=re.compile(r'मुहूर्त|घटिक|नाडिका|नाड़ी|याम|प्रहर|muhūrt|ghaṭik|nāḍik|nāḍī|yām|prahar',re.I)
day=re.compile(r'दिन|दिवस|दिवा|रात्र|निशा|अहन्|अहः|दिनार्ध|din|divas|divā|rātr|niśā|ahan|ahaḥ',re.I)
meta=json.loads((SRC/'sources.json').read_text())
out=[]; cov=[]
for s in meta:
 rows=json.load(gzip.open(SRC/s['file'],'rt')); c=Counter()
 for i,(ch,ref,txt) in enumerate(rows,1):
  tx=ud.normalize('NFC',txt); hits={k:sorted(set(m.group() for m in r.finditer(tx))) for k,r in rx.items()};hits={k:v for k,v in hits.items() if v}
  if sun.search(tx) and dirn.search(tx): hits['solar_direction_cooccurrence']=[sun.search(tx).group(),dirn.search(tx).group()]
  if dur.search(tx) and day.search(tx): hits['duration_cooccurrence']=[dur.search(tx).group(),day.search(tx).group()]
  if hits:
   c.update(hits.keys());out.append([s['id'],ch,ref,i,';'.join(hits),';'.join(','.join(v) for v in hits.values()),tx.replace('\n',' / '),hashlib.sha256(tx.encode()).hexdigest()])
 cov.append(dict(collection=s['id'],n=len(rows),candidate_units=sum(1 for r in out if r[0]==s['id']),categories=dict(c),source=s['source']))
with gzip.open(OUT/'obliquity_candidates.tsv.gz','wt',encoding='utf-8',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['collection','chapter','native_ref','source_ordinal','categories','lexical_hits','original_sanskrit','sha256']);w.writerows(out)
(OUT/'obliquity_coverage.json').write_text(json.dumps({'scope':'lexical screen; rows can be duplicate source witnesses; not all terms are astronomical; orientation/season supplementary','collections':cov,'all_units':sum(s['n'] for s in cov),'candidate_units':len(out),'category_definitions':P},ensure_ascii=False,indent=2)+'\n')
print('units',sum(x['n'] for x in cov),'candidates',len(out));print(Counter(k for row in out for k in row[4].split(';')))
