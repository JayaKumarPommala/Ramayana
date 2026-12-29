"""Reproduce §90 set checks. No orbital feasibility or dates are inferred."""
import json,sys,itertools,math
from pathlib import Path

def log(stage,level,event,detail):
 print(json.dumps(dict(stage=stage,level=level,event=event,detail=detail),ensure_ascii=False),flush=True)
try:
 d=json.loads(Path('data/verse-register/exaltation_charts_v190.json').read_text())
 table=d['parameters'][:]
 if '--invalid' in sys.argv:table.pop()
 if len(table)!=7 or len({x[0] for x in table})!=7:raise ValueError('Seven distinct grahas required')
 names=[x[0] for x in table]
 sets=list(itertools.combinations(names,5))
 with_sun=[x for x in sets if 'Sūrya' in x]
 assert len(sets)==math.comb(7,5)==21 and len(with_sun)==15
 assert any(set(x)==set(d['traditional_five']) for x in with_sun)
 assert len(d['cases'])==10 and sum(c['five'] for c in d['cases'])==4
 assert not any(c['five'] for c in d['cases'] if c['id'] in ['val_ce','an_sara','bhusundi','adbhuta','yoga','vedanta'])
 log('exaltation','INFO','combinations',{'total':len(sets),'sun_required':len(with_sun),'traditional':d['traditional_five'],'scope':'set membership only'})
 log('charts','INFO','independent',{'records':len(d['cases']),'unnamed_five':4,'observed_degrees':0,'observed_node_positions':0})
except Exception as e:
 log('audit','ERROR',type(e).__name__,str(e));sys.exit(1)
