# Rāmāyaṇa — Kalpabheda and birth-chart research

**Working research branch:** `research/kalpabheda-birth-charts` · ledger v1.8

## Repository structure

- [Master research ledger](research/Ramayana_Kalpabheda_Research_Ledger.md) — cumulative v1.0–1.8 findings, sources, uncertainties and chronology research.
- [Birth-chart evidence register](data/exaltation-register.json) — direct fields, unknown ancient parameters, and comparative horā tables kept separate from natal constraints.
- [Register consistency check](checks/check_exaltation_register.py) — standard-library Python, no ephemerides, and no astronomical constants. Run `python checks/check_exaltation_register.py` from the branch root.

## Current scope

Original Sanskrit root texts only for v1.5–1.8; earlier commentary work remains archived in the master ledger. Do not infer a birth year or apply received exaltation or planetary constants to the 24th Tretā. Preserve unknown quantities as null; keep distinct Rāmāyaṇa narrative witnesses separate. Conventional angular feasibility tests in earlier versions are conditional, not proof of ancient astronomical positions.

The five exalted Grahas remain unenumerated in the inspected birth passages. Ānanda Manohara explicitly adds midday; Adhyātma and Agastya Saṃhitā specify solar Meṣa. Five received Horā tables agree on the seven planets; original Sanskrit sources differ on Rāhu exaltation, and Vṛddhayavana and Nārada readings need textual collation. All comparative schemes remain excluded from natal constraints.

**v1.6:** §16 gives independent charts BC01–BC05 for Vālmīki, Adhyātma, the two Ānanda passages and the former-Kalpa Padma narrative. Never combine natal constraints across these records. The v1.5 evidence register remains unchanged as no astronomical evidence was added in v1.6.

**v1.8:** §18 publishes six independent natal loci (BC01–BC06), the separate [concordance TSVs and manifest](data/concordance), and the [lexical build script](checks/build_concordance.py). It records 63,844 primary source units + 463 supplements and 19,452 hit rows; Ānanda OCR completeness is not certified. Manohara 9.96–98 gives solar Meṣa and Cancer lagna, and Vālmīki received 2.15.3 recalls Cancer lagna. Five-graha membership remains unknown. Run the updated register check with Python; the lexical parser requires lxml and the original inputs named in the manifest.
