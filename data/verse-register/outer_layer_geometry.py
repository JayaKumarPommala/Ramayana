"""Conditional equal-sector test already explored in ledger §29; not adopted as Ānanda's system."""
from fractions import Fraction as F
from pathlib import Path
import json
# Same shared zero, equal 27 nakṣatras and 30 tithi sectors, as §29 comparator.
moon=(F(280,3),F(320,3)) # Pushya 7th? 0-index 7: 93 1/3 to 106 2/3
elong=(F(108),F(120)) # bright Daśamī
sun_raw=(moon[0]-elong[1],moon[1]-elong[0])
sun=tuple(x+360 for x in sun_raw)
sum_raw=(2*moon[0]-elong[1],2*moon[1]-elong[0])
indra=(F(1000,3),F(1040,3)) # 26th equal yoga sector only in conventional ordering
assert sun[0]>330 and sun[1]<360
assert sum_raw[1]<indra[0]
karanas=['Bava','Bālava','Kaulava','Taitila','Gara','Vaṇij','Viṣṭi']
k=[karanas[(i-1)%7] for i in [18,19]]
assert 'Bava' not in k
out={'event':'AN_royal_day, Pramāṇa 98.32–34','status':'conditional comparator only; not proof of historical Jyotiṣa system','assumptions':['equal 27 nakṣatra sectors with shared 0','bright Daśamī elongation 108–120 degrees','conventional equal-sum yoga with Aindra as 26th','conventional repeating karaṇa sequence starting in second half of bright Pratipad'],'moon_pushya_deg':list(map(str,moon)),'sun_envelope_deg':list(map(str,sun)),'sun_sign_if_comparator':'Mīna','sun_moon_sum_deg_mod360':list(map(str,sum_raw)),'aindra_sector_deg':list(map(str,indra)),'aindra_intersection':False,'dasami_karanas_if_conventional':k,'bava_matches':False,'note':'Envelopes use limiting bounds, not exact measured coordinates. No Sunday date searched, no constants modified. Whole reported tuple not satisfiable jointly under this comparator; no propagation of conditional Sun as an authenticated placement.'}
(Path(__file__).parent/'outer_layer_geometry_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False))
