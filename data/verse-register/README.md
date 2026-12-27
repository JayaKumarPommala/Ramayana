# Source-local astronomy and character register — v1.14

This is a reusable index, not a reconstructed historical ephemeris. User's frozen rule: every encountered source unit receives a record; append source-local astronomy and character claims to the reviewed facts register; do not merge works or variants. Future runs extend coverage by kāṇḍa and witness. No commentary, absolute birth year, epoch fitting or altered constants.

## Files

- `valmiki-ce.tsv`, `valmiki-received.tsv`, `adhyatma.tsv`, `ananda-sara.tsv`, `ananda-sara-supplement.tsv`: every extracted opening unit, including no-match rows. Stable key = witness + raw source_ref + occurrence. Normalized Sanskrit SHA-256 identifies the exact extracted text for subsequent retrieval; not a substitute for the Sanskrit source. Astro and character candidate fields are lexical, unadjudicated, may contain false positives (e.g., guru teacher, Rāma namesake, Tara star/person, Aja goat/person), and may miss sandhi, implicit people and unlisted names. No-match means no configured match, not absence.
- `character_aliases.tsv`: search stems, not a list of 187 authenticated persons. Apply candidate ID only inside the witness and event context.
- `event_facts.tsv`: manually adjudicated claims with stable IDs, actual Sanskrit lexical keys, source references, explicit event identity, person keys, category, interpretation, status. Rāvaṇa's family, Hanumān's two birth variants, Sītā's land eclipse, dates of brothers, rites, travel, ages, deity versus graha are independent records. Manohara M01/M02 are previously checked print claims, not newly indexed verses. Multiple people in a row are associated with that event, not an assertion that every field applies to every person. Source reference ranges are human-readable; abbreviated AN displayed numbering is retained using @div:ordinal. Negative evidence/similes registered and excluded from inference.
- `fixed_clock.py`, `fixed_clock_results.json`: rational test of unchanged user-frozen Lagadha mean rates, comparing anonymous lunation phase compatibility, no actual or candidate historical year, no assignments of named months, zodiac degrees or absolute time.
- `build_register.py`, `manifest.json`: reproducible extraction, hashes and record counts; based on prior `checks/build_concordance.py` with opening-text filter; no commentary or translation fields.
- Birth charts and clock snapshots: `../../research/three_layer/charts.md` and `../../research/Ramayana_Kalpabheda_Research_Ledger.md`, §24. The prior numerical engine is not modified.

## Sanskrit input locator map

| Witness | Source input | Original root location |
|---|---|---|
| VAL_CE | v_ce.xml | https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_rAmAyaNa.xml |
| VAL_REC | v_rec_1.json | https://raw.githubusercontent.com/lakshaykumar-smartdata/Valmiki_Ramayan_Dataset/main/data/kandas/01_Bala_Kanda.json ; only shloka_text read; truncated twin verse independently checked at https://heritage.iitk.ac.in/VRAM/1.18.14 |
| ADH | ad_zip.zip | https://codeload.github.com/stotrasamhita/AdhyatmaRamayanam/zip/refs/heads/master ; TeX/BalaKanda.tex; corroborate root https://sanskritdocuments.org/doc_raama/adhyaatmaRamBal.html |
| AN_SAT | an_01_01.html through an_01_13.html | https://satsangdhara.net/anand/anand-01-01.htm through https://satsangdhara.net/anand/anand-01-13.htm ; Sanskrit div.shl only. Sāra is not Bāla; chapters 6–13 are later narrative, retained separately. Some segment numbering malformed; no silent correction. |
| ANANDA_MANOHARA | prior print p.667 and p.684 (not part of this corpus scan) | https://archive.org/download/srimad-ananda-ramayana/page/n682.jpg and https://archive.org/download/srimad-ananda-ramayana/page/n700.jpg |
| Conditional clock | Ārca VJ mūla | https://tylergneill.github.io/gretil-mirror/gretil/corpustei/transformations/html/sa_lagadha-RgvedavedAGgajyotiSa.htm ; vv.1–7,16–21,25–32. Prior frozen rates; no new historical interpretation. |

Run with Python 3, lxml, original files named as above: `python build_register.py INPUT_DIR OUTPUT_DIR`. `character_aliases.tsv` must be beside the script. Verify hashes in manifest, then `python fixed_clock.py`. The extraction registers lexical clues in all 7,090 records; 61 selected manually adjudicated claim rows (two from prior Manohara collation). Full manual adjudication/all-character ontology, variant manuscript verification and other kāṇḍas remain pending. Existing §18 lexical index and §19 genealogy evidence retained, not overwritten.

## Apply for later research

Append or correct with stable witness/ref/occurrence, person role (speaker/subject/relative/deity/simile), native term, event anchor, field/value, confidence, source and supersession note. Never convert ordinary adjectives or genealogical deities into physical positions. Keep reported calendar dates separate from derived phases and model hypotheses. An event can link to other events only through an explicit, source-local relation. Continue retrieving and indexing every new verse read; unresolved entities get provisional IDs until authenticated. Retain prior evidence even when a claim changes.

### v1.15 — character-centric register and family/exile clock

`individual_birth_register.tsv` indexes one row per source-local person or natal branch; unknown fields are intentional. It is a materialized index of selected event facts, not a complete character roster. Preserve all other event associations in the existing full verse registers. New evidence A20–A25 is appended rather than rewriting witness readings. AN_1947 denotes the 1947 print-based digital text, not a checked manuscript. `family_clock.py` and `family_clock_results.json` provide exact rational, conditional same-lunation and sibling tests and a 14-year recurrence check. The model has no historical epoch, fixed named lunar month assignment, or changed constants.

Frozen incremental policy: every read verse is indexed with its witness, native reference, character associations (multiple allowed), family/date/phase/duration/astronomical clues and status; unknown remains unknown. New people receive distinct stable IDs, alternative accounts remain separate, and explicit negatives (similes, non-natal events) are retained. Birth charts are refreshed after each substantive result.

### v1.16 — Ānanda Manohara and adjacent ritual passages

The `ananda-manohara.tsv` is a lexical source-local index of 2,343 source units (2,336 visible parent-page sections from flattened 110–131 plus seven single-passage aggregate checks). It includes adjacent summary fragments, potential transcription artifacts, no-match rows and duplicates at differing locator granularity, not 2,343 unique verses or full manual review. Five parent pages explicitly truncate 459 passages collectively; aggregates are extra checks, not completion of tails. See `ananda-manohara-coverage.json`, `build_manohara_index.py` and ledger §26. Native source IDs retained; 114 colophon says Rājya; 121 heading/colophon says Manohara 11, while prior print locator 12 is kept separately. No claims of all Manohara being scanned. New event M03–M13 and five source-specific individual birth rows. Calendar comparator `calendar_convention.py` uses the frozen mean tithi rate only; 81 inclusive phase labels are not an exact 81 civil-day fit. No new birth year or rate fitting.

### v1.17 — Janmakāṇḍa next-generation birth constraints

Indexed all nine Satsangdhara chapter pages (811 source units incl. auxiliaries) and Pramāṇa flattened 53–65 (833 sections including summaries/colophons): 1,644 source units, not unique Sanskrit verses or complete manual adjudication; 1,385 lexical candidates, 219 no-match, 40 auxiliary-review. `ananda-janma.tsv`, `ananda-janma-coverage.json`, `build_janma_index.py` retain sources/local labels/hashes. J01–J13 added (91 total event rows); eight next-generation birth entries added (48 total). `janma_clock.py` / `janma_clock_results.json` are conditional scenarios with frozen Lagadha rates and no year. Lava's Āśvina Sunday creation episode is independent of Kuśa's night birth; not natural twins in Ānanda. All prior work-level natal charts unchanged. Existing Manohara truncated 459 parent units remain unresolved.

### v1.18 — Vivāhakāṇḍa
Nine Satsangdhara chapter pages and Pramāṇa 66–75 indexed separately (1,188 source units including auxiliary items; lexical scan, not complete manual adjudication; digit/punctuation losses and merged verses retained as limitations). Added V01–V10 (101 event facts total), two future birth entries (50 total), 36 character alias candidates. See `ananda-vivaha.tsv`, `ananda-vivaha-coverage.json`, `build_vivaha_index.py`, `vivaha_family.tsv`, `vivaha_clock.py`, `vivaha_clock_results.json`. Separate Ānanda event charts; no named ucca membership newly found.

### v1.19 — comparative bala rules
`bala_rule_register.tsv`: 11 independently sourced rules/observations, no external rule promoted to natal fact. `bala_source_candidates.tsv` and `bala_source_coverage.json`: all 27 flattened Muhūrtacintāmaṇi paths (559 displayed root units, 29 lexical candidates; not full manual adjudication). `bala_compare.py`, `bala_compare_results.json`: Nārada ninefold Tārā inverse and Bṛhatsaṃhitā lunar relative sign scenario; Vālmīki received four-brother comparison; no year/constants/physical star calibration. No birth or event register changes; all existing source-local natal fields frozen.

### v1.20 — obliquity and celestial reference frame
36 available Sanskrit collections, 63,698 displayed units and 1,649 broad lexical candidates (not unique or manually adjudicated verses). `obliquity_candidates.tsv.gz` retains source locators/hashes, `obliquity_coverage.json` counts per collection, `obliquity_evidence.tsv` holds 33 source-specific reviewed rows O01–O33, and `build_obliquity_evidence.py` merges them idempotently into event_facts.tsv (134 reviewed events overall). Candidate scan is reproducible with `obliquity_scan.py`. Ānanda OCR gaps remain. No numerical obliquity, birth year, new natal fields or adjustments.

### v1.21 — graha/star layer concordance
38 source collections (63,703 numbered/display units incl. 5 targeted Sanskrit root supplements), 8,199 lexical matches split into eleven compressed TSV parts. 65 reviewed source rows G01–G65 with original Sanskrit and SHA-256, 30 event-specific graphs, 36 semantic links, 199 reviewed event facts total, no natal changes. `outer_layer_geometry.py` conditional equal-sector comparator, not a physical ephemeris; no new constants. No full semantic adjudication or manuscript completion claimed.

### v1.22 — phase anchors and exact conditional interval propagation
24 new reviewed source rows G66–G89, now 89 outer-layer evidence rows, 36 graphs, 40 semantic links; 223 event facts overall, natal 50 unchanged. One targeted Sanskrit received Suvela supplement; prior lexical screen preserved as prior scope. `outer_layer_propagation.py` and results: seven source-local equal-sector scenarios, 54 ideal opposition pairs, categorical Mercury/Mars battle separation. No rates/epoch/physical frame fitted.

### v1.23 — celestial-frame source audit
`outer_layer_celestial_frame.py` creates 60 new reviewed source rows CF01–CF60, exact original Sanskrit/hash TSV, filtered candidate gzip and JSON identifiability audit. 39 collections, 63,704 units screened, 57 deliberately narrow lexical hits; adjacent context reviewed, not exhaustive manual corpus or apparatus examination. 283 event facts, 50 natal records unchanged. No measured numerical frame equations; no year, constants or commentaries. Rerunning replaces only the CF rows.

### v1.24 — four-clue audit
`outer_layer_four_clues.py`, TSV, candidate gzip and JSON results: 519 lexical hits across 63,704 display units, 99 source-specific adjudications SF01–SF99 (includes re-review); 382 event facts, 50 natal unchanged. Two independently labelled conditional Puṣya/full-Moon interval calculations. Source role distinctions and unresolved lexical ambiguity included; no rates, year, constants or physical stellar identity fitted. Script reruns idempotently for SF rows.

### v1.25 — frozen Astronomical research publishing hub
The HTML hub is rebuilt from the canonical registers and complete ledger automatically on every deployment. All text artifacts and compressed candidate registers in the research/register directories are discoverable, including older Ānanda lexical registers that were not in the previous narrow filename filter. The user-approved repeat-run workflow is in root AGENTS.md and ledger §35. No chart positions or observations changed in this organization update.

v1.26: `obliquity_identifiability.py` reauthenticates existing SF adjudications against the indexed original roots and writes independent witness/passage inverse charts. No additional event or birth row was established; no cross-work transfer. The conditional phase bounds do not measure tilt. See ledger §36.

v1.27: `stellar_sequence.py` indexes 43 stellar lexical label families across all 39 source collections; compressed candidate rows are not confirmed observations. Reviewed TSV and results JSON preserve source-specific Sanskrit, partial temporal graphs, conditional departure phase bounds and six-stage reconstruction status. Twelve additional event rows; natal records unchanged.

v1.28: `stellar_frame_context.py` classifies every hit in the five selected stellar label families (30) and contextualizes with 30 further Sanskrit passages. Twelve additional context records, all natal records unchanged; no metric celestial inputs. See §38 and Four-lead frame geometry.

- v1.29 horizon_motion.py: 39 collections/63,704 display units, 323 narrow lexical candidates (not authenticated facts), 36 selected root/context adjudications, 18 additional contextual event records, 424 total; no numeric celestial input or natal modifications. Candidate gzip and reviewed TSV retain witness and source locator. Geometry examples are synthetic non-identifiability tests.

- v1.30 quantitative_motion.py — narrow distance/time, shadow and clock screen: all 62 candidate units adjudicated with 35 additional contextual units (97 total), 28 new contextual event records (452 total). Two native solar distance/time rates and conditional 30-ghaṭī night OCR clue, no physical angular inputs; independent birth charts unchanged. Gzip candidate register and reviewed TSV retain witness and hashes.
