"""Earth-centred ray integration; exact angular envelopes and synthetic joint witnesses.
No physical frame calibration, epochs, rates, or invented observational coordinates.
"""
import csv,json,math,hashlib,sys,traceback
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parent
fixture='--failure-fixture' in sys.argv
L=Path(sys.argv[sys.argv.index('--failure-fixture')+1]) if fixture else P/'all_layers_inverse.log.jsonl'
L.write_text('');checks=[]
def log(stage,event,level='INFO',**detail):
 with L.open('a') as f:f.write(json.dumps(dict(stage=stage,event=event,level=level,detail=detail),ensure_ascii=False)+'\n')
def check(ok,msg):
 if not ok:raise AssertionError(msg)
 checks.append(msg);log('TEST','PASS',name=msg)
def load(n):return json.loads((P/n).read_text())
def hashfile(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
def merge(x):
 result=[]
 for l,h in sorted(x):
  if h<=l:continue
  if result and l<=result[-1][1]:result[-1]=(result[-1][0],max(h,result[-1][1]))
  else:result.append((l,h))
 return result
def wrap_arc(l,h):
 return [(max(F(0),l-360*k),min(F(360),h-360*k)) for k in range(-3,4) if max(F(0),l-360*k)<min(F(360),h-360*k)]
def enc(rows):return [[str(l),str(h)] for l,h in merge(rows)]
def pairdiff(a,b):
 return enc([z for l,h in a for x,y in b for z in wrap_arc(F(l)-F(y),F(h)-F(x))])
def star_band(body,moon):
 return enc([z for l,h in body for x,y in moon for z in wrap_arc(F(l)-F(y)+80,F(h)-F(x)+F(280,3))])
def inside(x,rs):return any(F(l)<F(x)<F(h) for l,h in rs)
def ear(a,b):return abs((a-b+180)%360-180)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(v):
 n=math.sqrt(dot(v,v));return tuple(x/n for x in v)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def ray(l,b=0):
 l,b=map(math.radians,(l,b));return (math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b))
def deg(x):return math.degrees(x)
def asin(x):return deg(math.asin(max(-1,min(1,x))))
def lon(v):return deg(math.atan2(v[1],v[0]))%360
def at(v,x,y):return deg(math.atan2(dot(v,y),dot(v,x)))%360
NAMES=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']
DIGN=dict(zip(NAMES,[0,30,270,150,90,330,180]))
def exalt(b,l):return DIGN[b]<=l<DIGN[b]+30
def sample_branch(c,b):
 # Find an interior integer witness for exact membership and inner elongations. Not orbital dynamics or historical ephemeris.
 isdark='dark' in c['id']; phases=range(277,288) if isdark else range(97,108)
 p=b['domains'];mem=set(b['members'])
 for s in [7]+list(range(1,360)):
  if not inside(s,p['Sun']):continue
  for phase in [101]+list(phases) if not isdark else list(phases):
   m=(s+phase)%360
   if not inside(m,p['Moon']) or m==105 or m==285:continue
   if (exalt('Sun',s)!=('Sun'in mem)) or (exalt('Moon',m)!=('Moon'in mem)):continue
   pl={'Sun':s,'Moon':m,'Jupiter':105}
   for name in ['Mercury','Venus','Mars','Saturn']:
    vals=[j for j in range(360) if inside(j,p[name]) and exalt(name,j)==(name in mem) and (name not in ('Mercury','Venus') or ear(j,s)<90)]
    if not vals:break
    pl[name]=vals[len(vals)//2]
   if len(pl)==7 and exalt('Jupiter',105)==('Jupiter'in mem):return pl,phase
 raise AssertionError('No diagnostic grid witness '+c['id']+str(b['members']))
def geometry(c,branch):
 pl,phase=sample_branch(c,branch);m=pl['Moon'];s=pl['Sun'];d=(m-87)%360;L0=105
 # Lagna/co-rising stronger comparator used only when passage contains lagna/suggested lagna; for Manohara12 use local noon only.
 noon=c['id']=='manohara12_bright_free_offset'
 lat={x:0. for x in pl}
 if noon:
  lat['Moon']=3.;n=ray(s);poles=[ray(25,65),ray(25,45)]
 else:
  n=unit(add(mul(ray(L0+90),.1),(0.,0.,1.)))
  lat['Moon']=deg(math.atan(-.1*math.sin(math.radians(m-L0))))
  # This extra co-rise condition is a test fixture, not an asserted source constraint in Adhyātma or Manohara9.
  vL=ray(L0);vM=ray(m,lat['Moon']);east0=unit(add(vL,vM));p0=cross(n,east0)
  poles=[unit(add(mul(n,k),p0)) for k in (1.,3.)]
 v={b:ray(l,lat[b]) for b,l in pl.items()}
 i=12.;t=math.tan(math.radians(lat['Moon']))/math.tan(math.radians(i));u=asin(t)
 omegas=[(m-u)%360,(m-180+u)%360]
 axes=[]
 for o in omegas:
  k=(o+180)%360
  beta=deg(math.atan(math.tan(math.radians(i))*math.sin(math.radians(m-o))))
  assert abs(beta-lat['Moon'])<1e-10 and abs(ear(o,k)-180)<1e-10
  axes.append(dict(ascending=o,descending=k,lunar_latitude=beta))
 output=[]
 for P0 in poles:
  east=unit(cross(P0,n));north=cross(n,east);x=unit(cross((0,0,1),P0));y=cross(P0,x)
  eps=asin(math.sqrt(P0[0]**2+P0[1]**2));phi=asin(dot(n,P0));rows=[]
  assert P0[2]>0
  for b in NAMES:
   r=v[b];star=ray((pl[b]-d)%360,lat[b]);rot=ray(pl[b],lat[b])
   assert abs(dot(r,rot)-1)<1e-12
   eq=(dot(r,x),dot(r,y),dot(r,P0));hor=(dot(r,east),dot(r,north),dot(r,n))
   assert abs(dot(eq,eq)-1)<1e-12 and abs(dot(hor,hor)-1)<1e-12
   rows.append(dict(body=b,sign_lon=pl[b],stellar_lon=(pl[b]-d)%360,beta=lat[b],ra=at(r,x,y),dec=asin(dot(r,P0)),alt=asin(dot(r,n)),az=at(r,north,east),rising_derivative=dot(cross(P0,n),r),stellar_ray=star,sign_ray=r))
  for a in rows:
   for b2 in rows:
    assert abs(dot(a['stellar_ray'],b2['stellar_ray'])-dot(a['sign_ray'],b2['sign_ray']))<1e-12
  if noon: assert abs(dot(v['Sun'],n)-1)<1e-12
  else:
   for name in ('Moon','Jupiter'):
    assert abs(dot(v[name],n))<1e-12 and dot(cross(P0,n),v[name])>0
   assert abs(dot(ray(L0),n))<1e-12 and dot(cross(P0,n),ray(L0))>0
  node_rows=[]
  for a in axes:
   pair=[]
   for kind in ('ascending','descending'):
    l=a[kind];r=ray(l)
    pair.append(dict(kind=kind,sign_lon=l,stellar_lon=(l-d)%360,beta=0,ra=at(r,x,y),dec=asin(dot(r,P0)),alt=asin(dot(r,n)),az=at(r,north,east)))
   assert abs(ear(pair[0]['stellar_lon'],pair[1]['stellar_lon'])-180)<1e-9
   assert abs(pair[0]['alt']+pair[1]['alt'])<1e-9 and abs(pair[0]['dec']+pair[1]['dec'])<1e-9
   node_rows.append(pair)
  output.append(dict(epsilon=eps,site_latitude=phi,pole=P0,zenith=n,earth_phase=at(n,x,y),rows=rows,node_rows=node_rows))
 check(phase==(m-s)%360 and (m-d)%360==87 and all(ear(pl[x],s)<90 for x in ('Mercury','Venus')),c['id']+' joint ray fixture '+','.join(branch['members']))
 check(abs(output[0]['epsilon']-output[1]['epsilon'])>1e-4 and abs((omegas[0]-omegas[1]+90)%180-90)>1e-5,c['id']+' two distinct tilts and node axes '+','.join(branch['members']))
 return dict(phase=phase,offset=d,lagna=None if noon else L0,noon=noon,node_test_inclination=i,axes=axes,frames=output,caveat='Synthetic sign-domain witness only. Free location, orientation, latitude and sample inclination; not a historical sky or dynamical solution.')
def main():
 inp=['event_facts.tsv','individual_birth_register.tsv','graha_frame_inverse_results.json','node_inverse_results.json'];hs={n:hashfile(n) for n in inp};log('RUN','START',inputs=hs)
 prior=load('graha_frame_inverse_results.json');node=load('node_inverse_results.json');cases=[]
 for c in prior['cases']:
  dark='dark' in c['id'];phase=(F(276),F(288)) if dark else (F(96),F(108))
  sunstar=enc(wrap_arc(F(80)-phase[1],F(280,3)-phase[0]))
  branches=[]
  for b in c['exclusive']:
   p=b['domains'];d=pairdiff(p['Moon'],[['80','280/3']])
   star={x:star_band(p[x],p['Moon']) for x in NAMES}
   star['Sun']=sunstar;star['Moon']=[['80','280/3']]
   zero_moon_karka=any(max(F(l),F(90))<min(F(h),F(120)) for l,h in p['Moon'])
   branches.append(dict(members=b['members'],sign_domains=p,stellar_envelopes=star,offset_mod360=d,extra_zero_lat_moon_karka=zero_moon_karka,fixture=geometry(c,b)))
  cases.append(dict(id=c['id'],title=c['title'],refs=c['refs'],branches=branches,sun_stellar=sunstar if branches else [],actual_coordinates=None))
  log('PROJECTION','PROJECTED' if branches else 'EXPECTED_REJECTION',case=c['id'],branches=len(branches))
 check(sum(len(c['branches']) for c in cases)==11,'Eleven surviving prior membership branches independently integrated')
 check(cases[0]['sun_stellar']==[['332','1072/3']], 'Bright Punarvasu solar stellar arc')
 dark=next(c for c in cases if c['id']=='received_dark_free_offset')
 check(dark['sun_stellar']==[['152','532/3']], 'Dark Punarvasu solar stellar arc')
 bright=next(c for c in cases if c['id']=='received_bright_free_offset')
 check(sum(b['extra_zero_lat_moon_karka'] for b in bright['branches'])==1 and sum(b['extra_zero_lat_moon_karka'] for b in dark['branches'])==0,'Extra zero-latitude Moon rising Karka removes dark comparator and two bright branches')
 # All 11 sample membership branches have two node axes and two Earth tilts, even with strong extra horizon tests where possible.
 refs=['R03','G35','G36','G55','G56','G57','A01','A15','A16','A17','G61','G22','G23','G24','G49','G50','G51','G05','G06','NR03','NR04','NR06']
 facts={r['fact_id']:r for r in csv.DictReader((P/'event_facts.tsv').open(),delimiter='\t')}
 check(all(x in facts for x in refs),'Sanskrit refs resolve')
 check(hs=={n:hashfile(n) for n in inp},'Input hashes unchanged')
 births=list(csv.DictReader((P/'individual_birth_register.tsv').open(),delimiter='\t'));check(len(births)==50,'All 50 natal rows retained')
 out=dict(cases=cases,events=dict(battle=prior['battle'],hanuman_phase=node['timing'],node_events=node['events']),unconstrained=['Vālmīki CE main birth','Ānanda Sāra birth','All historical obliquities, Earth site latitudes, distances, physical node labels and coordinates'],sources=[facts[x] for x in refs],checks=checks,errors=0,births=50,changed=0,baseline_hashes=hs,scope='All four layers integrated on a unit direction sphere: geocentric observable ray, graha sign frame, stellar frame, and hypothetical lunar node plane. Angular radii in drawings arbitrary, no physical distances. Stellar graha envelopes except Sun/Moon are conservative marginal ranges, not exact joint bounds.')
 (P/'all_layers_inverse_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 log('RUN','COMPLETE',checks=len(checks),branches=11,frames=22,node_axes=22,errors=0,expected_rejections=2)
 print(len(checks),'checks; 11 branches, 22 Earth frames and 22 node-axis alternatives')
if __name__=='__main__':
 try:
  if fixture:raise RuntimeError('Injected failure fixture only')
  main()
 except Exception:
  log('RUN','UNEXPECTED_ERROR','ERROR',traceback=traceback.format_exc());raise
