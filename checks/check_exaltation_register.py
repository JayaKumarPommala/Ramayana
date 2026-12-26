from pathlib import Path
import itertools
import json

d = json.loads((Path(__file__).resolve().parents[1] / "data/exaltation-register.json").read_text())
for source in ("valmiki", "adhyatma", "ananda_manohara", "agastya_samhita"):
    assert d[source]["exalted_graha_group_count"] == 5
    assert d[source]["exalted_graha_identities"] is None
    assert d[source]["exaltation_system"] is None
assert d["valmiki"]["sun_rashi"] is None
assert d["adhyatma"]["sun_rashi"] == "Mesha"
assert all(v is None for v in d["ancient_parameters"].values())
assert d["comparison_only"]["apply_to_natal_chart"] is False
names = [r["graha"] for r in d["comparison_only"]["received_hora_table"]]
groups = list(itertools.combinations(names, 5))
assert len(groups) == 21
assert all(sum(name in g for g in groups) == 15 for name in names)
assert sum(len(list(itertools.combinations(names, n))) for n in (5, 6, 7)) == 29
assert d["ananda_sara"]["exalted_graha_group_count"] is None
assert d["ananda_manohara"]["time_of_day"] == "madhyahna"
assert d["ananda_manohara"]["sun_rashi"] is None
assert d["ananda_manohara"]["lagna"] is None
assert d["agastya_samhita"]["sun_rashi"] == "Mesha"
assert d["comparison_only"]["degree_classification"]["apply_to_natal_chart"] is False
assert len(d["comparison_only"]["sources"]) == 5
assert {r["rahu"] for r in d["comparison_only"]["node_alternatives"]} == {"Vrishabha", "Mithuna"}
assert d["comparison_only"]["node_alternatives"][1]["ketu"] is None
assert all(not r["apply_to_natal_chart"] and not r["authenticated_degree_variant"] for r in d["comparison_only"]["uncollated_readings"])
assert all(not r["named_five_found"] for r in d["purana_birth_passages"])
print("PASS: unknowns preserved; comparative table isolated; hypothetical subset counts verified")
