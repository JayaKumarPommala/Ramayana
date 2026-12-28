"""§74. Check local text anchors before comparing conditional Tretā selections."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REG = HERE.parents[1] / "data/verse-register"
log = []


def record(event, detail, level="info"):
    row = dict(level=level, event=event, detail=detail)
    log.append(row)
    print(json.dumps(row, ensure_ascii=False))


def run():
    chart = json.loads((REG / "recurrence.json").read_text())
    facts = {r["fact_id"]: r for r in csv.DictReader(
        (REG / "event_facts.tsv").read_text().splitlines(), delimiter="\t")}
    links = chart["links"]
    keys = [k for _, group in chart["groups"] for k in group.split()]
    if set(keys) != set(links) or len(set(keys)) != len(keys) or not facts.keys() >= set(keys):
        raise ValueError("Check evidence keys")
    if "--error-fixture" in sys.argv:
        facts["TR19"]["original_sanskrit_key"] = "हनूमन्तम्"
    for k, witness, fragment in [
        ("TR02", "BHUSUNDI", "प्रतिकल्पं प्रतित्रेतमेवमेव"),
        ("TR04", "BHUSUNDI", "यम उवाच"),
        ("TR06", "VAYU_PUR", "ऋतञ्जयो नाम व्यास"),
        ("TR07", "NARADA_PUR", "७२-३४"),
        ("TR10", "AN_PR", "कमंडलौ"),
        ("TR13", "AN_PR", "मुनिरूपिणा"),
        ("TR18", "AN_PR", "हिमपर्वतम्"),
        ("TR19", "AN_PR", "पातालं प्रेषयामास राघवो मकरध्वजम्"),
        ("TR25", "BHUSUNDI", "राकायां"),
        ("TR26", "BHUSUNDI", "उत्तराफल्गुनीयुते"),
    ]:
        if facts[k]["witness"] != witness or fragment not in facts[k]["original_sanskrit_key"]:
            raise ValueError("Source or reading mismatch at " + k)
    record("source_links", len(keys))
    prior = json.loads((REG / "sarasvata.json").read_text())
    if prior["promises"] != chart["promises"]:
        raise ValueError("Promise chart differs from §73")
    numerals = {"BH01": (22, "द्वाविंशतितमे"), "SP01": (26, "षड्विंशके"), "BH02": (30, "त्रिंशे")}
    anchors = []
    for n, _, _, verb, _, key in chart["promises"]:
        value, word = numerals[key]
        if int(n) != value or not all(s in facts[key]["original_sanskrit_key"]
                                     for s in (word, verb, "सारस्वत", "त्रेता")):
            raise ValueError("Invalid promise " + key)
        anchors.append(value)
    step = anchors[1] - anchors[0]
    if step != 4 or anchors[2] - anchors[1] != step:
        raise ValueError("Unexpected spacing")
    endpoints = [anchors[0] - step, anchors[-1] + step]
    window = list(range(endpoints[0], endpoints[1] + 1))
    stride = window[::step]
    different = sorted(set(window) - set(stride))
    if not set(endpoints) <= set(stride) or len(different) != 12:
        raise ValueError("Invalid comparison")
    record("conditional_common_index", dict(step=step, endpoints=endpoints, separating=different))
    record("no_unique_ruling_manu", None)
    return dict(promise_labels=anchors, extrapolated_only=endpoints, every=window,
                stride=stride, separating=different, ruling_manu=None, birth_ordinal=None)


if __name__ == "__main__":
    try:
        out = run()
    except Exception as error:
        record("failed", str(error), "error")
        sys.exit(1)
    (HERE / "recurrence_results.json").write_text(json.dumps(out, indent=2) + "\n")
    (HERE / "recurrence_log.jsonl").write_text("".join(json.dumps(r) + "\n" for r in log))
