"""Where the lost points went. Written after the results were known, so it explains and proves nothing.

    python3 after_the_run.py

It reads the published answers in results/ and writes after_the_run.json.
"""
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


def main():
    tight, roomy, rules = load("hosted_tight"), load("hosted_roomy"), load("rules")
    granite, llama = load("granite4-3b"), load("llama3.2-3b")
    local = granite + llama
    single = [r for r in local if r["calls"] == 1]
    out = {"hosted_tight": by_arm(tight), "hosted_roomy": by_arm(roomy), "granite4_3b": by_arm(granite), "llama3_2_3b": by_arm(llama),
           "local": by_arm(local), "rules": summary(rules),
           "tight_all_arms": summary(tight),
           "local_context": {"size": max(r["context"] for r in local), "most_tokens_in_and_out": max(r["input_tokens"] + r["output_tokens"] for r in single),
                             "overflows": sum(bool(r["overflow"]) for r in local)}}
    (HERE / "after_the_run.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("written")


if __name__ == "__main__":
    main()
