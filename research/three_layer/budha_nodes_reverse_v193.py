"""Necessary longitude bounds and event-local counterexamples; no ephemeris or rates."""
from fractions import Fraction as F
from pathlib import Path
import json,sys

def emit(stage,level,event,detail):print(json.dumps(dict(stage=stage,level=level,event=event,detail=detail),ensure_ascii=False),flush=True)
def sep(a,b):return abs((a-b+180)%360-180)
def model(s,m,d,b,node):
 return (F(0)<=s<F(24) and F(96)<=m-s<F(108) and F(90)<=m<F(120)
  and F(80)+d<=m<F(280,3)+d and sep(b,s)<90 and not F(150)<=b<F(180)
  and ((node+180)%360-node)%360==180)
try:
 if '--invalid' in sys.argv:raise ValueError('invalid geometry fixture')
 sun=F(12);moon=F(110);off=F(25)
 samples=[('Makara',F(285)),('Kumbha',F(315)),('Mīna',F(345)),('Meṣa',F(15)),('Vṛṣabha',F(45)),('Mithuna',F(75)),('Karkaṭa',F(100))]
 for sign,b in samples:
  assert model(sun,moon,off,b,F(45))
  assert ['Meṣa','Vṛṣabha','Mithuna','Karkaṭa','Siṃha','Kanyā','Tulā','Vṛścika','Dhanu','Makara','Kumbha','Mīna'][int(b//30)]==sign
  later=F(70)
  assert F(40)+off<=later<F(160,3)+off
  delta=(later-b)%360
  assert (b+delta)%360==later
  emit('mercury','INFO','candidate',{'sign':sign,'birth_longitude_deg':int(b),'departure_orbit_model':'not tested','battle_rohini_example_deg':int(later),'net_displacement_mod_deg':int(delta)})
 assert model(sun,moon,off,F(15),F(45)) and model(sun,moon,off,F(15),F(75))
 assert not model(sun,moon,off,F(150),F(45))
 assert (F(40)+F(8,3),F(160,3)+F(40))==(F(128,3),F(280,3))
 emit('nodes','INFO','counterexamples',{'rahu_choices_deg':[45,75],'ketu_choices_deg':[225,255],'note':'Only algebraic source-local witnesses, not ephemeris-validated charts.'})
 emit('domains','INFO','necessary_bounds',{'sun_assumption':'[0°,24°) if Vālmīki Cancer Moon + bright Navamī + Sun Meṣa','mercury_bound':'(270°,360°) ∪ [0°,114°)','broader_aries':'(270°,360°) ∪ [0°,120°)','strong_rohini_later':'(42°40′,93°20′) if sector and offset held fixed','assumption':'Mercury heliocentrically strictly interior to Earth, purely geometric necessary bound, not a measured elongation limit'})
 rows=[
 {'id':'val_received','mercury':'Conditional necessary domain (270°,360°) ∪ [0°,114°), seven rāśis from Makara through Karkaṭa. Requires Meṣa Sun, Cancer Moon and interior-orbit geometry.','rahu':'Unknown at birth. During departure Sun, Mars and Rāhu afflict Daśaratha’s unnamed star (G06); not a natal longitude.','ketu':'Unknown. If treated as opposite Rāhu, ΩK = ΩR + 180° mod 360.','bridge':'Departure Budha–Soma approach (received 2.41.11); later Budha–Rohiṇī (G48–49). Neither supplies an elapsed angle or orbital rate.','refs':'R03;G06;G48;G49'},
 {'id':'val_ce','mercury':'No natal Sun or five exaltations established in CE register. Budha–Rohiṇī belongs to later battle (G22).','rahu':'The astrologers’ later unnamed-star report (G05) is not natal.','ketu':'Unknown. Opposite-node relation remains a model assumption.','bridge':'Departure and battle events remain CE-local; no natal-to-event displacement is supplied.','refs':'C05;G05;G07;G22'},
 {'id':'adh','mercury':'Conditional necessary domain (270°,360°) ∪ [0°,120°) under explicit Meṣa Sun and interior-orbit geometry; not a full physical ephemeris.','rahu':'Unknown at birth.','ketu':'Unknown at birth.','bridge':'No independent quantified natal-to-later Budha/Rāhu/Ketu bridge identified in the registered source.','refs':'D02;G35;G36'},
 {'id':'an_sara','mercury':'Unknown. No Meṣa or five-count in this passage.','rahu':'Hanumān’s later Sun/Rāhu episode is not placed at Rāma’s birth.','ketu':'NR07 names Ketu in an invocation without a natal longitude.','bridge':'No quantified natal-to-event displacement established.','refs':'A01;NR07'},
 {'id':'an_m9','mercury':'Conditional necessary domain (270°,360°) ∪ [0°,120°) under explicit Meṣa Sun and interior-orbit geometry.','rahu':'Unknown at birth.','ketu':'Unknown at birth.','bridge':'The Punarvasu/budha Aṣṭamī line is a separate ritual instruction, not a natal Budha position.','refs':'M01'},
 {'id':'an_m12','mercury':'Conditional necessary domain (270°,360°) ∪ [0°,120°) only if the user-supplied Meṣa Sun is applied and Mercury is interior.','rahu':'Unknown at birth.','ketu':'Unknown at birth.','bridge':'The Navamī passage describes an observance and does not assign Mercury to a star.','refs':'M02'},
 {'id':'bhusundi','mercury':'Unknown at birth. BH05 is a festival statement about own houses, not natal exaltation.','rahu':'Unknown at birth.','ketu':'Unknown at birth.','bridge':'No quantified natal-to-event displacement established.','refs':'BH04;BH05'},
 {'id':'adbhuta','mercury':'Unknown from the reviewed natal register.','rahu':'Unknown.','ketu':'Unknown.','bridge':'No source-local natal bridge established.','refs':''},
 {'id':'yoga','mercury':'Unknown from the reviewed natal register.','rahu':'Unknown.','ketu':'Unknown.','bridge':'No source-local natal bridge established.','refs':''},
 {'id':'vedanta','mercury':'Unknown from the reviewed natal register.','rahu':'Unknown.','ketu':'Unknown.','bridge':'No source-local natal bridge established.','refs':''}]
 for x in rows:emit('source','INFO','natal_domain',x)
 obj={'rows':rows,'candidate_signs':[x[0] for x in samples],'warning':'The 90° bound is necessary only, not an actual maximum or a guarantee that an orbit or horoscope is realizable. Source moments and textual parallels stay separate.'}
 Path('data/verse-register/budha_nodes_reverse_v193.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
except Exception as e:
 emit('audit','ERROR',type(e).__name__,str(e));sys.exit(1)
