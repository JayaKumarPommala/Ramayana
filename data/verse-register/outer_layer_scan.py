"""Index all visible root-text units for graha, stars, directions, and motions.
Broad name candidates are not confirmed astronomical evidence."""
import re,csv,gzip,json,hashlib,collections,unicodedata as u
from pathlib import Path
R=Path(__file__).resolve().parents[2]; D=R/'docs/data'; V=R/'data/verse-register'
patterns={
'Sun':r'सूर्य|सूर्य्य|आदित्य|दिवाकर|भास्कर|पूषण|पूषा|पूष्ण|अर्क|रवि|सवित|दिनकर|sūry|ādity|divākar|bhāskar|pūṣa|pūṣṇ|arka|ravi|savit|dinakar',
'Moon':r'चन्द्र|चंद्र|इन्दु|इंदु|शशाङ्क|शशांक|शशिन|शशी|सोम|निशाकर|हिमांशु|चन्द्रम|cand[r]?a|indu|iṃdu|śaśāṅk|śaśāṃk|śaśin|śaśī|soma|niśākar|himāṃśu',
'Mars':r'अङ्गारक|अंगारक|भौम|भूमिसुत|भूसुत|मङ्गल|मंगल|लोहिताङ्ग|लोहितांग|कुज|aṅgārak|aṃgārak|bhauma|bhūmisut|bhūsut|maṅgala|maṃgala|lohitāṅg|lohitāṃg|kuja',
'Mercury':r'बुध|सौम्य|रौहिणेय|budha|saumya|rauhiṇeya',
'Jupiter':r'बृहस्पति|गुरु|जीव|सुरगुरु|देवगुरु|bṛhaspati|guru|jīva',
'Venus':r'शुक्र|उशन|भृगुसुत|भार्गव|सितग्रह|śukra|uśan|bhṛgusuta|bhārgava|sitagraha',
'Saturn':r'शनैश्चर|शनैश्|शनिश्|शनि|मन्दग्रह|सौरि|śanaiścar|śanaiś|śani|mandagraha|sauri',
'Rahu':r'राहु|rāhu',
'Ketu':r'केतु|ketu',
'graha':r'ग्रह|graha',
'star':r'नक्षत्र|ऋक्ष|तारका|तारागण|तारक|ज्योतिष|भचक्र|nakṣatra|ṛkṣa|tārak|tārāgaṇa|jyotiṣ|bhacakra',
'star_name':r'अश्विनी|भरणी|कृत्तिका|कृतिक|रोहिणी|मृगशिर|मृगशीर्ष|आर्द्रा|पुनर्वसु|पुष्य|तिष्य|आश्लेष|मघा|फल्गुनी|फाल्गुनी|हस्त|चित्रा|स्वाती|विशाख|अनूराध|ज्येष्ठा|मूल|आषाढ|अभिजित|श्रवण|धनिष्ठा|शतभिष|प्रोष्ठपद|भाद्रपद|रेवती|ध्रुव|सप्तर्षि|अरुन्धती|अगस्त्य|त्रिशङ्कु|aśvinī|bharaṇī|kṛttikā|rohiṇī|mṛgaśir|mṛgaśīrṣ|ārdrā|punarvasu|puṣya|tiṣya|āśleṣ|maghā|phalgunī|phālgunī|hasta|citrā|svātī|viśākh|anūrādh|jyeṣṭhā|mūla|āṣāḍh|abhijit|śravaṇ|dhaniṣṭhā|śatabhiṣ|proṣṭhapad|bhādrapad|revatī|dhruva|saptarṣi|arundhatī|aruṃdhatī|agastya|triśaṅku',
'motion':r'वक्र|प्रतिवक्र|अतिचार|अनुवक्र|उदय|अस्तम|अस्तंग|अस्तम्|उदित|अभ्युद|प्रदक्षिण|परिक्रम|अतिक्रम|संक्रम|सङ्क्रम|संचर|सञ्चर|संचार|सञ्चार|अनुग|अन्वग|आक्रम|पीड|ग्रस|ग्रहण|संयोग|संयुक्त|समेत|योग|आश्रित|अधिष्ठित|उपगत|उपेत|समीप|तस्थौ|व्यवस्थित|अभ्येत्य|vakra|prativakra|aticār|anuvakra|udaya|astam|astaṃg|udit|abhyud|pradakṣiṇ|parikram|atikram|saṃkram|saṅkram|saṃcar|sañcar|saṃcār|anuga|anvaga|ākrama|pīḍ|gras|grahaṇa|saṃyog|saṃyukt|sameta|yoga|āśrit|adhiṣṭhit|upagata|upeta|samīpa|tasthau|vyavasthit|abhyetya',
'position':r'उच्च|नीच|राशि|लग्न|मेष|वृषभ|मिथुन|कर्कट|सिंह|कन्या|तुला|वृश्चिक|धनुस्|मकर|कुम्भ|मीन|मध्याह्न|दक्षिण|उत्तर|पूर्व|पश्चिम|ucca|nīca|rāśi|lagna|meṣa|vṛṣabh|mithuna|karkaṭ|siṃha|kanyā|tulā|vṛścik|dhanus|makara|kumbha|mīna|madhyāhn|dakṣiṇ|uttara|pūrva|paścima',
'phase':r'तिथि|पक्ष|पौर्णम|पूर्णिमा|अमावास|दर्श|नवमी|tithi|pakṣa|paurṇam|pūrṇimā|amāvās|darśa|navamī',
}
rx={k:re.compile(v,re.I) for k,v in patterns.items()}; planets=list(patterns)[:9]; out=[]; stats=[]
for s in json.load(open(D/'sources.json')):
 c=collections.Counter(); rows=json.load(gzip.open(D/(s['id']+'.json.gz'),'rt')); n=0
 for i,(ch,ref,t) in enumerate(rows,1):
  t1=u.normalize('NFC',t); hits={k:sorted(set(r.findall(t1))) for k,r in rx.items() if r.search(t1)}
  bodies=[k for k in planets if k in hits]; stars=[k for k in ('star','star_name') if k in hits]
  if not(bodies or stars or 'graha' in hits):continue
  tags=[]
  if bodies and stars:tags.append('graha_star')
  if len(bodies)>1:tags.append('multiple_graha')
  if ('motion' in hits or 'position' in hits) and (bodies or 'graha' in hits):tags.append('motion_position')
  if 'phase' in hits and bodies:tags.append('phase_graha')
  if not tags:tags=['name_only']
  c.update(tags);n+=1
  out.append([s['id'],ch,ref,i,';'.join(bodies),';'.join(stars),';'.join(tags),json.dumps(hits,ensure_ascii=False,separators=(',',':')),t.replace('\n',' / '),hashlib.sha256(t.encode()).hexdigest()])
 stats.append({'collection':s['id'],'units':len(rows),'candidates':n,'tags':dict(c)})
parts=[]
for i in range(0,len(out),800):
 name=f'outer_layer_candidates_{i//800+1:02}.tsv.gz'
 with gzip.open(V/name,'wt',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['collection','chapter','native_ref','ordinal','bodies','star_terms','tags','lexical_hits','original_sanskrit','sha256']);w.writerows(out[i:i+800])
 parts.append({'file':name,'rows':len(out[i:i+800])})
(V/'outer_layer_coverage.json').write_text(json.dumps({'units':sum(x['units'] for x in stats),'candidate_units':len(out),'collections':stats,'parts':parts,'patterns':patterns,'caution':'Lexical candidates only, homonyms intentionally retained; not adjudicated astronomical facts.'},ensure_ascii=False,indent=2))
print(sum(x['units'] for x in stats),len(out),collections.Counter(tag for r in out for tag in r[6].split(';')))
