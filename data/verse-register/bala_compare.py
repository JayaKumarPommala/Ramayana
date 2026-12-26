"""Categorical source-local comparison only. No epoch, no rates or exaltation map."""
from itertools import product
from fractions import Fraction as F
import json
TARA=['Janma','Sampat','Vipat','Ksema','Pratyari','Sadhaka','Vadha','Mitra','Paramamitra']
# Order independently supported by Brhatsamhita 101.1-6; separate comparator assumptions.
N='Asvini Bharani Krttika Rohini Mrgasiras Ardra Punarvasu Pusya Aslesa Magha PurvaPhalguni UttaraPhalguni Hasta Citra Svati Visakha Anuradha Jyestha Mula Purvasadha Uttarasadha Sravana Dhanistha Satabhisaj PurvaBhadrapada UttaraBhadrapada Revati'.split()
good={2,4,6,8,9}
def tara(b,e):return 1+(N.index(e)-N.index(b))%9
def inverse(e,cls):return [b for b in N if tara(b,e)==cls]
def basic_candidates(b):return [e for e in N if tara(b,e) in good]
def joint(bs):return [e for e in N if all(tara(b,e) in good for b in bs)]
# Vālmīki received alone: explicit birth stars plus same occasion wedding election.
births={'Rama':'Punarvasu','Bharata':'Pusya','Laksmana':'Aslesa','Satrughna':'Aslesa'}
event='UttaraPhalguni'
# BS 103.4 reading confirmed by 103.8-10; distinct comparator, not modern rules.
moon_good={1,3,6,7,10,11}
def moon_offset(b,e):return 1+(e-b)%12
def cand_inverse(e):return [b for b in range(12) if moon_offset(b,e) in moon_good]
# Punarvasu padas under BS 101.2; sign sectors hypothetical equal-angle geometry, no stellar coordinate inference.
data={'policy':'all external rules are scenarios, no mutation of natal data',
'fixed_rates_unchanged':{'tithi_per_civil_day':'62/61','nakshatra_per_civil_day':'603/610'},
'valmiki_received':{p:{'birth_nakshatra':b,'wedding_election':event,'tara':tara(b,event),'class':TARA[tara(b,event)-1],'narada_basic_preferred':tara(b,event) in good,'preferred_event_count':len(basic_candidates(b))} for p,b in births.items()},
'joint_preferred_slots':joint(list(births.values())),
'known_event_known_class_birth_candidate_count':{str(c):len(inverse(event,c)) for c in range(1,10)},
'known_event_only_preferred_birth_candidates':len([b for b in N if tara(b,event) in good]),
'unknown_birth_unknown_event_preferred_pairs':sum(tara(b,e) in good for b,e in product(N,repeat=2)),
'unknown_birth_unknown_event_total_pairs':27**2,
'candrabala_bs103_4':{'preferred_relative_signs':sorted(moon_good),'known_event_sign_possible_birth_signs':len(cand_inverse(0)),'unknown_event_and_birth_pairs':sum(moon_offset(b,e) in moon_good for b,e in product(range(12),repeat=2)),'total_pairs':144},
'conditional_geometry':{'punarvasu_padas_1_3':'Mithuna','pada_4':'Karkata','sun_Mesa_max_elongation_deg_supremum':str(F(280,3)),'bright_navami_min_elongation_deg':96,'gap_degrees':str(96-F(280,3)),'applicable_only_if_equal_sectors_and_tithi_angle_assumptions':True},
'ananda':{'wedding_nakshatras_unknown':True,'next_generation_natal_nakshatras_unknown':True,'new_natal_assignments':0},
'adhyatma':{'wedding_nakshatras_unknown':True,'new_natal_assignments':0},
'valmiki_ce':{'natal_nakshatras_unknown':True,'new_natal_assignments':0}}
assert [v['tara'] for v in data['valmiki_received'].values()]==[6,5,4,4]
assert len(data['joint_preferred_slots'])==0
assert data['unknown_birth_unknown_event_preferred_pairs']==405
assert data['candrabala_bs103_4']['unknown_event_and_birth_pairs']==72
print(json.dumps(data,indent=2))
