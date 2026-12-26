"""Relative calendar test; no epoch or new rates. Ordinary consecutive named months only."""
from fractions import Fraction as F
from itertools import product
import json
T=F(62,61)
D=F(603,610)
def phase(month,bright,convention):
    # half-open tithi coordinate intervals, same named year; no adhikamasa assumed
    first=bright if convention=='amanta' else not bright
    return 30*month+(0 if first else 15)
def test(c):
    a,b,d,e=[phase(m,p,c) for m,p in [(1,True),(1,False),(2,True),(2,False)]]
    choices=[range(x,x+15) for x in (a,b,d,e)]
    good=sum(all(x<y for x,y in zip(seq,seq[1:])) for seq in product(*choices))
    return dict(phase_starts=[a,b,d,e],ordered_discrete_slots=good,total_slots=15**4)
out={'rates':{'tithi_per_civil_day':str(T),'nakshatra_per_civil_day':str(D)},'model':'ordinary months; strict narrative order; no intercalation or date','amanta':test('amanta'),'purnimanta':test('purnimanta'),'mean_month_days':str(30/T),'same_month_bright_to_dark_tithi_start_separation_in_civil_days':str(15/T),'sixteen_festival_days':sum([1,1,1,4,2,1,1,1,1,1,1,1]),'limitations':['Discrete tithi labels only; no event tithi known','No physical directions, exact nakshatra or marriage age','Purnimanta failure is conditional on uninterrupted ordinary named months and forward narrative order']}
assert out['amanta']['ordered_discrete_slots']==50625 and out['purnimanta']['ordered_discrete_slots']==0 and out['sixteen_festival_days']==16
print(json.dumps(out,indent=2))
