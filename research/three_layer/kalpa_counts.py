"""§§76–78. Count complete cycles independently of the recurrence assumption."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REG = HERE.parents[1] / "data" / "verse-register"


def check(test, message):
    if not test:
        raise ValueError(message)


def run(emit, fixture):
    with (REG / "event_facts.tsv").open(encoding="utf-8") as stream:
        facts = {r["fact_id"]: r for r in csv.DictReader(stream, delimiter="\t")}
    sources = json.loads((REG / "kalpa_counts.json").read_text(encoding="utf-8"))
    for key in sources["links"]:
        expected = "apparatus" if key in {"TK25","TK26","TK27","TK28"} else "direct"
        check(facts[key]["status"] == expected, key)
    # Keep editor-reported variants distinct from images of manuscript leaves.
    targets = sources["targets"]
    check([w["siglum"] for w in targets] == ["म₁","दे₉"], "witness order")
    for w, word in zip(targets, ("आदिमः","अग्रजः")):
        record = facts[w["source"]]
        check(w["siglum"] in record["native_ref"] and word in record["original_sanskrit_key"], w["source"])
        check(w["leaf_verified"] is False and w["ordinal"] is None, "unsupported witness ordinal")
        emit("witness", "INFO", w["siglum"], [w["shelf"],word,"apparatus only"])
    check("सोऽन्तिमः" not in facts["TK25"]["original_sanskrit_key"] and
          "सोऽन्तिमः" in facts["TK26"]["original_sanskrit_key"], "23a variant attribution")
    check("पद्म" in facts["TK21"]["original_sanskrit_key"] and
          "पक्ष" not in facts["TK21"]["original_sanskrit_key"], "23b corrected reading")
    for key, word in {"TK02":"kalpaśatāni", "TK03":"aṣṭamaḥ", "TK05":"prathamaḥ",
                      "TK12":"त्रिगुण", "TK13":"कृतमान", "TK15":"चतुर्दश",
                      "TK18":"सोऽन्तिमः", "TK19":"कल्पोऽयमष्टमः", "TK20":"आदिमः",
                      "TK21":"सोऽन्तिमः", "TK23":"प्रथमः", "HX34":"प्रतिकल्पं भवेद्रामो", "TR02":"प्रतित्रेत"}.items():
        check(word in facts[key]["original_sanskrit_key"], key)
    emit("input", "INFO", "passages", len(sources["links"]))
    # TK06 and TK12 give independent constructions of the same four lengths.
    names = ["Kṛta", "Tretā", "Dvāpara", "Tiṣya"]
    ages = [[name, i*100, i*1000, i*100, i*1200] for name, i in zip(names, (4,3,2,1))]
    check(all(sum(row[1:4]) == row[4] for row in ages), "internal twilight")
    cycle = sum(row[4] for row in ages)
    check(cycle == 12000, "cycle")
    manus, per_manu, duration = 14, 71, 1000  # TK13
    slots = manus * per_manu
    gap = ages[0][-1]
    joints, rest = divmod((duration - slots)*cycle, gap)
    check(rest == 0 and joints == 1+(manus-1)+1, "junctions")
    check(per_manu*cycle == 852000 and duration*cycle == slots*cycle+joints*gap, "closure")
    emit("calendar", "INFO", "complete_cycles_and_junctions", [slots, joints])
    if fixture:
        check(slots == duration, "fixture counted the junctions as full cycles")
    # TK01–05, TK09, TK14–16. A year counts day-night pairs once.
    year, life = 300+60, 100
    half = year * life // 2
    check(half == 18000 and year*life == 36000, "half")
    def row(label, days):
        return [label, days, days*manus, days*joints, days*duration, days, days*slots]
    rows = [row(label, n) for label, n in [
        ("One daytime Kalpa",1), ("One year",year), ("Completed half",half),
        ("Before an eighth Kalpa¹",half+8-1), ("Full lifetime",year*life)]]
    check(rows[2][-1] == 17892000 and rows[-1][-1] == 35784000, "Tretā projection")
    check(rows[2][4]-rows[2][-1] == 108000, "excess")
    # §77. The current daytime is open. Count only completed ones.
    audit = []
    for r in rows:
        label, days, nmanu, njoint, lengths, _, nt = r
        excluded, rem = divmod(njoint * gap, cycle)
        check(rem == 0 and lengths - excluded == nt == nmanu * per_manu, label)
        audit.append([label, lengths, njoint, excluded, nt])
    branches = []
    for index, source in [(1, "Viṣṇu · first"), (8, "Kūrma CE · eighth¹")]:
        completed = half + index - 1
        check(completed == rows[len(branches)+2][1], source)
        branches.append([source, index-1, completed, completed+1, completed*slots])
    check(branches[1][2:] == [18007,18008,17898958], "conditional eighth")
    delta = [b-a for a,b in zip(rows[2][1:], rows[3][1:])]
    check(delta == [7,98,105,7000,7,6958], "difference")
    emit("chronology", "INFO", "branches", branches)
    emit("calendar", "INFO", "excluded_cycle_lengths", [r[3] for r in audit])
    emit("calendar", "EXPECTED_REJECTION", "subtract_junctions_twice", slots-audit[0][3])
    # HX23, HX25. Verify ordinal by enumerating actual Tretās, ignoring junctions.
    entries = [(m, j) for m in range(1,manus+1) for j in range(1,per_manu+1)]
    ordinal = entries.index((7,24))+1
    check(ordinal == (7-1)*per_manu+24 == 450 and len(entries)==slots, "ordinal")
    emit("scope", "INFO", "local_ordinal", ordinal)
    for name, value in [("night_as_creation", 2*half), ("all_lengths_as_tretas", half*duration)]:
        check(value != (half if name == "night_as_creation" else half*slots), name)
        emit("scope", "EXPECTED_REJECTION", name, value)
    return dict(verified_target_leaves=sum(w["leaf_verified"] for w in targets),
                common_ordinal=None, sandhi_audit=audit, branches=branches, delta=delta, ages=ages, cycle=cycle, slots=slots, junctions=joints, rows=rows,
                local_ordinal=ordinal, exact_incarnations=None, rings_per_birth=None,
                source_count=len(sources["links"]), changed_natal_fields=[])


if __name__ == "__main__":
    log = []
    def emit(stage, level, event, detail):
        log.append(dict(stage=stage, level=level, event=event, detail=detail))
    try:
        data = run(emit, "--error-fixture" in sys.argv)
    except Exception as error:
        emit("validation", "ERROR", type(error).__name__, str(error))
        print(json.dumps(log[-1]), file=sys.stderr)
        raise
    emit("output", "INFO", "checked", len(data["rows"]))
    (HERE/"kalpa_counts_results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    (HERE/"kalpa_counts_log.jsonl").write_text("".join(json.dumps(r)+"\n" for r in log),encoding="utf-8")
