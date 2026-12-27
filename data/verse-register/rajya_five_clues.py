"""v1.33: source-local endpoint hypotheses and a native clock identifiability test."""
import json, math, gzip, re
from pathlib import Path
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
prev=json.loads((P/'native_geometry_results.json').read_text())['ring']
R=prev['centerline_candidate']; gap=prev['stated_interval']; speed=4404
assert R==15750000 and gap==15741000
hyp=[]
for name,m in [('Centre',0),('Base edge',8000),('Summit edge',16000)]:
 for label,k in [('Inner edge',-1000),('Centreline',0),('Outer edge',1000)]:
  g=R+k-m;hyp.append(dict(meru=name,ring=label,prediction=g,residual=g-gap))
assert sum(x['residual']==0 for x in hyp)==1
hits=[]
for s in json.loads((D/'sources.json').read_text()):
 if not s['id'].startswith(('an','pr')):continue
 for ch,ref,t in json.load(gzip.open(D/s['file'])):
  if re.search(r'nimeṣ|nimeś|निमेष|निमेश',t,re.I):hits.append([s['id'],str(ch),str(ref),t])
results=dict(scan='https://sarvakosh.com/api/scan/6a906dc575440fbf28c46648',source='https://indike.org/pramana/in.lit.ramayana.upajivya.ananda.86',R=R,gap=gap,width_assumed=2000,hypotheses=hyp,diameter=2*R,circumference=2*math.pi*R,quarter_arc=math.pi*R/2,quarter_nimesa=math.pi*R/(2*speed),circuit_nimesa=2*math.pi*R/speed,gap_radius_nimesa=2*math.pi*gap/speed,nimesa_hits=hits,clues=[
 ['Missing 67','Recovered in print; OCR merged it with 68. Distinct cities, not a timing rule.'],
 ['Boundary width','2,000 general boundary mountains; specific application to Mānasottara conditional.'],
 ['Interval endpoints','15,741,000 corroborated in print; one exact match among nine specified models, not explicit endpoints.'],
 ['Solar route and city timing','Cardinal cities only; no solar times or explicit ring orbit in 63–73.'],
 ['Native clock','No authenticated ghaṭikā–nimeṣa conversion or full-day period. Conditional circuit only.']])
(P/'rajya_five_clues_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print('Endpoint models:',len(hyp),'exact:',sum(x['residual']==0 for x in hyp),'nimeṣa candidate units:',len(hits))
