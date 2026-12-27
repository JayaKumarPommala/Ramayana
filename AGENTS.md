# Ramayana research project — frozen publishing workflow

User-approved rule (v1.25): **Astronomical research** is the permanent, dedicated left-hand menu in the GitHub Pages research atlas (`docs/index.html`, `#astronomy/overview`).

For every future astronomical research run, even if a hypothesis fails or no natal field changes:
1. Append the findings, source-specific Sanskrit locators/quotations, evidence grades, calculations, contradictions and unresolved findings to the same canonical `research/Ramayana_Kalpabheda_Research_Ledger.md`. Keep earlier findings and note any supersession.
2. Update the source-local event/character registers and independent chart ledger with the exact delta (or record no change). Keep Vālmīki, Adhyātma and Ānanda separate; retain CE/received and Ānanda passage/witness provenance. Original Sanskrit evidence only for the current astronomy investigation; prior commentary research is historical, not current constraints. No birth-year search, changed astronomical constants, assumed physical stellar zero, or forced unknowns.
3. Add new computational artifacts and indexed evidence in the existing research/data directories. Run `python scripts/build_site.py`; the Astronomical research hub automatically includes all ledger sections, evidence, chart and calculation artifacts. Add a dedicated submenu or specialist chart when needed; keep the existing `#research/...` URLs as backwards-compatible routes.
4. Run `node scripts/test_astronomy_hub.js` and verify the hub, changed evidence/visualization, and source counts; commit on `research/kalpabheda-birth-charts` and verify GitHub Pages deployment. Do not claim deployment or research completion when unverified.

An event fact is a reviewed record, not necessarily a distinct observation. Lexical candidates are not authenticated facts. Original-source browsing stays Sanskrit-only.

Frozen navigation rule (v1.26): all main sidebar menu groups start collapsed, including on a direct deep link. Opening a group closes all other groups; its own summary toggles closed; standalone Overview/Complete research ledger close all groups. Selecting a submenu keeps its parent open. Preserve the exclusive accordion and test it on every HTML update.

Permanent Patterns menu (v1.31): maintain data/verse-register/patterns.json alongside the canonical ledger on future research runs. Record observed/textual, derived, conditional, variant/contradiction, excluded and unresolved patterns with stable IDs, topic, claim, limitation, source-local reviewed fact IDs, ledger section links and optional formula. Keep cross-work contrasts non-propagating. The build validates references; test menu and filters with the existing atlas tests.
