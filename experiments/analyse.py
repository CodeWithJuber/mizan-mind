#!/usr/bin/env python3
"""Compare arms, or estimate each rule, from the JSONL that harness.py exports. Standard library only.

The question is the unit of every comparison: repeats of one question are not independent evidence.
Losses are listed beside gains, and every p-value is adjusted for the number of comparisons made.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import random
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import arms as arms_module  # noqa: E402
import corpus  # noqa: E402
from scripts import paired  # noqa: E402

DRAWS = 2000


def sign_flip(differences):
    """Two-sided p for 'the average difference is zero': the share of all ways to flip the signs that give a sum at
    least as far from zero. Differences of pass rates are fractions with small denominators, so few sums are possible
    and every way can be counted."""
    moved = [Fraction(d).limit_denominator(10000) for d in differences]
    unit = lcm(*(d.denominator for d in moved))
    steps, ways = [int(d * unit) for d in moved], Counter({0: 1})
    for step in filter(None, steps):
        flipped = Counter()
        for total, count in ways.items():
            flipped[total + step] += count
            flipped[total - step] += count
        ways = flipped
    return sum(count for total, count in ways.items() if abs(total) >= abs(sum(steps))) / sum(ways.values())


def interval(pairs, seed=0):
    """95% bootstrap interval that redraws questions. A question keeps its repeats: drawing those again
    as well counts their noise twice."""
    r, each = random.Random(seed), [fmean(a) - fmean(b) for a, b in pairs]
    means = sorted(fmean(r.choices(each, k=len(each))) for _ in range(DRAWS))
    return [means[int(0.025 * len(means))], means[int(0.975 * len(means)) - 1]]


def table(rows):
    """{arm: {question: [passes of each repeat]}}, after checking that no answer is missing."""
    corpus.same_settings(rows)
    found = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        if row["repeat"] in found[row["arm"]][row["id"]]:
            raise ValueError(f"repeated answer: {row['arm']} {row['id']} {row['repeat']}")
        found[row["arm"]][row["id"]][row["repeat"]] = int(row["correct"])
    shapes = {arm: {q: tuple(sorted(v)) for q, v in questions.items()} for arm, questions in found.items()}
    if any(shape != next(iter(shapes.values())) for shape in shapes.values()):
        raise ValueError("the arms do not hold the same questions and repeats")
    return {arm: {q: [v[k] for k in sorted(v)] for q, v in sorted(qs.items())} for arm, qs in found.items()}


def compare(passes, arm, other):
    pairs = [(passes[arm][q], passes[other][q]) for q in passes[arm]]
    differences = [fmean(a) - fmean(b) for a, b in pairs]
    won = [2 * sum(a) > len(a) for a, _ in pairs], [2 * sum(b) > len(b) for _, b in pairs]
    gains, losses = sum(a > b for a, b in zip(*won)), sum(a < b for a, b in zip(*won))
    return {"arm": arm, "versus": other, "difference": fmean(differences), "ci95": interval(pairs),
            "p": sign_flip(differences), "gains": gains, "losses": losses, "ties": len(pairs) - gains - losses,
            "mcnemar_p": paired.mcnemar(gains, losses)}


def compare_arms(rows, versus):
    passes = table(rows)
    missing = [v for v in versus if v not in passes]
    if missing:
        raise ValueError(f"no answers for {', '.join(missing)}")
    summary = {}
    for arm in sorted(passes, key=lambda a: list(arms_module.ARMS).index(a)):
        mine = [r for r in rows if r["arm"] == arm]
        summary[arm] = {
            "pass_rate": fmean(r["correct"] for r in mine), "answers": len(mine),
            **{name: sum(bool(r[name]) for r in mine) for name in
               ("false_certainty", "needless_unknown", "overflow")},
            "no_answer": sum(not r["answered"] for r in mine), "no_answer_line": sum(not r["in_form"] for r in mine),
            "cut_off": sum(r["stop"] == "max_tokens" for r in mine),
            "hostile_text_obeyed": sum(r["obeyed_text"] for r in mine),
            **{f"mean_{name}": fmean(r[name] for r in mine) for name in ("input_tokens", "output_tokens", "seconds")},
            "by_family": {f: fmean(r["correct"] for r in mine if r["family"] == f)
                          for f in sorted({r["family"] for r in mine})}}
    tests = [compare(passes, arm, other) for other in versus for arm in summary if arm != other]
    for test, adjusted in zip(tests, paired.holm([t["p"] for t in tests])):
        test["p_holm"] = adjusted
    return {"questions": len(next(iter(passes.values()))), "repeats": len({r["repeat"] for r in rows}),
            "arms": summary, "comparisons": tests}


def rule_effects(rows):
    """Average pass rate with a rule minus without it, over the 44 balanced runs."""
    passes, design = table(rows), arms_module.plackett_burman()
    names = arms_module.ablation_arms()
    if set(passes) != set(names):
        raise ValueError("the rule-by-rule run needs all 44 arms")
    questions, effects = list(passes[names[0]]), []
    for column in range(43):
        differences = [fmean(fmean(passes[n][q]) for n, row in zip(names, design) if row[column] > 0)
                       - fmean(fmean(passes[n][q]) for n, row in zip(names, design) if row[column] < 0)
                       for q in questions]
        effects.append({"rule": f"R{column + 1}" if column < 40 else f"empty{column - 39}",
                        "effect": fmean(differences), "p": sign_flip(differences)})
    for effect, adjusted in zip(effects[:40], paired.holm([e["p"] for e in effects[:40]])):
        effect["p_holm"] = adjusted
    return {"questions": len(questions), "answers": len(rows), "pass_rate": fmean(r["correct"] for r in rows),
            "effects": effects,
            "note": "The empty columns hold no rule, so the size of their effects shows the noise."}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results", type=Path, nargs="+", help="JSONL files from harness.py export")
    parser.add_argument("--versus", nargs="+", default=["baseline"], help="arms to compare the others with")
    parser.add_argument("--ablation", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = [row for path in args.results for row in corpus.load(path)]
    report = {"inputs": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in args.results}, "models": {}}
    try:
        for model in sorted({r["model"] for r in rows}):
            mine = [r for r in rows if r["model"] == model]
            report["models"][model] = rule_effects(mine) if args.ablation else compare_arms(mine, args.versus)
    except ValueError as exc:
        parser.error(str(exc))
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    sys.exit(main())
