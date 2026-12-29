"""Check §81 from the registered Sanskrit excerpts, with local counters only."""
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
REG = HERE.parents[1] / 'data' / 'verse-register'
LOG = []


def log(stage, event, detail, level='info'):
    LOG.append(dict(stage=stage, level=level, event=event, detail=detail))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def treta(manu, cycle):
    require(1 <= manu <= 14 and 1 <= cycle <= 71, 'Outside a Manu or cycle')
    return (manu - 1) * 71 + cycle


def check():
    data = json.loads((REG/'kalpa_timeline.json').read_text())
    sources = {s['id']: s for s in data['sources']}
    with (REG/'event_facts.tsv').open() as f:
        facts = {r['fact_id']: r for r in csv.DictReader(f, delimiter='\t')}
    for k, s in sources.items():
        require(s['sa'] == facts[k]['original_sanskrit_key'], k)
    for row in data['links'] + data['events']:
        require(set(row[-1].split()) <= sources.keys(), row[0])
    log('register', 'matched', len(sources))
    names = {}
    for k, seq in data['series'].items():
        require([v['n'] for v in seq] == list(range(1, 31 if k == 'Matsya' else 34)), k)
        for item in seq:
            require(all(sources[j]['work'] == k.split()[0] for j in item['refs']), k)
        names[k] = {v['n']: v['name'] for v in seq}
    for k in ['Liṅga A', 'Liṅga B']:
        require([names[k][n] for n in range(29,34)] ==
                ['Śvetalohita','Rakta','Pītavāsas','Asita','Sarvarūpaka'], k)
    require('एकोनविंशकः' in sources['KT30']['sa'] and data['series']['Vāyu'][28]['grade']=='Conflict','Vāyu 22.9')
    require('त्रयस्त्रिंशत्तमो' in sources['KT11']['sa'] and 'त्रयस्त्रिंशत्तमो' in sources['KT31']['sa'], '33')
    log('lists','two Liṅga parsings and independent comparisons',{k:len(v) for k,v in names.items()})
    require([v[24] for v in names.values()] == ['Ākūti']*3+['Sāvitrī'], '24')
    m = names['Matsya']
    a,b = [next(i for i,label in m.items() if label == x) for x in ('Sārasvata','Vārāha')]
    require((a,b)==(12,26) and m[27]=='Vairāja', 'month')
    require(treta(1,1)==1 and treta(7,24)==450 and treta(14,71)==994,'Tretā count')
    for test in [(7,72),(0,24),(15,1),(7,0)]:
        try:
            treta(*test)
        except ValueError:
            log('junctions','expected rejection',test)
        else:
            raise RuntimeError(test)
    result = dict(monthPositions=[a,b], separation=b-a, strictlyBetween=b-a-1,
                  conditionalReturn=len(m)-b+a, priorTretas=treta(7,24)-1,
                  treta=treta(7,24), perKalpa=treta(14,71), natalChanges=0)
    require(len(data['natal'])==7 and all(x[2]=='Unchanged' for x in data['natal']), 'natal')
    log('ordinal','passed',result)
    return result


if __name__ == '__main__':
    fixture = '--invalid' in sys.argv
    try:
        if fixture:
            treta(7,72)
        result = check()
        (HERE/'kalpa_timeline_results.json').write_text(json.dumps(result,indent=2)+'\n')
    except Exception as e:
        log('validation','invalid input',str(e),'error')
        raise
    finally:
        body = ''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in LOG)
        if not fixture:
            (HERE/'kalpa_timeline_log.jsonl').write_text(body)
        print(body, end='')
