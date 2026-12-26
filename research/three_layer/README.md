# Three-layer celestial constraint model (v1)

Run with Python 3.10+ (standard library only):

```sh
cd research/three_layer
python -m unittest -v
python engine.py
```

Repository placement: `research/three_layer/`. The default run consumes `constraints.json` (source-local assertions transcribed from ledger v1.11, not a new Sanskrit textual collation) and generates deterministic `results.json` and `charts.md`.

- Earth: common observer-centered direction, not an orbital model.
- Graha: named body domains; unknown is null. Named sign placement is a symbolic statement, not a longitude.
- Stellar: named birth stars remain categorical, with no assumed modern yogatārā direction.
- Forward and backward equality propagation is restricted to stated same-event links (Ānanda reconciliation explicitly a hypothesis) and the received Vālmīki birth-lagna reminiscence. Derived fields retain originating fact IDs and equality-link IDs, not new quotations.
- Chronological closure is only a before/after graph; natal sky cannot be propagated to later sky without a rate and elapsed-time model. Narrative election/prediction is not automatically an observed sky.
- Five-ucca is a count only; the universe of possible members and exaltation map are not assumed. No longitude, latitude, pāda, or membership is generated from a mere sign name.
- The geometric method consumes only explicit finite candidate points (degrees longitude/latitude) and angular relations from a named witness profile. It performs bidirectional arc consistency and then finite depth-first search to reject inconsistent cycles. The pruning is valid only *within the supplied candidate scenario*. Arc consistency alone is not global consistency. Search limits return an incomplete state, not a solved chart.
- A caller may constrain a graha against a supplied outer-layer star direction, but source-local `birth_star` is not automatically interpreted as exact Moon-to-yogatārā alignment. Caller-supplied labels can screen candidate points against explicit sign labels; an unlabeled point remains unclassified, not automatically compatible evidence.
- Exact point adjacency reports nearest preceding/following known longitude (ties retained), nearest known angular distance on the sphere, closest supplied stars, and unresolved bodies. It cannot identify unknown intermediate planets. At a pole the longitudinal neighbor list is undefined. The relative radii (1, 2, 3) are visualization units, not physical distances.
- No birth year, epoch, ephemeris, star catalogue, ayanāṃśa, obliquity, orbital constants, current exaltation table, or commentary used. No cross-witness graph edges.

## Optional geometry profile

Use `python engine.py --profiles scenario.json --out scenario-results.json --charts scenario-charts.md`. Example deliberately synthetic, not Rāma's sky:

```json
{
  "VAL_REC": {
    "witness": "VAL_REC",
    "candidates": {
      "Sun": {"complete_within_scenario": true, "points": [
        {"id":"s1","lon":350,"lat":0}, {"id":"s2","lon":80,"lat":0}
      ]},
      "Moon": {"complete_within_scenario": true, "points": [
        {"id":"m1","lon":90,"lat":0}, {"id":"m2","lon":180,"lat":0}
      ]}
    },
    "stars": [{"id":"X","lon":90,"lat":0}],
    "angular_rules": [
      {"id":"phase","a":"Sun","b":"Moon","kind":"elongation","min":95,"max":105},
      {"id":"outer","a":"Moon","b":"star:X","kind":"separation","min":0,"max":0}
    ]
  }
}
```

The signed elongation is (b longitude − a longitude) mod 360; bounds are inclusive; a wrapped interval may be represented with min > max. Spatial separation uses both longitude and latitude. The illustrative inputs are not a tithi conversion or a historical claim. This profile selects s1 and m1, the others remain unknown. The unit vector is projected along all three concentric display spheres. Exact numerical comparisons use ordinary floating geometry; tolerances are supplied explicitly for same-direction constraints. Numeric angles are not evidence of a rāśi unless the candidate has a supplied label. This is a finite candidate solver, not a continuous inversion engine or an astronomical integrator.

## Verification

The default run yields 6, 0, 6 and 24 newly populated event-field slots (received Vālmīki, CE, Adhyātma, Ānanda). These 36 are derived slots, not 36 new Sanskrit or celestial discoveries. Numerical coordinates: 0/9 for each, because no source-local coordinate profile was supplied. Tests include seam wrap, latitude-aware separation, star-to-Moon backward filtering, forward planetary filtering, temporal closure, conflicting textual assertions, witness isolation, partial input, cyclic global contradictions, and bounded search.
