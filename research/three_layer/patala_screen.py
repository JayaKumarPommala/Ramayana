"""Optional Sanskrit proximity index for §75. Run in a local corpus directory.
Use --build-db DUMP.bz2 first. wiki.db is made from the Wikimedia sawikisource December 2026 main namespace.
Extract content-branch archives for vishvAsa/rAmAyaNam and vishvAsa/purANam
to r/ and p/ with the top-level directory stripped. Retain kAvyam excluding
bhAShAntaram and vAlmIkIyam/mAhAtmyam for r/. For p/ retain the Markdown
tree. Pass the §74 input root as first argument (ss62, ptext, wg63?.txt).
No downloads. Redirect stdout to the summary JSON. --show prints review
locators on stderr. Raw matches may include headings or unrelated words.
No automatic story identifications, date assignments or witness votes.
"""
import json
import re,sqlite3,sys,collections
from pathlib import Path
ring=re.compile('(?<!स)(?<!लोपा)(?<!सा)(?:मुद्रि[कच]|मुद्र[ांम्]|मुद्रे|मुद्रया)|[ंङ]्?गुल[िी]य|[ंङ]्?गुर[िी]|अङ्गुलिक|अङ्गुलीम|करभूषण|अंगुलिक|अंगुलीम|(?<!sa)mudrik|(?<!sa)mudrā|aṅgul[īi]y|aṅgurī')
h=re.compile('हनु(?:म|ू)|हनूम|मारुति|आञ्जनेय|अञ्जनी|अञ्जना|वायुपुत्र|पवनात्मज|वायुसुत|मारुतात्मज|हनूमान|कपीश|वानर|कपिवर|पवनसुत|अंजनी|आंजनेय|hanum|hanūm|māruti|vāyuputr|vānara|kapīś')
under=re.compile('विवर|बिल|पाताल|पाताळ|रसातल|नागलोक|नागराज|नागेश|सर्पराज|नागाधिप|वासुकि|विवर|गर्त|भूतराज|भूतपति|भोगवत|रन्ध्र|अधोलोक|भुवोऽध|pātāl|rasātal|nāgarāj|nāgalok|vivar|bhogavat|vāsuki|randhr')
hero=re.compile('राघव|श्रीराम|सीता|दाशरथि|दशरथ|रावण|जानकी|लक्ष्मण|कौसल्य|raghav|rāghav|sītā|rāvaṇ|daśarath|lakṣmaṇ')
def build_db(dump):
 import bz2
 import xml.etree.ElementTree as ET
 with sqlite3.connect('wiki.db') as db, bz2.open(dump) as source:
  db.execute("CREATE TABLE wiki(title,rev,t)")
  for _,p in ET.iterparse(source):
   if p.tag.endswith('}page'):
    if p.findtext('{*}ns')=='0':
     db.execute("INSERT INTO wiki VALUES(?,?,?)",(p.findtext('{*}title'),p.findtext('{*}revision/{*}id'),p.findtext('{*}revision/{*}text') or ''))
    p.clear()

def docs():
 db=sqlite3.connect('wiki.db')
 for title,rev,t in db.execute("select * from wiki where title like '%पुराण%' or title like '%रामायण%' or title like '%रामचरित%' or title like '%रघुवंश%' or title like '%हनुम%' or title like '%हनूम%' or title like '%वासिष्ठ%' or title like '%राघव%' or title like '%रामकथा%' or title like '%रामोपाख्यान%' or title like '%रामाभ्युदय%' or title like '%रावणवध%' or title like '%जानकी%'"):
  yield 'wiki',title+'#'+rev,t
 for d in ['r','p']:
  for f in sorted(Path(d).rglob('*.md')):
   if any(w in str(f) for w in ['/meta/', '_en.', '_hi.', 'TIkA','-TIk','laxmaNasUriH','tatparyaprakasa']):continue
   if f.name.startswith('_') or 'TIkA' in str(f) or 'bhAShAntaram' in str(f):continue
   if d=='r' and not str(f).startswith(('r/kAvyam/', 'r/vAlmIkIyam/mAhAtmyam/')):continue
   t=f.read_text()
   if 'summary>मूलम्</summary>' in t:
    t=' '.join(re.findall(r'<summary>मूलम्</summary>\s*(.*?)\s*</details>',t,re.S))
   yield d,str(f),t
 for group,g in [('ss62','*'),('ptext','*'),('','wg63?.txt')]:
  d=str(Path(sys.argv[1])/group)
  for f in sorted(Path(d).glob(g)):
   yield group or 'ocr',f.name,f.read_text()

deep=re.compile('पाताल|पाताळ|रसातल|नागलोक|नागराज|नागाधिप|वासुकि|भोगवत|भूतलोक|भूतराज|अधोलोक|pātāl|rasātal|nāgalok|nāgarāj|vāsuki|bhogavat')
vow=re.compile('सरय[ूुं]|साकेत|स्वधाम|निजधाम|दुर्वास|वैकुण्ठ|वैकुंठ|चिरञ्जीव|चिरंजीव|स्वर्गारोह|स्वर्गारो|प्रस्थान|saray|sāket|svadhām|durvās|cirañjīv|vaikuṇṭh|svargāro|prasthān')
many=re.compile('सहस्र|कोटि|असंख्य|असङ्ख्य|अनन्त|गणय|अनेक|sahasra|koṭi|asaṅkh|gaṇay')
def screen():
 stats=collections.defaultdict(collections.Counter)
 for d,name,t in docs():
  if not t.strip():continue
  c=stats[d]
  c['inputs']+=1
  t=' '.join(t.split())
  if not (h.search(t) and hero.search(t)):continue
  flags=set()
  for m in ring.finditer(t):
   i=m.start()
   z=t[max(0,i-2600):i+2600]
   if not (h.search(z) and hero.search(z)):continue
   f={'ring'}
   if under.search(z):f.add('realm_or_opening')
   if deep.search(z):f.add('realm')
   if vow.search(z):f.add('departure')
   if many.search(z):f.add('quantity')
   if 'realm' in f and 'departure' in f:f.add('joint')
   if 'realm_or_opening' in f and 'departure' in f:f.add('broad_joint')
   flags.update(f)
   if '--show' in sys.argv: print(d,name,i,','.join(sorted(f)),t[max(0,i-32):i+45],file=sys.stderr,sep='\t')
  c.update(flags)
 return dict(radius_characters=2600,unit='distinct input files or pages per column, possible overlaps',sources=stats)
if __name__=='__main__':
 if sys.argv[1]=='--build-db':build_db(sys.argv[2])
 else:print(json.dumps(screen(),sort_keys=True,indent=2))
