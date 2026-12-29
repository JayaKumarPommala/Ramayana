"""§85. Run from the repository root. Stdout is the reproducible JSONL log."""
from pathlib import Path
import csv
import json
import sys

D = Path('data/verse-register')

def emit(stage, level, event, detail):
    print(json.dumps(dict(stage=stage, level=level, event=event, detail=detail),
                     ensure_ascii=False), flush=True)

def check(condition, detail):
    if not condition:
        raise ValueError(detail)

def run():
    d = json.loads((D/'kalpa_names.json').read_text())
    a = json.loads((D/'kalpa_names_manifest.json').read_text())
    m, b = d['matsya'], d['bhav']
    if '--invalid' in sys.argv:
        m.pop()
    check(len(m) == 30 and len(b) == 18, 'Invalid list length')
    check(m == [r['name'] for r in json.loads((D/'kalpa_timeline.json').read_text())['series']['Matsya']], '§81 list changed')
    check(d['charts'][:7] == json.loads((D/'treta_evidence.json').read_text())['charts'], 'Chart drift')
    with (D/'event_facts.tsv').open() as f:
        facts = {r['fact_id']:r for r in csv.DictReader(f,delimiter='\t')}
    for s in d['sources']:
        check(facts[s['id']]['original_sanskrit_key'] == s['sa'], s['id'])
    check(set(k for row in d['pairs']+d['rows'] for k in row[-1].split()) <= set(d['earlier'])|{s['id'] for s in d['sources']},'Broken reference')
    counts = list(map(sum,zip(*a['stats'].values())))
    check(counts == [10448,1805307,14612,2423,960,5455,93,262,306], 'Scan drift')
    emit('index','INFO','coverage',dict(groups=len(a['stats']), records=len(d['sources']),counts=counts))
    check(m.count('Vārāha') == 1, 'Expected one Vārāha')
    alignments = []
    for r in range(30):
        def at(n):
            return m[(n-1+r)%30]
        seq = [at(n) for n in (18000,18001,18002)]
        pos = 1 + ((m.index('Vārāha')-r)%30)
        check([at(pos+i) for i in (-1,0,1)] == ['Ghora','Vārāha','Vairāja'], 'Adjacency drift')
        if seq[1] == 'Vārāha':
            alignments.append(r)
        emit('month','INFO','rotation',dict(offset=r,boundary=seq,position=pos))
    check(alignments == [25] and 'Pādma' not in m, 'Rotation failed')
    emit('month','INFO','expected_rejection','0 of 30 match Pādma → Vārāha by exact labels')
    check(14+7 == 21 and len(b)*2000 == 36000 and 18000%len(b) == 0, 'Series arithmetic')
    triplet = [b[(n-1)%len(b)] for n in range(18001,18004)]
    check(triplet == ['Kūrma','Matsya','Śvetavārāha'], 'Order changed')
    emit('turn','INFO','conditional',dict(triplet=triplet,turns_elapsed=1000,elapsed=18002,current=18003))
    emit('charts','INFO','complete',dict(independent=7,external=1,natal_changes=0))

if __name__ == '__main__':
    try:
        run()
    except Exception as exc:
        emit('audit','ERROR',type(exc).__name__,str(exc))
        sys.exit(1)
