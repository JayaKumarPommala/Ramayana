"""Index visible Pramana Sanskrit sections; no semantic assignment by regex.
Run: python build_index.py HTML_DIRECTORY ALIAS_TSV OUTPUT_DIRECTORY
Uses astronomy patterns from previous register; no refactoring of fixed rates.
"""
import ast,csv,hashlib,json,re,sys,unicodedata as ud
from pathlib import Path
from collections import Counter
from lxml import html
src,aliasfile,out=map(Path,sys.argv[1:4]);out.mkdir(exist_ok=True)
N=lambda t:ud.normalize('NFC',re.sub(r'\s+',' ',t)).strip()
# A compact, explicit candidate vocabulary (not manual semantic adjudication).
P={
'calendar':r'tithi|māsa|pakṣ|navam|nāvam|amāvās|pūrṇim|paurṇim|paurṇamās|pratipad|dvitīy|tṛtīy|caturth|pañcam|paṃcam|ṣaṣṭh|saptam|aṣṭam|daśam|ekādaś|dvādaś|trayodaś|caturdaś|caitr|vaiśākh|māgh|phālgun|saṃvatsar|ṛtu|ayan|vāsar|jayant',
'star':r'nakṣatr|ṛkṣ|punarvas|puṣy|tiṣy|āśleṣ|maghā|citrā|hasta|rohiṇ|mṛgaśir|ārdr|phalgun|phālgun|śravaṇ|revat|svāt|kṛttik|aśvin|bharaṇ|mūl|viśākh|anurādh|jyeṣṭh|āṣāḍh|dhaniṣṭh|śatabhiṣ|bhādrapad',
'graha':r'graha|ucca|occa|lagn|rāśi|meṣ|karkaṭ|budh|guru|śukr|śani|rāhu|ketu|gaurāṃ|bṛhaspat|maṅgal|maṃgal|bhauma',
'sun_moon':r'sūry|ravi|bhānu|ādity|divākar|pūṣ|ark|candr|caṃdr|indu|iṃdu|śaś|soma',
'time':r'muhūrt|madhyāhn|madhyandin|prāta|prabhāt|sandhy|saṃdhy|uday|astam|ghaṭik|nāḍī|yāma|dinān|varṣ|vayas',
'birth_genealogy':r'janm|jāta|prasūt|garbh|āvirās|āvirbh|prakaṭ|avatār|tanay|nandan|naṃdan|ātmaj|anuj|agraj|putr|sut|vaṃś|yamal'}
aliases=[]
with aliasfile.open() as f:
 for r in csv.DictReader(f,delimiter='\t'):
  if r['IAST_stems']:
   try: aliases.append((r['candidate_id'],re.compile(r['IAST_stems'],re.I)))
   except re.error: pass
if not any(k=='suvarcala' for k,_ in aliases):aliases.append(('suvarcala',re.compile('suvarcal',re.I)))
rx={k:re.compile(v,re.I) for k,v in P.items()}; stats=[]; tot=Counter()
with (out/'ananda-manohara.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['witness','source_ref','unit_type','normalized_sanskrit_sha256','astro_chronology_term_candidates','character_candidates','review_state'])
 for n in range(110,132):
  p=src/f'{n}.html'; d=html.parse(str(p)); units=d.xpath('//section[@id][p]'); state=Counter(); alltext=N(' '.join(d.getroot().itertext()))
  m=re.search(r'First 200 of (\d+) passages',alltext); expected=int(m.group(1)) if m else len(units)
  for e in units:
   t=N(' '.join(' '.join(x.itertext()) for x in e.xpath('./p'))); ref=e.get('id')
   marks=['%s=%s'%(k,','.join(sorted({z.group(0) for z in r.finditer(t)}))) for k,r in rx.items() if r.search(t)]
   names=[k for k,r in aliases if r.search(t)]
   kind='numbered_section' if re.fullmatch(r'\d+\.\d+',ref) else 'supplement_or_colophon'
   review='lexical_candidate' if names or marks else 'no_lexical_match'
   if re.search(r'ayodhyāmeṃ|kī mahimākā|hindī',t,re.I):kind='possible_non_sanskrit_OCR';review='excluded_non_sanskrit_candidate'
   w.writerow(['AN_MAN_PR',ref,kind,hashlib.sha256(t.encode()).hexdigest(),';'.join(marks),';'.join(names),review]);state[review]+=1;tot[review]+=1
  stats.append({'chapter_path':n,'indexed':len(units),'site_advertised_or_visible':expected,'truncated':bool(m),'review_counts':dict(state),'source_url':f'https://indike.org/pramana/in.lit.ramayana.upajivya.ananda.{n}'})
  # Parent paths above retain their own truncation counts. Extra passage pages are aggregate source units.
 tails=[] 
 if (src/'tails.json').exists():
  for item in json.loads((src/'tails.json').read_text()):
   if not item.get('text'):continue
   t=N(item['text']); marks=['%s=%s'%(k,','.join(sorted({z.group(0) for z in r.finditer(t)}))) for k,r in rx.items() if r.search(t)]
   names=[k for k,r in aliases if r.search(t)]
   review='lexical_candidate' if names or marks else 'no_lexical_match'
   w.writerow(['AN_MAN_PR',item['ref']+'@single','single_passage_page_aggregate',hashlib.sha256(t.encode()).hexdigest(),';'.join(marks),';'.join(names),review]);tot[review]+=1;tails.append(item['ref'])
(out/'ananda-manohara-coverage.json').write_text(json.dumps({'scope':'visible sections of flattened 110–131 (including adjacent summary fragments); not a complete edition nor complete semantic adjudication','witness':'AN_MAN_PR','index_rows':sum(s['indexed'] for s in stats)+len(tails),'single_passage_aggregate_checks':tails,'review_totals':dict(tot),'coverage':stats},indent=2,ensure_ascii=False)+'\n')
