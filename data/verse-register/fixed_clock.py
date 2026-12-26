"""Conditional fixed Lagadha mean sector clock; no historical year, absolute coordinates, or adjustments."""
from fractions import Fraction as F
import json
N,T=F(603,610),F(62,61)
def overlaps(nakshatra_offset,tithi_ordinal):
    """Sravishtha=0; tithi 1..30. Unknown intra-tithi phase allowed.
    62 anonymous lunations scanned, not year-of-birth candidates.
    """
    hits=[]
    for m in range(62):
        lo,hi=F(30*m+tithi_ordinal-1)/T,F(30*m+tithi_ordinal)/T
        cycle=int(lo*N//27)
        for c in range(cycle-1,cycle+2):
            a=max(lo,F(27*c+nakshatra_offset)/N)
            b=min(hi,F(27*c+nakshatra_offset+1)/N)
            if a<b: hits.append({'lunation_slot':m,'overlap_duration_days':str(b-a)})
    return hits
def main():
    # Distinct witness constraints; equal result counts are NOT shared event identity.
    cases=[('VAL_REC','rama_birth_bright_if',11,9),('VAL_REC','rama_birth_dark_if',11,24),
           ('ADH','rama_birth',11,9),('ANANDA_MANOHARA','rama_birth',11,9),
           ('AN_SAT','hanuman_birth_haridini_if_ekadasi',14,11)]
    results=[]
    for w,event,n,t in cases:
        h=overlaps(n,t)
        results.append({'witness':w,'event':event,'tithi_ordinal':t,'naksatra_offset':n,'overlap_count':len(h),'anonymous_lunations':h})
    assert [r['overlap_count'] for r in results]==[4,5,4,4,5]
    assert 2*N==F(603,305) and 2*T==F(124,61)
    assert 1830*N==1809 and 1830*T==1860
    data={'status':'conditional model comparison only; no named-month phase assignment',
          'assumptions':['user frozen Lagadha mean rates','uniform 27 sectors with Sravishtha origin and equal tithi intervals','at cycle start both lights at Sravishtha and elongation zero','no epoch, year or adhimasa placement inferred'],
          'rates':{'nakshatra_per_civil_day':str(N),'tithi_per_civil_day':str(T)},
          'wedding_hypothetical_exact_two_days':{'nakshatra_change':str(2*N),'tithi_change':str(2*T),'fractional_Magha_lower_bound':str(2-2*N),'status':'compatible, not identified: third ordinal day is not exact elapsed 48 hours'},
          'cases':results}
    print(json.dumps(data,indent=2))
if __name__=='__main__': main()
