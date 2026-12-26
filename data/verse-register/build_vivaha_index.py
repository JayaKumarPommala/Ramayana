"""Source-local lexical index; display labels retained, no semantic inference.
Usage: python build_janma_index.py source_dir alias_tsv output_dir
Input sat1..9.html from Satsangdhara Vivahakanda; pr66..75.html from Pramana.
"""
import csv, sys, re, json, hashlib, unicodedata as ud
from pathlib import Path
from collections import Counter
from lxml import html
src,alias,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
N=lambda t:ud.normalize('NFC',re.sub(r'\s+',' ',t)).strip()
DV=str.maketrans('०१२३४५६७८९','0123456789')
P={
'calendar':('तिथि|मास|संक्रान्ति|सक्रान्ति|संक्रांति|वैशाख|ज्येष्ठ|श्रावण|भाद्र|मार्गशीर्ष|मारशीर्ष|फाल्गुन|कुहू|दर्श|दर्ष|पक्ष|नवमी|एकादश|प्रतिपद|अष्टमी|पूर्णिमा|पौर्णिम|अमावास|आश्विन|चैत्र|माघ|रविवार|वार|संवत्सर','tithi|mās|saṃkrānti|vaiśākh|jyeṣṭh|śrāvaṇ|bhādr|mārgaśīrṣ|phālgun|kuhū|darś|pakṣ|navam|ekādaś|pratipad|aṣṭam|pūrṇim|paurṇim|amāvās|āśvin|caitr|māgh|ravivār|vāsar|saṃvatsar'),
'birth_age':('गर्भ|प्रसू|सुषुव|जन्म|जातकर्म|पुंसवन|सीमन्त|सीमंत|वय|वर्ष|अब्द|यमल|ज्येष्ठ|कनिष्ठ|अनुज','garbh|prasū|suṣuv|janm|jātakarm|puṃsavan|sīmant|vaya|varṣ|abda|yamal|jyeṣṭh|kaniṣṭh|anuj'),
'astronomy':('ग्रह|नक्षत्र|लग्न|मुहूर्त|गुरु|शुक्र|गणक|पंचांग|पञ्चाङ्ग|ताराबल|चन्द्रबल|चंद्रबल|रवि|सूर्य|चन्द्र','graha|nakṣatr|lagn|muhūrt|guru|śukr|gaṇak|paṃcāṃg|pañcāṅg|tārābal|candrabala|caṃdrabala|ravi|sūry|candr'),
'duration':('अहोरात्र|रात्र|रजनी|निशि|दिवस|दिने|अहनि|प्रभात|मध्याह्न|अन्तर|अंतर|काल','ahorātr|rātr|rajan|niś|divas|din|ahan|prabhāt|madhyāhn|antar|aṃtar|kāl')}
R={k:(re.compile(a),re.compile(b,re.I)) for k,(a,b) in P.items()}
A=[(r['candidate_id'],(re.compile(r['Devanagari_stems']),re.compile(r['IAST_stems'],re.I))) for r in csv.DictReader(alias.open(),delimiter='\t') if r['Devanagari_stems'] and r['IAST_stems']]
rows=[]; coverage=[]; stats=Counter()
def add(w,ref,t,kind,mode):
 t=N(t)
 if not t:return
 marks=['%s=%s'%(k,','.join(sorted({m.group(0) for m in rx[mode].finditer(t)}))) for k,rx in R.items() if rx[mode].search(t)]
 names=[k for k,r in A if r[mode].search(t)]
 state='lexical_candidate' if marks or names else 'no_lexical_match'
 if kind in ('colophon_or_auxiliary','possible_non_sanskrit_title'):state='auxiliary_review'
 rows.append([w,ref,kind,hashlib.sha256(t.encode()).hexdigest(),';'.join(marks),';'.join(names),state]);stats[state]+=1
for n in range(1,10):
 p=src/f'sat{n}.html';d=html.parse(str(p));before=len(rows)
 for j,node in enumerate(d.xpath('//div[@class="shl"]'),1):
  t=node.text_content();pos=0;seq=0
  for m in re.finditer(r'॥\s*([०-९0-9][०-९0-9 ।]*?)\s*॥',t):
   v=re.sub(r"[^0-9]","",m[1].translate(DV));seg=t[pos:m.start()];pos=m.end();seq+=1
   kind='colophon_or_auxiliary' if re.search(r'इति\s+श्री[\s\S]{0,180}(सर्गः|अध्यायः)',seg) else 'numbered_segment'
   if n==9 and ('विवाहकांडे सर्गा' in seg or re.fullmatch(r'\s*(उपवनदर्शनम्|उपवनक्रीडा|सीतात्यागः|कुशलवोत्पत्तिः|रामरक्षा|कमलहरणम्|पुत्रभ्यां संग्रामः|सीताग्रहणम्|बालानामुपनयनम्)\s*',seg)):kind='colophon_or_auxiliary'
   add('AN_VIV_SAT',f'6.{n}.{v}@{j}:{seq}',seg,kind,0)
  if N(t[pos:]):add('AN_VIV_SAT',f'6.{n}.tail@{j}',t[pos:],'colophon_or_auxiliary',0)
 coverage.append({'witness':'AN_VIV_SAT','chapter':n,'indexed':len(rows)-before,'source_url':f'https://satsangdhara.net/anand/anand-06-{n:02}.htm','html_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for n in range(66,76):
 p=src/f'pr{n}.html';d=html.parse(str(p));before=len(rows);units=d.xpath('//section[@id][p]')
 for e in units:
  ref=e.get('id');t=' '.join(' '.join(x.itertext()) for x in e.xpath('./p'))
  k='numbered_section' if re.fullmatch(r'\d+\.\d+',ref) else 'colophon_or_auxiliary'
  if re.search(r'kā janma|kā upanayana|ke āśrama|kā punar|kā upavana|kā sītā',t,re.I):k='possible_non_sanskrit_title'
  add('AN_VIV_PR',ref,t,k,1)
 coverage.append({'witness':'AN_VIV_PR','chapter_path':n,'indexed':len(rows)-before,'source_url':f'https://indike.org/pramana/in.lit.ramayana.upajivya.ananda.{n}','html_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
with (out/'ananda-vivaha.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['witness','source_ref','unit_type','normalized_sanskrit_sha256','astro_chronology_term_candidates','character_candidates','review_state']);w.writerows(rows)
(out/'ananda-vivaha-coverage.json').write_text(json.dumps({'scope':'Nine Satsangdhara chapter pages and Pramana flattened paths 66–75 (incl. colophons and summary); not unique verses or full manual adjudication','counts':dict(Counter(r[0] for r in rows)),'review_totals':dict(stats),'coverage':coverage},ensure_ascii=False,indent=2)+'\n')
