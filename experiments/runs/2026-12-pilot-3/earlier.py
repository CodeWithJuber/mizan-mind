"""What the two earlier runs say about the questions of this one. Reads their published answers, writes earlier.json.

It picks the kinds of question by the answers without a prompt. A kind is kept when they are right clearly more often than by guessing
or by always saying UNKNOWN. Then it shows what the second run found on those kinds and how large a difference a given number of questions can find.
"""
import gzip
import json
from pathlib import Path
from statistics import fmean, stdev

HERE = Path(__file__).resolve().parent
GUESS = {"finishing_order": 20, "deciding_constraint": 20, "moved_objects": 25, "missing_input": 100}  # percent right without solving
ABOVE = 20                                       # points above that which a kind needs


def answers(run):
    return [json.loads(line) for name in ("granite4-3b", "llama3.2-3b")
            for line in gzip.open(HERE.parent / run / "results" / f"{name}.jsonl.gz", "rt", encoding="utf-8")]


def difference(rows, arm, other):
    found = {}
    for row in rows:
        found.setdefault(row["id"], {}).setdefault(row["arm"], []).append(row["correct"])
    each = [100 * (fmean(q[arm]) - fmean(q[other])) for q in found.values()]
    return {"points": round(fmean(each), 1), "spread": round(stdev(each), 1), "questions": len(each)}


def main():
    first, second = answers("2026-12-pilot"), answers("2026-12-pilot-2")
    kinds = {}
    for kind in sorted({r["family"] for r in second}):
        plain = [r["correct"] for r in first + second if r["family"] == kind and r["arm"] == "baseline"]
        kinds[kind] = {"right": sum(plain), "of": len(plain), "percent": round(100 * fmean(plain)), "without_solving": GUESS.get(kind, 0)}
        kinds[kind]["kept"] = kinds[kind]["percent"] >= kinds[kind]["without_solving"] + ABOVE
        early = fmean(r["correct"] for r in first if r["family"] == kind and r["arm"] == "baseline")
        kinds[kind]["kept_by_the_first_run_alone"] = 100 * early >= kinds[kind]["without_solving"] + ABOVE

    def every_pair(mark):
        mine = [r for r in second if kinds[r["family"]][mark]]
        return {f"{a} against {b}": difference(mine, a, b) for a, b in
                (("neutral", "baseline"), ("lite", "baseline"), ("mini", "baseline"), ("mini", "neutral"), ("open", "lite"))}

    pairs = every_pair("kept")
    kept = {mark: [r["seconds"] for r in second if kinds[r["family"]]["kept"] == mark] for mark in (True, False)}
    found = {name: {n: round(2.8 * pairs[name]["spread"] / n ** 0.5, 1) for n in (96, 120, 160)}   # 1.96 + 0.84: four of five cases
             for name in ("mini against neutral", "open against lite")}                          # the closest to S2 and to S3
    (HERE / "earlier.json").write_text(json.dumps(
        {"kinds": kinds, "second_run_on_the_kept_kinds": pairs,
         "second_run_on_kinds_kept_by_the_first_run_alone": every_pair("kept_by_the_first_run_alone"),
         "seconds_per_answer": {"kept": round(fmean(kept[True]), 1), "left_out": round(fmean(kept[False]), 1)},
         "points_found_in_four_of_five_cases": found}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
