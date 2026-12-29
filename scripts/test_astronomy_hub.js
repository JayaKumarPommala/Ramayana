// Smoke test the atlas JS handlers against the current generated bundle, using a minimal DOM mock.
// This is a logic test, not a visual browser test. Run from repository root.
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),assert=require('assert');
const html=fs.readFileSync('docs/index.html','utf8'),js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const D=JSON.parse(zlib.gunzipSync(fs.readFileSync('docs/data/research.json.gz'))),S=JSON.parse(fs.readFileSync('docs/data/sources.json'));
const el={};const get=id=>el[id]??(el[id]={value:'',textContent:'',_html:'',querySelectorAll:()=>[],classList:{toggle(){},remove(){}}});
function parse(v){for(const m of v.matchAll(/<select\b[^>]*\bid="([^"]+)"[^>]*>([\s\S]*?)<\/select>/g)){const x=get(m[1]),o=m[2].match(/<option(?: value="([^"]*)")?[^>]*>([^<]*)<\/option>/);x.value=o?(o[1]??o[2]):''}for(const m of v.matchAll(/<input\b[^>]*\bid="([^"]+)"[^>]*>/g))get(m[1]).value=''}
function elem(id){const x=get(id);if(!Object.getOwnPropertyDescriptor(x,'innerHTML'))Object.defineProperty(x,'innerHTML',{get(){return this._html},set(v){this._html=v;parse(v);if(id==='astroArtifactSelect'){const o=v.match(/<option value="([^"]*)"/);this.value=o?o[1]:''} else if(id==='chapter')this.value='';}});return x}
let ctx={document:{getElementById:elem,querySelectorAll:()=>[]},location:{hash:''},window:{scrollTo(){}},console,Dseed:D,Sseed:S,loadGz:file=>JSON.parse(zlib.gunzipSync(fs.readFileSync('docs/data/'+file)))};
vm.createContext(ctx);vm.runInContext(js.slice(0,js.indexOf("$('menu').onclick"))+'\nD=Dseed;S=Sseed;gz=async file=>loadGz(file);',ctx);
const call=x=>vm.runInContext(x,ctx),content=()=>elem('content').innerHTML;
call('makeNav()');assert(!/<details\b[^>]*\bopen\b/.test(elem('nav').innerHTML));assert.equal((elem('nav').innerHTML.match(/name="atlas-menu"/g)||[]).length,7);
const groupsMock=[{open:true},{open:false},{open:true},{open:false},{open:false}];
elem('nav').querySelectorAll=()=>groupsMock;
const summary={closest:()=>groupsMock[1]};
ctx.testEvent={target:{closest:q=>q==='summary'?summary:null}};
call('navAccordion(testEvent)');assert(groupsMock.every(x=>!x.open));
groupsMock[1].open=true;call('navAccordion(testEvent)');assert(groupsMock[1].open);
ctx.testEvent={target:{closest:q=>q==='a.navlink'?{closest:()=>null}:null}};
call('navAccordion(testEvent)');assert(groupsMock.every(x=>!x.open));
assert(elem('nav').innerHTML.includes('Astronomical research'));assert((elem('nav').innerHTML.match(/href="#astronomy\//g)||[]).length>=13);
call('astroOverview()');assert(content().includes(D.astronomy.counts.units.toLocaleString())&&content().includes(String(D.facts.length))&&content().includes('Research chapter index'));
call("astroFindings('34')");assert.equal(elem('astroSection').value,'34');assert(elem('astroFindingBody').innerHTML.includes('Four-clue stellar-frame audit'));
elem('astroSection').value='';elem('astroQuery').value='Hemanta';elem('astroQuery').oninput();assert(!elem('astroFindCount').textContent.startsWith('0 /'));
call('astroBirths()');assert.equal(elem('astroBirthCount').textContent,D.births.length+' / '+D.births.length+' birth records');elem('astroWork').value='adh';elem('astroWork').onchange();assert(elem('astroBirthRows').innerHTML.includes('Adhyātma'));assert(!elem('astroBirthRows').innerHTML.includes('Vālmīki'));
call('astroVerses()');assert(elem('astroEvPager').innerHTML.includes(D.facts.length+' / '+D.facts.length));elem('astroEvSearch').value='SF01';elem('astroEvSearch').oninput();assert(elem('astroEvPager').innerHTML.includes('1 / '+D.facts.length));assert(elem('astroEvRows').innerHTML.includes('SF01'));
call('astroAudits()');assert.equal(elem('astroArtifactCount').textContent,D.astronomy.inventory.length+' / '+D.astronomy.inventory.length+' artifacts');elem('astroArtifactQuery').value='outer_layer_four_clues_candidates';elem('astroArtifactQuery').oninput();assert.equal(elem('astroArtifactCount').textContent,'1 / '+D.astronomy.inventory.length+' artifacts');assert(elem('astroArtifactBody').innerHTML.includes('download'));
for(const k of ['charts','outer','propagation','obliquity','frame','four-clues','coverage']){try{call('research('+JSON.stringify(k)+')');assert(content().includes('<h1>'));}catch(e){throw new Error(k+': '+e.message)}}
call("research('obliquity')");assert(content().includes('four-clue inverse audit')&&content().includes('3°20′–28°40′'));elem('obWitness').value='2';elem('obWitness').onchange();assert(elem('obEvidence').innerHTML.includes('Śarad'));
call("research('stellar-sequence')");assert(content().includes('Stellar sequence & motion')&&content().includes('160°00′–185°20′'));elem('stellarWitness').value='Ānanda SAT';elem('stellarWitness').onchange();assert(elem('stellarRows').innerHTML.includes('श्रवण'));assert(!elem('stellarRows').innerHTML.includes('Vālmīki CE'));
call("research('frame-context')");assert(content().includes('Four-lead frame geometry')&&content().includes('10:1'));elem('fcWitness').value='Adhyātma';elem('fcWitness').onchange();assert(elem('fcRows').innerHTML.includes('false segmentation'));assert(!elem('fcRows').innerHTML.includes('Vālmīki CE'));
call("research('horizon-motion')");assert(content().includes('Horizon &amp; diurnal motion')&&content().includes('140°'));elem('hmWitness').value='Adhyātma';elem('hmWitness').onchange();assert(elem('hmRows').innerHTML.includes('रात्रौ')&&!elem('hmRows').innerHTML.includes('Vālmīki CE'));
call("research('quantitative-motion')");assert(content().includes('Quantitative motion &amp; native clock')&&content().includes('4,404')&&content().includes('30 ghaṭīs'));elem('qmWitness').value='Ānanda SAT';elem('qmWitness').onchange();assert(elem('qmRows').innerHTML.includes('योजनानां सहस्रे')&&!elem('qmRows').innerHTML.includes('Vālmīki CE'));
console.log('Accordion, inverse chart and VM checks: 17 nav routes, overview, findings, independent birth filters, verse search, artifact search, seven retained specialist handlers passed.');

const pats=JSON.parse(D.audits['patterns.json']);
assert.equal((elem('nav').innerHTML.match(/href="#patterns\//g)||[]).length,7);
call("patterns('overview')");assert.equal(elem('patCount').textContent,pats.length+' / '+pats.length+' patterns');assert(elem('patRows').innerHTML.includes('#astronomy/verses/R03'));
elem('patWork').value='adh';elem('patWork').onchange();assert(elem('patRows').innerHTML.includes('Adhyātma'));assert(!elem('patRows').innerHTML.includes('#astronomy/verses/R03'));assert(elem('patRows').innerHTML.includes('Filtered provenance shown'));
call("patterns('derived')");assert.equal(elem('patCount').textContent,pats.filter(p=>p.category==='derived').length+' / '+pats.length+' patterns');elem('patQuery').value='4,404';elem('patQuery').oninput();assert(elem('patCount').textContent.startsWith('1 /'));
call("astroVerses('R03')");assert.equal(elem('astroEvSearch').value,'R03');assert(elem('astroEvPager').innerHTML.includes('1 / '+D.facts.length));
console.log('Patterns menu, classification, evidence links, work filter and source deep links passed.');

call("research('native-geometry')");assert(content().includes('15,750,000')&&content().includes('22,470.519661'));elem('ngWitness').value='ADH';elem('ngWitness').onchange();assert(elem('ngRows').innerHTML.includes('प्रहरार्धेन')&&!elem('ngRows').innerHTML.includes('NG59'));console.log('Native geometry evidence and conditional circuit checks passed.');

call("research('rajya-clues')");assert(content().includes('15,741,000')&&content().includes('0 — exact')&&content().includes('RG01')&&content().includes('5,617.629915'));assert.equal(JSON.parse(D.audits['rajya_five_clues_results.json']).hypotheses.filter(h=>h.residual===0).length,1);console.log('Rājya endpoint, scan and conditional time chart passed.');

call("research('reverse-engineering')");assert(content().includes('18,000')&&content().includes('Generic width match')&&content().includes('60–132°')&&content().includes('No intersection')&&content().includes('G45'));const rev=JSON.parse(D.audits['reverse_engineering_results.json']);assert.equal(rev.geometry.implied_initial_width,'100000');assert.equal(rev.calendar.shared_yoga_and_royal_moon.length,0);console.log('Reverse geometry, calendar inverse and source links passed.');

call("research('native-panchanga')");assert(content().includes('Kṛṣṇa Caturthī')&&content().includes('NP02')&&content().includes('63,704')===false);const np=JSON.parse(D.audits['native_panchanga_results.json']);assert.equal(np.actual.length,0);assert.equal(np.leave_tithi_out_pushya[0].half_index,36);assert.equal(np.keep_dasami.length,6);console.log('Native pañcāṅga print and exact cell audit passed.');

call("research('panchanga-models')");assert(content().includes('Śrīvatsa')&&content().includes('67/62')&&content().includes('63,704')&&content().includes('Āśvina Sunday'));console.log('Alternative rule discrimination and weekday context passed.');

call("research('aindra-witnesses')");assert(content().includes('ಇಂದ್ರಯೋಗೋ')&&content().includes('17,335')&&content().includes('10690/31')&&content().includes('620 fragment headings'));console.log('Indrayoga print witness, independent calendar and exact relative constraints passed.');
call("research('transit-audit')");assert(content().includes('Personal transits')&&content().includes('63,704')&&content().includes('5929/2511'));elem('trSearch').value='dasharatha';elem('trSearch').oninput();assert(elem('trRows').innerHTML.includes('Personal unnamed star'));assert.equal(JSON.parse(D.audits['personal_transit_audit_results.json']).character_index.length,976);console.log('Personal transit audit and independent character filter passed.');
call("research('five-grahas')");assert(content().includes('सोच्च-')&&content().includes('दशमे')&&content().includes('506*')&&content().includes('50 records preserved'));console.log('Critical apparatus and independent pāda comparison passed.');
call("research('ucca-semantics')");assert(content().includes('85')&&content().includes('63,704')&&content().includes('Received dark shared grid'));assert.deepEqual(JSON.parse(D.audits['ucca_semantic_audit_results.json']).cases.map(c=>c.upper_bound),[4,4,5]);console.log('Ucca semantics and conditional five-member bounds passed.');

call("research('co-rising')");assert(content().includes('Guru–Candra co-rising')&&content().includes('63,704')&&content().includes('79.2282'));const co=JSON.parse(D.audits['corising_geometry_results.json']);assert(co.synthetic.rising_derivatives_per_radian.every(x=>x>0)&&co.synthetic.tithi===9&&co.hits.length===15);console.log('Co-rising geometry fixture and source-local audit passed');

call("research('stellar-horizon')");assert(content().includes('63,704')&&content().includes('35 selected')&&content().includes('36 event graphs'));const sh=JSON.parse(D.audits['stellar_horizon_inverse_results.json']);assert(sh.candidate_reviews.length===51&&sh.events.every(e=>e.exact_ray_matches===0)&&sh.fixture.exact_two_pair_rotation_residual<1e-10&&sh.fixture.three_track_pole_error<1e-10);
console.log('Stellar horizon five clues, exact-ray admission and inverse fixture passed');
for(const [k,v] of Object.entries({g1l:'0',g1b:'0',s1l:'10',s1b:'0',g2l:'90',g2b:'0',s2l:'100',s2b:'0'}))elem('ray_'+k).value=v;
call('rayMatchCompute()');assert(elem('rayResult').innerHTML.includes('Pair separations agree')&&elem('rayResult').innerHTML.includes('10.00000000°'));
elem('ray_s2l').value='110';call('rayMatchCompute()');assert(elem('rayResult').innerHTML.includes('Exact rotation cannot'));
elem('ray_s2b').value='91';call('rayMatchCompute()');assert(elem('rayResult').textContent.includes('Latitude must'));
console.log('Ray comparator input, exact pair, mismatch and latitude validation passed');

call("research('multi-graha')");assert(content().includes('Conditional battle angular regions')&&content().includes('56°40′')&&content().includes('आहत्याङ्गारकस्तस्थौ')&&content().includes('<svg')&&content().includes('9 event groups'));const mg=JSON.parse(D.audits['multi_graha_inverse_results.json']);assert(mg.events.length===9&&mg.comparator.minimum_mars_sun==='170/3'&&mg.comparator.moon_step[1]==='80/3'&&mg.comparator.minimum_sun_mula==='170/3');console.log('Multi-graha exact bounds, variants, technical diagram and event independence passed');

call("research('p0-p6')");assert(content().includes('56°40′')&&content().includes('50 independent chart records')&&content().includes('32 subset tests')&&content().includes('21 assertions passed')&&content().includes('<svg'));
const inverse=JSON.parse(D.audits['p0_p6_inverse_results.json']),ilog=D.audits['p0_p6_inverse.log.jsonl'].trim().split('\n').map(JSON.parse);
assert.equal(inverse.P1.adh_bright_mesha.count,1);assert.equal(inverse.P2.royal_minimal_conflict_cores.length,3);assert.equal(inverse.P4.rank,0);assert.equal(inverse.P6.changed,0);assert.equal(inverse.errors,0);assert(ilog.every(x=>x.level!=='ERROR')&&ilog.at(-1).event==='COMPLETE');assert.equal(typeof elem('p0Log').onclick,'function');assert.equal(typeof elem('p0Runtime').onclick,'function');
call("for(let i=0;i<205;i++)atlasLog('INFO','fixture',{i})");assert.equal(call('atlasRuntimeLog.length'),200);assert.equal(call('atlasRuntimeLog[0].detail.i'),5);
console.log('P0–P6 exact results, source-linked chart table, logger, bounded runtime buffer and download handlers passed');

call("research('graha-frame')");assert(content().includes('Graha domains &amp; obliquity')&&content().includes('Jupiter, Mars, Saturn')&&content().includes('85.4111')&&content().includes('50 assertions passed')&&content().includes('<svg'));
const gf=JSON.parse(D.audits['graha_frame_inverse_results.json']),gflog=D.audits['graha_frame_inverse.log.jsonl'].trim().split('\n').map(JSON.parse);
assert.deepEqual(gf.received_both_fortnights,['Jupiter','Mars','Saturn']);assert.deepEqual(gf.cases[0].union.Mercury,[['0','120'],['270','360']]);assert(gf.frame.every(r=>r.identified_epsilon===null&&r.fixtures.every(f=>Math.abs(f.horizon_residual)<1e-12&&f.rising_derivative>0)));assert.equal(gf.changed,0);assert.equal(gf.errors,0);assert(gflog.every(r=>r.level!=='ERROR')&&gflog.at(-1).event==='COMPLETE');assert.equal(typeof elem('gfLog').onclick,'function');console.log('Graha projection, horizon fixtures, log and chart route passed');

call("research('rahu-ketu')");assert(content().includes('Rāhu–Ketu inverse')&&content().includes('216–240°')&&content().includes('168–192°')&&content().includes('34 assertions')&&content().includes('361 lexical matches')&&content().includes('<svg'));
const ni=JSON.parse(D.audits['node_inverse_results.json']),nl=D.audits['node_inverse.log.jsonl'].trim().split('\n').map(JSON.parse);
assert(ni.natal.every(x=>x.actual===null&&x.rahu_domain.join(',')==='0,360'));assert.equal(ni.geometry.ritual.azimuth_difference,45);assert.equal(ni.geometry.ritual.astronomical,false);assert.equal(ni.changed,0);assert.equal(ni.errors,0);assert(nl.every(x=>x.level!=='ERROR')&&nl.at(-1).event==='COMPLETE');assert.equal(typeof elem('nodeLog').onclick,'function');assert(fs.existsSync('docs/data/node_lexical_candidates.tsv.gz'));console.log('Independent node cases, phase inverse, ritual exclusion and logs passed');
call("astroVerses('NR03')");assert(elem('astroEvPager').innerHTML.includes('1 / '+D.facts.length));assert(elem('astroEvRows').innerHTML.includes('NR03 ·'));call("astroVerses('R03')");assert(elem('astroEvPager').innerHTML.includes('1 / '+D.facts.length));assert(!elem('astroEvRows').innerHTML.includes('NR03 ·'));console.log('Exact fact-ID collision regression fixed (R03 versus NR03)');
call("research('all-layers')");assert(content().includes('Integrated Earth–graha–stellar–Rāhu/Ketu')&&content().includes('29 assertions'));
const al=JSON.parse(D.audits['all_layers_inverse_results.json']),allog=D.audits['all_layers_inverse.log.jsonl'].trim().split('\n').map(JSON.parse);
assert.equal(al.cases.reduce((n,c)=>n+c.branches.length,0),11);assert.equal(al.changed,0);assert.equal(al.errors,0);assert(allog.every(x=>x.level!=='ERROR')&&allog.at(-1).event==='COMPLETE');
assert(elem('layerBody').innerHTML.includes('Test-only integrated point geometry')&&elem('layerBody').innerHTML.includes('<svg'));
const lay0=elem('layerBody').innerHTML;elem('layerEarth').value='1';elem('layerEarth').onchange();assert.notEqual(elem('layerBody').innerHTML,lay0);const lay1=elem('layerBody').innerHTML;elem('layerNode').value='1';elem('layerNode').onchange();assert.notEqual(elem('layerBody').innerHTML,lay1);
elem('layerCase').value='5';elem('layerCase').onchange();assert(elem('layerBody').innerHTML.includes('No feasible branch'));console.log('Integrated layer coordinate transformations, fixture selectors, and rejected branch handled');
call("research('lunar-event-clock')");
assert(content().includes('Subsequent lunar event clock')&&content().includes('<svg')&&content().includes('26°40′'));
const lc=JSON.parse(D.audits['lunar_event_clock_results.json']);
assert.equal(lc.rows.length,25);assert.equal(lc.changed,0);assert.equal(lc.errors,0);assert.deepEqual(lc.conditional_sector.forward_no_full_turn_open,['0','80/3']);
assert(elem('lunarRows').innerHTML.includes('LC25'));elem('lunarWitness').value='ce-2';elem('lunarWitness').onchange();assert(elem('lunarRows').innerHTML.includes('LC06')&&!elem('lunarRows').innerHTML.includes('LC07'));
assert(JSON.parse(D.audits['lunar_event_clock.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Lunar clock source grouping, interval and witness filter passed');
call("research('chronology-inverse')");
assert(content().includes('Chronological inverse · natal phase'));
const ci=JSON.parse(D.audits['chronology_inverse_results.json']);
assert.equal(ci.rows.length,28);assert.equal(ci.changed,0);assert.equal(ci.ananda[0].manohara_compatible,1368);
assert(elem('chronResult').innerHTML.includes('91.4839')&&elem('chronResult').innerHTML.includes('Rejected')&&elem('chronResult').innerHTML.includes('<svg'));
elem('chronAge').value='1';elem('chronAge').onchange();assert(elem('chronResult').innerHTML.includes('1152'));
elem('chronPhase').value='dark';elem('chronPhase').onchange();assert(elem('chronResult').innerHTML.includes('Not applicable'));
elem('chronWitness').value='ADH';elem('chronWitness').onchange();assert(elem('chronRows').innerHTML.includes('CI13')&&!elem('chronRows').innerHTML.includes('CI14'));
assert(JSON.parse(D.audits['chronology_inverse.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Joint chronological inverse, age/phase sensitivities, chart, full event domains and independent witness filter passed');
call("research('marriage-exile')");
const me=JSON.parse(D.audits['marriage_exile_inverse_results.json']);
assert.equal(me.rows.length,36);assert.equal(me.changed,0);assert.deepEqual(me.age_tests.filter(x=>x.full_exit).map(x=>x.lunations),[298,310]);
assert(content().includes('Marriage &amp; exile inverse')&&content().includes('93.6318')&&content().includes('76.9652')&&elem('mePlot').innerHTML.includes('<svg'));
elem('meWitness').value='AN_SAT';elem('meWitness').onchange();assert(elem('meRows').innerHTML.includes('ME23')&&!elem('meRows').innerHTML.includes('ME01'));
assert(JSON.parse(D.audits['marriage_exile_inverse.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Marriage/exile source local phase, age and offset sensitivities passed');
call("research('wedding-month')");
const wm=JSON.parse(D.audits['wedding_month_inverse_results.json']);
assert.equal(wm.rows.length,24);assert(wm.rows.every(r=>r.tests.some(t=>t.branches.length)));
assert(wm.margasirsa_pancami.every(r=>!r.compatible));assert(content().includes('<svg')&&elem('wmRows').innerHTML.includes('Margasirsa'));
elem('wmW').value='VAL_REC';elem('wmW').onchange();assert(elem('wmRows').innerHTML.includes('153'));
assert(JSON.parse(D.audits['wedding_month_inverse.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Wedding-month phase matrix, witness selector, rejection and chart passed');
call("research('natal-backtrack')");
const nb=JSON.parse(D.audits['natal_backtrack_results.json']);
assert.equal(nb.rows.length,24);assert.deepEqual(nb.rows.filter(r=>!r.branches.length).map(r=>r.month),['Sravana','Pausa']);
assert.deepEqual(nb.brothers[1].tithis,[9,10]);assert.deepEqual(nb.brothers[2].tithis,[10,11]);
assert(elem('nbPlot').innerHTML.includes('80.9254')&&elem('nbPlot').innerHTML.includes('<svg'));
elem('nbK').value='310';elem('nbK').onchange();assert(elem('nbPlot').innerHTML.includes('91.6716'));
assert(JSON.parse(D.audits['natal_backtrack.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Natal backtrack joint calendars, sibling ranges and graha selector passed');
call("research('planet-motion')");
const pm=JSON.parse(D.audits['planet_motion_bridge_results.json']);
assert.equal(pm.contexts.length,12);assert.deepEqual(pm.families[0].tests.map(t=>t.exact_mercury_moon_possible),[true,true,false,false]);assert.deepEqual(pm.families[0].tests[1].birth.padas,[4]);
assert(elem('pmPlot').innerHTML.includes('<svg')&&elem('pmPlot').innerHTML.includes('91.4994'));
elem('pmK').value='310';elem('pmK').onchange();assert(elem('pmPlot').innerHTML.includes('64.2009'));
elem('pmW').value='VAL_REC';elem('pmW').onchange();assert(elem('pmVerses').innerHTML.includes('2.41.11'));
assert(JSON.parse(D.audits['planet_motion_bridge.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Planet motion bridge exact contact, co-rise geometry and source selector passed');
call("research('corise-latitude')");
const cl=JSON.parse(D.audits['corise_latitude_inverse_results.json']);
assert(cl.cases.filter(r=>r.compatible).length===4&&cl.actual_epsilon===null);
assert(elem('clPlot').innerHTML.includes('<svg')&&elem('clPlot').innerHTML.includes('1.6068'));
elem('clCase').value='298:1/4';elem('clCase').onchange();assert(elem('clPlot').innerHTML.includes('1.6406')&&elem('clPlot').innerHTML.includes('83.9123'));
assert(cl.cases.filter(r=>r.compatible).every(r=>r.synthetic_fixtures.every(f=>Math.max(...f.residuals.map(Math.abs),Math.abs(f.coronation_sunrise_residual))<1e-12&&Math.min(...f.rising,f.coronation_rising_derivative)>0)));
assert(JSON.parse(D.audits['corise_latitude_inverse.log.jsonl'].trim().split('\n').at(-1)).event==='COMPLETE');console.log('Correlated co-rise latitude and free obliquity fixtures passed');
call("research('site-location')");
const gl=JSON.parse(D.audits['site_location_inverse_results.json']);
assert.equal(gl.records.length,21);assert.equal(gl.actual_latitude,null);assert.equal(gl.actual_epsilon,null);
assert(elem('geoRoutes').innerHTML.includes('R_1.005.007')&&elem('geoRoutes').innerHTML.includes('<svg'));
elem('geoWitness').value='ANANDA';elem('geoWitness').onchange();assert(elem('geoRoutes').innerHTML.includes('23.96')&&elem('geoRoutes').innerHTML.includes('New confluence'));
elem('geoWitness').value='ADH';elem('geoWitness').onchange();assert(elem('geoRoutes').innerHTML.includes('2.5.60')&&!elem('geoRoutes').innerHTML.includes('R_1.005.007'));
elem('geoCap').value='5';elem('geoCap').onchange();assert(elem('geoPlot').innerHTML.includes('53.9123')&&elem('geoPlot').innerHTML.includes('<svg'));
assert.equal(JSON.parse(D.audits['site_location_inverse.log.jsonl'].trim().split('\n').at(-1)).event,'COMPLETE');console.log('Location sources, independent route graphs and latitude frontier passed');
call("research('sita-manifestations')");
const sm=JSON.parse(D.audits['sita_manifestation_audit_results.json']);
assert.equal(sm.records.length,22);assert.equal(sm.tracks.length,11);assert.equal(sm.natal_changes,0);assert.equal(sm.earlier_heard_kalpas,null);
assert(elem('sitaTrack').innerHTML.includes('<svg')&&elem('sitaVerses').innerHTML.includes('R_7.017.031'));
elem('sitaW').value='ADH';elem('sitaW').onchange();assert(elem('sitaVerses').innerHTML.includes('रामायणानि')&&!elem('sitaVerses').innerHTML.includes('R_7.017.031'));
elem('sitaW').value='AN_SAT';elem('sitaW').onchange();assert(elem('sitaVerses').innerHTML.includes('तुर्यवेलायां'));
assert.equal(sm.duration_raw_ratio,3000);
assert.equal(JSON.parse(D.audits['sita_manifestation_audit.log.jsonl'].trim().split('\n').at(-1)).event,'COMPLETE');
console.log('Sītā independent timelines, source filtering, Sanskrit verses and unknown chronology checks passed');
call("research('kalpa-coordinates')");
const kc=JSON.parse(D.audits['kalpa_coordinate_audit_results.json']);
assert.equal(kc.records.length,27);assert.equal(kc.tracks.length,5);assert.equal(kc.natal_changes,0);
assert.deepEqual(kc.tracks.map(t=>t.kalpa),[null,null,null,null,'Sārasvata']);
assert.deepEqual(kc.tracks.map(t=>t.cycle),[null,null,28,null,null]);
assert(kc.tracks.every(t=>t.manvantara===null));assert.equal(kc.absolute_birth_year,null);
assert(elem('kcPlot').innerHTML.includes('<svg')&&elem('kcVerses').innerHTML.includes('R_2.102.005'));
elem('kcW').value='ADH';elem('kcW').onchange();assert(elem('kcVerses').innerHTML.includes('ष्टाविंशतिपर्यये')&&!elem('kcVerses').innerHTML.includes('R_2.102.005'));
elem('kcW').value='BHUSUNDI';elem('kcW').onchange();assert(elem('kcPlot').innerHTML.includes('Sārasvata')&&elem('kcVerses').innerHTML.includes('कल्पं सारस्वतं प्राप्य'));
assert.equal(JSON.parse(D.audits['kalpa_coordinate_audit.log.jsonl'].trim().split('\n').at(-1)).event,'COMPLETE');
console.log('Independent Kalpa coordinate audit, unknowns, Sārasvata distinction and witness filters passed');

call("research('bhusundi-authentication')"); assert(content().includes("22")&&content().includes("30")&&content().includes("पुनर्वसौ")&&content().includes("<svg")); assert.equal(S.filter(s=>s.id.startsWith("bhu-")).length,29); console.log("Bhūśuṇḍi source coverage and independent chart passed");
const catalog=JSON.parse(D.audits['ramayana_index.json']).entries;
assert.equal(new Set(catalog.map(x=>x.id)).size,catalog.length);
assert(catalog.every(x=>/^(https:\/\/|#)/.test(x.url)));
assert.equal(catalog.filter(x=>x.chart).length,4);
for(const [k] of call('indexTopics')){call('ramayanaIndex('+JSON.stringify(k)+')');assert(elem('riRows').innerHTML.length>70,k)}
call("ramayanaIndex('all')");elem('riQuery').value='Bhusundi';elem('riQuery').oninput();assert(elem('riRows').innerHTML.includes('#bhu/births'));
elem('riReset').onclick();assert(elem('riCount').textContent.startsWith('122 '));
call("ramayanaIndex('names')");assert(elem('riCount').textContent.startsWith('30 ')&&elem('riRows').innerHTML.includes('116.70'));
call("ramayanaIndex('coverage')");assert(elem('riCount').textContent.startsWith('151 '));
call("ramayanaIndex('purana')");elem('riStatus').value='Embedded narrative';elem('riStatus').onchange();assert(elem('riRows').innerHTML.includes('Garuḍa')&&!elem('riRows').innerHTML.includes('Mārkaṇḍeya'));
console.log('Rāmāyaṇa index, Sanskrit catalogue, search, filters and coverage passed');

call("ramayanaIndex('all')");for(const q of ['adbhuta ramayana','अद्भुतरामायणम्']){elem('riQuery').value=q;elem('riQuery').oninput();assert(elem('riCount').textContent.startsWith('1 '));}
const survey=JSON.parse(D.audits['ramayana_survey.json']).sources;
assert.equal(Object.keys(survey[4].works).length,108);
assert.equal(survey.slice(0,4).reduce((n,g)=>n+Object.values(g.works)[0].units,0),20335);
assert(D.births.length>=51);

const independent=JSON.parse(D.audits['independent_ramayanas.json']);
assert.deepStrictEqual(independent.rows.map(r=>r.id),catalog.map(r=>r.id));
assert.equal(independent.rows.length,122);
for(const [name,n] of Object.entries(independent.classes))
 assert.equal(independent.rows.filter(r=>r.classification===name).length,n);
const atRC=n=>independent.rows[n-1];
for(const r of independent.rows){
 assert(r.decision&&independent.classes[r.classification]&&/^(https:\/\/|#)/.test(r.source));
 assert(r.refs.every(id=>D.facts.some(f=>f.fact_id===id)));
 assert(r.events.every(e=>e.mahayuga===null&&e.manvantara===null));
 if(r.classification==='Catalogue label')assert.equal(r.events.length,0);
}
assert.deepStrictEqual(atRC(4).events.map(e=>e.ordinal),[null,22,26,30]);
assert.equal(atRC(2).events[0].counted,'paryāya');
assert.equal(atRC(5).events.length,0);
assert.deepStrictEqual(independent.rows.filter(r=>r.events.some(e=>e.ordinal===24)).map(r=>r.id),['RC046','RC056','RC057','RC064','RC067']);
assert.deepStrictEqual(independent.rows.filter(r=>r.events.some(e=>e.ordinal===24&&e.phase==='Tretā')).map(r=>r.id),['RC064','RC067']);
assert.equal(atRC(119).events[0].ordinal,null);
assert.equal(require('crypto').createHash('sha256').update(fs.readFileSync('data/verse-register/individual_birth_register.tsv','utf8').split('\n').slice(0,52).join('\n')+'\n').digest('hex'),'2a6f3f10f78ce20392e90d5d25a7a8fe48e28ce04b628c2560125716ae9c5874');
call("research('independent-ramayanas')");
assert(elem('icCount').textContent.startsWith('6 records')&&elem('icRows').innerHTML.includes('IC07'));
elem('ic24').onclick();assert(elem('icCount').textContent.startsWith('5 records')&&elem('icTable').innerHTML.includes('Vāyu'));
elem('icReset').onclick();assert(elem('icCount').textContent.startsWith('122 records'));
elem('icQuery').value='moksopaya';elem('icQuery').oninput();assert(elem('icRows').innerHTML.includes('IC04'));
elem('icReset').onclick();elem('icKind').value='Catalogue label';elem('icKind').onchange();assert(elem('icCount').textContent==='30 records · 0 event rows');
console.log('122 chronology records, local numerals, linked Sanskrit and birth register integrity passed');
elem('icNatal').onclick();
assert(elem('icCount').textContent.startsWith('7 records'));
assert.equal(independent.natal.length,10);
assert(independent.natal.every(n=>n[3].split(' ').every(id=>atRC(Number(n[0].slice(0,3))).refs.includes(id))));
assert(elem('icCharts').innerHTML.includes('Ketu in Mithuna')&&elem('icCharts').innerHTML.includes('Bhānuputra'));
elem('icQuery').value='RC021';elem('icQuery').oninput();
assert(elem('icRows').innerHTML.includes('रविभौमगुरु')&&!elem('icCharts').innerHTML.includes('Śukra in Mīna'));
console.log('Supplementary literary charts and cross-work isolation passed');
ctx.location.hash='#astronomy/independent-ramayanas/literary';call('independentRamayanas()');assert(elem('icCharts').innerHTML.includes('Ketu in Mithuna'));
ctx.location.hash='#astronomy/independent-ramayanas/24';call('independentRamayanas()');assert(elem('icCount').textContent.startsWith('5 records'));

// §72 keeps works, witnesses, recurrences and text counts at different levels.
const seven=JSON.parse(D.audits['seven_traditions.json']);
assert.deepStrictEqual(seven.rows.map(r=>r.id),catalog.slice(0,7).map(r=>r.id));
assert.deepStrictEqual(seven.rows.filter(r=>r.kalpa).map(r=>r.kalpa),['Sārasvata']);
assert(seven.rows.every(r=>r.mahayuga===null && r.manvantara===null));
const allowedWitnesses=[['VAL_CE','VAL_REC'],['ADH'],['AN_SAT','AN_PR'],['BHUSUNDI'],['ADBHUTA_RAM'],['YV','MOKSOPAYA'],['VEDANTA_RAM']];
const refSet=new Set();
for(const [i,r] of seven.rows.entries()){
 for(const id of r.refs){
  const f=D.facts.find(f=>f.fact_id===id);
  assert(f&&allowedWitnesses[i].includes(f.witness),r.id+' '+id);
  assert(!refSet.has(id)&&seven.links[id].startsWith('https://'),id);
  refSet.add(id);
 }
}
assert.equal(refSet.size,51);
assert.equal([...refSet].filter(k=>/^SE\d\d$/.test(k)).length,24);
assert.deepStrictEqual(seven.cases.map(c=>c.ordinal),[22,26,30]);
assert(seven.cases.every(c=>c.refs.every(id=>seven.rows[3].refs.includes(id))));
assert.deepStrictEqual(seven.counts.map(c=>c[0]),['12','7','11']);
ctx.location.hash='#astronomy/seven-traditions';
call("research('seven-traditions')");
assert.equal(elem('svCount').textContent,'7 of 7 traditions · 51 evidence records');
assert(content().includes('Triyugā')&&content().includes('30 − 22'));
for(const [n,r] of seven.rows.entries()){
 elem('svSelect').value=r.id;elem('svSelect').onchange();
 const out=elem('svCards').innerHTML;
 assert.equal((out.match(/<article/g)||[]).length,1);
 assert(r.refs.every(k=>out.includes('#astronomy/verses/'+k)));
 assert(allowedWitnesses[n].length);
}
elem('svClear').onclick();elem('svQuery').value='Moksopaya';elem('svQuery').oninput();
assert(elem('svCount').textContent.startsWith('1 of 7')&&elem('svCards').innerHTML.includes('RC006'));
ctx.location.hash='#astronomy/seven-traditions/RC003';call("sevenTraditions()");
assert(elem('svCards').innerHTML.includes('कल्पभेदाज्जाताः')&&!elem('svCards').innerHTML.includes('त्रेतामुखे'));
call("astroFindings('72')");assert.equal(elem('astroSection').value,'72');
console.log('Seven traditions, evidence isolation, local numbers and chapter links passed');

// §73 preserves the byte-identical 51-row prefix and adds three reports.
assert.equal(D.births.length,55);
assert.deepStrictEqual(D.births.slice(51,54).map(b=>b.nakshatra),['Aśvinī','Bhadrā (bhadrākhya)','unknown']);
assert(D.births.slice(51,54).every(b=>b.witness==='BHUSUNDI'&&b.lagna==='unknown'));
const sp=JSON.parse(D.audits['sarasvata.json']);
const spModelResult=JSON.parse(D.audits['three_layer/sarasvata_results.json']);
assert.deepStrictEqual(spModelResult.numbers,[22,26,30]);
assert.deepStrictEqual(spModelResult.common_origin_differences,[4,4]);
assert.strictEqual(spModelResult.selected_manu,null);
assert.strictEqual(spModelResult.calendar_gaps,null);
assert.strictEqual(spModelResult.selected_mahayuga,null);
assert.strictEqual(spModelResult.distinct_birth_count,null);
assert.equal(spModelResult.reset_slots.length,14);
assert.equal(sp.groups.length,5);
assert.equal(sp.works.length,7);
assert.equal(Object.keys(sp.links).length,39);
call("research('sarasvata')");
assert(content().includes('Three promises in Sārasvata')&&content().includes('Aśvinī'));
for(const [id,link] of Object.entries(sp.links)){
 assert(link.startsWith('https://')&&elem('spEvidence').innerHTML.includes(link));
 assert(D.facts.some(f=>f.fact_id===id));
}
elem('spQuery').value='षड्विंशके';elem('spQuery').oninput();
assert(elem('spEvidence').innerHTML.includes('SP01')&&elem('spCount').textContent.startsWith('1 of'));
elem('spQuery').value='';elem('spGroup').value='4';elem('spGroup').onchange();
assert(elem('spEvidence').innerHTML.includes('SP19')&&!elem('spEvidence').innerHTML.includes('SP01'));
for(const [i,k] of ['open','index steps','slot 1','14 Manu'].entries()){
 elem('spModel').value=String(i);elem('spModel').onchange();assert(elem('spAnswer').textContent.includes(k));
}
console.log('Sārasvata checks, 39 references, independent reports and four counter views passed.');

// §74. Preserve independent witnesses and test the interactive comparison.
const tr=JSON.parse(D.audits['recurrence.json']);
assert.equal(D.births[54].person,'makaradhvaja');
assert.equal(D.births[54].tithi,'unknown');
assert.equal(D.births[54].witness,'AN_PR');
assert.equal(tr.works.length,7);
assert.deepStrictEqual(tr.promises,sp.promises);
call("research('recurrence')");
assert.equal(Object.keys(tr.links).length,36);
assert(elem('trCount').textContent.startsWith('36 of 36'));
for(const [i,n] of [3,17,5,12].entries()){
 elem('trModel').value=String(i);elem('trModel').onchange();
 assert.equal((elem('trScale').innerHTML.match(/trOn/g)||[]).length,n);
 assert.equal((elem('trScale').innerHTML.match(/trAnchor/g)||[]).length,3);
}
elem('trGroup').value='3';elem('trGroup').onchange();
assert(elem('trSources').innerHTML.includes('TR19')&&!elem('trSources').innerHTML.includes('TR11'));
elem('trFind').value='राघवो मकरध्वजम्';elem('trFind').oninput();
assert(elem('trCount').textContent.startsWith('1 of 36'));
call("astroFindings('74')");assert.equal(elem('astroSection').value,'74');
console.log('§74 destinations, independent origin, filters and conditional Tretā chart passed.');

// §75. Distinguish co-occurrence, complete events and the two actor pairings.
const hx=JSON.parse(D.audits['patala.json']);
const hxModel=JSON.parse(D.audits['three_layer/patala_results.json']);
assert.deepStrictEqual(hxModel.complete_episodes,[]);
assert.deepStrictEqual(hxModel.teller_conflicts,[true,true]);
assert.equal(hxModel.ring_to_kalpa_mapping,null);
assert.equal(hxModel.screen.joint,hx.matches.length);
call("research('patala')");
assert.equal(hxModel.source_count,58);
assert(elem('hxCount').textContent.startsWith('58 of 58'));
for(const [i,n] of [3,1,0,1,2,0].entries()){
 elem('hxStep').value=i===5?'all':String(i);elem('hxStep').onchange();
 assert(elem('hxMatch').textContent.startsWith(n+' of 8'));
}
assert(elem('hxTable').innerHTML.includes('No complete scene'));
assert(elem('hxBattles').innerHTML.indexOf('Rāmopākhyāna')<elem('hxBattles').innerHTML.indexOf('Vālmīki CE'));
elem('hxPair').value='1';elem('hxPair').onchange();
assert(elem('hxBattles').innerHTML.indexOf('Rāmopākhyāna')>elem('hxBattles').innerHTML.indexOf('Vālmīki CE'));
elem('hxGroup').value='0';elem('hxGroup').onchange();elem('hxFind').value='बहुमुद्रादर्शनं';elem('hxFind').oninput();
assert(elem('hxCount').textContent.startsWith('1 of 58')&&elem('hxSources').innerHTML.includes('HX02'));
call("astroFindings('75')");assert.equal(elem('astroSection').value,'75');
console.log('§75 five-element chart, actor comparison, Sanskrit search and evidence links passed.');

// §76. Calendar closure and two independent recurrence readings.
const tk=JSON.parse(D.audits['three_layer/kalpa_counts_results.json']);
assert.equal(tk.exact_incarnations,null);
assert.equal(tk.local_ordinal,450);
assert.equal(tk.slots*tk.cycle+tk.junctions*tk.ages[0][4],12000000);
assert.deepStrictEqual(tk.rows[2].slice(1),[18000,252000,270000,18000000,18000,17892000]);
call("research('kalpa-counts')");
assert(elem('tkCount').textContent.startsWith('42 of 42'));
assert(elem('tkResults').innerHTML.includes('17,892,000'));
for(const [i,n] of ['994','357,840','17,892,000','17,898,958','35,784,000'].entries()){
 elem('tkSpan').value=String(i);elem('tkSpan').onchange();
 assert(elem('tkResults').innerHTML.includes(n));
}
elem('tkGroup').value='2';elem('tkGroup').onchange();
assert(elem('tkCount').textContent.startsWith('7 of 42'));
elem('tkFind').value='प्रतित्रेत';elem('tkFind').oninput();
assert(elem('tkCount').textContent.startsWith('1 of 42')&&elem('tkSources').innerHTML.includes('TR02'));
call("astroFindings('76')");assert.equal(elem('astroSection').value,'76');
console.log('§76 calendar closure, scenarios, Sanskrit filters and ledger passed.');

// §77. A junction occupies time without adding a Tretā.
assert.deepStrictEqual(tk.delta,[7,98,105,7000,7,6958]);
assert.deepStrictEqual(tk.sandhi_audit[3].slice(1),[18007000,270105,108042,17898958]);
assert.deepStrictEqual(tk.branches.map(r=>r.slice(1)),[[0,18000,18001,17892000],[7,18007,18008,17898958]]);
call("research('kalpa-counts')");
assert(content().includes('kurma-5-22-23.jpg')&&content().includes('visnu-1-3-26-27.jpg'));
assert(content().includes('18,008')&&content().includes('आदिमः'));
for (const [i,r] of tk.sandhi_audit.entries()){
 assert.equal(r[1]-r[3],r[4]);assert.equal(r[2]*4800,r[3]*12000);
 elem('tkSpan').value=String(i);elem('tkSpan').onchange();
 assert(elem('tkResults').innerHTML.includes(r[3].toLocaleString('en-US')+' in junction time'));
}
elem('tkGroup').value=String(JSON.parse(D.audits['kalpa_counts.json']).groups.findIndex(g=>g[1].includes('TK20')));
elem('tkFind').value='आदिमः';elem('tkGroup').onchange();
assert(elem('tkSources').innerHTML.includes('TK20')&&elem('tkCount').textContent.startsWith('1 of 42'));
call("astroFindings('77')");assert.equal(elem('astroSection').value,'77');
console.log('§77 manuscript, ordinal branches, independent junction totals and search passed.');

// §78. Separate editor reports, public inventory records and verified leaves.
assert.equal(tk.verified_target_leaves,0);
assert.strictEqual(tk.common_ordinal,null);
const tkw=JSON.parse(D.audits['kalpa_counts.json']);
assert.deepStrictEqual(tkw.targets.map(w=>w.shelf),['110/19129','16 of 1873–74']);
assert(tkw.targets.every(w=>w.ordinal===null&&!w.leaf_verified));
call("research('kalpa-counts')");
for(const word of ['GBMPUOBORKGM020435','110/19129','0 of 2 original leaves verified','आदिमः','अग्रजः','व्यतीतः','सोऽन्तिमः','kurma-apparatus-40.jpg','kurma-siglum-m1.jpg','kurma-catalogue-de9.jpg']) assert(content().includes(word),word);
elem('tkGroup').value=String(tkw.groups.findIndex(g=>g[1].includes('TK25')));
elem('tkFind').value='';elem('tkGroup').onchange();
assert(elem('tkCount').textContent.startsWith('6 of 42'));
elem('tkFind').value='सोऽन्तिमः';elem('tkFind').oninput();
assert(elem('tkSources').innerHTML.includes('TK26')&&!elem('tkSources').innerHTML.includes('TK25'));
call("astroFindings('78')");assert.equal(elem('astroSection').value,'78');
console.log('§78 witness attribution, shelfmarks, digitization status and chapter controls passed.');

// §79. A speaker is not necessarily an addressee. Keep search leads separate.
const pm69=JSON.parse(D.audits['purana_mantras.json']),pscan=JSON.parse(D.audits['purana_candidates.json']);
assert.equal(pm69.parallel.length,9);assert.equal(pm69.natal.length,7);
assert.equal(pm69.rows.length,102);assert.equal(new Set(pm69.rows.slice(0,92).map(x=>x.name)).size,72);
assert.equal(pscan.scope.reduce((n,s)=>n+s[4],0),pscan.candidates.length);
assert.equal(pscan.candidates.length,562);
for(const row of pm69.rows){
 const f=D.facts.find(f=>f.fact_id===row.id);
 assert(f&&f.original_sanskrit_key===row.sa&&row.sa.length>0,row.id);
 assert(row.ids.every(id=>D.aliases.some(a=>a.candidate_id===id)),row.id);
}
call("research('purana-mantras')");
assert(elem('pmCount').textContent.startsWith('102 of'));
elem('pmRama').onclick();assert.equal(elem('pmCount').textContent,'2 of 102 records');
for(const word of ['महाभागाय','mahā-rājāya'])assert(elem('pmList').innerHTML.includes(word));
elem('pmBook').value='Bhāgavata';elem('pmBook').onchange();assert.equal(elem('pmCount').textContent,'1 of 102 records');
elem('pmClear').onclick();elem('pmFind').value='मनसादेव्यै';elem('pmFind').oninput();assert.equal(elem('pmCount').textContent,'2 of 102 records');
elem('pmRaw').value='मनसादेव्यै';elem('pmRaw').oninput();assert(elem('pmLeads').innerHTML.includes('/09/48.md'));
call("astroFindings('79')");assert.equal(elem('astroSection').value,'79');
console.log('§79 prayers, chronology, Sanskrit, aliases and search controls passed.');

// §80. Every prior hit must map to one full block. A timing cue alone cannot date a mantra.
const ms70=JSON.parse(D.audits['mantra_chronology.json']),o70=JSON.parse(D.audits['om_review.json']);
const broad70=JSON.parse(zlib.gunzipSync(fs.readFileSync('docs/data/mantra_search.json.gz')));
assert.equal(o70.review.length,562);
assert.equal(new Set(o70.review.map(r=>r[2])).size,559);
o70.review.forEach(([c,label,s,b,a,f,r],i)=>{
 assert(c in o70.classes && s.includes(pscan.candidates[i][3]),i+1);
 if(r)assert.equal(s,o70.review[r-1][2]);
});
assert.equal(o70.review.filter(x=>x[0]==='C').length,41);
assert.equal(o70.review.filter(x=>x[5]==='same').length,1);
assert.equal(broad70.length,29987);assert.equal(o70.stats.length,27);
for(const [work,,,marked,unmarked,same,near]of o70.stats){
 const scoped=broad70.filter(x=>x[0]===work);
 assert.equal(scoped.length,unmarked);assert.equal(scoped.filter(x=>x[4]==='same').length,same);
 assert.equal(scoped.filter(x=>x[4]).length,near);
}
assert.deepStrictEqual(ms70.screen.map(r=>r.slice(1,7)),broad70.filter(x=>x[4]==='same'));
assert.equal(ms70.screen.length,94);assert.equal(ms70.manus.length,14);
assert.equal(ms70.records.length,129);
for(const r of ms70.records){
 const f=D.facts.find(f=>f.fact_id===r.id);
 assert(f&&f.original_sanskrit_key===r.sa,r.id);assert(r.people.every(k=>D.aliases.some(a=>a.candidate_id===k)));
}
assert(ms70.records.slice(0,22).every(x=>!/[ॐ]|ओं/.test(x.sa)&&x.sa.includes('विद्महे')));
assert.equal(ms70.records[15].manu,'—');
assert(ms70.records[31].yuga.includes('28th'));assert.equal(ms70.records[35].kalpa,'Padma');
call("research('mantra-survey')");
assert(elem('msCount').textContent.startsWith('129 of 129'));
elem('msGay').onclick();assert(elem('msCount').textContent.startsWith('22 of'));
elem('msNext').onclick();assert(elem('msList').innerHTML.includes('यमः'));
elem('msOpen').onclick();assert(elem('msCount').textContent.startsWith('2 of 94'));
elem('msMode').value='om';elem('msMode').onchange();
assert(elem('msCount').textContent.startsWith('562 of'));
elem('msQ').value='O396';elem('msQ').oninput();assert(elem('msList').innerHTML.includes('स्वायम्भुवस्य'));
elem('msRama').onclick();assert(elem('msList').innerHTML.includes('श्रीरामाय'));
call("astroFindings('80')");assert.equal(elem('astroSection').value,'80');
console.log('§80 562 original hits, 94 decisions, 27 search collections, registers and charts passed.');
// §81. Ordinals are compared only within their source lists.
call("research('kalpa-timeline')");
assert(elem('ktCount').textContent==='63 of 63');
assert(elem('ktEvidence').innerHTML.includes('एकोनत्रिंशकः'));
assert(elem('ktSelected').innerHTML.includes('Conflict'));
for(let i=1;i<=33;i++){
 elem('ktN').value=String(i);elem('ktN').onchange();
 assert(elem('ktSelected').innerHTML.includes('Position '+i+'<'));
 assert(!elem('ktEvidence').innerHTML.includes('undefined'));
}
elem('kt24').onclick();assert(elem('ktSelected').innerHTML.includes('Ākūti')&&elem('ktSelected').innerHTML.includes('Sāvitrī'));
elem('kt12').onclick();assert(elem('ktSelected').innerHTML.includes('Sārasvata'));
elem('kt26').onclick();assert(elem('ktEvidence').innerHTML.includes('वाराहस्तु'));
elem('ktQ').value='KT42';elem('ktQ').oninput();assert(elem('ktList').innerHTML.includes('मात्स्यो'));
call("astroFindings('81')");assert.equal(elem('astroSection').value,'81');
console.log('§81 names, sources, 33 selections and ordinal comparisons passed.');
// §82. Compare names without propagating a date from one work to another.
const reg72=JSON.parse(D.audits['office_register.json']),oc72=JSON.parse(D.audits['three_layer/office_results.json']);
assert.equal(reg72.manus.length,14);assert.equal(reg72.cycles.length,28);assert.equal(reg72.works.length,7);
assert.equal(reg72.manus.flatMap(x=>x.sages).length,98);
assert.deepEqual(oc72.overlaps.map((v,i)=>v===7?i+1:0).filter(Boolean),[7]);
assert.equal(Object.values(oc72.groups).flatMap(g=>g.hits).length,4);
assert(reg72.sources.every(s=>s.url.startsWith('https://')&&D.facts.some(x=>x.fact_id===s.id&&x.original_sanskrit_key===s.sa)));
assert.equal(oc72.natalChanges,0);
call("research('chronological-register')");
assert(elem('coBody').innerHTML.includes('Purandara'));
for(const [button,limit] of [['Manus',14],['Cycles',28],['Works',7]]){
 elem('co'+button).onclick();
 for(let n=1;n<=limit;n++){
  elem('coPick').value=String(n);elem('coPick').onchange();
  assert(elem('coBody').innerHTML.includes('lang="sa"'));
  assert(!elem('coBody').innerHTML.includes('undefined'));
  if(button==='Cycles'&&n===24)assert(elem('coBody').innerHTML.includes('व्यासो यक्षो')&&elem('coBody').innerHTML.includes('ṛkṣo'));
  if(button==='Cycles'&&n===10)assert(elem('coBody').innerHTML.includes('Bhṛgu')&&elem('coBody').innerHTML.includes('Name open'));
 }
}
elem('coSources').onclick();assert(elem('coCount').textContent==='181 of 181 records');
elem('coPerson').value='Śūlī';elem('coPerson').onchange();assert(elem('coList').innerHTML.includes('OS24'));
elem('coPerson').value='';elem('coQ').value='OR07';elem('coQ').oninput();assert(elem('coCount').textContent==='1 of 181 records');
call("astroFindings('82')");assert.equal(elem('astroSection').value,'82');
console.log('§82 passed 49 register selections, source integrity, variants and name search.');
// §83. Separate a local Tretā number from an assumed Manu.
call("research('treta-evidence')");
const tr73=JSON.parse(D.audits['treta_evidence.json']);
assert.equal(tr73.sources.length,67);
assert(tr73.sources.every(s=>D.facts.some(x=>x.fact_id===s.id&&x.original_sanskrit_key===s.sa)));
assert(elem('trProof').innerHTML.includes('सप्तविंशतिके'));
assert.equal(elem('trManu').value,'');assert(elem('trResult').textContent.includes('open'));
for(const [i,arr] of [tr73.cases,tr73.series,tr73.counts].entries()){
 arr.forEach((r,j)=>{elem('trEvent').value=i+'-'+j;elem('trEvent').onchange();
 assert(r[r.length-1].split(' ').every(k=>elem('trProof').innerHTML.includes(k+' · Sanskrit')));
 assert(!elem('trProof').innerHTML.includes('undefined'))})
}
for(const [m,s] of [['6','68 positions earlier'],['7','3 positions later'],['','order remains open']]){
 elem('trManu').value=m;elem('trManu').onchange();assert(elem('trResult').textContent.includes(s));
 assert.equal((elem('trChart').innerHTML.match(/class="trial"/g)||[]).length,m?1:0)
}
elem('trQ').value='सप्तविंशतिके';elem('trQ').oninput();assert.equal(elem('trN').textContent,'1 of 67 records');
call("astroFindings('83')");assert.equal(elem('astroSection').value,'83');
console.log('§83 passed 23 comparisons, Sanskrit search and conditional ordering.');
// §84 · No common origin assumed across the Kalpa series.
call("research('kalpa-timeline')");
const ka74=JSON.parse(D.audits['kalpa_review.json']);
assert.equal(ka74.rows.length,63);assert.equal(ka74.sources.length,12);
assert(ka74.sources.every(s=>D.facts.some(f=>f.fact_id===s.id&&f.original_sanskrit_key===s.sa)));
for(const [n,k] of [[18000,'Pitṛ'],[18001,'Śveta'],[18026,'Vārāha'],[18008,'Kandarpa']]){
 elem('kaDay').value=String(n);elem('kaDay').onchange();assert(elem('kaAnswer').textContent.includes('· '+k+'.'));
 assert.equal((elem('kaBar').innerHTML.match(/<span /g)||[]).length,30);
}
call("astroFindings('84')");assert.equal(elem('astroSection').value,'84');
console.log('§84 checked calendar comparisons, four scenarios and evidence.');
// §85. Verify every comparison, the search and all offsets against the Python log.
call("research('kalpa-names')");
const kn75=JSON.parse(D.audits['kalpa_names.json']);
assert.equal(kn75.sources.length,34);assert.equal(kn75.charts.length,8);
assert(kn75.sources.every(s=>D.facts.some(f=>f.fact_id===s.id&&f.original_sanskrit_key===s.sa)));
assert(elem('knProof').innerHTML.includes('प्रतिपद्ब्रह्मणो'));
for(const [i,n] of [9,7,4].entries())for(let j=0;j<n;j++){
 elem('knPick').value=i+'-'+j;elem('knPick').onchange();
 assert(elem('knProof').innerHTML.includes('lang="sa"')&&!elem('knProof').innerHTML.includes('undefined'));
}
const offsets75=D.audits['three_layer/kalpa_names_log.jsonl'].trim().split('\n').map(s=>JSON.parse(s)).filter(x=>x.event==='rotation');
assert.equal(offsets75.length,30);
for(const {detail:t} of offsets75){
 elem('knShift').value=String(t.offset);elem('knShift').onchange();
 assert(elem('knResult').textContent.includes(t.boundary.slice(0,2).join(' → ')+'. Vārāha falls on day '+t.position+'.'));
 assert.equal((elem('knMonth').innerHTML.match(/<span /g)||[]).length,30)
}
elem('knQuery').value='रामो जातः परात्परः';elem('knQuery').oninput();assert(elem('knCount').textContent.startsWith('1 of '));
call("astroFindings('85')");assert.equal(elem('astroSection').value,'85');
console.log('§85 passed 20 comparisons, 30 rotations and Sanskrit search.');
// §86. The third count has no restart. Test each relative phase and proof link.
call("research('kalpa-scopes')");
const kx76=JSON.parse(D.audits['kalpa_scopes.json']);
assert.equal(kx76.sources.length,40);
assert.deepEqual(kx76.charts,kn75.charts);
assert(elem('kxProof').innerHTML.includes('तदाप्रभृति'));
for(const [i,n] of [10,18,4,5].entries()){
 assert.equal(kx76.groups[i].length,n);
 for(let j=0;j<n;j++){
  elem('kxPick').value=i+'-'+j;elem('kxPick').onchange();
  const body=elem('kxProof').innerHTML;
  assert(!body.includes('undefined')&&kx76.groups[i][j].at(-1).split(' ').every(s=>body.includes(s)))
 }
}
const phases76=D.audits['three_layer/kalpa_scopes_log.jsonl'].trim().split('\n').map(s=>JSON.parse(s)).filter(x=>x.event==='phase');
assert.equal(phases76.length,6);
for(const {detail:t} of phases76){
 elem('kxShift').value=String(t.r);elem('kxShift').onchange();
 assert(elem('kxHits').textContent.startsWith(t.labels.length+' of 4'));
 assert.equal((elem('kxMonth').innerHTML.match(/<span /g)||[]).length,90);
 for(const n of [1,33,34,90,18000,18001,18003]){
  elem('kxDay').value=String(n);elem('kxDay').onchange();
  const result=elem('kxResult').textContent;
  assert(result.includes('Bhaviṣya '+(1+(n-1+t.r)%18)+' ')&&result.includes('Matsya '+(1+(n-1)%30)+' '));
  assert.equal(result.includes('outside displayed'),n>33)
 }
}
elem('kxQuery').value='KX39';elem('kxQuery').oninput();assert(elem('kxAll').innerHTML.includes('वाल्मीकिना'));
call("astroFindings('86')");assert.equal(elem('astroSection').value,'86');
console.log('§86 passed 37 comparisons, six shifts, day boundaries and source checks.');
// §90. Each source keeps its own text and optional conditional mapping.
call("research('exaltation-charts')");
const e90=JSON.parse(D.audits['exaltation_charts_v190.json']);
assert.equal(e90.cases.length,10);assert.equal(e90.parameters.length,7);
assert(elem('e90verse').innerHTML.includes('स्वोच्चसंस्थेषु'));
for(const c of e90.cases){
 elem('e90case').value=c.id;elem('e90mode').value='attested';elem('e90case').onchange();
 assert(elem('e90meta').textContent.includes(c.ref));
 assert.equal((elem('e90chart').innerHTML.match(/ · explicit/g)||[]).length,c.sun?1:0);
 elem('e90mode').value='traditional';elem('e90mode').onchange();
 assert.equal((elem('e90chart').innerHTML.match(/ · conditional/g)||[]).length,c.five?(c.sun?4:5):0)
}
for(const [k,out] of [['A','Rāhu Vṛṣabha, Ketu Vṛścika'],['B','Rāhu Mithuna, Ketu Dhanu'],['none','unknown']]){
 elem('e90nodes').value=k;elem('e90nodes').onchange();assert(elem('e90nodeout').textContent.includes(out))
}
call("astroFindings('90')");assert.equal(elem('astroSection').value,'90');
console.log('§90 passed ten independent charts and two separate nodal hypotheses.');
// §91. Check source-local propagation and preserve unavailable data.
call("research('exaltation-charts')");
const p91=JSON.parse(D.audits['rama_birth_constraints_v191.json']);
assert.equal(elem('e90mode').value,'traditional');
assert.equal(p91.rows.length,10);
for(const c of p91.rows){
 elem('e90case').value=c.id;elem('e90case').onchange();
 assert.equal(elem('e91result').textContent,c.status);
 if(c.windows.length)assert(elem('e91windows').textContent.includes(c.windows[0][0]));
 else assert(elem('e91windows').textContent.includes('not determined'));
}
assert.deepEqual(p91.rows.find(x=>x.id==='val_received').windows,[['332°00′','357°20′'],['152°00′','177°20′']]);
call("astroFindings('91')");assert.equal(elem('astroSection').value,'91');
console.log('§91 passed ten source-local propagation cases.');
call("research('exaltation-charts')");
assert.equal((elem('e91wheel').innerHTML.match(/<div style=/g)||[]).length,12);
assert(elem('e91wheel').innerHTML.includes('Candra ?')&&elem('e91wheel').innerHTML.includes('Bṛhaspati ?'));
elem('e90case').value='adh';elem('e90case').onchange();assert(elem('e91wheel').innerHTML.includes('Sūrya · stated'));
elem('e90case').value='an_sara';elem('e90case').onchange();assert(!elem('e91wheel').innerHTML.includes('Maṅgala ?'));
console.log('§91 twelve-sign chart displays only local or conditional placements.');
// §92. Never propagate one witness's constraints into another.
call("research('exaltation-charts')");
const rev92=JSON.parse(D.audits['reverse_birth_v192.json']);
assert.equal(rev92.rows.length,10);
for(const row of rev92.rows){
 elem('e90case').value=row.id;elem('e90case').onchange();
 assert(elem('e92mode').textContent.includes(row.mode));
 assert(elem('e92domains').innerHTML.includes(row.mercury));
 assert(elem('e92domains').innerHTML.includes(row.nodes));
}
assert(rev92.rows.find(r=>r.id==='adh').moon.includes('[96°,138°)'));
assert(rev92.rows.find(r=>r.id==='val_received').phase.includes('bright follows only'));
assert.equal(rev92.rows.find(r=>r.id==='bhusundi').mercury,'unknown');
assert.notEqual(rev92.examples[0].mercury,rev92.examples[1].mercury);
assert.notEqual(rev92.examples[0].rahu,rev92.examples[1].rahu);
call("astroFindings('92')");assert.equal(elem('astroSection').value,'92');
console.log('§92 passed ten source-local reverse constraints and underdetermination examples.');
// §93. Later omens do not become natal coordinates.
call("research('exaltation-charts')");
const rev93=JSON.parse(D.audits['budha_nodes_reverse_v193.json']);
assert.equal(rev93.rows.length,10);assert.equal(rev93.candidate_signs.length,7);
for(const row of rev93.rows){
 elem('e90case').value=row.id;elem('e90case').onchange();
 assert(elem('e93domains').innerHTML.includes(row.mercury));
 assert(elem('e93domains').innerHTML.includes(row.rahu));
 assert(elem('e93domains').innerHTML.includes(row.ketu));
}
assert(rev93.rows.find(r=>r.id==='val_received').mercury.includes('[0°,114°)'));
assert(rev93.rows.find(r=>r.id==='bhusundi').mercury.includes('Unknown'));
call("astroFindings('93')");assert.equal(elem('astroSection').value,'93');
console.log('§93 passed ten source-local Budha/node domains.');
