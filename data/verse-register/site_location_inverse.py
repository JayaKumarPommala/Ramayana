"""Source-local geographic constraints; no historical coordinates or constants."""
import csv,gzip,json,math,sys,logging
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; REG=Path(__file__).parent
# IDs, source, precise raw locators, witness, interpretation, characters
SPECS=[
('GL01','ce-1',['R_1.005.005','R_1.005.006','R_1.005.007','R_1.005.009','R_1.005.017'],'VAL_CE','Kosala on Sarayū; Ayodhyā 12 by 3 yojanas on level ground, Daśaratha residence; no axial bearing or coordinates.','dasharatha;manu'),
('GL02','ce-1',['R_1.017.006','R_1.017.008','R_1.017.009'],'VAL_CE','Births in royal narrative; city implied by residence, no astronomical horizon.','rama;bharata;laksmana;satrughna;kausalya;kaikeyi;sumitra'),
('GL03','ce-1',['R_1.023.007','R_1.023.008'],'VAL_CE','Textual Kailāsa–Mānasa–Sarayū–Ayodhyā river connection, no measured coordinates.','rama;visvamitra'),
('GL04','ce-2',['R_2.043.007','R_2.043.008','R_2.043.009','R_2.043.010','R_2.044.001','R_2.044.002'],'VAL_CE','Kosala→Vedaśruti→direction inhabited by Agastya→Gomatī→Syandikā→Śṛṅgaverapura/Gaṅgā; direction not observed star altitude.','rama;sita;laksmana;sumantra'),
('GL05','ce-2',['R_2.086.035'],'VAL_CE','Bharata army travels south; qualitative route bearing, not natal latitude.','bharata'),
('GL06','val_rec',['1.5.5','1.5.6','1.5.7','1.5.9','1.5.17'],'VAL_REC','Received independently states same 12:3 yojana geometry, Sarayū and city.','dasharatha;manu'),
('GL07','val_rec',['1.18.8','1.18.9','1.18.10'],'VAL_REC','Birth horizon language; coordinates still absent, exact geometric co-rise only comparator.','rama;kausalya'),
('GL08','val_rec',['1.24.8','1.24.9'],'VAL_REC','Kailāsa–Mānasa–Sarayū flows by Ayodhyā; no observed angle.','rama;visvamitra'),
('GL09','val-rec-2',['2.49.10','2.49.11','2.49.12','2.50.1','2.50.12'],'VAL_REC','Vedaśruti→Agastya direction→Gomatī→Syandikā→Gaṅgā, no precise bearings or duration.','rama;sita;laksmana;sumantra'),
('GL10','val-rec-2',['2.92.37'],'VAL_REC','Bharata army southward; no latitude.','bharata'),
('GL11','adh',['1.3.1','1.3.13','1.3.14','1.3.15'],'ADH','Ayodhyā ruler and royal residence, then birth; no geographic latitude or natal solar altitude.','dasharatha;rama;kausalya'),
('GL12','adh-2',['2.5.51','2.5.60','2.6.21'],'ADH','Tamasā→Gaṅgā near Śṛṅgavera→Guha crossing; no transfer of Vālmīki dimensions.','rama;sita;laksmana;guha'),
('GL13','an_sat',['1.1.30@1:29','1.1.32@1:31','1.1.35@1:34'],'AN_SAT','Sarayū at Ayodhyā/Sāketa; Kosala situated near Ayodhyā in this account, not automatically identical political geography to Vālmīki.','dasharatha;kausalya'),
('GL14','pr-1-20',['1.30','1.32','2.4','7.72','7.73','7.75'],'AN_PR','Ayodhyā, Sarayū, neighboring Kosala, birth in lying-in chamber at midday, exile Tamasā then Śṛṅgavera; distinct clock retained.','dasharatha;rama;kausalya;sita;laksmana;guha'),
('GL15','pr-manohara',['121.3','121.4','121.5','121.23'],'AN_MAN_PR','Ayodhyā ruler; Rama born in palace at midday; Rāmatīrtha Sarayū separately identified. Noon is time, not measured zenith angle.','dasharatha;rama;kausalya'),
('GL16','pr-21-40',['22.35','22.36','22.39','22.40','22.41','22.58'],'AN_PR','Gaṅgā–Sarayū confluence, intended northern locality of Gaṅgā; yojana camp interval/extent wording, no camp count or total mileage.','rama;sita;laksmana;bharata;satrughna'),
('GL17','pr-21-40',['23.61','23.62','23.68','23.72','23.73'],'AN_PR','One month slow pilgrimage with one/two/three-day stops; Mudgala arrives from south of Bhāgīrathī; no speed or distance. 23.61 contains 23.60 in digital order.','rama;sita;mudgala'),
('GL18','pr-21-40',['23.79','23.80','23.84','23.86','23.87','23.88','23.90','23.91'],'AN_PR','Himalaya→Bindusaras→Mānasa→Ayodhyā→eastern ocean; Bhāgīrathī joins Sarayū. Narrative hydrology, not survey.','rama;manu;bhagiratha;mudgala'),
('GL19','pr-21-40',['23.95','23.96','23.97','23.98','23.100','23.104','24.2'],'AN_PR','Sarayū split into old and new channels; new Dadri/Mudgala confluence distinct from old confluence. No geodetic calibration.','rama;sita;laksmana;mudgala'),
('GL20','an-2',['2.3.35@1:33','2.3.39@1:37','2.4.96@1:96','2.4.104@1:104','2.5.2@1:2'],'AN_SAT_YATRA','Separate digital witness independently attests old/new Sarayū confluences.','rama;sita;laksmana;mudgala'),
('GL21','pr-21-40',['28.6','28.7'],'AN_PR','Pilgrimage Mānasa in Himādri; both Gaṅgā and Sarayū said to issue from it, no latitude.','rama;sita'),
]
def main():
 logs=[]
 def log(stage,event,detail,level='INFO'):
  logs.append(dict(stage=stage,level=level,event=event,detail=detail))
 try:
  if '--fail-test' in sys.argv: raise ValueError('deliberate malformed location fixture')
  data={}
  for _,src,*_ in SPECS:
   if src not in data:
    with gzip.open(ROOT/'docs/data'/f'{src}.json.gz','rt') as f:
     data[src]={r:t for _,r,t in json.load(f)}
  records=[]
  for id,src,refs,w,claim,people in SPECS:
   verses=[dict(ref=r,sanskrit=data[src][r]) for r in refs]
   records.append(dict(id=id,source=src,witness=w,refs=refs,verses=verses,claim=claim,characters=people))
  log('source','AUTHENTICATED_DIGITAL_ROOTS',{'groups':len(records),'unique_verse_refs':len({(r['source'],v['ref']) for r in records for v in r['verses']})})
  prev=json.loads((REG/'corise_latitude_inverse_results.json').read_text())
  case=next(r for r in prev['cases'] if r['k']==298 and r['t']=='1/4')
  c=case['sin_min']
  matrix=[]
  for B in [1,3,5,10]:
   bound=90-math.degrees(math.atan(math.tan(math.radians(B))/c))
   matrix.append(dict(B=B,total_min=bound,epsilon_min=[max(0,bound-p) for p in [0,20,25,30,35,45,60,80]]))
  # Illustrative latitude family: even if dimensions were assumed E-W/N-S,
  # longitude span depends on cos(phi); unknown radius cancels.
  aspect=[dict(phi=p,angular_span_ratio=4/math.cos(math.radians(p))) for p in [0,20,30,45,60,80]]
  assert all(math.isclose(x['angular_span_ratio']*math.cos(math.radians(x['phi'])),4) for x in aspect)
  assert all(all(e>=0 for e in r['epsilon_min']) for r in matrix)
  log('geometry','CHECKED',{'city_ratio':4,'site_fixtures':len(aspect),'conditional_cells':sum(len(r['epsilon_min']) for r in matrix)})
  out=dict(version='1.55',records=records,city_ratio=4,aspect=aspect,trial_site_latitudes=[0,20,25,30,35,45,60,80],conditional_received=matrix,actual_latitude=None,actual_longitude=None,actual_epsilon=None,formula='D_EW/D_NS≈cos(phi) Δlongitude/Δlatitude; |phi|+epsilon≥90−atan(tan B/c)',c=c)
  (REG/'site_location_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
  log('finish','COMPLETE',{'actual_site':None,'actual_obliquity':None})
 except Exception as e:
  log('failure','ERROR',str(e),'ERROR')
  if '--fail-test' in sys.argv: print(json.dumps(logs[-1]));sys.exit(1)
  (REG/'site_location_inverse.log.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in logs));raise
 (REG/'site_location_inverse.log.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in logs))
if __name__=='__main__':main()
