"""Source-local conditional mean clock. No epoch, birth year or rate fitting."""
from fractions import Fraction as F
import json
N,T=F(603,610),F(62,61)
def phase(m,t): return F(30*m+t-1)/T,F(30*m+t)/T
def interval(m,t,n):
    a,b=phase(m,t)
    k=int(a*N//27)
    for c in range(k-1,k+2):
        lo,hi=max(a,F(27*c+n)/N),min(b,F(27*c+n+1)/N)
        if lo<hi: return lo,hi
def sectors(a,b):
    return sorted({i%27 for i in range(int(a*N),int(b*N)+1) if max(a,F(i)/N)<min(b,F(i+1)/N)})
def fmt(x): return {'fraction':str(x),'decimal':round(float(x),8)}
def cases(t): return [m for m in range(62) if interval(m,t,11)]
def range_delta(a,b): return [fmt(b[0]-a[1]),fmt(b[1]-a[0])]
def family():
    out=[]
    for m in cases(9):
        r=interval(m,9,11); h=interval(m,11,14)
        p=phase(m,15)
        out.append(dict(slot=m, branch_A_compatible=bool(h), branch_A_elapsed_days_open_bounds=range_delta(r,h) if h else None,
                        branch_B_elapsed_days_open_bounds=range_delta(r,p),
                        branch_B_possible_nakshatra_offsets=sectors(*p), end_full_moon_sector=int(p[1]*N)%27))
    return out
def siblings(t):
    out=[]
    for m in cases(t):
        r=interval(m,t,11); c=int(r[0]*N//27)
        row={'slot':m}
        for person,n in [('bharata',12),('laksmana_and_satrughna',13)]:
            a,b=F(c*27+n)/N,F(c*27+n+1)/N
            row[person]=sorted({i%30+1 for i in range(int(a*T),int(b*T)+1) if max(a,F(i)/T)<min(b,F(i+1)/T)})
        out.append(row)
    return out
def main():
    result={'model':'Lagadha uniform mean comparator only; same-work hypothesis; Sravishtha offset zero; phase intervals half-open; no named month or epoch indexing',
            'rates':{'nakshatra_per_day':str(N),'tithi_per_day':str(T)},
            'ananda_hanuman_conditional_same_lunation':family(),
            'valmiki_received_conditional_same_lunar_passage':{'rama_bright_navami':siblings(9),'rama_dark_navami':siblings(24)},
            'ananda_exile':{'fixed_366_day_years':{'days':5124,'tithi_advance':str(5124*T),'tithi_residue':str(5124*T%30),'same_tithi_possible':False},
            'lunar_calendar_alternative':[{'lunations':m,'matching_phase_days':fmt(30*m/T),'relative_to_5124_days':fmt(30*m/T-5124),'same_named_tithi_duration_open_bounds_days':[fmt((30*m-1)/T),fmt((30*m+1)/T)],'nakshatra_displacement_mod27':fmt(30*m*N/T%27)} for m in (173,174)]}}
    assert [r['slot'] for r in result['ananda_hanuman_conditional_same_lunation'] if r['branch_A_compatible']]==[14,39]
    assert 5124*T%30==18 and 1830*T==1860 and 1830*N==1809
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
