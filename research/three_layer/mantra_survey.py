"""Run from the repo root with the Sanskrit Wikisource pages-articles bz2 and vishvAsa/purANam checkout.
python research/three_layer/mantra_survey.py pages-articles.xml.bz2 /path/to/purANam
No dates are assigned by the search. The reviewed chart and classifications are separate.
"""
import bz2, gzip, hashlib, html, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from purana_scan import BLOCK, REV

REG = Path('data/verse-register')
HERE = Path(__file__).parent
DUMP = 'c73e87be59e49072ff81bc9280e5fae4c3ebebb0fd1a3e3ac94c677503fdb23b'
TITLES = dict(zip(
    'अग्नि कूर्म गरुड नारद पद्म ब्रह्म ब्रह्मवैवर्त ब्रह्माण्ड भविष्य श्रीमद्भागवत मत्स्य मार्कण्डेय लिङ्ग वराह वामन विष्णु शिव स्कन्द वायु देवीभागवत कालिका गणेश कल्कि विष्णुधर्मोत्तर हरिवंश बसव मल्ल'.split(),
    'Agni Kūrma Garuḍa Nārada Padma Brahma Brahmavaivarta Brahmāṇḍa Bhaviṣya Bhāgavata Matsya Mārkaṇḍeya Liṅga Varāha Vāmana Viṣṇu Śiva Skanda Vāyu Devī-Bhāgavata Kālikā Gaṇeśa Kalki Viṣṇudharmottara Harivaṃśa Basava Malla'.split()))
TITLES.update({'श्रीमद्भागवत महा':'Bhāgavata','श्रीभविष्य':'Bhaviṣya','भविष्यमहा':'Bhaviṣya','ब्रह्मवैवर्तमहा':'Brahmavaivarta','भागवत':'Bhāgavata'})
CODE = dict(F='Invocation or offering', H='Hymn, praise or contemplation', T='Ritual syllables, placement or fragment',
            K='Protective verse', R='Heading, rule or description', E='Terminal marker',
            C='Chapter colophon', A='Spoken assent', X='Suspect token inside a word', S='Recital calendar')
OM = re.compile('ॐ|ओ[ंँम्]|औ[ंँम्]|ओ३|ओकार|ओङ्कार|ओंकार|प्रणव')
TIME = re.compile(r'कल्प(?:े|स्य|ादौ|ान्ते)|मन्वन्तर|मन्वंतर|वैवस्वत|स्वायम्भुव|स्वायंभुव|स्वारोचिष|सावर्णि|युग(?:े|स्य|ान्ते|ादौ)|कृतयुग|सत्ययुग|त्रेता|द्वापर|कलियुग|कलौ|परार्द्ध?े')
RULES = [
    ('oblation',r'स्वाहा|स्वाहेति|वषट्|वौषट्|हूं फट्|हुं फट्'),
    ('salutation',r'नमः|नमो(?:\s|ऽ|स्तु)|नमस्ते|नमस्तुभ्य|नम इति|नमश्च|नमोस्तु|नमों|नमस्कार'),
    ('formula',r'मन्त्र(?!ि[णभ])|मंत्र(?!ि[णभ])|गायत्र|विद्महे|प्रचोदयात्|बीजाक्षर|बीजं|बीजम्|एकाक्षर|षडक्षर|अष्टाक्षर|द्वादशाक्षर|ह्रीं|क्लीं|ऐं|श्रीं|क्रीं|फट्'),
    ('praise',r'स्तोत्र|स्तुतिं|स्तुतिः|स्तुवे|स्तौमि|स्तुमः|प्रणतोऽस्मि|वन्दे|भजे|जय देव|जय जय|शरणं प्रप'),
    ('protection',r'कवच|पातु मे|मां पातु|मामव|रक्ष रक्ष|त्राहि|पाहि'),
    ('practice',r'जपेत्|जपेच्च|जपं|जजाप|जप्त्वा|सञ्जप|न्यसेत्|ध्याये|ध्यानं|ध्यायामि')]
RULES = [(k,re.compile(p)) for k,p in RULES]
def log(event, **kv):
    print(json.dumps(dict(stage='survey',level='INFO',event=event,**kv),ensure_ascii=False),flush=True)

def pages(source):
    with bz2.open(source) as inp:
        for _,p in ET.iterparse(inp):
            if p.tag.rsplit('}',1)[-1]!='page': continue
            title=p.findtext('{*}title')
            if p.findtext('{*}ns')=='0' and 'पुराण' in title and p.find('{*}redirect') is None:
                rev=p.find('{*}revision')
                yield title,rev.findtext('{*}id'),rev.findtext('{*}text') or ''
            p.clear()

def units(text):
    text=html.unescape(text)
    text=re.sub(r'<!--.*?-->|<ref\b[^>]*>.*?</ref>|\{\{.*?\}\}|\[\[.*?\]\]',' ',text,flags=re.I|re.S)
    text=re.sub(r'<br\b[^>]*>', '\n', text,flags=re.I)
    text=re.sub(r'<[^>]*>|[\u200b-\u200d\ufeff]', '', text)
    for line in re.split(r'[\r\n]+|(?<=[॥।])(?=\s*[^०-९0-9।॥\s])',text):
        line=' '.join(line.split())
        if len(re.findall('[अ-ह]',line))<3 or re.search(r'[A-Za-z]|(?:है|हैं|को|में|के लिए|टीका|व्याख्या|अनुवाद)(?:\s|$)',line):continue
        yield line

def wiki(items):
    rows=[]; stats={}; labels=list(dict.fromkeys(TITLES.values()))
    for book in labels: stats[book]=[0]*6
    for title,num,text in items:
        book=TITLES.get(title.split('पुराण')[0])
        if not book or re.search('हिन्दी|अनुवाद|व्याख्या|टीका',title): continue
        counts=stats[book]; counts[0]+=1
        seg=list(units(text)); counts[1]+=len(seg)
        near=[bool(TIME.search(a)) for a in seg]
        for j,a in enumerate(seg):
            match=next(((key,rx.search(a)) for key,rx in RULES if rx.search(a)),None)
            if not match:continue
            key,m=match
            if OM.search(a):
                counts[2]+=1;continue
            counts[3]+=1
            if near[j]:counts[4]+=1
            flag='same' if near[j] else 'near' if any(near[max(j-2,0):j+3]) else ''
            if flag:counts[5]+=1
            # A short key in the index, plus a stable link to the whole page.
            start=max(0,m.start()-36);end=min(len(a),m.end()+58)
            snippet=('…' if start else '')+a[start:end]+('…' if end<len(a) else '')
            rows.append([book,num,j+1,key,flag,snippet])
    assert sum(v[3] for v in stats.values())==len(rows)
    log('index',hits=len(rows),works=sum(v[1]>0 for v in stats.values()))
    return [[k,*v] for k,v in stats.items()],rows

def review(corpus):
    data=json.loads((REG/'purana_candidates.json').read_text())
    assert data['revision']==REV
    choices={}
    for line in (HERE/'om_classification.txt').read_text().splitlines():
        key,kind,*label=line.split()
        bounds=key.split('-')
        for n in range(int(bounds[0]),int(bounds[-1])+1):
            assert n not in choices and kind in CODE
            choices[n]=[kind,' '.join(label)]
    assert set(choices)==set(range(1,563)) and len(data['candidates'])==562
    cache={};seen={};out=[]
    for n,(path,line,idx,start) in enumerate(data['candidates'],1):
        if path not in cache:
            text=(corpus/path).read_text()
            cache[path]=[(text.count('\n',0,m.start())+1,' '.join(m[1].split())) for m in BLOCK.finditer(text)]
        blocks=cache[path]
        lineno,a=blocks[idx-1]
        assert line==lineno and start in a and re.search('ॐ|ओं',a)
        before=blocks[idx-2][1] if idx>1 else ''
        after=blocks[idx][1] if idx<len(blocks) else ''
        kind,labels=choices[n]
        # Exact whitespace-normalized repeats are *linked*, never deleted.
        prior=seen.setdefault(a,n)
        flag='same' if TIME.search(a) else 'near' if TIME.search(before+' '+after) else ''
        out.append([kind,labels,a,before,after,flag,prior if prior!=n else 0])
    log('classified',hits=len(out),unique=len(seen))
    return out

def save(corpus,items):
    audit=review(corpus)
    stats,rows=wiki(items)
    data=dict(classes=CODE,review=audit,stats=stats,dump=DUMP,revision=REV)
    (REG/'om_review.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    # Load the search index only when requested. Preserve the revision and unit offset.
    target=Path('docs/data/mantra_search.json.gz')
    target.write_bytes(gzip.compress(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
    log('saved',rows=len(rows))

if __name__=='__main__':
    try:
        source=Path(sys.argv[1])
        with source.open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=DUMP:raise ValueError('Unexpected dump')
        save(Path(sys.argv[2]),pages(source))
    except Exception as e:
        print(json.dumps(dict(level='ERROR',stage='survey',event='failed',detail=str(e))))
        raise
