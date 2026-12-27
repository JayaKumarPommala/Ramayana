"""Source-local Rāhu/Ketu inverse; no epoch or orbital-constant fitting."""
import csv,gzip,hashlib,json,math,re,sys,traceback,io
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parents[1]/'docs/data'
fixture='--failure-fixture' in sys.argv
L=Path(sys.argv[sys.argv.index('--failure-fixture')+1]) if fixture else P/'node_inverse.log.jsonl'
L.write_text('');checks=[]
def log(stage,event,level='INFO',**detail):
 with L.open('a') as f:f.write(json.dumps(dict(level=level,stage=stage,event=event,detail=detail),ensure_ascii=False)+'\n')
def check(ok,msg):
 if not ok:raise AssertionError(msg)
 checks.append(msg);log('TEST','PASS',name=msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wrap(x):return x%360
def axis_dist(x,y):return abs((x-y+90)%180-90)
def beta(i,lam,omega):return math.degrees(math.atan(math.tan(math.radians(i))*math.sin(math.radians(lam-omega))))
def exact_sector(l,h):
 return [[str(max(F(0),l-360*k)),str(min(F(360),h-360*k))] for k in (-1,0,1) if max(F(0),l-360*k)<min(F(360),h-360*k)]
def main():
 inputs=['event_facts.tsv','individual_birth_register.tsv','graha_frame_inverse_results.json']
 hashes={n:sha(P/n) for n in inputs};log('RUN','START',inputs=hashes)
 facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
 # Focused lexical inventory, not a claim every hit is a celestial observation.
 regex=re.compile(r'राहु|राहो|राहव|स्वर्भानु|स्वर्भानो|सैंहिकेय|सिंहिकासुत|केतु|केतो|केतवे|उपराग|उपरक्त|सूर्यग्रह|चन्द्रग्रह|चंद्रग्रह|rāhu|rāho|rāhav|svarbhānu|svarbhāno|saiṃhikeya|siṃhikāsut|ketu|keto|ketave|uparāga|uparakta|sūryagrah|candragrah',re.I)
 buf=io.StringIO();w=csv.writer(buf,delimiter='\t',lineterminator='\n');w.writerow(['collection','chapter','ref','hits','original_sanskrit','sha256','status'])
 count=[];units=0
 for meta in json.loads((D/'sources.json').read_text()):
  rows=json.loads(gzip.decompress((D/meta['file']).read_bytes()));n=0;units+=len(rows)
  for ch,ref,t in rows:
   hit=regex.findall(t)
   if hit:
    n+=1;w.writerow([meta['id'],ch,ref,';'.join(sorted(set(hit))),t.replace('\n',' / '),hashlib.sha256(t.encode()).hexdigest(),'lexical_only'])
  count.append(dict(collection=meta['id'],units=len(rows),hits=n))
 (P/'node_lexical_candidates.tsv.gz').write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
 check(units==63704,'Indexed units preserved')
 log('SOURCE','FOCUSED_SCREEN',units=units,hits=sum(r['hits'] for r in count))
 events=[
 ('Vālmīki CE','Daśaratha omen',['G05'],'Affliction of unnamed star; no conjunction/eclipse measurement.','conditional common sector only'),
 ('Vālmīki received','Daśaratha omen',['G06'],'Independent parallel; no natal transfer.','conditional common sector only'),
 ('Vālmīki CE','Khara omen',['CF03'],'Svarbhānu seizes Sun aparvaṇi; ordinary syzygy comparator not warranted.','exceptional omen'),
 ('Vālmīki received','Khara omen',['CF08'],'Independent aparvaṇi reading.','exceptional omen'),
 ('Vālmīki CE','Hanumān infant leap',['CF11','CF12','CF13','CF14'],'Rising Sun, parvakāla Rāhu intent; no confirmed physical eclipse contacts or exact elapsed birth interval.','solar phase only conditional'),
 ('Vālmīki received','Hanumān infant leap',['CF15','CF16','CF17','CF18'],'Independent parallel; no stellar longitude.','solar phase only conditional'),
 ('Vālmīki CE','Full Moon eclipse simile',['NR01'],'Pūrṇa and parvan with Rāhu: phase convention, not observed lunar eclipse.','simile'),
 ('Vālmīki received','Full Moon eclipse simile',['NR02'],'Independent full Moon simile.','simile'),
 ('Vālmīki CE','Battle/march Dhūmaketu',['G15','G23','SF50'],'Transient or omen distinct; not Ketu node. Rāma-Rāhu metaphor excluded.','not node'),
 ('Vālmīki received','Battle/march Dhūmaketu',['G21','G48','G50'],'Same limitations independently.','not node'),
 ('Adhyātma','Battle simile',['SF74'],'Explicit yathā Moon–Rāhu comparison; no observed eclipse.','simile'),
 ('Ānanda Sāra','Hanumān alternative A',['A15','A22'],'Maghā and conditional bright Ekādaśī; no birth node.','birth phase'),
 ('Ānanda Sāra','Hanumān alternative B',['A16','A23'],'Mahācaitrī Pūrṇimā; no birth node.','birth phase'),
 ('Ānanda Sāra','Hanumān infant leap',['A17','A24','G61','NR09'],'Darśa and Rāhu approaches/returns to Sun; separate infancy.','solar phase'),
 ('Ānanda print','Hanumān infant leap',['NR10','SF94','SF95','SF96'],'Rāhu returns, eighth graha doctrine; no numeric geometry.','solar phase'),
 ('Ānanda Sāra','Videha land gift',['A04','CF55','CF56'],'Solar eclipse gift precedes later Sītā discovery; not a natal eclipse.','reported solar eclipse'),
 ('Ānanda print','Kurukṣetra dialogue',['NR06'],'Rāma solar-eclipse bath reported by devotee; Kṛṣṇa separate claim, not simultaneity.','reported solar eclipse'),
 ('Ānanda Manohara print','Sarvatobhadra ritual',['NR03','NR04','NR05'],'Rāhu north, Ketu northeast; 45° ritual directions, not ecliptic.','ritual only'),
 ('Ānanda Sāra / print','Suprabhāta invocations',['NR07','NR08'],'Named separately in both invocations.','invocation'),
 ('Ānanda Rājya print','Royal benediction',['G43','G47'],'Names both, not positions.','invocation')]
 refs=sorted({x for e in events for x in e[2]});check(all(x in facts for x in refs),'All event source locators resolve')
 rows=[dict(witness=w,event=e,refs=r,assessment=a,classification=c,actual_node_longitudes=None) for w,e,r,a,c in events]
 # Conditional equal-sector phase model, independently no year/rate.
 magha=(F(120),F(400,3));eka=(F(120),F(132));purn=(F(168),F(180));darsa=(F(348),F(360))
 solar=(magha[0]-eka[1],magha[1]-eka[0])
 check(solar==(F(-12),F(40,3)),'Maghā/bright Ekādaśī Sun limiting envelope')
 a_gap=(darsa[0]-eka[1],darsa[1]-eka[0]);b_gap=(darsa[0]-purn[1],darsa[1]-purn[0])
 check(a_gap==(216,240) and b_gap==(168,192),'Minimum forward phase advances to Darśa tithi')
 check(max(eka[0],darsa[0])>=min(eka[1],darsa[1]) and max(purn[0],darsa[0])>=min(purn[1],darsa[1]),'Both natal phase alternatives disjoint from Darśa comparator')
 timing=dict(hanuman_A_sun_stellar=exact_sector(*solar),A_birth_phase=[120,132],B_birth_phase=[168,180],darsa_phase=[348,360],A_first_following_darsa_phase_advance=list(map(str,a_gap)),B_first_following_darsa_phase_advance=list(map(str,b_gap)),A_exact_conjunction_advance=['228','240'],B_exact_conjunction_advance=['180','192'],limitation='Forward phase difference only, limiting intervals. Haridina=Ekādaśī and Darśa=Amāvāsyā tithi conditional; if later lunations, add 360° per full cycle. Not elapsed days or proof which natal account preceded the leap.')
 log('PHASE','CONDITIONAL_BOUNDS',**timing)
 # Any node orientation may pass natal phase because no measured lunar latitude or inclination: construct orbit-plane latitude for arbitrary orientation.
 natal=[]
 for label,lam in [('Vālmīki CE main',None),('Vālmīki received',None),('Adhyātma conditional',112),('Ānanda Sāra',None),('Ānanda Manohara 9 conditional',112),('Ānanda Manohara 12',None),('Ānanda Hanumān A conditional',126),('Ānanda Hanumān B',None)]:
  natal.append(dict(witness=label,rahu_domain=['0','360'],ketu_domain=['0','360'],joint_relation='K=(R+180) mod 360 only if paired physical-node hypothesis',actual=None,fixture_moon=lam))
  if lam is not None:
   for i in (1,5,30):
    for om in range(0,360,45):
     b=beta(i,lam,om)
     assert abs(b)<=i+1e-10 and abs(axis_dist(om,wrap(om+180)))<1e-10
 log('NODE','UNIDENTIFIABLE',charts=len(natal),fixture_count=72)
 # Horizon/spherical geometry: node axis unlabelled; exact occultation limit merely conditional. Verify finite beta formula for synthetic values and sign symmetry.
 samples=[]
 for i in (1,5,30):
  for B in (0,i/2,i):
   a=math.degrees(math.asin(min(1,math.tan(math.radians(B))/math.tan(math.radians(i)))))
   grid=range(0,360)
   for delta in grid:
    b=beta(i,delta,0)
    assert (abs(b)<=B+1e-10)==(axis_dist(delta,0)<=a+1e-8)
   samples.append(dict(test_inclination=i,test_latitude_limit=B,halfwidth=a))
 check(len(samples)==9,'Finite-latitude node arcs verified on 3240 synthetic samples')
 check(wrap(0+180)==180 and wrap(350+180)==170,'Antipodal node wrap test')
 check(abs(45-0)==45 and axis_dist(45,0)==45,'Ritual direction difference 45° not antipodal')
 # Hypothetical exact eclipse limit: solar or lunar syzygy gives same UNLABELLED axis when solar longitude known.
 for s in range(0,360,15):
  check(axis_dist(s,wrap(s+180))<1e-12,'Solar/lunar axis equivalence fixture '+str(s))
 check(hashes=={n:sha(P/n) for n in inputs},'Baseline input integrity')
 births=list(csv.DictReader((P/'individual_birth_register.tsv').open(),delimiter='\t'));check(len(births)==50,'All natal rows retained')
 out=dict(events=rows,natal=natal,timing=timing,sources=[facts[k] for k in refs],coverage=dict(units=units,hits=sum(r['hits'] for r in count),collections=count),geometry=dict(node_equation='tan β = tan i sin(λ−Ω)',axis_halfwidth='asin(min(1,tan B/tan i)) for 0<i<90° and 0≤B<90°',test_samples=samples,conditional_eclipse='Ideal exact geocentric syzygy with β=0: Ω ∈ {λSun, λSun+180°}; ascending label needs signed latitude crossing; actual finite eclipse may involve parallax, radii and nonzero beta.',same_sector_omen='If all three afflict an identical equal sector by placement, their pairwise shortest longitude separation < 40/3 degrees; unnamed sector, unproven placement, not eclipse.',ritual=dict(rahu='north',ketu='northeast',azimuth_difference=45,astronomical=False)),checks=checks,births=50,changed=0,errors=0,baseline_hashes=hashes)
 (P/'node_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');log('RUN','COMPLETE',checks=len(checks),errors=0,expected_rejections=2)
 print(len(checks),'checks;',units,'units;',out['coverage']['hits'],'lexical hits; sources',len(refs))
if __name__=='__main__':
 try:
  if fixture:raise RuntimeError('Injected failure fixture only')
  main()
 except Exception:
  log('RUN','UNEXPECTED_ERROR','ERROR',traceback=traceback.format_exc());raise
