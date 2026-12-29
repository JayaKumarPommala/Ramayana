"""§82. Reproducible name screen and ordinal checks, Python standard library."""
import csv, gzip, json, re, sys, unicodedata
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REG=ROOT/'data/verse-register'
DOC=ROOT/'docs/data'
log=[]

def record(stage,event,detail,level='info'):
    log.append(dict(stage=stage,level=level,event=event,detail=detail))

def check(ok,msg):
    if not ok:
        raise ValueError(msg)

def ordinal(m,t):
    check(1<=m<=14 and 1<=t<=71,'Manu or cycle out of range')
    return (m-1)*71+t

def save(name,x):
    (HERE/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')

# Search stems only. The latter three tests require co-occurrence, in one
# chapter of one asset. Overlapping windows are retained.
terms={
 'Vasiṣṭha':'वसि[षश]्ठ|वशि[षश]्ठ|vasiṣṭh|vaśiṣṭh',
 'Kaśyapa':'कश्यप|काश्यप|k[āa]śyap',
 'Atri':'अत्रि|अत्रे|अत्र्य|थात्रि|ऽत्रि|thātri|atri|atre|atry',
 'Jamadagni':'जमदग्न|jamadagn',
 'Gautama':'गौतम|gautam',
 'Viśvāmitra':'विश्वामित्र|viśvāmitr',
 'Bharadvāja':'भरद्वाज|bharadvāj',
 'Vyāsa':'व्यास|vyās','Ṛkṣa or Yakṣa':'ऋक्ष|यक्ष|ṛkṣ|yakṣ',
 'Śūlī':'शूली|शूलिन|śūlī|śūlin','Naimiṣa':'नैमिष|naimiṣ',
 'Śālihotra':'शालिहोत्र|शलिहोत्र|ś[āa]lihotr',
 'Agniveśa':'अग्निवेश|agniveś','Yuvanāśva':'युवनाश्व|yuvanāśv',
 'Śaradvasu':'शरद्वसु|śaradvas','Manu 7':'वैवस्वत|vaivasvat|श्राद्धदेव|śrāddhadev',
 'Purandara':'पुर[ंन]्?दर|pura[ṃn]dar','Ruling term':'मन्व[ंन]्?तर|manva[nṃ]tar|अन्तरे|अंतरे|antare'}
rx=[re.compile(p) for p in terms.values()]

import hashlib

def markers(sa):
    txt=unicodedata.normalize('NFC',sa.lower())
    return {i for i,r in enumerate(rx) if r.search(txt)}

def supplement(src):
    """Regenerate the additional name index from downloaded originals."""
    directory=Path(src)
    raw='https://raw.githubusercontent.com/vishvAsa/rAmAyaNam/content/kAvyam/pramANa-sankalanam/'
    files={}
    for stem,group,n in [('adbhuta','Adbhuta',4),('vedantaramayana','Vedānta',3)]:
        for j in range(1,n+1):
            num=f'{j:02}'
            files[stem+num]=(group,stem+num+'.md',raw+'upajivya_'+stem+'/sarva-prastutiH/'+num+'.md')
    files['mu']=('Yogavāsiṣṭha · Mokṣopāya','mu.htm','https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_mokSopAya.htm')
    extra={}
    for key,(group,filename,url) in files.items():
        data=(directory/filename).read_bytes()
        text=data.decode()
        units=[]
        if key=='mu':
            units=[[v.rsplit('.',1)[0],v,' '.join(re.sub('<[^>]*>',' ',b).split())] for v,b in re.findall(r'<p id="MU_([0-9.]+)">(.*?)<span class="ref">',text,re.S)]
        else:
            for x in re.split('(?m)^## ',text)[1:]:
                v=x.splitlines()[0].strip()
                y=re.search('<summary>मूलम्</summary>(.*?)</details>',x,re.S)
                if y:
                    units.append([v.split('.')[0],v,' '.join(y[1].split())])
        hits=[]
        for j,(c,v,b) in enumerate(units):
            bits=markers(b)
            if bits:
                hits.append([j,c,v,sorted(bits)])
        extra[key]=dict(group=group,source=url,filename=filename,sha256=hashlib.sha256(data).hexdigest(),count=len(units),hits=hits)
    return extra

def feed():
    for a in json.loads((DOC/'sources.json').read_text()):
        code=a['id']
        group=next((title for prefix,title in [('ce-','Vālmīki CE'),('val','Vālmīki received'),('adh','Adhyātma'),('bhu','Bhūśuṇḍi'),('an','Ānanda'),('pr-','Ānanda')] if code.startswith(prefix)),None)
        check(group is not None,code)
        with gzip.open(DOC/a['file']) as f:
            units=json.load(f)
        check(len(units)==a['count'],code)
        yield code,group,len(units),((j,c,v,markers(b)) for j,(c,v,b) in enumerate(units))
    extra=json.loads((REG/'office_supplement.json').read_text())
    if '--check-dir' in sys.argv:
        check(supplement(sys.argv[sys.argv.index('--check-dir')+1])==extra,'source digest or name mask changed')
    for key,a in extra.items():
        yield key,a['group'],a['count'],((j,c,v,set(b)) for j,c,v,b in a['hits'])

def scan():
    groups={}
    for code,group,total,units in feed():
        g=groups.setdefault(group,dict(assets=0,units=0,maxSages=0,example='',hits=[]))
        g['assets']+=1
        g['units']+=total
        window=[]
        for j,chapter,ref,names in units:
            if window and chapter!=window[-1][1]:
                window=[]
            if not names:
                continue
            window=[x for x in window if j-x[0]<9]+[(j,chapter,ref,names)]
            allnames=set.union(*(x[3] for x in window))
            count=len(allnames&set(range(7)))
            if count>g['maxSages']:
                g.update(maxSages=count,example=[code,window[0][2],ref])
            for kind,need in [('all seven',set(range(7))),('Vyāsa and three markers',{7,8,9,10}),('four companions',{11,12,13,14}),('Manu and Indra with interval',{15,16,17})]:
                if need<=allnames and not need<=set.union(set(),*(x[3] for x in window[:-1])):
                    start=max(k for k in range(len(window)) if need<=set.union(*(x[3] for x in window[k:])))
                    g['hits'].append([kind,code,window[start][2],ref])
    return groups

def run():
    d=json.loads((REG/'office_register.json').read_text())
    refs={r['id'] for r in d['sources']}
    with (REG/'event_facts.tsv').open() as f:
        facts={r['fact_id']:r for r in csv.DictReader(f,delimiter='\t')}
    with (REG/'character_aliases.tsv').open() as f:
        aliases={line.split('\t')[0] for line in f}
    for r in d['sources']:
        f=facts[r['id']]
        check(f['original_sanskrit_key']==r['sa'] and set(f['characters'].split(';'))<=aliases,r['id'])
    for k,n in [('manus',14),('cycles',28)]:
        check([r['n'] for r in d[k]]==list(range(1,n+1)),k)
        for row in d[k]:
            check(set(row['refs'])<=refs,k)
    for r in d['manus']:
        check(len(set(r['sages']))==7 and r['indra'] and r['manu'],r['n'])
    for r in d['cycles']:
        check(r['vyasa'] and r['yogi'] and r['parallel'],r['n'])
    check(len(d['works'])==7 and all(set(r['refs'])<=refs for r in d['works']),'traditions')
    check(d['people'] and all(len(x['names'])>=1 for x in d['people'].values()),'names')
    check('यक्षो' in facts['OS24']['original_sanskrit_key'] and 'ṛkṣo' in facts['OL24']['original_sanskrit_key'],'24 variant')
    for key,person in d['people'].items():
        check(person['id'] in aliases and set(person['refs'])<=refs,key)
        for ref in person['refs']:
            check(person['id'] in facts[ref]['characters'].split(';'),key)
    def standard(x):
        return {'Kāśyapa':'Kaśyapa'}.get(x,x)
    # Compare sets, not name order. Limit this comparison to the indexed rosters.
    target={standard(k) for k in list(terms)[:7]}
    scores=[len(target.intersection(map(standard,r['sages']))) for r in d['manus']]
    check([j for j,x in enumerate(scores,1) if x==7]==[7],'roster uniqueness in the table')
    check(all(set(range(7))<=markers(facts[k]['original_sanskrit_key']) for k in ['OR01','OR02','OB07','OM07']),'seven-name stem regression')
    check('vālmīkistatparaḥ' in facts['OV08']['original_sanskrit_key'] and 'ऋक्षो' in facts['OX24']['original_sanskrit_key'],'24 anchors')
    check(d['cycles'][9]['yogi']=='—' and d['cycles'][9]['kurma'][1]=='Bhṛgu','10 overfill')
    check(d['cycles'][26]['vyasa']=='Jātūkarṇya' and 'OX27' in d['cycles'][26]['refs'],'27 source')
    check(len(d['natal'])==7 and all(x[2]=='Unchanged' for x in d['natal']),'chart delta')
    record('identity','lexical overlap with the 14 displayed groups',scores)
    check(ordinal(1,1)==1 and ordinal(14,71)==994 and ordinal(7,24)==450,'ordinal')
    for test in [(0,24),(15,1),(7,0),(7,72)]:
        try:
            ordinal(*test)
        except ValueError:
            record('boundary','expected rejection',test)
        else:
            raise RuntimeError(test)
    record('register','validated',dict(sages=98,cycles=28,works=7,sources=len(refs)))
    groups=scan()
    check(sum(v["units"] for v in groups.values())==101629,"recheck changed corpus")
    record('screen','units per group',{k:v['units'] for k,v in groups.items()})
    result=dict(groups=groups,overlaps=scores,conditional={n:ordinal(7,n) for n in (22,24,26,28,30)},slots=sum(len(r['sages']) for r in d['manus']),natalChanges=0)
    save('office_results.json',result)
    record('result','complete',dict(hits=sum(len(v['hits']) for v in groups.values()),natalChanges=0))
if __name__=='__main__':
    try:
        if '--invalid' in sys.argv:
            ordinal(15,1)
        elif '--screen' in sys.argv:
            print(json.dumps(scan(),ensure_ascii=False))
        else:
            run()
    except Exception as e:
        record('validation','failure',str(e),'error')
        raise
    finally:
        output=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in log)
        if len(sys.argv)==1:
            (HERE/'office_log.jsonl').write_text(output)
        print(output,end='')
