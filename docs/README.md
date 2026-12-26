# Rāmāyaṇa research atlas
Static GitHub Pages site; no client secrets, API keys or external runtime dependency. Serve over HTTP. The source reader requires a browser with native gzip decompression (current Chrome, Edge, Firefox and Safari).
 
## Update policy
The canonical source of findings is `research/Ramayana_Kalpabheda_Research_Ledger.md`, `research/three_layer/charts.md` and `data/verse-register/`. After each research update, preserve independent witnesses, then run `python scripts/build_site.py` and commit the generated `docs/data/research.json.gz`. The Pages workflow also rebuilds this from canonical files on every matching branch push.

When new original Sanskrit is read, append to the appropriate source gzip JSON file (row = [chapter, native reference, Sanskrit text]) and update `docs/data/sources.json` counts and provenance. Do not include translations, commentary or unverified reconstructions. The snapshot importer documents extraction of the currently archived corpus (input root contains ram_clock_src, ram_clock_work, ram_janma, ram_vivaha and ram_manohara; these raw input archives are not bundled). Source reader coverage is not synonymous with semantic adjudication.

## Deploy
GitHub Pages is configured with Pages → Source → GitHub Actions. The public destination is https://jayakumarpommala.github.io/Ramayana/. The workflow is scoped to `research/kalpabheda-birth-charts` and deploys only `docs/`. Private repository Pages eligibility and visibility depend on account policy. Do not change the repository visibility to enable publication without explicit authorization.
 
Alternatively, if using branch-based Pages, select the research branch and /docs directory; run the builder and commit generated data after every finding. The Pages URL in this mode is the repository Pages root.
 
## Local
`python -m http.server 8000 --directory docs` then open localhost:8000.
