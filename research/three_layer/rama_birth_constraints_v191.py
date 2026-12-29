"""Source-local tithi windows on the existing diagnostic grid, not an ephemeris."""
from fractions import Fraction as F
from pathlib import Path
import json,sys,itertools

def emit(event,level,detail):
 print(json.dumps(dict(stage='birth_constraints',level=level,event=event,detail=detail),ensure_ascii=False),flush=True)
def display(x):
 x=F(x);d=x.numerator//x.denominator;m=(x-d)*60
 return f'{d}°{int(m):02d}′' if m.denominator==1 else str(x)+'°'
def range_of(m,d):
 lo=(m[0]-d[1])%360;hi=(m[1]-d[0])%360
 if lo>=hi:raise ValueError('window wraps: split before applying')
 return [display(lo),display(hi)]
try:
 if '--invalid' in sys.argv:raise ValueError('invalid sector fixture')
 p=(F(80),F(280,3));p4=(F(90),F(280,3))
 bright=(F(96),F(108));dark=(F(276),F(288))
 assert range_of(p,bright)==['332°00′','357°20′']
 assert range_of(p,dark)==['152°00′','177°20′']
 assert range_of(p4,bright)==['342°00′','357°20′']
 assert range_of(p4,dark)==['162°00′','177°20′']
 rows=[
 {'id':'val_received','name':'Vālmīki · received','phase':'not specified','sun_evidence':'unstated','windows':[range_of(p,bright),range_of(p,dark)],'pada4':[range_of(p4,bright),range_of(p4,dark)],'status':'Traditional Sun in Meṣa conflicts with both diagnostic windows; Moon/Jupiter in Cancer requires reading lagna as sign placement.'},
 {'id':'val_ce','name':'Vālmīki · CE register','phase':'unknown','sun_evidence':'unstated','windows':[],'pada4':[],'status':'No natal tithi, star or five-count verified in this register; apparatus not inspected here.'},
 {'id':'adh','name':'Adhyātma','phase':'bright','sun_evidence':'Meṣa stated','windows':[range_of(p,bright)],'pada4':[],'status':'Explicit Meṣa and bright Navamī/Punarvasu have no simultaneous solution on this diagnostic grid.'},
 {'id':'an_sara','name':'Ānanda · Sāra','phase':'unknown','sun_evidence':'madhage ravi','windows':[],'pada4':[],'status':'Punarvasu and a five-graha count are not in this passage; no solar range derived.'},
 {'id':'an_m9','name':'Ānanda · Manohara 9','phase':'prākpakṣa; bright interpretation conditional','sun_evidence':'Meṣa stated','windows':[range_of(p,bright)],'pada4':[],'status':'Conditional bright interpretation conflicts with explicit Meṣa on this grid. The printed dual gurugaurāṃśvoḥ remains unresolved.'},
 {'id':'an_m12','name':'Ānanda · Manohara 12','phase':'bright','sun_evidence':'unstated','windows':[range_of(p,bright)],'pada4':[],'status':'Sun falls in Mīna on this grid; the traditional Sun-in-Meṣa assignment conflicts. This is an observance account; locator needs collation.'},
 {'id':'bhusundi','name':'Bhūśuṇḍi','phase':'bright','sun_evidence':'unstated','windows':[range_of(p,bright)],'pada4':[],'status':'Sun falls in Mīna on this grid. No five-exaltation natal statement is transferred here.'},
 {'id':'adbhuta','name':'Adbhuta','phase':'unknown','sun_evidence':'unstated','windows':[],'pada4':[],'status':'Insufficient registered natal constraints.'},
 {'id':'yoga','name':'Yogavāsiṣṭha','phase':'unknown','sun_evidence':'unstated','windows':[],'pada4':[],'status':'Insufficient registered natal constraints.'},
 {'id':'vedanta','name':'Vedānta Rāmāyaṇa','phase':'unknown','sun_evidence':'unstated','windows':[],'pada4':[],'status':'Insufficient registered natal constraints.'}]
 emit('validated','INFO',{'punarvasu':'[80°, 93°20′)','pada4':'[90°, 93°20′)','bright_navami':'[96°, 108°)','dark_navami':'[276°, 288°)','solar_windows_open':True,'scope':'equal sectors, shared zero, simultaneous ecliptic longitudes only'})
 for row in rows:emit('source','INFO',row)
 Path('data/verse-register/rama_birth_constraints_v191.json').write_text(json.dumps({'grid':'27 equal sectors, shared sign/star zero; test assumption, not authenticated historical frame','rows':rows,'traditional':['Sun Meṣa','Mars Makara','Jupiter Karkaṭa','Venus Mīna','Saturn Tulā'],'limits':'Mercury, Rāhu, Ketu, individual degrees and historical stellar zero remain undetermined. No ephemeris, date or physical node assignment.'},ensure_ascii=False,indent=2)+'\n')
except Exception as e:
 emit('error','ERROR',str(e));sys.exit(1)
