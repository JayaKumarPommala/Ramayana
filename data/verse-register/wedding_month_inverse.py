"""Exact, witness-local month/phase enumeration; no epoch or fitted constants."""
from fractions import Fraction as F
from collections import Counter
from itertools import combinations
from pathlib import Path
import json,sys,gzip
P=Path(__file__).resolve().parent
R=F(67,62)
# Named full moon associations are a diagnostic, not statements in epic.
MONTHS=[('Caitra',(13,14)),('Vaisakha',(15,)),('Jyestha',(17,)),('Asadha',(19,20)),('Sravana',(21,)),('Bhadrapada',(24,25)),('Asvina',(0,)),('Karttika',(2,)),('Margasirsa',(4,)),('Pausa',(7,)),('Magha',(9,)),('Phalguna',(10,11))]
W=(F(440,3),F(160)); EX=(F(520,3),F(200))
def band(stars):return F(40*min(stars),3),F(40*(max(stars)+1),3)
def intersect(a,b):
 l,h=max(a[0],b[0]),min(a[1],b[1]);return (l,h) if l<h else None
def serial(a):return [str(v) for v in a]
def schedule_counts(start,steps):
 # Intercalary month follows one of 60 regular months; distinct 12-month blocks.
 # start phase is ordinary Caitra-cycle slot, end excluded.
 counts=Counter()
 for a,b in combinations(range(60),2):
  if a//12==b//12:continue
  k=steps+sum((start+i)%60 in (a,b) for i in range(steps))
  counts[k]+=1
 assert sum(counts.values())==1440
 return counts
def candidate(moon,full,phase_ref,phase_range):
 # M_w and F independent interval, with F possibly wrapped; physical elongation clipped.
 e=(phase_ref-(full[1]-moon[0])/R,phase_ref-(full[0]-moon[1])/R)
 return intersect(e,phase_range)
def branches(full):
 out=[]
 for name,ref,lim in [('bright',180,(F(0),F(180))),('dark_amanta',180,(F(180),F(360))),('dark_purnimanta',540,(F(180),F(360)))]:
  for w in range(-1,3):
   f=(full[0]+360*w,full[1]+360*w)
   if e:=candidate(W,f,ref,lim):
    out.append(dict(fortnight=name,full_winding=w,elongation=serial(e),tithis=[i for i in range(1,16) if intersect(e,(lim[0]+12*(i-1),lim[0]+12*i))]))
 return out
def main():
 if '--fail-test' in sys.argv:raise RuntimeError('intentional invalid fixture')
 rows=[]
 for witness,years in [('VAL_CE',1),('VAL_REC',12)]:
  for idx,(month,stars) in enumerate(MONTHS):
   f=band(stars); offset=(-idx)%12; slots=12*years+offset
   counts=Counter()
   # all 5 possible positions in anonymous intercalation cycle; counts descriptive only
   for y in range(5):counts.update(schedule_counts(12*y+idx,slots))
   tested=[]
   for k,n in sorted(counts.items()):
    drift=(360*R*k)%360; hits=[]
    for q in (-1,0,1,2):
     back=(EX[0]-drift+360*q,EX[1]-drift+360*q)
     if fw:=intersect(f,back):
      hits.extend(dict(full_moon=serial(fw),**b) for b in branches(fw))
    tested.append(dict(k=k,schedules=n,drift=str(drift),branches=hits))
   rows.append(dict(witness=witness,month=month,ordinary_slots=slots,full_band=serial(f),standalone=branches(f),tests=tested))
 # Independent Marga bright 5 test, single-star and deliberately broader adjacent sector.
 diagnostic=[]
 for stars in [(4,),(4,5)]:
  possible=(W[0]+R*(180-60),W[1]+R*(180-48)); f=band(stars)
  matches=[intersect(possible,(f[0]+360*q,f[1]+360*q)) for q in range(-1,3)]
  assert not any(matches)
  diagnostic.append(dict(stars=stars,full_moon_required=serial(possible),month_band=serial(f),compatible=False))
 assert len(rows)==24 and all(sum(t['schedules'] for t in r['tests'])==7200 for r in rows)
 assert all(r['standalone'] for r in rows)
 assert all(not any(5 in b['tithis'] and b['fortnight']=='bright' for b in r['standalone']) for r in rows if r['month']=='Margasirsa')
 out=dict(version='1.51',rate=str(R),wedding_moon=serial(W),exit_full_moon=serial(EX),assumptions='Completed residence treated as nominal calendar-year block plus up to 11 ordinary month offsets; anonymous intercalations, regular months, named full-moon associations, uniform equal sectors. NOT an exact textual wedding-to-exile interval.',rows=rows,margasirsa_pancami=diagnostic,changed=0,errors=0)
 (P/'wedding_month_inverse_results.json').write_text(json.dumps(out,indent=2)+'\n')
 return rows
try: rows=main()
except Exception as e:
 log=dict(stage='run',level='ERROR',event='UNEXPECTED_EXCEPTION',detail=repr(e))
 if '--fail-test' in sys.argv:print(json.dumps(log))
 else:(P/'wedding_month_inverse.log.jsonl').write_text(json.dumps(log)+'\n')
 raise
else:
 logs=[dict(stage='source',level='INFO',event='REUSED',detail='ME01/04/05/06/07/08 and ME10/12/13/15/16/17; no new root observation'),dict(stage='inverse',level='INFO',event='PASS',detail='24 independent witness/month rows, 7200 anonymous schedules per row; exact fractions, both month conventions'),dict(stage='gate',level='INFO',event='EXPECTED_REJECTION',detail='Margasirsa bright Pancami fails even with adjacent Ardra included; not an authenticated root date'),dict(stage='run',level='INFO',event='COMPLETE',detail='No natal fields or constants changed')]
 (P/'wedding_month_inverse.log.jsonl').write_text(''.join(json.dumps(l)+'\n' for l in logs))
