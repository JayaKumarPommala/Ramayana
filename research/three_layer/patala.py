"""§75. Check curated passages as independent units, never a union of episodes."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REG = HERE.parents[1] / 'data/verse-register'
log = []


def record(stage, event, detail, level='info'):
    row = dict(stage=stage, level=level, event=event, detail=detail)
    log.append(row)
    print(json.dumps(row, ensure_ascii=False))


def run():
    chart = json.loads((REG / 'patala.json').read_text())
    facts = {r['fact_id']: r for r in csv.DictReader(
        (REG / 'event_facts.tsv').read_text().splitlines(), delimiter='\t')}
    ids = [k for _, refs in chart['groups'] for k in refs.split()]
    if len(ids) != len(set(ids)) or set(ids) != chart['links'].keys() or not facts.keys() >= set(ids):
        raise ValueError('Broken source references')
    if '--error-fixture' in sys.argv:
        facts['TR19']['original_sanskrit_key'] = 'हनूमन्तम्'
    readings = {'TR19': 'राघवो मकरध्वजम्', 'TR18': 'हिमपर्वतम्',
                'TR10': 'कमंडलौ', 'HX02': 'बहुमुद्रादर्शनं च सेतुबन्धस्ततः परम्',
                'HX23': 'रामेणैव', 'HX25': 'लक्ष्मणेन', 'HX26': 'सप्तमवैवस्वत',
                'HX29': 'hatvā bharatāgrajo', 'HX30': 'ब्रह्मास्त्रेण सौमित्रि',
                'HX33': 'स्वायम्भुवेऽन्तरे', 'HX34': 'प्रतिकल्पं भवेद्रामो'}
    for k, phrase in readings.items():
        if phrase not in facts[k]['original_sanskrit_key']:
            raise ValueError('Reading mismatch at '+k)
    record('input','verified',len(ids))
    matches = []
    for title, refs, marks, _ in chart['scenes']:
        if not set(refs.split()) <= set(ids) or len(marks) != 5 or set(marks)-{0,1}:
            raise ValueError('Malformed episode '+title)
        missing = [k for k,v in zip(chart['stages'], marks) if not v]
        if not missing:
            matches.append(title)
        record('episode','incomplete_as_expected' if missing else 'complete',dict(source=title,missing=missing))
    # Sanskrit actor extraction is deliberately restricted to the cited clauses.
    actors = []
    for row, k in zip(chart['battles'], ('HX23','HX30','HX25','HX29'),strict=True):
        if k not in row[-1].split():
            raise ValueError('Mismatched battle key')
        name = 'Rāma' if k in ('HX23','HX29') else 'Lakṣmaṇa'
        if row[3] != name:
            raise ValueError('Mismatched actor at '+k)
        actors.append(name)
    conflicts = [actors[a] != actors[a+1] for a in (0,2)]
    record('battle','teller_pair_disagreement',conflicts)
    groups = json.loads((HERE/'patala_screen.json').read_text())['sources']
    totals = {k:sum(v.get(k,0) for v in groups.values()) for k in ('inputs','ring','broad_joint','joint')}
    if totals['joint'] != len(chart['matches']):
        raise ValueError('Review the narrow matches again')
    record('screen','input_units',totals)
    return dict(complete_episodes=matches, source_count=len(ids), screen=totals,
                teller_conflicts=conflicts, ring_to_kalpa_mapping=None)


if __name__=='__main__':
    try:
        result = run()
    except Exception as exc:
        record('audit','failed',str(exc),'error')
        sys.exit(1)
    (HERE/'patala_results.json').write_text(json.dumps(result,indent=2)+'\n')
    (HERE/'patala_log.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in log))
