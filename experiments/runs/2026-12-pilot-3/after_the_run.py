"""What lies behind the seven verdicts. It explains and proves nothing: no test of the card rests on it.

    python3 after_the_run.py

The looks were chosen while the plan was being frozen, before the first real answer. It reads the published questions and
answers and writes after_the_run.json. The intervals are the ones of analyse.py.
"""
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import fmean, median
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]), str(HERE.parents[1])]
import analyse  # noqa: E402
from evaluate import ARMS, BRIEF, PAIRS  # noqa: E402

MODELS = ("granite4-3b", "llama3.2-3b")


def load(folder):
    rows = []
    for name in MODELS:
        with gzip.open(folder / f"{name}.jsonl.gz", "rt", encoding="utf-8") as stream:
            rows += [{**json.loads(line), "model": name.replace(".", "_")} for line in stream]
    return rows


def points(rows, arm, other):
    """Arm minus other, in points of right answers, with a 95% interval over questions."""
    found = {a: {} for a in (arm, other)}
    for r in rows:
        if r["arm"] in found:
            found[r["arm"]].setdefault(r["id"], []).append(int(r["correct"]))
    pairs = [(found[arm][q], found[other][q]) for q in sorted(found[arm])]
    low, high = analyse.interval(pairs)
    return {"points": 100 * fmean(fmean(a) - fmean(b) for a, b in pairs), "low": 100 * low, "high": 100 * high}


def summary(rows):
    wrong = [r for r in rows if not r["correct"]]
    return {"answers": len(rows), "right": sum(r["correct"] for r in rows), "percent": 100 * fmean(r["correct"] for r in rows),
            "needless_unknown": sum(r["needless_unknown"] for r in rows),
            "wrong_without_answer": sum(not r["answered"] for r in wrong),
            "wrong_with_another_answer": sum(r["answered"] and not r["needless_unknown"] for r in wrong),
            "brief": sum(r["output_tokens"] <= BRIEF for r in rows), "cut_off": sum(r["stop"] == "max_tokens" for r in rows),
            "overflow": sum(r["overflow"] for r in rows),
            "input_tokens": fmean(r["input_tokens"] for r in rows), "output_tokens": fmean(r["output_tokens"] for r in rows),
            "output_tokens_median": median(r["output_tokens"] for r in rows),
            "right_by_kind": dict(sorted(Counter(r["family"] for r in rows if r["correct"]).items()))}


def moved(rows, arm, other="baseline"):
    """Answer by answer: the same model and question under `other` and under `arm`."""
    one, two = ({(r["model"], r["id"]): r for r in rows if r["arm"] == a} for a in (other, arm))
    lost = [k for k in one if one[k]["correct"] and not two[k]["correct"]]
    won = sum(two[k]["correct"] and not one[k]["correct"] for k in one)
    return {"lost": len(lost), "won": won, "net_lost": len(lost) - won,
            "lost_to_unknown": sum(two[k]["needless_unknown"] for k in lost),
            "lost_to_another_answer": sum(two[k]["answered"] and not two[k]["needless_unknown"] for k in lost),
            "lost_without_answer": sum(not two[k]["answered"] for k in lost),
            "lost_and_became_brief": sum(one[k]["output_tokens"] > BRIEF >= two[k]["output_tokens"] for k in lost)}


def main(folder=HERE / "results"):
    rows = load(folder)
    models, kinds = (sorted({r[f] for r in rows}) for f in ("model", "family"))
    by_model = {m: [r for r in rows if r["model"] == m] for m in models}
    by_kind = {k: [r for r in rows if r["family"] == k] for k in kinds}
    found = {
        "questions": len({r["id"] for r in rows}), "answers": len(rows), "models": len(models),
        "arms": {a: summary([r for r in rows if r["arm"] == a]) for a in ARMS},
        "by_model": {m: {a: summary([r for r in mine if r["arm"] == a]) for a in ARMS} for m, mine in by_model.items()},
        "points_by_kind": {n: {k: points(some, *p) for k, some in by_kind.items()} for n, p in PAIRS.items()},
        "one_kind_left_out": {n: {k: points([r for r in rows if r["family"] != k], *p) for k in kinds} for n, p in PAIRS.items()},
        "moved_from_none": {a: moved(rows, a) for a in ARMS[1:]},
        "cut_off": sum(r["stop"] == "max_tokens" for r in rows),
        "largest_input_and_output": max(r["input_tokens"] + r["output_tokens"] for r in rows)}
    return found


if __name__ == "__main__":
    (HERE / "after_the_run.json").write_text(json.dumps(main(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
