"""What lies behind the seven verdicts. Written after the results were known, so it explains and proves nothing.

    python3 after_the_run.py

It reads the published questions and answers and writes after_the_run.json. The intervals are the ones of analyse.py.
"""
from collections import Counter
import gzip
import json
from pathlib import Path
import random
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import analyse  # noqa: E402

ARMS = ("baseline", "mini", "lite", "neutral", "open")
BRIEF = 15      # tokens, the same limit as in evaluate.py
PAIRS = {"lite_against_none": ("lite", "baseline"), "neutral_against_none": ("neutral", "baseline"), "mini_against_none": ("mini", "baseline"),
         "open_against_none": ("open", "baseline"), "lite_against_neutral": ("lite", "neutral"), "open_against_lite": ("open", "lite"),
         "mini_against_lite": ("mini", "lite"), "mini_against_neutral": ("mini", "neutral")}


def load():
    rows = []
    for name in ("granite4-3b", "llama3.2-3b"):
        with gzip.open(HERE / "results" / f"{name}.jsonl.gz", "rt", encoding="utf-8") as stream:
            rows += [json.loads(line) for line in stream]
    return rows


def summary(rows):
    wrong = [r for r in rows if not r["correct"]]
    brief = [r for r in rows if r["output_tokens"] <= BRIEF]
    longer = [r for r in rows if r["output_tokens"] > BRIEF]
    return {"answers": len(rows), "right": sum(r["correct"] for r in rows), "percent": 100 * fmean(r["correct"] for r in rows),
            "needless_unknown": sum(r["needless_unknown"] for r in rows),
            "wrong_without_answer": sum(not r["answered"] for r in wrong),
            "wrong_with_another_answer": sum(r["answered"] and not r["needless_unknown"] for r in wrong),
            "brief": len(brief), "brief_right": sum(r["correct"] for r in brief),
            "longer": len(longer), "longer_right": sum(r["correct"] for r in longer),
            "cut_off": sum(r["stop"] == "max_tokens" for r in rows), "overflow": sum(r["overflow"] for r in rows),
            "input_tokens": fmean(r["input_tokens"] for r in rows), "output_tokens": fmean(r["output_tokens"] for r in rows),
            "right_by_kind": dict(sorted(Counter(r["family"] for r in rows if r["correct"]).items()))}


def points(rows, arm, other, brief=False):
    """Arm minus other, in points of right answers or of brief ones, with a 95% interval over questions."""
    found = {a: {} for a in (arm, other)}
    for r in rows:
        if r["arm"] in found:
            found[r["arm"]].setdefault(r["id"], []).append(int(r["output_tokens"] <= BRIEF if brief else r["correct"]))
    pairs = [(found[arm][q], found[other][q]) for q in sorted(found[arm])]
    low, high = analyse.interval(pairs)
    return {"points": 100 * fmean(fmean(a) - fmean(b) for a, b in pairs), "low": 100 * low, "high": 100 * high}


def moved(rows, arm, other="baseline"):
    """Answer by answer: the same model and question under `other` and under `arm`."""
    one, two = ({(r["model"], r["id"]): r for r in rows if r["arm"] == a} for a in (other, arm))
    lost = [k for k in one if one[k]["correct"] and not two[k]["correct"]]
    return {"lost": len(lost), "won": sum(two[k]["correct"] and not one[k]["correct"] for k in one),
            "lost_to_unknown": sum(two[k]["needless_unknown"] for k in lost),
            "lost_to_another_answer": sum(two[k]["answered"] and not two[k]["needless_unknown"] for k in lost),
            "lost_without_answer": sum(not two[k]["answered"] for k in lost),
            "lost_and_became_brief": sum(one[k]["output_tokens"] > BRIEF >= two[k]["output_tokens"] for k in lost),
            "same_text": sum(one[k]["response"].strip() == two[k]["response"].strip() for k in one)}


def beyond_half(rows, arm):
    """The points of an arm less half the points of lite, both against no prompt, with an interval. For neutral this is E19 of the card."""
    share = {}
    for r in rows:
        share.setdefault(r["id"], {}).setdefault(r["arm"], []).append(int(r["correct"]))
    each = [{a: fmean(v) for a, v in share[q].items()} for q in sorted(share)]
    pairs = [([s[arm] - s["baseline"]], [(s["lite"] - s["baseline"]) / 2]) for s in each]
    low, high = analyse.interval(pairs)
    return {"points": 100 * fmean(a[0] - b[0] for a, b in pairs), "low": 100 * low, "high": 100 * high}


def flips_in_the_first_run():
    """Luck alone: the first run asked every question three times. Of the pairs that begin with a right answer without a prompt,
    how many are wrong when the same model gets the same question again?"""
    answers = {}
    for name in ("granite4-3b", "llama3.2-3b"):
        for path in (HERE.parent / "2026-12-pilot" / "results").glob(f"*{name}*.jsonl.gz"):
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                for r in map(json.loads, stream):
                    if r["arm"] == "baseline":
                        answers.setdefault((name, r["id"]), []).append(r["correct"])
    again = {}      # by question, both models together
    for (_, q), tries in answers.items():
        again.setdefault(q, []).extend(not b for i, a in enumerate(tries) for j, b in enumerate(tries) if i != j and a)
    again = [v for _, v in sorted(again.items()) if v]
    r, means = random.Random(0), []
    for _ in range(analyse.DRAWS):
        means.append(fmean(x for v in r.choices(again, k=len(again)) for x in v))
    means.sort()
    return {"questions": len({q for _, q in answers}), "answers": sum(map(len, answers.values())),
            "wrong_again_percent": 100 * fmean(x for v in again for x in v),
            "low": 100 * means[int(0.025 * len(means))], "high": 100 * means[int(0.975 * len(means)) - 1]}


def main():
    rows = load()
    models = sorted({r["model"] for r in rows})
    kinds = sorted({r["family"] for r in rows})
    lost = {a: {(r["model"], r["id"]) for r in rows if r["arm"] == a and not r["correct"]} for a in ("lite", "neutral")}
    right = {(r["model"], r["id"]) for r in rows if r["arm"] == "baseline" and r["correct"]}
    found = {
        "questions": len({r["id"] for r in rows}), "answers": len(rows), "models": len(models),
        "arms": {a: summary([r for r in rows if r["arm"] == a]) for a in ARMS},
        "by_model": {m.split(":")[0].replace(".", "_"): {
            "arms": {a: summary([r for r in rows if r["arm"] == a and r["model"] == m]) for a in ARMS},
            "points": {n: points([r for r in rows if r["model"] == m], *p) for n, p in PAIRS.items()},
            "brief_points_lite_against_neutral": points([r for r in rows if r["model"] == m], "lite", "neutral", brief=True)} for m in models},
        "points": {n: points(rows, *p) for n, p in PAIRS.items()},
        "net_lost": {a: moved(rows, a)["lost"] - moved(rows, a)["won"] for a in ("lite", "neutral")},
        "net_lost_by_kind": {a: {k: moved(only, a)["lost"] - moved(only, a)["won"] for k in kinds
                                 for only in [[r for r in rows if r["family"] == k]]} for a in ("lite", "neutral")},
        # the four kinds that lose most with lite, chosen after looking
        "net_lost_in_four_kinds": {a: sum(moved(four, a)["lost"] - moved(four, a)["won"] for four in [
            [r for r in rows if r["family"] in ("base_rate", "counterexample", "hostile_text", "stock")]]) for a in ("lite", "neutral")},
        "cut_off": sum(r["stop"] == "max_tokens" for r in rows), "first_run": flips_in_the_first_run(),
        "neutral_beyond_half_of_lite": beyond_half(rows, "neutral"), "mini_beyond_half_of_lite": beyond_half(rows, "mini"),
        "moved": {a: moved(rows, a) for a in ARMS[1:]}, "open_moved_from_lite": moved(rows, "open", "lite"),
        "lost_with_both_long_texts": len(right & lost["lite"] & lost["neutral"]),
        # the smallest and largest loss when one kind of question is left out
        "one_kind_left_out": {n: [f([points([r for r in rows if r["family"] != k], *PAIRS[n])["points"] for k in kinds]) for f in (min, max)]
                              for n in ("lite_against_none", "neutral_against_none", "lite_against_neutral", "open_against_lite", "mini_against_none")},
        "without_missing_input": {n: points([r for r in rows if r["family"] != "missing_input"], *PAIRS[n])
                                  for n in ("lite_against_none", "neutral_against_none", "lite_against_neutral")},
        "largest_input_and_output": max(r["input_tokens"] + r["output_tokens"] for r in rows),
        "answered_by": sorted({n for r in rows for n in r["answered_by"]}),
    }
    (HERE / "after_the_run.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
