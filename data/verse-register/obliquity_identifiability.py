"""v1.26: original-root evidence to geometry; no epoch, ephemeris, star IDs or fitted constants."""
from pathlib import Path
import csv, gzip, json, hashlib, math
from fractions import Fraction as F
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
with (P/'outer_layer_four_clues.tsv').open(encoding='utf-8') as f:
    records={r['fact_id']:r for r in csv.DictReader(f,delimiter='\t')}
sources=json.loads((D/'sources.json').read_text())
corpus={s['id']:{r:t for _,r,t in json.load(gzip.open(D/s['file']))} for s in sources}
# Reauthenticate every reviewed row against the actual independent Sanskrit root snapshot.
for r in records.values():
    t=corpus[r['collection']][r['native_ref']]
    assert hashlib.sha256(t.encode()).hexdigest()==r['sha256'],r['fact_id']
    assert t.replace('\n',' / ')==r['original_sanskrit'],r['fact_id']
assert len(records)==99
def ids(*a):return [f'SF{x:02}' for x in a]
def group(w,label,pole,agastya,winter,contact,assessment,conditional=False):
    clues=[]
    for k,(refs,meaning) in zip(('pole','agastya','winter','contact'),(pole,agastya,winter,contact)):
        rs=[records[x] for x in refs]
        assert all(r['witness'] in w for r in rs), (label,k)
        clues.append(dict(clue=k,evidence=rs,assessment=meaning))
    return dict(witness=label,clues=clues,metric_inputs=0,
                obliquity='Unknown',conditional_tilt='Positive tilt if winter description encodes changing geometric solar declination' if conditional else 'No tilt restriction from these clues',
                assessment=assessment,birth_delta='None; prior natal fields retained',conditional=conditional)
ce=group(['VAL_CE'],'Vālmīki CE',(ids(1,2,3,4,5,10),'Southern lights and circumambulation, not measured P or E.'),(ids(21,22,23),'Human sage; no stellar altitude.'),(ids(34,35,36,37),'Southern Sun and longer winter nights; no duration, latitude, or exact solstice.'),(ids(48,51,53),'Relative named associations; not measured eclipse geometry.'),'Conditional seasonal sign only.',True)
rec=group(['VAL_REC'],'Vālmīki received',(ids(6,7,8,9,13),'Independent southern lights and circumambulation; no metric axis.'),(ids(25,26,27),'Human sage and southern region.'),(ids(41,42,43,44),'Independent southern Sun and longer winter nights; no numeric duration.'),(ids(54,57,59),'Separate received contact associations, no measured gap.'),'Conditional seasonal sign only.',True)
adh=group(['ADH'],'Adhyātma',(ids(67,68,69),'Human sage assembly.'),(ids(70,71,72,73),'Noon visit and hermitage, not stellar transit.'),(ids(75),'Śarad only; no coupled winter Puṣya.'),(ids(74),'Explicit yathā comparison.'),'No numeric or qualitative tilt inference from these four clues.')
sat=group(['AN_SAT','AN_VIV_SAT'],'Ānanda SAT (Sāra / Yātrā / Vivāha, separate events)',(ids(76,78),'Dhruvatva and genealogy.'),(ids(80),'Southern journey, not stellar rising.'),(ids(83,85,86),'Winter pastime and Puṣya election in distinct kāṇḍas; no common event.'),(ids(89,90,91,92,93),'Uparāga explanation, no angles/times.'),'No tilt restriction; do not link separate events.')
ocr=group(['AN_PR','AN_VIV_PR'],'Ānanda flattened print/OCR (separate passages)',(ids(77,79),'Dhruvatva and genealogy.'),(ids(81,82),'Journey and temple direction.'),(ids(84,87,88),'Winter pastime and Puṣya election are independent.'),(ids(94,95,96,97,98),'Eclipse etiology; no measured geometry.'),'Independent witness; no tilt restriction.')
def man(label,ref):
    return group([],label,([], 'No metric pole in this natal passage.'),([], 'No stellar Agastya datum in this natal passage.'),([], 'No coupled winter Puṣya datum in this natal passage.'),([], 'No timed occultation in this natal passage.'),ref+'; do not transfer Manohara 113.10 Vasu invocation or other Ānanda events to this birth.')
cases=[ce,rec,adh,sat,ocr,man('Ānanda Manohara 9','118.96–97'),man('Ānanda Manohara 12','121.4–5')]
# Strict root evidence never supplies a numerical angle. The earlier equal-sector
# comparison is reused only as an explicitly counterfactual phase test.
old=json.loads((P/'outer_layer_four_clues_results.json').read_text())
def interval_text(a):
    def fmt(v):
        d=int(v);m=int((v-d)*60);return f'{d}°{m:02}′'
    return '–'.join(map(fmt,a))
for case,sc in zip(cases[:2],old['scenarios']):
    assert sc['witness']==('VAL_CE' if case is ce else 'VAL_REC')
    phases=[]
    for key,title in [('exact_opposition','Exact opposition'),('purnima_interval','Full-moon tithi envelope')]:
        a,b=map(F,sc[key])
        # If at southern turning point, L = lambda - theta = 270 degrees.
        sol=(a-270,b-270)
        # If merely southern declination, theta belongs to circular union
        # (a,b+180) modulo 360 in degrees; limiting endpoints only.
        neg=[(a,F(360)),(F(0),b+180-360)]
        phases.append(dict(case=title,solar=[str(a),str(b)],solar_display=interval_text((a,b)),equinoctial_zero_if_solstice=list(map(str,sol)),zero_display=interval_text(sol),
           equinoctial_zero_if_south=[[str(x),str(y)] for x,y in neg],south_display=' / '.join(interval_text(x) for x in neg),obliquity='Undetermined'))
    case['phase_scenarios']=phases
# Analytic existence proof for any positive acute tilt:
# choose 0<u1<u2<pi/2, delta_i=-asin(sin(epsilon)*sin(u_i)).
# Choose 0<phi<pi/2-|delta_2|. Then H0 decreases and night increases.
# Test dimensionless sample fractions of a right angle (NOT estimates/constants).
checks=[]
for fr in (F(1,100),F(1,4),F(1,2),F(3,4),F(1),):
    eps=float(fr)*math.pi/2
    u1,u2=math.pi/12,math.pi/6
    d1,d2=[-math.asin(math.sin(eps)*math.sin(u)) for u in (u1,u2)]
    phi=(math.pi/2-abs(d2))/2
    h1,h2=[math.acos(-math.tan(phi)*math.tan(d)) for d in (d1,d2)]
    assert d2<d1<0 and 0<h2<h1<math.pi
    checks.append(dict(tilt_fraction_of_right_angle=str(fr),south=True,night_increases=True))
out=dict(version='1.26',scope='99 existing reviewed root records reauthenticated by snapshot hashes; no new observations or birth fields',cases=cases,
 metric_inputs=0,root_numeric_obliquity=None,proof_checks=checks,
 proof='For any 0<epsilon<=pi/2 select 0<u1<u2<pi/2 and delta_i=-asin(sin(epsilon)*sin(u_i)); choose 0<phi<pi/2-|delta_2|. H0=acos(-tan(phi)*tan(delta)) decreases, so night length increases. Thus no positive lower bound or upper bound below a right angle follows. At epsilon=0 declination is zero in this ideal model; literal seasonal variation excludes zero only conditionally.',
 manohara_shared_ritual=records['SF99'],
 caveat='The phase envelopes use only the already-tested equal-sector grid and unproved co-event hypothesis; an exact southern solstice is an additional hypothetical condition. Neither establishes obliquity, a physical equinox, a star identity, latitude, birth epoch, or graha coordinate.')
(P/'obliquity_identifiability_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(f'{len(records)} root hashes verified; {len(cases)} independent witness/passage charts; {len(checks)} constructive checks; 0 metric constraints; no natal rows changed.')
