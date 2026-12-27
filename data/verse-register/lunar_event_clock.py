"""Source-local chronological Moon constraints; no epoch or adopted mean motion."""
from pathlib import Path
from fractions import Fraction as F
import csv,gzip,json,sys,html
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
OUT=P/'lunar_event_clock_results.json'
LOG=P/'lunar_event_clock.log.jsonl'
logs=[]
def log(stage,event,detail='',level='INFO'):
    logs.append(dict(stage=stage,level=level,event=event,detail=detail))
sources={x['id']:x for x in json.loads((ROOT/'docs/data/sources.json').read_text())}
cache={}
def root(s,r):
    if s not in cache:
        cache[s]={row[1]:row[2] for row in json.load(gzip.open(ROOT/'docs/data'/sources[s]['file']))}
    return cache[s][r].replace('\n',' / ')
# Each tuple: source, native locator, event, people, interpretation, grade.
spec=[
('ce-2','R_2.004.021','CE_coronation_eve','dasharatha;rama_dasharathi','Moon Punarvasu today; Puṣya tomorrow predicted','reported'),
('ce-2','R_2.013.003','CE_coronation_dawn','rama_dasharathi;vasistha','Narrator confirms Puṣya at sunrise; no separate measured Moon position','direct calendar'),
('ce-2','R_2.013.018','CE_coronation_dawn','dasharatha;rama_dasharathi','Night has passed; morning present','direct relative time'),
('ce-2','R_2.041.002','CE_exile_night1','rama_dasharathi;lakshmana;sita','First exile night at Tamasā','direct relative time'),
('ce-2','R_2.056.014','CE_exile_night5','kausalya;rama_dasharathi','Kausalyā says five nights counted','direct ordinal'),
('ce-2','R_2.057.003','CE_exile_night6','dasharatha;kausalya;rama_dasharathi','Sixth night, at midnight, king recalls earlier deed; not an observed Moon','direct ordinal'),
('val-rec-2','2.4.21','REC_coronation_eve','dasharatha;rama_dasharathi','Moon Punarvasu today; Puṣya tomorrow predicted','reported'),
('val-rec-2','2.15.3','REC_coronation_dawn','rama_dasharathi;vasistha','Puṣya and sunrise; received-only additional Cancer lagna and birth wording','direct calendar'),
('val-rec-2','2.15.23','REC_coronation_dawn','dasharatha;rama_dasharathi','Night gone, auspicious day present','direct relative time'),
('val-rec-2','2.46.2','REC_exile_night1','rama_dasharathi;lakshmana;sita','First exile night','direct relative time'),
('val-rec-2','2.62.18','REC_exile_night5','kausalya;rama_dasharathi','Five nights counted','direct ordinal'),
('val-rec-2','2.63.4','REC_exile_night6','dasharatha;kausalya;rama_dasharathi','Sixth night at midnight; not a measured lunar position','direct ordinal'),
('ce-5','R_5.015.001','CE_lanka_search','hanuman;sita','Moon goes across sky after arrival','direct qualitative'),
('ce-5','R_5.016.001','CE_lanka_search','hanuman;sita','Little night remained during search; ordering not angular measurement','direct relative time'),
('adh-2','2.2.9','ADH_coronation_eve','rama_dasharathi;vasistha','Preparations for tomorrow morning, no named star here','plan'),
('adh-2','2.3.34','ADH_coronation_dawn','dasharatha;kaikeyi','Night passed, singers at dawn','direct relative time'),
('adh-5','5.1.45','ADH_lanka_entry','hanuman','Night entry in Lankini speech; no phase','direct relative time'),
('adh-5','5.2.57','ADH_lanka_search','sita;hanuman','Sītā fears next dawn; prospective, not actual death or Moon observation','prediction'),
('adh-6','6.14.15','ADH_return','rama_dasharathi;lakshmana;bharadvaja','Completed 14th year, Pañcamī; no pakṣa or nakṣatra stated','direct tithi'),
('pr-1-20','7.72','AN_exile_departure','rama_dasharathi;lakshmana;sita','Māgha bright Pañcamī at Tamasā','direct tithi'),
('pr-1-20','16.61','AN_return','rama_dasharathi;sita;bharadvaja','Completed 14th year, Māgha bright Caturthī','direct tithi'),
('pr-1-20','16.68','AN_return_deadline','bharata;shatrughna','Bharata proposes sunset deadline, not lunar observation','prediction'),
('pr-manohara','118.95','AN_ritual_ashtami','rama_dasharathi;sita','Caitra bright Aṣṭamī with Punarvasu and Budha in ritual formula; Budha may denote Wednesday, not graha longitude','ritual'),
('pr-manohara','118.96','AN_manohara_9','rama_dasharathi;kausalya','Caitra Navamī Punarvasu; narrative natal statement continues next two verses','natal context'),
('pr-manohara','118.99','AN_ritual_navami','rama_dasharathi','Conditional annual festival, not historical consecutive transit','ritual')]
def run():
    if '--fail-test' in sys.argv: root('ce-2','INTENTIONALLY_MISSING')
    rows=[]
    for i,(s,r,e,people,meaning,grade) in enumerate(spec,1):
        rows.append(dict(id=f'LC{i:02}',source=s,ref=r,event=e,people=people,sanskrit=root(s,r),meaning=meaning,grade=grade))
    log('source','VERIFIED',f'{len(rows)} exact indexed Sanskrit locators')
    w=F(40,3); p=(6*w,7*w); u=(7*w,8*w)
    shift=(u[0]-p[1], u[1]-p[0])
    phase=lambda t:(F(12*(t-1)),F(12*t))
    a,b=phase(5),phase(4)
    change=(b[0]-a[1],b[1]-a[0])
    # Conditional sunrise Sun = ecliptic ascendant only if simultaneous exact geometric rise.
    rec_rel=(u[0]-120,u[1]-90)
    assert p==(80,F(280,3)) and u==(F(280,3),F(320,3))
    assert shift==(0,F(80,3)) and change==(-24,0)
    assert rec_rel==(F(-80,3),F(50,3))
    assert len({r['id'] for r in rows})==25 and all(r['sanskrit'] for r in rows)
    assert phase(5)==(48,60) and phase(20)==(228,240)
    assert phase(4)==(36,48)
    log('inverse','BOUNDS','Exact rational endpoints; strict differences; no mean rate selected')
    log('gate','EXPECTED_UNRESOLVED','Birth-to-event durations and lunar rate/frame unknown; all natal rows unchanged')
    result=dict(version='1.48',rows=rows,conditional_sector={'Punarvasu':[str(x) for x in p],'Pushya':[str(x) for x in u],'forward_no_full_turn_open':[str(x) for x in shift]},received_exact_sunrise_shared_zero={'signed_phase_open':[str(x) for x in rec_rel],'premises':['exact simultaneous geometric sunrise','Karka rising ecliptic intersection','equal stellar/sign zero','Puṣya interpreted as lunar sector']},ananda_phase={'departure':[48,60],'return':[36,48],'unwrapped_shift':'360k + (-24°, 0°)','modulo_open':[336,360]},adhyatma_return_phase=[[48,60],[228,240]],changed=0,errors=0,natal_unknown=True)
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    log('run','COMPLETE','25 roots; 4 independent witness timelines; 0 natal positions changed')
try:
    run()
except Exception as e:
    log('run','UNEXPECTED_EXCEPTION',repr(e),'ERROR')
    if '--fail-test' not in sys.argv: LOG.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in logs))
    else: print(json.dumps(logs[-1],ensure_ascii=False))
    raise
else:
    LOG.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in logs))
