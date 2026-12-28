"""Counter-origin sensitivity for §73. No astronomical inputs."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REG = ROOT / 'data/verse-register'
LOG = []
def log(stage, level, event, detail):
    row = dict(stage=stage, level=level, event=event, detail=detail)
    LOG.append(row)
    print(json.dumps(row, ensure_ascii=False), flush=True)

def compare(origins, nums):
    if len(origins) != len(nums) or not origins or len(set(origins)) != 1 or None in origins:
        return None
    return [b-a for a,b in zip(nums,nums[1:])]

def run():
    facts = {r['fact_id']:r for r in csv.DictReader((REG/'event_facts.tsv').read_text().splitlines(), delimiter='\t')}
    chart = json.loads((REG/'sarasvata.json').read_text())
    anchors = {'BH01':(22,'द्वाविंशतितमे युगे'), 'SP01':(26,'षड्विंशके त्रेतायुगे'), 'BH02':(30,'त्रिंशे त्रेताभिधे युगे')}
    if '--error-fixture' in sys.argv:
        facts['SP01']['original_sanskrit_key'] = ''
    for row in chart['promises']:
        key = row[-1]
        n, phrase = anchors[key]
        f = facts[key]
        if f['witness']!='BHUSUNDI' or str(n)!=row[0] or phrase not in f['original_sanskrit_key'] or 'सारस्वत' not in f['original_sanskrit_key']:
            raise ValueError('Missing or mismatched Sanskrit anchor '+key)
    nums = [int(r[0]) for r in chart['promises']]
    if nums != [22,26,30]:
        raise ValueError('Unexpected promise list')
    log('input','info','checked',nums)
    for origins in ([None]*3, ['a','b','a']):
        if compare(origins,nums) is not None:
            raise ValueError('Unlicensed common origin')
        log('scope','info','rejected_as_expected',origins)
    slots = list(range(1,15))
    if not all(1<=n<=71 for n in nums):
        raise ValueError('Test only covers first 71 full cycles')
    delta = compare(['same']*3,nums)
    out = dict(numbers=nums, common_origin_attested=False, calendar_gaps=None,
               common_origin_differences=delta, span=sum(delta),
               scale_ref='SP25', kalpa_start_slots=[1], reset_slots=slots,
               selected_manu=None, selected_mahayuga=None, distinct_birth_count=None)
    log('models','info','conditional',out)
    folder=Path(__file__).parent
    (folder/'sarasvata_results.json').write_text(json.dumps(out,indent=2)+'\n')
    (folder/'sarasvata_log.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in LOG))

if __name__=='__main__':
    try:
        run()
    except Exception as exc:
        log('validation','error','failed',str(exc))
        raise
