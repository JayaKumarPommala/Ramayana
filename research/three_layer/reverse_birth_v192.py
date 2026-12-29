"""Source-local longitude constraints; no orbital propagation or epoch."""
from fractions import Fraction as F
from pathlib import Path
import json,sys

def log(stage,level,event,detail):print(json.dumps(dict(stage=stage,level=level,event=event,detail=detail),ensure_ascii=False),flush=True)
def hit(s,m,offset,force_cancer=False):
 star=(F(80)+offset,F(280,3)+offset)
 return F(0)<=s<F(30) and F(96)<=m-s<F(108) and star[0]<=m<star[1] and (not force_cancer or F(90)<=m<F(120))
try:
 if '--invalid' in sys.argv:raise ValueError('invalid interval fixture')
 # Fixed 30-degree signs, tithi 12 degrees and 27 equal lunar sectors.
 assert F(96)-F(280,3)==F(8,3)
 assert F(138)-F(80)==F(58)
 assert F(120)-F(80)==F(40)
 for off,s,m in [(F(3),F(1,5),F(963,10)),(F(15),F(5),F(105)),(F(25),F(12),F(110)),(F(57),F(59,2),F(686,5))]:
  assert hit(s,m,off)
 assert not hit(F(0),F(96),F(8,3))
 assert not hit(F(30),F(138),F(58))
 assert hit(F(5),F(105),F(15),True) and hit(F(12),F(110),F(25),True)
 # Construct two distinct logical counterexamples for unidentifiability.
 examples=[dict(offset=15,sun=5,moon=105,jupiter=95,mars=285,venus=345,saturn=195,mercury=10,rahu=45,ketu=225),dict(offset=25,sun=12,moon=110,jupiter=95,mars=285,venus=345,saturn=195,mercury=15,rahu=50,ketu=230)]
 for x in examples:
  assert hit(F(x['sun']),F(x['moon']),F(x['offset']),True)
  assert (x['ketu']-x['rahu'])%360==180
  assert not 150<=x['mercury']<180
 assert examples[0]['mercury']!=examples[1]['mercury'] and examples[0]['rahu']!=examples[1]['rahu']
 log('geometry','INFO','bounds',{'sun_aries':'[0,30)','bright_navami':'[96,108)','moon_from_both':'[96,138)','moon_cancer_extra':'[96,120)','sun_with_cancer':'[0,24)','offset':'(2°40′,58°)','offset_with_cancer':'(2°40′,40°)','shared_zero_survives':False})
 log('proof','INFO','multiple_logical_assignments',{'examples':examples,'scope':'Longitudes satisfy simplified algebra only, not an ephemeris, actual horizon or proof of simultaneous planetary orbits.'})
 rows=[
 {'id':'val_received','mode':'conditional bright branch','moon':'[96°,120°) only if Cancer placement is accepted','sun':'[0°,24°) with Moon in Cancer','mercury':'not Kanyā if exactly five among seven and the supplied five are the only five','nodes':'unknown; two alternative exaltation axes are not birth placements','offset':'(2°40′,40°) with Cancer Moon','phase':'bright follows only under the stated conditional assumptions','proof':'R03'},
 {'id':'val_ce','mode':'no natal constraint verified','moon':'unknown','sun':'unknown','mercury':'unknown','nodes':'unknown','offset':'unknown','phase':'unknown','proof':'C05'},
 {'id':'adh','mode':'explicit Meṣa Sun, bright Navamī','moon':'[96°,138°), therefore Karkaṭa or Siṃha, under conventional sign/tithi geometry','sun':'[0°,30°); [0°,24°) if Moon in Karkaṭa is added','mercury':'not Kanyā under exactly-five hypothesis','nodes':'unknown','offset':'(2°40′,58°); (2°40′,40°) if Moon Cancer is added','phase':'bright stated','proof':'D02;G35;G36'},
 {'id':'an_sara','mode':'no five-count or Punarvasu in source passage','moon':'unknown','sun':'madhage ravi, sign not specified','mercury':'unknown','nodes':'unknown','offset':'unknown','phase':'unknown','proof':'A01'},
 {'id':'an_m9','mode':'Meṣa stated, prākpakṣa read as bright conditionally','moon':'[96°,138°) under bright interpretation; Cancer placement is an additional hypothesis','sun':'[0°,30°); [0°,24°) if Moon Cancer is added','mercury':'not Kanyā under exactly-five hypothesis','nodes':'unknown','offset':'(2°40′,58°); (2°40′,40°) if Moon Cancer is added','phase':'bright reading conditional','proof':'M01'},
 {'id':'an_m12','mode':'bright Navamī, Meṣa Sun is part of conditional traditional five','moon':'[96°,138°) under traditional Sun hypothesis','sun':'[0°,30°); [0°,24°) if Moon Cancer is added','mercury':'not Kanyā under exactly-five hypothesis','nodes':'unknown','offset':'(2°40′,58°) if traditional Sun hypothesis holds','phase':'bright stated','proof':'M02'},
 {'id':'bhusundi','mode':'bright Navamī; no five-count or Sun sign','moon':'unknown without physical stellar zero','sun':'unknown without physical stellar zero','mercury':'unknown','nodes':'unknown','offset':'unknown','phase':'bright stated','proof':'BH04;BH05'},
 {'id':'adbhuta','mode':'insufficient natal constraints','moon':'unknown','sun':'unknown','mercury':'unknown','nodes':'unknown','offset':'unknown','phase':'unknown','proof':''},
 {'id':'yoga','mode':'insufficient natal constraints','moon':'unknown','sun':'unknown','mercury':'unknown','nodes':'unknown','offset':'unknown','phase':'unknown','proof':''},
 {'id':'vedanta','mode':'insufficient natal constraints','moon':'unknown','sun':'unknown','mercury':'unknown','nodes':'unknown','offset':'unknown','phase':'unknown','proof':''}]
 for r in rows:log('source','INFO','domain',r)
 data={'rows':rows,'examples':examples,'bounds':{'moon':[96,138],'moon_cancer':[96,120],'sun_cancer':[0,24],'offset_min':'2°40′','offset_max':'58°','offset_cancer_max':'40°'},'warning':'Conditional logical examples are not physical charts. Unknown historical stellar zero, no epoch, no changed constants, no inference across sources.'}
 Path('data/verse-register/reverse_birth_v192.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
except Exception as e:
 log('audit','ERROR',type(e).__name__,str(e));sys.exit(1)
