"""Optional §74 substring screen. Pass three directories in this order.
1. One UTF-8 file per witness, lines of 'reference Sanskrit', e.g. from
   docs/data/*.json.gz using fields 1 and 2. References are removed.
2. UTF-8 Internet Archive OCR files wg632.txt, wg633.txt and wg634.txt.
3. Flat UTF-8 comparison extracts (GRETIL TEI bodies without tags and
   CLTK Wikisource Purāṇa pages). Supply local inputs, no downloads.

Offsets are in whitespace-normalized characters. A proximity match can
be a verse number, OCR error or an unrelated use. Counts are diagnostic.
Use --show for local review. Only aggregate counts and hashes are published.
"""
import hashlib
import json
import sys
from pathlib import Path
import re,collections
ordinals={'18':r'(?:अ|ऽ|ा|ो)ष्टा?दश|[aāo]ṣṭā?daś|अष्ठादश|अष्टा?दस|aṣṭā?daś|अष्टादश|अष्टोत्तरदश|दशाष्टम|दशाधिकाष्ट|अष्टा?दश|१८|(?<!\d)18(?!\d)','34':r'चतु[ःसरशष]?्?त्रि[ंशमँ]*[शसष]|चतुस्त्रि|चतु[रःश]्?उत्तरत्रिंश|चतुरधिकत्रिंश|चतुर्थत्रिंश|त्रिंशच्चतुर्थ|cat[uū][ḥrsṣ]?tri[ṃmṅ]ś|caturottaratr|३४|(?<!\d)34(?!\d)','22':r'द्वावि[ंँ]?श|dvāviṃś','26':r'षड्?वि[ंँ]?श|पड़्?वि[ंँ]?श|ṣaḍviṃś','30':r'त्रि[ं]?शे|triṃśe'}
t='त्रेत|जेतायुग|जरेताभिधे|tretā'
age='युग|त्रेत|जेतायुग|जरेताभिधे|tretā|yug|परिवर्त|parivart|मन्व[ंन]|manvantar'
ring='मुद्रि[कच]|मुद्रां|मुद्राम|ङ्गुलीय|ंगुलीय|ङ्गुरी|मुद्राः|मुहरि|mudrik|mudrā[mṃḥ]|aṅgulī|aṅgurī'
realm='पाताल|रसातल|नागलोक|भोगवत|नागराज|अधोलोक|भूतराज|भूतपत|नागाधिप|pātāl|rasātal|nāgalok|bhogavat|nāgarāj|adholok|bhūtarāj'
pot='कम[णं]्?[डद]ल|kamaṇḍal'
manu='वैवस्वत|वैवस्‍वत|मन्वन्त|मन्वंत|vaivasvat|manvantar'
sar='सारस्वत|सारखत|sārasvat'
def scan(s):
 for n,rx in ordinals.items():
  for m in re.finditer(rx,s):
   x=s[max(0,m.start()-118):m.end()+118]
   if re.search(age,x):
    if re.search(t,x):yield n+'T',m.start(),x
    if n in ('18','34') and not m.group()[0].isdigit():yield n+'Y',m.start(),x
 for k,rx,other,sz in [('ring',ring,realm,900),('pot',ring,pot,420),('manu',sar,manu,850)]:
  for m in re.finditer(rx,s):
   x=s[max(0,m.start()-sz):m.end()+sz]
   if re.search(other,x):yield k,m.start(),s[max(0,m.start()-52):m.end()+51]

def inventory(paths,strip_labels):
 totals=collections.Counter()
 digest=hashlib.sha256()
 for p in paths:
  s=p.read_text(encoding="utf-8")
  s=' '.join(re.sub(r'^\S+ ','',l) if strip_labels else l for l in s.splitlines())
  digest.update(hashlib.sha256(s.encode()).digest())
  for kind,offset,text in scan(s):
   totals[kind]+=1
   if '--show' in sys.argv:
    print(p.name,kind,offset,' '.join(text.split()),file=sys.stderr)
 return dict(files=len(paths),sha256_of_ordered_digests=digest.hexdigest(),candidate_windows=totals)

if __name__=='__main__':
 if len(sys.argv)<4:
  raise SystemExit(__doc__)
 base,ocr,comparison=map(Path,sys.argv[1:4])
 inputs=sorted(p for p in base.iterdir() if p.is_file())
 external=sorted(p for p in comparison.iterdir() if p.is_file())
 data={p.name:inventory([p],True) for p in inputs}
 for n in [632,633,634]:
  p=ocr/('wg%d.txt'%n)
  data[p.name]=inventory([p],False)
 data['comparison']=inventory(external,False)
 print(json.dumps(data,sort_keys=True,indent=2))
