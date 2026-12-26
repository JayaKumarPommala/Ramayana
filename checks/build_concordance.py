import re,json,csv,hashlib,zipfile,unicodedata as ud
from pathlib import Path
from collections import Counter,defaultdict
from lxml import etree,html
import sys
if len(sys.argv)!=3: raise SystemExit('usage: python build_concordance.py INPUT_DIR OUTPUT_DIR')
D=Path(sys.argv[1]); out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
N=lambda t:ud.normalize('NFC',re.sub(r'\s+',' ',t)).strip()
# Deliberately broad lexical stems: not syntactic or semantic assertions.
P={
'ucca':('उच्च|उच्चै|उच्चो|उच्चा|प्रोच्च|स्वोच्च|तुंग|तुङ्ग|नीच|अधोग्रह','(?:ucca|occa)|t[uū][ṅṃ]ga|nīca'),
'graha':('ग्रह','graha'),
'lagna':('लग्न|लग्नं','lagn'),
'rasi':('राशि|मेष|वृषभ|मिथुन|कर्कट|कर्कटक|कुळीर|कुलीर|सिंह|कन्या|तुला|वृश्चिक|धनुस्|धनुर्|मकर|कुम्भ|कुंभ|मीन','rāśi|meṣ|vṛṣabh|mithun|karkaṭ|kulīr|kuḷīr|siṃh|kany|tulā|vṛścik|dhanur|dhanuṣ|makar|kumbh|mīn'),
'naksatra':('नक्षत्र|ऋक्ष|र्क्ष|अश्विनी|भरणी|कृत्तिका|रोहिणी|मृगशिर|आर्द्रा|पुनर्वस|पुष्य|तिष्य|आश्लेष|आश्रे|मघा|फल्गुन|फाल्गुन|हस्त|चित्रा|स्वाती|विशाख|अनुराध|ज्येष्ठ|मूल|आषाढ|अषाढ|श्रवण|धनिष्ठ|शतभिष|प्रोष्ठपद|भाद्रपद|रेवती|अभिजित्','nakṣatr|ṛkṣ|aśvin|bharaṇ|kṛttik|rohiṇ|mṛgaśir|ārdr|punarvas|puṣy|tiṣy|āśleṣ|āśreṣ|maghā|phalgun|phālgun|hasta|citrā|svāt|viśākh|anurādh|jyeṣṭh|mūl|āṣāḍh|aṣāḍh|śravaṇ|dhaniṣṭh|śatabhiṣ|proṣṭhapad|bhādrapad|revat|abhijit'),
'calendar':('तिथि|मास|पक्ष|नवमी|नवमा|नावमि|अमावास|पूर्णिमा|पौर्णमास|प्रतिपद|द्वितीया|तृतीया|चतुर्थी|पञ्चमी|पंचमी|षष्ठी|सप्तमी|अष्टमी|दशमी|एकादशी|द्वादशी|त्रयोदशी|चतुर्दशी|चैत्र|वैशाख|ज्यैष्ठ|आषाढ|श्रावण|भाद्र|आश्विन|कार्त्तिक|कार्तिक|मार्गशीर्ष|पौष|माघ|फाल्गुन|ऋतु|संवत्सर|अयन','tithi|māsa|pakṣa|navam|nāvam|amāvās|pūrṇim|paurṇamās|pratipad|dvitīyā|tṛtīyā|caturthī|pañcamī|paṃcamī|ṣaṣṭhī|saptamī|aṣṭamī|daśamī|ekādaśī|dvādaśī|trayodaśī|caturdaśī|caitr|vaiśākh|jyaiṣṭh|āṣāḍh|śrāvaṇ|bhādr|āśvin|kārttik|kārtik|mārgaśīrṣ|pauṣ|māgh|phālgun|ṛtu|saṃvatsar|ayana'),
'time':('मुहूर्त|मध्याह्न|मध्यन्दिन|मध्यम् दिवा|प्रातः|प्रभात|सन्ध्या|संध्या|उदय|अस्तम|अभ्युदित|घटिका|नाडी|नाड़ी|याम','muhūrt|madhyāhn|madhyandin|prātaḥ|prabhāt|sandhy|saṃdhy|uday|astam|abhyudit|ghaṭik|nāḍī|yāma'),
'sun':('सूर्य|सूर्य्य|रवि|भानु|आदित्य|दिवाकर|दिनकर|दिनेश|सवित|सवित्र|पूषण|पूष्ण|पूषा|अर्क|अंशुम|अंशुमा|तपन|मार्तण्ड|मार्तंड|मिहिर|भास्कर','sūry|ravi|bhānu|ādity|divākar|dinakar|dineś|savit|pūṣ|ark|aṃśum|tapan|mārtaṇḍ|mārtaṃḍ|mihir|bhāskar'),
'moon':('चन्द्र|चंद्र|इन्दु|इंदु|शशि|शशी|शशांक|शशाङ्क|सोम|निशाकर|निशानाथ|हिमांशु|शीतांशु|गौरांशु|गौरांश|विन्दु','candr|caṃdr|indu|iṃdu|śaśi|śaśī|śaśāṅk|śaśāṃk|soma|niśākar|niśānāth|himāṃś|śītāṃś|gaurāṃś|gaurāṃgy'),
'mars':('अङ्गारक|अंगारक|लोहिताङ्ग|लोहितांग|कुज|भौम|मङ्गलग्रह|मंगलग्रह|मङ्गल|मंगल','aṅgārak|aṃgārak|lohitāṅg|lohitāṃg|kuja|bhauma|maṅgal|maṃgal'),
'mercury':('बुध|सौम्य|बौध','budh|saumya|baudh'),
'jupiter':('बृहस्पति|वृहस्पति|वाक्पत|वाग्पत|सुरगुरु|देवगुरु|जीव|गुरु|गुरौ|गुरो','bṛhaspat|vṛhaspat|vākpat|vāgpat|suragur|devagur|jīva|gur[uoa]'),
'venus':('शुक्र|उशन|भार्गव|काव्य|सित','śukr|uśan|bhārgav|kāvya|sita'),
'saturn':('शनैश्चर|शनैश्च|शनिश्चर|शनि|मन्द|मंद|सौरि','śanaiścar|śanaiśc|śaniścar|śani|manda|maṃda|sauri'),
'node_comet':('राहु|केतु|धूमकेतु|शिखि|स्वर्भानु|ग्रहण|उपराग|ग्रहग्रस्त','rāhu|ketu|dhūmaketu|śikhi|svarbhānu|grahaṇ|uparāg'),
'chronology':('जन्म|जात|अजनय|प्रसूत|सुषुव|गर्भ|आविरास|आविर्भूत|प्रकट|अवतार|वर्ष|वयसा|विवाह|अभिषेक','janm|jāta|ajanay|prasūt|suṣuv|garbh|āvirās|āvirbhūt|prakaṭ|avatār|varṣ|vayas|vivāh|abhiṣek')
}
rx={k:[re.compile(a),re.compile(b,re.I)] for k,(a,b) in P.items()}
units=defaultdict(list);meta={};issues=[]
def add(w,ref,t,part,kind='verse',url=''):
 t=N(t)
 if t:units[w].append((str(ref),t,str(part),kind,url))
# GRETIL: all numbered line groups, no header.
ns={'t':'http://www.tei-c.org/ns/1.0'}
r=etree.parse(str(D/'v_ce.xml'),etree.XMLParser(collect_ids=False))
for e in r.xpath('//t:body//t:lg',namespaces=ns):
 ref=e.get('{http://www.w3.org/XML/1998/namespace}id')
 add('VAL_CE',ref,' '.join(''.join(x.itertext()) for x in e.xpath('./t:l',namespaces=ns)),ref[2:3],'verse','https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_rAmAyaNa.xml')
# Received text: split embedded verse labels only where feasible. Preserve a fallback record-wise scan for any identified source record that has no exact label text.
mark=re.compile(r'(?<!\d)(\d+)\s*\.\s*(\d+)\s*\.\s*(\d+)(?!\d)')
for k in range(1,8):
 data=json.loads((D/f'v_rec_{k}.json').read_text()); by=defaultdict(set);fallback={}
 valid={(k,int(y['sarga']),int(y['shloka'])) for y in data}
 for y in data:
  ref=(k,int(y['sarga']),int(y['shloka']));t=N(y['shloka_text'])
  found=[];start=0
  for m in mark.finditer(t):
   idx=tuple(map(int,m.groups())); seg=t[start:m.start()].strip('।| .')
   if idx in valid and seg:by[idx].add(seg);found.append(idx)
   start=m.end()
  if ref not in found: fallback[ref]=t
 for ref in sorted(valid):
  ts=by.get(ref);u='https://github.com/lakshaykumar-smartdata/Valmiki_Ramayan_Dataset/tree/main/data/kandas'
  if ts:
   # Multiple discrepant source copies: combine all variants, label as such.
   add('VAL_REC','.'.join(map(str,ref)),' || '.join(sorted(ts)),k,'verse' if len(ts)==1 else 'variant_group',u)
  else:add('VAL_REC','.'.join(map(str,ref)),fallback.get(ref,''),k,'source_record_fallback',u)
 # Additional scan of any fallback with residual text not represented in direct segments: underlying source row not discarded
 for ref,t in fallback.items():
  if ref in by and not any(N(v)==N(t) for v in by[ref]):
   add('VAL_REC_SUPPLEMENT','.'.join(map(str,ref)),t,k,'group_fallback',u)
# Adhyatma: extract Sanskrit brace groups immediately preceding verse labels; TeX uses %s-v, labels may share layout macros.
z=zipfile.ZipFile(D/'ad_zip.zip')
kn=['Bala','Ayodhya','Aranya','Kishkindha','Sundara','Yuddha','Uttara']
for k,name in enumerate(kn,1):
 s=z.read('AdhyatmaRamayanam-master/TeX/'+name+'Kanda.tex').decode()
 pos=0
 for m in re.finditer(r'%\s*(\d+)\s*-\s*(\d+)[^\n]*',s):
  block=s[pos:m.start()].replace(r'\mbox{}',''); pos=m.end()
  toks=[g for g in re.findall(r'\{([^{}]+)\}',block) if re.search('[\u0900-\u097f]',g)]
  # Exclude named section, speaker and other non-verse brace arguments on same line.
  lines=[]
  for l in block.splitlines():
   if re.match(r'\s*\{',l):
    lines+=re.findall(r'\{([^{}]+)\}',l)
   elif re.match(r'\s*\\(?:shloka|twolineshloka|threelineshloka|onelineshloka|fourlineindentedshloka)\s*\{',l):
    lines+=re.findall(r'\{([^{}]+)\}',l)
  t=' '.join(lines or toks)
  if not t: issues.append(('ADH',k,m.group(0)));continue
  add('ADH',f'{k}.{m[1]}.{m[2]}',t,k,'verse_label','https://github.com/stotrasamhita/AdhyatmaRamayanam/blob/master/TeX/'+name+'Kanda.tex')
 # scan residual Sanskrit after final label if any brace verse
 tail=' '.join(g for l in s[pos:].splitlines() if re.match(r'\s*\{',l) for g in re.findall(r'\{([^{}]+)\}',l))
 if tail:add('ADH_SUPPLEMENT',f'{k}.tail',tail,k,'unlabelled_tail')
# Ananda Satsangdhara: numbered Sanskrit only from shl div. Exclude terminal colophon explicitly.
dev=str.maketrans('०१२३४५६७८९','0123456789')
for p in sorted(D.glob('an_[0-9][0-9]_[0-9][0-9].html')):
 k,c=map(int,p.stem.split('_')[1:]); h=html.fromstring(p.read_bytes()); url=f'https://satsangdhara.net/anand/anand-{k:02}-{c:02}.htm'
 for j,node in enumerate(h.xpath('//div[@class="shl"]')):
  # Preserve display numbers; stop at final explicit colophon when recognizable.
  t=node.text_content()
  pos=0; seq=0
  for m in re.finditer(r'॥\s*([०-९0-9]+)\s*॥',t):
   v=m[1].translate(dev); seg=t[pos:m.start()];pos=m.end();seq+=1
   if re.search(r'इति\s+श्री[\s\S]{0,160}(सर्गः|अध्यायः)',seg):continue
   add('AN_SAT',f'{k}.{c}.{v}@{j+1}:{seq}',seg,k,'numbered_segment',url)
  # report remaining Sanskrit if it might include unnumbered lines, but exclude obvious colophon
  tail=t[pos:].strip()
  if tail and len(re.findall('[\u0900-\u097f]',tail))>20 and not ('सर्गः' in tail or 'अध्यायः' in tail):
   add('AN_SAT_SUPPLEMENT',f'{k}.{c}.tail{j+1}',tail,k,'unlabelled_tail',url)
# Ananda Pramana: numbered sections only (prose p-n / Hindi editorial titles excluded). Numbering flattened.
for p in sorted(D.glob('an_pram_*.html')):
 h=html.fromstring(p.read_bytes()); key=p.stem.split('_')[-1]
 for sec in h.xpath('//*[@id="pre"]//section'):
  ref=sec.get('id','')
  numbered=bool(re.search(r'\.\d+[a-z]?$',ref))
  ts=sec.xpath('./p[@lang="sa-Latn"]')
  if not ts:continue
  t=' '.join(' '.join(x.itertext()) for x in ts)
  add('AN_PRAM' if numbered else 'AN_PRAM_SUPPLEMENT',ref,t,key,'numbered_ocr_passage' if numbered else 'unlabelled_ocr_lead','https://indike.org/pramana/in.lit.ramayana.upajivya.ananda.'+ref)
# Former-Kalpa Padma root chapter 5.116; complete web-readable verse sequence 1–305.
pos=[]
for number,line in json.loads((D/'padma-lines.json').read_text()):
 if line.startswith('['):continue
 m=re.search(r'\|\|\s*(\d+)\s*\|\|',line)
 if m:
  pos.append(line[:m.start()]);add('PADMA_5_116',f'5.116.{m[1]}',' '.join(pos),5,'numbered_verse','https://www.wisdomlib.org/hinduism/book/padma-purana-sanskrit/d/doc428054.html');pos=[]
 else:pos.append(line)
# Output derived reference index; no source texts redistributed. local candidate text for audit.
counts={}; candidates=[]
with (out/'ramayana-concordance-v1.8.tsv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.writer(f,delimiter='\t');writer.writerow(['witness','reference','unit_type','matched_stems'])
 for w,ls in units.items():
  pc=Counter();hits=Counter();terms=Counter();refc=Counter()
  for ref,t,part,typ,url in ls:
   pc[part]+=1;refc[ref]+=1
   mode=0 if re.search('[\u0900-\u097f]',t) else 1
   found={k:sorted(set(m.group(0) for m in rr[mode].finditer(t))) for k,rr in rx.items()}
   found={k:v for k,v in found.items() if v}
   if not found:continue
   hits[part]+=1;terms.update(found.keys())
   writer.writerow([w,ref,typ,';'.join(k+'='+','.join(v) for k,v in found.items())])
   if 'ucca' in found or ('graha' in found and len(set(found)&{'rasi','lagna','naksatra','chronology','sun','moon','mars','mercury','jupiter','venus','saturn','node_comet'})>=2) or ('lagna' in found and len(set(found)&{'rasi','naksatra','chronology','sun','moon','jupiter'})>=1):
    candidates.append((w,ref,','.join(found),t))
  counts[w]={'units':len(ls),'unique_refs':len(refc),'duplicate_ref_units':sum(v-1 for v in refc.values()),'matching_units':sum(hits.values()),'by_part':dict(pc),'hits_by_part':dict(hits),'category_counts':dict(terms),'unit_types':dict(Counter(x[3] for x in ls))}
(out/'candidates-local.tsv').write_text('\n'.join('\t'.join(x) for x in candidates))
(out/'all-local-units-local.json').write_text(json.dumps(units,ensure_ascii=False))
(out/'counts.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2))
print(json.dumps({w:{k:v for k,v in c.items() if k not in ['by_part','hits_by_part','category_counts']} for w,c in counts.items()},indent=2))
print('candidates',len(candidates),'issues',issues[:20])
