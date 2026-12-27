import json,gzip,re
from pathlib import Path
from fractions import Fraction as F
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs/data'
# explicit tithi words, technical starts and names; risk false hits handled by contextual review
T=r'(?:tith|pratipad|dvitīy|tṛtīy|caturth|pañcam|ṣaṣṭh|saptam|aṣṭam|navam|daśam|ekādaś|dvādaś|trayodaś|caturdaś|paurṇam|pūrṇim|amāvāsy)|तिथि|प्रतिप|द्वितीय|तृतीय|चतुर्थ|पञ्चम|पंचम|षष्ठ|सप्तम|अष्टम|नवम|दशम|एकादश|द्वादश|त्रयोदश|चतुर्दश|पौर्णम|पूर्णिम|अमावास'
N=r'nakṣatr|nakṣat|ṛkṣ|punarvas|puṣy|aśleṣ|magh[āa]|rohiṇ|jyeṣṭh|śravaṇ|citrā|svāt|revat|kṛttik|bharaṇ|aśvin|mṛgaśir|ārdr|phalgun|āṣāḍh|bhādrapad|dhaniṣṭh|śatabhiṣ|anurādh|viśākh|hast[ae]|नक्षत|ऋक्ष|पुनर्वसु|पुष्य|आश्लेष|मघा|रोहिण|ज्येष्ठ|श्रवण|चित्रा|स्वाति|रेवती|कृत्तिक|भरण|अश्विन|मृगशिर|आर्द्रा|फल्गुन|आषाढ|भाद्रपद|धनिष्ठ|शतभिष|अनुराध|विशाख|हस्ते'
Y=r'aindra|indrayog|māhendr|viṣkambh|vyatīpāt|vaidhṛt|pa[ñṃ]cā[ṅṃ]g|karaṇ|yog|ऐन्द्र|इन्द्रयोग|माहेन्द्र|विष्कम्भ|व्यतीपात|वैधृति|प[ञं]्चा[ङं]ग|पंचांग|पञ्चाङ्ग|करण|योग'
hits=[];counts={}
for s in json.load(open(D/'sources.json')):
 if not s['id'].startswith(('an','pr-')):continue
 a=json.load(gzip.open(D/s['file']));counts[s['id']]=len(a) 
 for i,(ch,r,t) in enumerate(a):
  if not re.search(T,t,re.I):continue
  c=[x for x in a[max(0,i-1):i+2] if x[0]==ch]
  if not any(re.search(N,x[2],re.I) for x in c):continue
  hits.append((s['id'],r,c))

grades={
'an_sat|1.10.15@1:15':'departure', 'an_sat|1.13.163@1:162':'Hanumān accounts',
'pr-1-20|13.15':'departure','pr-1-20|18.163':'Hanumān accounts',
'pr-manohara|114.2':'preferences','pr-manohara|118.96':'Aṣṭamī rite and natal context',
'pr-manohara|118.99':'Navamī rite','pr-manohara|118.100':'Navamī rite','pr-manohara|121.4':'natal',
'pr-manohara|118.138':'Caitra Citrā full-moon rite','pr-21-40|33.24':'calendar personification',
'pr-93-109|98.31':'royal report context','pr-93-109|98.32':'royal report','pr-93-109|98.33':'royal report',
}
ritual={'5.6.8@1:8','6.4.45@1:44','6.4.46@1:45','6.6.42@1:41','110.36','110.37','110.38','110.39','118.31','118.33','118.133','118.134','118.136','120.89','120.91','120.118','59.8','69.45','69.46','71.42','37.6','37.7','37.8'}
reviewed=[]
for coll,ref,ctx in hits:
    k=coll+'|'+ref
    grade=grades.get(k,'ritual/month ordinal or election; no simultaneous tithi-star reading' if ref in ritual else 'false positive: ordinal, homonym, liturgical name or ordinary hearing; no tithi-star observation')
    reviewed.append(dict(collection=coll,ref=ref,context=[[x[1],x[2]] for x in ctx],adjudication=grade))
assert len(reviewed)==59 and len(counts)==15
# Earlier frozen equal-sector clock; relative only, no ephemerides.
r=F(67,62)
def test(i,j=10):
    m0,m1=F(40*i,3),F(40*(i+1),3);d0,d1=F(12*(j-1)),F(12*j)
    v=[m+(180-d)*r for m in (m0,m1) for d in (d0,d1)]
    sums=[2*m-d for m in (m0,m1) for d in (d0,d1)]
    return {'moon':[str(m0),str(m1)],'tithi_elongation':[str(d0),str(d1)],'next_full_moon_unwrapped':[str(min(v)),str(max(v))],
      'possible_yoga_indices':[k+1 for k in range(27) if any(max(min(sums),F(40*k,3)+360*a)<min(max(sums),F(40*(k+1),3)+360*a) for a in (0,1,2))]}
royal,departure=test(7),test(21)
assert royal['possible_yoga_indices']==[6,7,8] and departure['possible_yoga_indices']==[7,8,9]
# Conditional reference only: if 'second of you' means the second sign from natal lunar sign, Gemini.
# No source specifies reference, so do not propagate to chart.
reference={'conditional_origin':'Mithuna','if_natal_moon_punarvasu_same_grid':'pādas 1–3','if_natal_karka_lagna_reference':'inconsistent (Karka=first)','status':'unresolved; no natal chart propagation'}
# Distinct edition, visually verified Sanskrit lines, not the translation below them.
witness={'edition':'Beladakere Sūryanārāyaṇaśāstrī, 1949, fifth part, p.205','scan':'https://archive.org/download/ksu.3992.srianandaramayan0000bela/page/n218.jpg',
'item':'https://archive.org/details/ksu.3992.srianandaramayan0000bela/page/n218/mode/1up',
'root_32':'svasti śrī rāghavendrāsti tithiśca daśamī sitā | bhānuvāraṃ sunakṣatraṃ puṣyākhyaṃ tvadya vartate',
'root_33':'indrayogo mahānadya bavākhyaṃ karaṇaṃ śubham | karkasthito’dya candro’sti dvitīyaste raghūttama',
'root_34':'māso’yaṃ caitramāso’sti vasantākhya ṛtustvayam | sukhaṃ kuruṣva rājyaṃ tvaṃ ciraṃ tiṣṭhāvanītale',
'variant':'indrayogo (ಇಂದ್ರಯೋಗೋ) vs aindrayogo; rāghavendrāsti vs rāghavādyāsti; bhānuvāraṃ vs bhānuvāraḥ',
'status':'separate printed edition, Sanskrit in Kannada script; descent from independent manuscript not established'}
sources=[
{'text':'Śivadharmaśāstra 6.137–139','sanskrit':'siddhaḥ sādhyaḥ śubho śubhro brāhmo māhendravaidhṛtī | candrasya bhānorutpannā hyete yogā mahābalāḥ','url':'https://indike.org/pramana/in.sampradaya.saiva.sivadharma.sivadharmasastra.6','result':'Māhendra in 26th place, Sun/Moon origin explicit; numerical sum not specified'},
{'text':'Lakṣmīnārāyaṇa Saṃhitā 2.175.20–23','sanskrit':'siddhiḥ sādhya śubhaḥ śuklo brahmā aindraśca vaidhṛtiḥ','url':'https://vishvasa.github.io/AgamaH_vaiShNavaH/svAmi-nArAyaNa-sampradAyaH/laxmI-nArAyaNa-saMhitA/2_tretA-yuga-santAnaH/175/','result':'Aindra in 26th position; no formula'},
{'text':'Vidyāmādhavīya, vol. 3, Nṛpābhiṣeka 12','sanskrit':'रवेःदिवसोसकौलवसुरेन्द्रतारके । कलयन्ति योगवरमैन्द्रसंज्ञितं स महीपतेरभिमतोऽभिषेचने','url':'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/vidyAmAdhavaH/vidyAmAdhavIyam_tRtIyasampuTam/','result':'Distinct coronation election: Sunday, Kaulava, Indra-star (Jyeṣṭhā), Guru conditions; conflicts with Puṣya/Bava; no commentary used; OCR sandhi provisional'},
{'text':'Bṛhatsaṃhitā 99.1','sanskrit':'patayaḥ syur indra-kamalaja-mitrāryama-bhū-śriyaḥ sa-yamāḥ','url':'https://sa.wikisource.org/wiki/बृहत्संहिता/अध्यायः_९९','result':'Indra presides over Bava; no equation equating Indrayoga to Bava or another yoga'},
]
edition_survey={'1947':{'groups':21,'fragment_headings':620,'source':'https://indike.org/pramana/in.lit.ramayana.upajivya.ananda%2Asuryanarayanasastri1947','screen':'narrow keyword test; mixed Sanskrit and Kannada transliterations, not full semantic collation; no target passage located there','departure':'āśvinī śukladaśamī śravaṇarkṣasamanvitā','pilgrimage':'paṁcāṁgapaṭṭaṁ vistārya tatra dr̥ṣṭvā balābalaṁ'},'1949':witness,'manuscript':{'NGMCP':'NAK 4/995, A357/5, D Rājya/Manohara 289 folios; target folio not retrieved','EAP729/1/2/137':'catalogue lead; archive-file HTTP 202 empty, not inspected','EAP729/1/2/138':'catalogue lead; archive-file HTTP 202 empty, not inspected'}}
out={'edition_survey':edition_survey,'counts':counts,'units':sum(counts.values()),'reviewed':reviewed,'royal':royal,'departure':departure,'relative_reference':reference,'witness':witness,'primary_rules':sources}
(P/'aindra_independent_audit_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(sum(counts.values()),len(reviewed),royal,departure)
