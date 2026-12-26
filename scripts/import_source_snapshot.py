from pathlib import Path
import json,gzip,re,unicodedata,zipfile
from collections import defaultdict
from lxml import etree,html
import sys
# Expects archived source directories under INPUT_ROOT (see docs/README.md).
base=Path(sys.argv[1]); dst=Path(__file__).resolve().parents[1]/'docs/data'; dst.mkdir(parents=True,exist_ok=True); src=base/'ram_clock_src'
N=lambda t:unicodedata.normalize('NFC',re.sub(r'\s+',' ',t)).strip()
metadata=[]
def save(key,label,scope,rows,source):
 # chapter, ref, Sanskrit only; original script
 payload=json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()
 file=key+'.json.gz';(dst/file).write_bytes(gzip.compress(payload,mtime=0))
 metadata.append(dict(id=key,title=label,scope=scope,count=len(rows),file=file,source=source,chapters=list(dict.fromkeys(r[0] for r in rows))))
# all seven books, native numbered line-groups; only root lines
tree=etree.parse(str(src/'v_ce.xml'),etree.XMLParser(collect_ids=False)); ns={'t':'http://www.tei-c.org/ns/1.0'}
groups=defaultdict(list)
for e in tree.xpath('//t:body//t:lg',namespaces=ns):
 ref=e.get('{http://www.w3.org/XML/1998/namespace}id') or ''
 m=re.match(r'R_(\d+)\.(\d+)\.',ref)
 if not m:continue
 t='\n'.join(N(''.join(l.itertext())) for l in e.xpath('./t:l',namespaces=ns))
 if t:groups[m[1]].append([m[1]+'.'+m[2],ref,t])
names=['Bāla','Ayodhyā','Araṇya','Kiṣkindhā','Sundara','Yuddha','Uttara']
for k,rows in sorted(groups.items()):save('ce-'+k,'Vālmīki CE · '+names[int(k)-1],'GRETIL numbered main-text line groups; displayed text not all semantically reviewed.',rows,'https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_rAmAyaNa.xml')
u=json.load(open(base/'ram_clock_work/units.json'))
for k,rows in [('VAL_REC',u['VAL_REC']),('ADH',u['ADH']),('AN_SAT',u['AN_SAT'])]:
 out=[[re.sub(r'@.*','',r[0]).rsplit('.',1)[0],r[0],r[1]] for r in rows]
 label,scope={'VAL_REC':('Vālmīki received · Bāla','Opening book only; extracted dataset records, variant groups retained.'),'ADH':('Adhyātma · Bāla','Opening book only; extracted verse labels.'),'AN_SAT':('Ānanda · Sāra','13 Sāra chapters, numbered segments; irregular source numbering retained.')}[k]
 save(k.lower(),label,scope,out,rows[0][-1])

z=zipfile.ZipFile(src/'ad_zip.zip')
for k,name in enumerate(['Bala','Ayodhya','Aranya','Kishkindha','Sundara','Yuddha','Uttara'],1):
 if k==1:continue
 s=z.read('AdhyatmaRamayanam-master/TeX/'+name+'Kanda.tex').decode()
 pos=0; out=[]
 for m in re.finditer(r'%\s*(\d+)\s*-\s*(\d+)[^\n]*',s):
  block=s[pos:m.start()].replace(r'\mbox{}',''); pos=m.end()
  lines=[]
  for l in block.splitlines():
   if re.match(r'\s*\{',l) or re.match(r'\s*\\(?:shloka|twolineshloka|threelineshloka|onelineshloka|fourlineindentedshloka)\s*\{',l):
    lines.extend(re.findall(r'\{([^{}]+)\}',l))
  if not lines:lines=[g for g in re.findall(r'\{([^{}]+)\}',block) if re.search('[\u0900-\u097f]',g)]
  t=N(' '.join(l for l in lines if re.search('[\u0900-\u097f]',l)))
  if t:out.append([f'{k}.{m[1]}',f'{k}.{m[1]}.{m[2]}',t])
 if out:save('adh-'+str(k),'Adhyātma · '+names[k-1],'TeX numbered verse-label extraction; opening research register does not yet cover this book.',out,'https://github.com/stotrasamhita/AdhyatmaRamayanam/blob/master/TeX/'+name+'Kanda.tex')

# More primary Sanskrit Satsangdhara pages, preserve original labels.
for book,slug,label in [(5,'janma','Janma'),(6,'vivaha','Vivāha')]:
 out=[]
 for n in range(1,10):
  p=base/f'ram_{slug}/sat{n}.html'
  for j,e in enumerate(html.parse(str(p)).xpath('//div[@class="shl"]'),1):
   t=e.text_content();pos=0
   for i,m in enumerate(re.finditer(r'॥\s*([०-९0-9][०-९0-9 ।]*?)\s*॥',t),1):
    seg=N(t[pos:m.start()]);pos=m.end()
    if seg and not re.search(r'इति\s+श्री.{0,180}(सर्गः|अध्यायः)',seg):
     v=re.sub(r'[^0-9]','',m[1].translate(str.maketrans('०१२३४५६७८९','0123456789')))
     out.append([f'{book}.{n}',f'{book}.{n}.{v}@{j}:{i}',seg])
 save('an-'+slug,'Ānanda · '+label,'Nine Satsangdhara chapter pages; numbered Sanskrit segments.',out,f'https://satsangdhara.net/anand/anand-{book:02}-01.htm')
# Pramana parent sections; exclude known non-Sanskrit titles and non-numbered summaries, retain displayed native locator.
for slug,lo,hi,label,pattern in [('manohara',110,131,'Manohara','{n}.html'),('janma',53,65,'Janma','{n}.html'),('vivaha',66,75,'Vivāha','pr{n}.html')]:
 out=[]
 for n in range(lo,hi+1):
  p=(base/('ram_'+slug))/pattern.format(n=n)
  for e in html.parse(str(p)).xpath('//section[@id][p]'):
   ref=e.get('id');t=N(' '.join(' '.join(x.itertext()) for x in e.xpath('./p')))
   if re.fullmatch(r'\d+\.\d+',ref) and t and not re.search(r'ayodhyāmeṃ|kī mahimākā|hindī|kā janma|kā upanayana|ke āśrama|kā punar|kā upavana|kā sītā',t,re.I):out.append([str(n),ref,t])
 save('pr-'+slug,'Ānanda · '+label+' (Pramāṇa)','Visible numbered source sections only; Manohara parent pages truncate some passages (459 unexposed in prior audit).',out,f'https://indike.org/pramana/in.lit.ramayana.upajivya.ananda.{lo}')
(dst/'sources.json').write_text(json.dumps(metadata,ensure_ascii=False,separators=(',',':')))
print([(x['id'],x['count']) for x in metadata])
