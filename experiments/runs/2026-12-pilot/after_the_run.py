"""Where the lost points went. Written after the results were known, so it explains and proves nothing.

    python3 after_the_run.py

It reads the published answers in results/ and writes after_the_run.json.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHORT = 15      # tokens: hardly more than the answer line. Chosen after looking at the answers.


def load(name):
    with gzip.open(HERE / "results" / f"{name}.jsonl.gz", "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def summary(rows):
    done = [r for r in rows if r["stop"] != "max_tokens"]
    wrong = [r for r in rows if not r["correct"]]
    short = [r for r in rows if r["output_tokens"] <= SHORT]
    return {"answers": len(rows), "right": sum(r["correct"] for r in rows), "finished": len(done),
            "right_among_finished": sum(r["correct"] for r in done),
            "needless_unknown": sum(r["needless_unknown"] for r in rows),
            "wrong_without_answer": sum(not r["answered"] for r in wrong),
            "wrong_with_another_answer": sum(r["answered"] and not r["needless_unknown"] for r in wrong),
            "short": len(short), "short_right": sum(r["correct"] for r in short),
            "longer": len(rows) - len(short), "longer_right": sum(r["correct"] for r in rows if r["output_tokens"] > SHORT),
            "mean_output_tokens": sum(r["output_tokens"] for r in rows) / len(rows),
            "right_by_kind": {k: sum(r["correct"] for r in rows if r["family"] == k) for k in sorted({r["family"] for r in rows})}}


def by_arm(rows):
    return {arm: summary([r for r in rows if r["arm"] == arm]) for arm in sorted({r["arm"] for r in rows})}


def pairs(rows):
    """The same model, question and repeat, once without a prompt and once with lite."""
    one, two, vote = ({(r["model"], r["id"], r["repeat"]): r for r in rows if r["arm"] == a} for a in ("baseline", "lite", "consistency"))
    lost = [k for k in one if one[k]["correct"] and not two[k]["correct"]]
    return {"lost": len(lost), "won": sum(two[k]["correct"] and not one[k]["correct"] for k in one),
            "lost_to_unknown": sum(two[k]["needless_unknown"] for k in lost),
            "lost_to_another_answer": sum(two[k]["answered"] and not two[k]["needless_unknown"] for k in lost),
            "lost_without_answer": sum(not two[k]["answered"] for k in lost),
            "lost_and_became_short": sum(one[k]["output_tokens"] > SHORT >= two[k]["output_tokens"] for k in lost),
            "vote_has_the_text_of_the_single_answer": sum(vote[k]["response"].strip() == one[k]["response"].strip() for k in one)}


def points(rows, arm, other="baseline"):
    """Share of right answers, arm minus other, in points."""
    share = {a: [r["correct"] for r in rows if r["arm"] == a] for a in (arm, other)}
    return 100 * (sum(share[arm]) / len(share[arm]) - sum(share[other]) / len(share[other]))


def without_rules(rows):
    """The rule-by-rule run has 44 combinations. One of them holds no rule at all."""
    none = [r for r in rows if set(r["arm"].split(":")[1]) == {"0"}]
    some = [r for r in rows if set(r["arm"].split(":")[1]) != {"0"}]
    share = [100 * sum(r["correct"] for r in part) / len(part) for part in (none, some)]
    return {"answers_without": len(none), "right_without": sum(r["correct"] for r in none), "percent_without": share[0], "percent_with": share[1],
            "points": share[1] - share[0]}


def exact_rule_p(rows):
    """results.json drew the p of each rule at random. Here every way to flip the signs is counted. Returns the smallest
    p after Holm's correction for 40 rules."""
    right = defaultdict(dict)
    for r in rows:
        right[r["id"]][r["arm"].split(":")[1]] = int(r["correct"])
    found = []
    for rule in range(40):
        moved = []
        for arms in right.values():
            part = [[right for flags, right in arms.items() if flags[rule] == flag] for flag in "10"]
            moved.append(Fraction(sum(part[0]), len(part[0])) - Fraction(sum(part[1]), len(part[1])))
        ways = Counter({Fraction(0): 1})
        for d in filter(None, moved):
            ways = sum((Counter({total + step: n for total, n in ways.items()}) for step in (d, -d)), Counter())
        found.append(sum(n for total, n in ways.items() if abs(total) >= abs(sum(moved))) / sum(ways.values()))
    return min(1, 40 * min(found))


def main():
    tight, roomy, rules = load("hosted_tight"), load("hosted_roomy"), load("rules")
    granite, llama = load("granite4-3b"), load("llama3.2-3b")
    local = granite + llama
    single = [r for r in local if r["calls"] == 1]
    out = {"hosted_tight": by_arm(tight), "hosted_roomy": by_arm(roomy), "granite4_3b": by_arm(granite), "llama3_2_3b": by_arm(llama),
           "local": by_arm(local), "rules": summary(rules),
           "local_pairs": pairs(local), "without_rules": without_rules(rules), "exact_smallest_rule_p_holm": exact_rule_p(rules),
           "points": {"tight": {a: points(tight, a) for a in ("verify", "mini", "refine")},
                      "roomy": {a: points(roomy, a) for a in ("consistency", "refine")}},
           "tight_all_arms": summary(tight),
           "local_context": {"size": max(r["context"] for r in local), "most_tokens_in_and_out": max(r["input_tokens"] + r["output_tokens"] for r in single),
                             "overflows": sum(bool(r["overflow"]) for r in local)}}
    (HERE / "after_the_run.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("written")


if __name__ == "__main__":
    main()
