"""Conditional Janmakanda relative intervals only. No date/year/phase origin fit."""
from fractions import Fraction as F
import json
T=F(62,61); D=F(603,610)
# 5-year Lagadha cycle: 62 mean lunations, 1830 civil days.
moon=30/T
# Assume ordinal eighth gestational month occupies [7,8) lunar months
# and two complete mean lunar months in hermitage; not stated numerical civil elapsed time.
birth_lo,birth_hi=9*moon,10*moon
leave_to_birth=2*moon
birth_to_return=1830-leave_to_birth
intervals=99*15 # first to hundredth if uninterrupted alternating Navami
cycle=F(intervals)/T
out={
'fixed_rates':{'tithi_per_civil_day':str(T),'naksatra_per_civil_day':str(D)},
'lunar_month_days':str(moon),
'gestation_conditional_half_open_days':[str(birth_lo),str(birth_hi)],
'departure_to_birth_equal_phase_days':str(leave_to_birth),
'birth_to_return_if_exact_five_years_after_departure_days':str(birth_to_return),
'birth_to_return_in_366_day_years':str(birth_to_return/366),
'first_to_hundredth_navami_if_unbroken_days':str(cycle),
'remaining_days_before_first_or_after_last_if_same_five_year_span':str(birth_to_return-cycle),
'weekdays':{'cycle_shift_days_mod_7':1830%7,'unknown_origin_weekday_all_offsets':list(range(7)),'conclusion':'Ashvina Sunday alone cannot fix tithi, nakshatra or unique anonymous slot without a weekday origin and month rule.'},
'limitations':['months interpreted as mean lunar months only in this scenario, not proven gestational unit','five year promise treated as exact 1830 days only in this scenario','99 intervals assumes every fortnight Navami from first to hundredth, no gaps; start/end phase, gaps and preparatory time unknown','do not convert narrative five-year ages to exact birthdays','separate Ashvina Sunday creation episode from natural birth and astronomical chart']
}
if __name__=='__main__':
 assert 1830*T==1860 and 1830*D==1809
 print(json.dumps(out,indent=2))
