"""Index original Sanskrit text units by lexical evidence class; does not infer facts.
Input: JSON {witness: [[reference, Sanskrit, kanda, unit_kind, source_url], ...]}.
No dates, calendars, commentaries or astronomical constants.
"""
import argparse, csv, hashlib, json, re
from pathlib import Path
from collections import Counter
RULES = {
 'conception_birth': (r'garbh|pras[ūu]|prasav|janm|janay|janit[āṛ]|jajñ|jajñe|ajāyat|vyajāy|jāt[āaoei]|sūt[āa]|suṣuv|apatya|yoni|dauhṛd|pāyas|antarvat|āpannasattv', r'गर्भ|प्रसू|प्रसव|जन्म|जनय|जनित|जज्ञ|जाय|जात|सूत|सुषुव|अपत्य|योनि|दौहृद|पायस|अन्तर्वत|आपन्नसत्त्व'),
 'genealogy': (r'putr|suta|sut[āai]|ātmaj|tanay|duhit|dauhitr|pit[ṛāu]|māt[ṛāu]|bhrāt|bhagin|svas[ṛā]|vaṃś|kul[aeo]|bhāry|patn|vivāh|vaivāh|kany|jāmāt|pautr', r'पुत्र|सुत|आत्मज|तनय|दुहित|दौहित्र|पित|मात|भ्रात|भगिन|स्वस|वंश|कुल|भार्य|पत्नी|विवाह|वैवाह|कन्य|जामात|पौत्र'),
 'age_elapsed': (r'vayas|vayo|varṣ|saṃvatsar|samā[ḥṃs ]|mās|ahorātr|rātr|din[aeo]|pakṣ|yauvan|bāly|jarā|vṛddh|ṣoḍaś|pañcaviṃś|aṣṭādaś|daśāh|ekādaśāh',r'वयस|वयो|वर्ष|संवत्सर|समा|मास|अहोरात्र|रात्र|दिन|पक्ष|यौवन|बाल्य|जरा|वृद्ध|षोडश|पञ्चविंश|अष्टादश|दशाह|एकादशाह'),
 'sky_calendar': (r'nakṣatr|tithi|muhūrt|grah|sūry|ravi[ṃḥm ]|bhāskar|dinakar|arka[ṃḥm ]|candr|śaś[āi]|soma[ṃḥm ]|indu|rāhu|svarbhān|ketu|ulk|tār[āak]|pūrṇim|paurṇam|amāvāsy|saṃkrānt|ayan|ṛtu|vasant|hemant|śarad|caitr|śrāvaṇ|phālgun|maghā|puṣy|punarvas|parvakāl|ap arva|aparva|uday|astaṃ|lagna|ucca',r'नक्षत्र|तिथि|मुहूर्त|ग्रह|सूर्य|रवि|भास्कर|दिनकर|अर्क|चन्द्र|शशि|शशाङ्क|सोम|इन्दु|राहु|स्वर्भानु|केतु|उल्का|तारा|तारक|पूर्णिमा|पौर्णम|अमावास्य|संक्रान्त|अयन|ऋतु|वसन्त|हेमन्त|शरद|चैत्र|श्रावण|फाल्गुन|मघा|पुष्य|पुनर्वसु|पर्वकाल|अपर्व|उदय|अस्तं|लग्न|उच्च'),
 'yuga': (r'kṛtayug|tretā|dvāpar|kaliyug|kalp|manvantar',r'कृतयुग|त्रेता|द्वापर|कलियुग|कल्प|मन्वन्तर'),
}
def main():
 p=argparse.ArgumentParser(); p.add_argument('corpus'); p.add_argument('output'); a=p.parse_args()
 data=json.loads(Path(a.corpus).read_text()); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
 manifest={'scope':['1','3','7'],'qualification':'Lexical candidate flags, not manual semantic adjudication. Nonmatches are not proof of absence. Group fallback not counted as individually numbered verses.','rules':RULES,'witnesses':{}}
 for source,fn,script in [('VAL_CE','valmiki-ce',0),('VAL_REC','valmiki-received',1),('VAL_REC_SUPPLEMENT','valmiki-received-fallback',1)]:
  counts=Counter(); hits=Counter(); by=Counter(); refs=Counter(); sources=set(); path=out/(fn+'.tsv')
  with path.open('w',encoding='utf8',newline='') as f:
   w=csv.writer(f,delimiter='\t',lineterminator='\n'); w.writerow(['reference','kanda','kind','candidate_flags'])
   for ref,txt,part,kind,url in data[source]:
    if str(part) not in ('1','3','7'): continue
    part=str(part); counts[part]+=1; refs[ref]+=1; sources.add(url)
    flags=[cat for cat,rules in RULES.items() if re.search(rules[script],txt,re.I)]
    if flags: hits[part]+=1
    for cat in flags: by[cat]+=1
    w.writerow([ref,part,kind,';'.join(flags)])
  manifest['witnesses'][source]={'units_by_kanda':dict(counts),'candidate_units_by_kanda':dict(hits),'flag_counts':dict(by),'duplicate_reference_units':sum(n-1 for n in refs.values()),'sources':sorted(sources),'index_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
