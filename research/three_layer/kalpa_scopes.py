"""§86. Run from repo root. Optional --invalid removes the last day."""
import csv
import json
import math
import sys
from pathlib import Path

D = Path("data/verse-register")

def log(stage, level, event, detail):
    print(json.dumps(dict(stage=stage,level=level,event=event,detail=detail),
                     ensure_ascii=False), flush=True)

def require(test, message):
    if not test:
        raise ValueError(message)

def main():
    d = json.loads((D/'kalpa_scopes.json').read_text())
    prev = json.loads((D/'kalpa_names.json').read_text())
    if '--invalid' in sys.argv:
        d['m'].pop()
    require([len(d[k]) for k in ['b','m','v']] == [18,30,33], 'List length mismatch')
    require(d['charts'] == prev['charts'] and d['m'] == prev['matsya'] and d['b'] == prev['bhav'], 'Source drift')
    require(d['v'] == [s['name'] for s in json.loads((D/'kalpa_timeline.json').read_text())['series']['Vāyu']], 'Vāyu drift')
    with (D/'event_facts.tsv').open() as f:
        facts = {r['fact_id']:r for r in csv.DictReader(f,delimiter='\t')}
    with (D/'character_aliases.tsv').open() as f:
        aliases = {r['candidate_id'] for r in csv.DictReader(f,delimiter='\t')}
    for s in d['sources']:
        require(facts[s['id']]['original_sanskrit_key'] == s['sa'] and set(s['who'].split(';'))<=aliases,s['id'])
    ids = set(d['earlier'])|{s['id'] for s in d['sources']}
    require({k for g in d['groups'] for row in g for k in row[-1].split()} <= ids <= facts.keys(),'Proof references')
    require(d['reverse'][:3] == d['b'][:3] and len(d['reverse'])==17,'Partial enumeration drift')
    require(d['upper'][10]=='Bhaviṣya' and d['b'][9]=='Bhaviṣya','Two levels')
    log('source','INFO','units',dict(added=len(d['sources']),visible=17,declared=18,upper=11,day=3))
    require(18*2000 == 36000 and (18003-1)%18+1 == 3,'Local arithmetic')
    def positions(n,r=0):
        return (1+(n-1+r)%18,1+(n-1)%30)
    g = math.gcd(18,30)
    span = math.lcm(18,30)
    require((g,span)==(6,90),'Period')
    totals = [[],[]]
    for r in range(g):
        grid = [positions(n,r) for n in range(1,span+1)]
        require(len(set(grid))==span,'Duplicate pair')
        require(set(grid)=={(b,m) for b in range(1,19) for m in range(1,31) if (b-m)%g==r},'Unexpected pair')
        trials = {}
        for i,kind in enumerate(['labels','subjects']):
            matches = []
            for title,b,m,refs in d['groups'][i+2]:
                days=[n for n,p in enumerate(grid,1) if p==(b,m)]
                require(len(days)==int((b-m)%g==r),'Phase mismatch')
                if days:
                    matches.append([title,days[0]])
            totals[i].append(len(matches))
            trials[kind] = matches
        log('month','INFO','phase',dict(r=r,**trials))
    require(totals==[[1,2,0,0,1,0],[0,2,2,1,0,0]],'Shift results')
    log('month','INFO','expected_rejection','No phase aligns all four related labels or all five title associations.')
    require(positions(33)==(15,3) and positions(18003)==(3,3),'Common-origin tests')
    require(positions(18003,0)[0]==3 and positions(1,2)[0]==3,'First day with shifted origin')
    L = math.lcm(span,33)
    require(L==990 and 36000%L==360,'Hypothetical third period')
    log('controls','INFO','conditional',dict(periods=[span,L],day33=positions(33),day18003=positions(18003),unproven_reset=True))
    log('charts','INFO','complete',dict(independent=7,external=1,changes=0))
if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        log('audit','ERROR',type(exc).__name__,str(exc))
        sys.exit(1)
