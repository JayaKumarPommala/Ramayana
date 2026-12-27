"""Original source-local event groups; frozen Lagadha diagnostic only."""
from fractions import Fraction as F
from pathlib import Path
import gzip,json,sys
P=Path(__file__).resolve().parent; ROOT=P.parents[1]
R=F(67,62); N=F(603,610); T=F(62,61)
SPECS=[
('ce-1','R_1.070.024','VAL_CE','wedding_election','rama_dasharathi;laksmana','Maghā today, Uttarā Phalgunī third ordinal day'),
('ce-1','R_1.071.011','VAL_CE','wedding','rama_dasharathi;laksmana;bharata;shatrughna;sita','Four couples same day'),
('ce-1','R_1.072.008','VAL_CE','wedding','rama_dasharathi;laksmana;bharata;shatrughna','Vijaya muhūrta'),
('ce-3','R_3.045.004','VAL_CE','residence','sita;rama_dasharathi','One year residence, not exact wedding elapsed time'),
('ce-3','R_3.045.005','VAL_CE','residence','sita;rama_dasharathi','After a year coronation proposal'),
('ce-2','R_2.003.004','VAL_CE','coronation','dasharatha;rama_dasharathi','Caitra preparation'),
('ce-2','R_2.004.021','VAL_CE','coronation_eve','dasharatha;rama_dasharathi','Moon Punarvasu, Puṣya tomorrow'),
('ce-2','R_2.013.003','VAL_CE','coronation_dawn','rama_dasharathi','Puṣya and risen Sun'),
('ce-2','R_2.041.002','VAL_CE','exile','rama_dasharathi;laksmana;sita','First exile night'),
('val_rec','1.71.24','VAL_REC','wedding_election','rama_dasharathi;laksmana','Maghā today, Uttarā Phalgunī third day'),
('val_rec','1.72.12','VAL_REC','wedding','rama_dasharathi;laksmana;bharata;shatrughna;sita','Four couples same day'),
('val-rec-3','3.47.4','VAL_REC','residence','sita;rama_dasharathi','Twelve years residence'),
('val-rec-3','3.47.5','VAL_REC','residence','sita;rama_dasharathi','Thirteenth year coronation'),
('val-rec-3','3.47.10','VAL_REC','age','sita;rama_dasharathi','Age twenty-five report; moment ambiguous'),
('val-rec-2','2.3.4','VAL_REC','coronation','dasharatha;rama_dasharathi','Caitra'),
('val-rec-2','2.4.21','VAL_REC','coronation_eve','dasharatha;rama_dasharathi','Punarvasu to Puṣya prediction'),
('val-rec-2','2.15.3','VAL_REC','coronation_dawn','rama_dasharathi','Risen Sun, Puṣya and Karka lagna; not exact sunrise measurement'),
('val-rec-2','2.46.2','VAL_REC','exile','rama_dasharathi;laksmana;sita','First exile night'),
('adh','1.6.45','ADH','wedding','rama_dasharathi;laksmana;bharata;shatrughna','Auspicious day, lagna, muhūrta unnamed'),
('adh','1.6.53','ADH','wedding','rama_dasharathi;sita','Pāṇigrahaṇa'),
('adh-2','2.3.34','ADH','coronation_dawn','dasharatha;kaikeyi','Night passed; dawn'),
('adh-2','2.5.45','ADH','exile','rama_dasharathi;sita;laksmana','Ratha departure, no lunar anchor'),
('an_sat','1.3.87@1:283','AN_SAT','wedding_election','rama_dasharathi;laksmana;bharata;shatrughna','Jyotirvid determines lagna and day'),
('an_sat','1.3.14@1:308','AN_SAT','wedding','rama_dasharathi;laksmana;bharata;shatrughna','Lagna muhūrta, unnamed'),
('an_sat','1.3.17@1:311','AN_SAT','wedding','rama_dasharathi;sita','Tārābala and candrabala benediction, no measured positions'),
('an_sat','1.3.19@1:313','AN_SAT','wedding','rama_dasharathi;sita;laksmana;bharata;shatrughna','Wedding rites for couples'),
('pr-1-20','4.2','AN_PR','post_marriage_visit','rama_dasharathi;sita;janaka','Āśvina autumn invitation, after marriage; not marriage month'),
('pr-1-20','4.15','AN_PR','post_marriage_visit','rama_dasharathi;sita;janaka','Dīpāvalī celebrations, married sons-in-law'),
('pr-1-20','5.54','AN_PR','marriage_interval','sita;rama_dasharathi','Eleventh year from lagna; six months clause difficult, no date'),
('an_sat','1.5.54@1:54','AN_SAT','marriage_interval','sita;rama_dasharathi','Independent OCR witness of eleventh-year wording'),
('pr-1-20','5.131','AN_PR','marriage_interval','sita;rama_dasharathi','Twelve years after marriage'),
('pr-1-20','5.133','AN_PR','marriage_interval','rama_dasharathi','Yuga scaling wording, not adopted'),
('pr-1-20','7.72','AN_PR','exile','rama_dasharathi;sita;laksmana','Māgha bright Pañcamī'),
('pr-1-20','7.73','AN_PR','exile','rama_dasharathi','Eighteenth year reached'),
('an_sat','1.6.72@1:71','AN_SAT','exile','rama_dasharathi;sita;laksmana','Māgha bright Pañcamī'),
('an_sat','1.6.73@1:72','AN_SAT','exile','rama_dasharathi','Eighteenth year reached')]
def serial(x):return [str(z) for z in x]
def overlap(a,b):
 l,h=max(a[0],b[0]),min(a[1],b[1]);return (l,h) if l<h else None
def full_interval(m,e,full):return (m[0]+R*(full-e[1]),m[1]+R*(full-e[0]))
def shifted_overlap(a,b):
 return [serial(o) for i in range(-2,3) if (o:=overlap(a,(b[0]+360*i,b[1]+360*i)))]
def main():
 if '--fail-test' in sys.argv:raise ValueError('intentional invalid fixture')
 src={x['id']:x for x in json.loads((ROOT/'docs/data/sources.json').read_text())};cache={}
 rows=[]
 for i,(s,ref,w,event,people,note) in enumerate(SPECS,1):
  if s not in cache:cache[s]={r[1]:r[2] for r in json.load(gzip.open(ROOT/'docs/data'/src[s]['file']))}
  rows.append(dict(id=f'ME{i:02}',source=s,ref=ref,witness=w,event=event,people=people,sanskrit=cache[s][ref].replace('\n',' / '),meaning=note))
 m=(F(280,3),F(320,3)); c=(F(520,3),F(560,3)); sv=(F(560,3),F(200)); f=(c[0],sv[1])
 groups=[]
 for name,q in [('Citra',c),('Svati',sv)]:
  e=(180-(q[1]-m[0])/R,180-(q[0]-m[1])/R)
  s=((1-1/R)*m[0]+q[0]/R-180,(1-1/R)*m[1]+q[1]/R-180)
  groups.append(dict(full_star=name,elongation=serial(e),sun_signed=serial(s),tithis=[i for i in range(1,16) if overlap(e,(12*(i-1),12*i))]))
 dark=[dict(reference=k,full=serial(full_interval(m,(F(180),F(360)),k)),overlap=shifted_overlap(full_interval(m,(F(180),F(360)),k),f)) for k in (180,540)]
 assert all(not x['overlap'] for x in dark)
 B=(F(80),F(280,3)); bb=overlap(full_interval(B,(F(96),F(108)),180),f);assert bb
 bd=[shifted_overlap(full_interval(B,(F(276),F(288)),k),f) for k in (180,540)];assert not any(bd)
 age=[]
 for k in (296,297,298,310):
  d=(360*R*k+180)%360-180; o=overlap((bb[0]+d,bb[1]+d),f)
  age.append(dict(lunations=k,shift=str(d),full_exit=serial(o) if o else None))
 assert [x['lunations'] for x in age if x['full_exit']]==[298,310]
 # additional conditional exact geometric sunrise Karka: d=sign longitude minus stellar longitude
 solar=(min(F(g['sun_signed'][0]) for g in groups),max(F(g['sun_signed'][1]) for g in groups))
 off=(90-solar[1],120-solar[0])
 old=json.loads((P/'all_layers_inverse_results.json').read_text());branches=[]
 for v in old['cases']:
  if v['id']!='received_bright_free_offset':continue
  for b in v['branches']:
   hits=[serial(h) for p in b['offset_mod360'] if (h:=overlap(off,tuple(F(x) for x in p)))]
   branches.append(dict(members=b['members'],prior=b['offset_mod360'],intersection=hits))
 assert sum(bool(x['intersection']) for x in branches)==1
 wedding=(F(440,3),F(160)); we=(180-(f[1]-wedding[0])/R,180-(f[0]-wedding[1])/R)
 marriage=[]
 for witness,counts in [('VAL_CE',[12,13]),('VAL_REC',[148,149,150])]:
  for k in counts:
   d=(360*R*k+180)%360-180;h=overlap((f[0]+d,f[1]+d),f)
   marriage.append(dict(witness=witness,lunations=k,shift=str(d),full_exit=serial(h) if h else None))
 out=dict(version='1.50',rows=rows,rate=str(R),caitra_pusya=groups,dark=dark,received_birth_full=serial(bb),birth_dark_full_overlap=bd,age_tests=age,exact_sunrise_offset=serial(off),prior_bright_branches=branches,marriage_if_caitra_phase=serial(we),marriage_tests=marriage,ananda_departure_phase=['48','60'],changed=0,errors=0)
 (P/'marriage_exile_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 return len(rows)
try:
 n=main()
except Exception as e:
 entry=dict(stage='run',level='ERROR',event='UNEXPECTED_EXCEPTION',detail=repr(e))
 if '--fail-test' in sys.argv:print(json.dumps(entry))
 else:(P/'marriage_exile_inverse.log.jsonl').write_text(json.dumps(entry)+'\n')
 raise
else:
 entries=[dict(stage='source',level='INFO',event='VERIFIED',detail=f'{n} indexed contexts'),dict(stage='inverse',level='INFO',event='PASS',detail='Exact fractional interval and branch assertions'),dict(stage='gate',level='INFO',event='EXPECTED_UNRESOLVED',detail='No actual tithi, longitude, age, offset or natal fields adopted'),dict(stage='run',level='INFO',event='COMPLETE',detail='Source local and conditional only')]
 (P/'marriage_exile_inverse.log.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in entries))
