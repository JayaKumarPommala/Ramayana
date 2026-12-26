"""Exact rational event-local interval propagation; fixed geometry scenario only.
No epoch, rates, star catalog, obliquity, ayanamsha or new physical constants."""
import json
from fractions import Fraction as F
from pathlib import Path
Z=F(360); W=Z/27
names=['Aśvinī','Bharaṇī','Kṛttikā','Rohiṇī','Mṛgaśiras','Ārdrā','Punarvasu','Puṣya','Āśleṣā','Maghā','Pūrva Phalgunī','Uttara Phalgunī','Hasta','Citrā','Svātī','Viśākhā','Anurādhā','Jyeṣṭhā','Mūla','Pūrva Āṣāḍhā','Uttara Āṣāḍhā','Śravaṇa','Dhaniṣṭhā','Śatabhiṣaj','Pūrva Bhādrapadā','Uttara Bhādrapadā','Revatī']
signs=['Meṣa','Vṛṣabha','Mithuna','Karkaṭa','Siṃha','Kanyā','Tulā','Vṛścika','Dhanu','Makara','Kumbha','Mīna']
def sector(i,n=27):return F(i)*Z/n,F(i+1)*Z/n
def wrap(a,b):
 if b-a>=Z:return [(F(0),Z)]
 a1=a%Z;b1=a1+b-a
 return [(a1,b1)] if b1<=Z else [(a1,Z),(F(0),b1-Z)]
def cross(a,b):return max(a[0],b[0])<min(a[1],b[1])
def labels(arcs,n,ls):return [ls[i] for i in range(n) if any(cross(x,sector(i,n)) for x in arcs)]
def nice(arcs):return [[str(a),str(b)] for a,b in arcs]
def solve(id,title,ref,star,tithi,explicit_sun=None,qualification=''):
 m=sector(names.index(star));d=F(tithi-1)*12,F(tithi)*12
 s=wrap(m[0]-d[1],m[1]-d[0]);target=sector(signs.index(explicit_sun),12) if explicit_sun else None
 ok=not target or any(cross(a,target) for a in s)
 feasible=[(max(x[0],target[0]),min(x[1],target[1])) for x in s if cross(x,target)] if target else s
 return dict(id=id,title=title,ref=ref,moons=nice([m]),moon_star=star,elongation=nice([d]),solar_envelope=nice(s),solar_signs=labels(s,12,signs),solar_stars=labels(s,27,names),explicit_sun=explicit_sun,compatible=ok,feasible_solar=nice(feasible),qualification=qualification)
rows=[
solve('VAL_REC_bright','Vālmīki received Rāma — bright branch','1.18.8–10','Punarvasu',9,None,'Pakṣa unspecified; bright is test branch, Aditi star and lunar convention conditional.'),
solve('VAL_REC_dark','Vālmīki received Rāma — dark branch','1.18.8–10','Punarvasu',24,None,'Pakṣa unspecified; dark is test branch, not preferred by text.'),
solve('ADH_birth','Adhyātma Rāma','1.3.14–15','Punarvasu',9,'Meṣa','Direct Meṣa Sun; no solution under shared equal sectors and lunar-birth-star interpretation.'),
solve('AN_manohara_9','Ānanda Manohara 9','118.96–98','Punarvasu',9,'Meṣa','Prākpakṣa interpreted as bright only for this test.'),
solve('AN_manohara_12','Ānanda Manohara 12','121.4–5','Punarvasu',9,None,'Independent passage; no direct Meṣa Sun; do not import 118.97.'),
solve('AN_hanuman_A','Ānanda Hanumān A — Ekādaśī hypothesis','1.13.162','Maghā',11,None,'Haridini = Ekādaśī conditional; alternative B remains separate.'),
solve('AN_royal_day','Ānanda royal daily pañcāṅga — subset only','98.32–34','Puṣya',10,None,'Aindra/Bava fail prior conditional comparator; this is Sun–Moon subset only, not a solved pañcāṅga.')]
assert rows[0]['solar_signs']==['Mīna'] and rows[1]['solar_signs']==['Kanyā']
assert not rows[2]['compatible'] and not rows[3]['compatible'] and rows[4]['compatible']
assert rows[5]['solar_signs']==['Meṣa','Mīna'] and rows[6]['solar_signs']==['Mīna']
# Exact opposition scenario: a 27-sector grid has two possible opposite sectors, not one.
pairs=[{'moon':names[i],'sun':labels(wrap(sector(i)[0]+180,sector(i)[1]+180),27,names)} for i in range(27)]
assert all(len(x['sun'])==2 for x in pairs)
# Battle: separation of categorical sectors, not measured angular distance.
m=sector(names.index('Rohiṇī'));a=sector(names.index('Viśākhā'));gap=(a[0]-m[1],a[1]-m[0])
assert gap==(F(440,3),F(520,3))
out=dict(schema='outer_layer_propagation_v1',scope='Exact rational limiting envelopes, not actual coordinates; 27 equal sectors, 12 signs, 30 tithi divisions, shared zero conditional from prior comparator. No physical obliquity or constants assigned.',scenarios=rows,opposition={'title':'Exact opposition as idealization, not a measured full-moon degree','events':['VAL_CE_suvela','VAL_REC_suvela','AN_hanuman_birth_B'],'pairs':pairs,'pair_count':sum(len(x['sun']) for x in pairs),'unanchored_sun_sectors':27,'unanchored_moon_sectors':27},battle={'Mercury':nice([m]),'Mars':nice([a]),'eastward_gap_limits_deg':nice([gap]),'unknown':['Sun','Moon','Jupiter','Venus','Saturn','Rahu','Ketu'],'caution':'Two independent named-sector placements at battle event; Dhūmaketu contact gives no Sun longitude; no transfer to Suvela or birth.'},tests='All seven scenario assertions, opposition pair count, battle gap exact.')
(Path(__file__).parent/'outer_layer_propagation_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print([(x['id'],x['solar_envelope'],x['solar_signs'],x['solar_stars'],x['compatible']) for x in rows]);print('opposition pairs',out['opposition']['pair_count'],'battle',gap)
