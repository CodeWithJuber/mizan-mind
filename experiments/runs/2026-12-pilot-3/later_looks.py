"""Six looks that were chosen after the answers had been seen. No test of the card rests on them, and no verdict changes with them.

    python3 later_looks.py

1. The grader wants the last line in the form that the question asks for. Some answers have the right value and extra words
   ("180 valves are left at the end."). Here an answer counts too when the value that it states at its end is the right one.
2. A stock question starts with a number of things of which some are used. Here the wrong answers are counted that are the
   result of leaving this step out.
3. Three versions are one text at three sizes: its first sentence, its first part and all of it. Here each is set beside no prompt.
4. How many brief answers are right, and what is left of the loss where both answers show some working.
5. The second run on the same four kinds of question, and its stock questions, with the same rules.
6. UNKNOWN where it was not needed. The frozen grader counts it after ANSWER or as the whole reply. Here a wrong answer counts too when its
   last line, or its text after ANSWER, has one of the wordings of OPEN_END. No other wording is read.

The separate check of the run asked for the last three looks and found one right answer that the first look had missed. The figures for
each model by the frozen grade are the ones of results.json, under names that the ledger can read.

It reads the published questions and answers and writes later_looks.json. The intervals are the ones of analyse.py.
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2]), str(HERE.parents[1])]
import analyse  # noqa: E402
import corpus  # noqa: E402
from after_the_run import load  # noqa: E402
from evaluate import ARMS, BRIEF, CAUSES, NO_DEFAULT, PAIRS, matched, points  # noqa: E402
from scripts import paired  # noqa: E402

OPEN_END = re.compile(r"unknown|cannot be determined|can't be determined|not enough information", re.I)


def stated(row):
    """What an answer says at its end: the text after ANSWER, or else its last line that holds a letter or a digit."""
    if row["stop"] == "max_tokens" or row["overflow"]:
        return ""
    lines = [line for line in row["response"].splitlines() if re.search(r"\w", line)]
    if row["answered"] and re.search(r"\w", row["given"]):
        return row["given"]
    after = re.split(r"(?i)\banswer[*_`]*\s*:", row["response"])[-1] if row["answered"] else ""      # "**Answer:**" on a line of its own
    return next((line for line in after.splitlines() if re.search(r"\w", line)), lines[-1] if lines else "")


def right_value(row, right):
    """The last number of that text is the right one, and the text does not take it back. Where NONE is right, it says NONE."""
    if row["correct"]:
        return True
    text = stated(row)
    if OPEN_END.search(text):
        return False
    numbers, none = re.findall(r"(?<![\w.])\d+(?:\.\d+)?", text.replace(",", "")), re.search(r"\bnone\b", text, re.I)
    if right == "NONE":
        return bool(none) and not numbers
    return not none and bool(numbers) and float(numbers[-1]) == float(right)


def without_the_use(question):
    """The result of a stock question when the things that are used are not taken away."""
    start, _, crates, each, damaged = map(int, re.search(
        r"starts with (\d+).*? uses (\d+).*? then (\d+) crates with (\d+).*? then (\d+)%", question["prompt"], re.S).groups())
    return (start + crates * each) * (100 - damaged) / 100


def left_out(row, wrong):
    numbers = re.findall(r"\d+(?:\.\d+)?", stated(row).replace(",", ""))
    return not row["value"] and bool(numbers) and abs(float(numbers[-1]) - wrong) <= 1        # the models round it


def every_pair(rows, field):
    return {name: points(analyse, rows, *pair, field) for name, pair in PAIRS.items()}


def one_text(rows):
    """One text at three sizes against no prompt: tokens added, and points by the frozen grade."""
    size = {arm: sum(r["input_tokens"] for r in rows if r["arm"] == arm) / sum(r["arm"] == arm for r in rows) for arm in ARMS}
    return {arm: {"tokens_added": size[arm] - size["baseline"], **points(analyse, rows, arm, "baseline")}
            for arm in ("one_line", "unrelated_short", "unrelated")}


def brevity(rows):
    """Brief answers, and the pairs of no prompt and the long text in which neither answer is brief."""
    short = [r for r in rows if r["output_tokens"] <= BRIEF]
    one, two = ({(r["model"], r["id"]): r for r in rows if r["arm"] == a} for a in ("baseline", "unrelated"))
    shown = [k for k in one if min(one[k]["output_tokens"], two[k]["output_tokens"]) > BRIEF]
    lost = [two[k] for k in one if one[k]["correct"] and not two[k]["correct"]]
    return {"brief": len(short), "brief_and_right": sum(r["correct"] for r in short), "both_show_working": len(shown),
            "right_without_a_prompt": sum(one[k]["correct"] for k in shown), "right_with_the_long_text": sum(two[k]["correct"] for k in shown),
            "lost_and_became_brief_and_unknown": sum(r["needless_unknown"] and r["output_tokens"] <= BRIEF for r in lost)}


def second_run():
    """The run of 28 December 2026, whose texts were a licence (`neutral`) and three prompts, on the four kinds and on all ten."""
    folder = HERE.parent / "2026-12-pilot-2"
    questions = {q["id"]: q for q in corpus.load(folder / "data" / "questions.jsonl")}
    rows = load(folder / "results")
    kinds = {r["family"] for r in load(HERE / "results")}
    four, stock = [r for r in rows if r["family"] in kinds], [r for r in rows if r["family"] == "stock"]
    for row in stock:                                                              # the other kinds have answers of another form
        row["value"] = right_value(row, questions[row["id"]]["answer"])
    arms = ("baseline", "neutral", "mini", "lite", "open")
    granite = [r for r in stock if r["model"].startswith("granite4")]
    return {"licence_text": {"all_ten_kinds": points(analyse, rows, "neutral", "baseline"), "the_four_kinds": points(analyse, four, "neutral", "baseline")},
            "mini": {"all_ten_kinds": points(analyse, rows, "mini", "baseline"), "the_four_kinds": points(analyse, four, "mini", "baseline")},
            "stock": {a: {"answers": sum(r["arm"] == a for r in stock), "right": sum(r["correct"] for r in stock if r["arm"] == a),
                          "right_value": sum(r["value"] for r in stock if r["arm"] == a)} for a in arms},
            "granite4_stock_use_left_out": {a: sum(left_out(r, without_the_use(questions[r["id"]])) for r in granite if r["arm"] == a) for a in arms},
            "granite4_stock_answers": len(granite) // len(arms)}


def main():
    questions = {q["id"]: q for q in corpus.load(HERE / "data" / "questions.jsonl")}
    rows = load(HERE / "results")
    for row in rows:
        row["value"] = right_value(row, questions[row["id"]]["answer"])
    models = sorted({r["model"] for r in rows})
    alone = {m: every_pair([r for r in rows if r["model"] == m], "value") for m in models}
    looked_at = {n: [r for r in rows if n != "presence" or r["model"] == NO_DEFAULT.replace(":", "-").replace(".", "_")] for n in CAUSES}
    chance = [analyse.sign_flip([sum(a) / len(a) - sum(b) / len(b) for a, b in matched(looked_at[n], *PAIRS[n], "value")]) for n in CAUSES]
    stock = [r for r in rows if r["family"] == "stock"]

    def count(some, test):
        return {arm: sum(bool(test(r)) for r in some if r["arm"] == arm) for arm in ARMS}

    only_form = [r for r in rows if r["value"] and not r["correct"]]
    return {
        "frozen_grade_by_model": {m: every_pair([r for r in rows if r["model"] == m], "correct") for m in models},
        "one_text": {"both": one_text(rows), **{m: one_text([r for r in rows if r["model"] == m]) for m in models}},
        "right_value": {
            "all": every_pair(rows, "value"), "by_model": alone, "right": count(rows, lambda r: r["value"]),
            "right_by_model": {m: count([r for r in rows if r["model"] == m], lambda r: r["value"]) for m in models},
            "causes": {n: {"p": p, "p_holm": h} for n, p, h in zip(CAUSES, chance, paired.holm(chance), strict=True)}},
        "marked_wrong_for_form": {
            "all": len(only_form), "by_arm": count(only_form, lambda r: True),
            "by_model": {m: count([r for r in only_form if r["model"] == m], lambda r: True) for m in models},
            "by_kind": dict(sorted(Counter(r["family"] for r in only_form).items())),
            "stock": {m: count([r for r in only_form if r["model"] == m and r["family"] == "stock"], lambda r: True) for m in models}},
        "brevity": brevity(rows),
        "stock_without_the_calls": {field: points(analyse, stock, "mini_open", "mini", field) for field in ("correct", "value")},
        "stock_against_no_prompt": {arm: {field: points(analyse, stock, arm, "baseline", field) for field in ("correct", "value")} for arm in ("mini", "mini_open")},
        "base_rate_loss": {m: points(analyse, [r for r in rows if r["model"] == m and r["family"] == "base_rate"], "unrelated", "baseline") for m in models},
        "unknown_in_any_form": count(rows, lambda r: r["needless_unknown"] or not r["correct"] and OPEN_END.search(stated(r))),
        "second_run": second_run(),
        "stock_wrong_value": {m: count([r for r in stock if r["model"] == m], lambda r: not r["value"]) for m in models},
        "stock_right_value": {m: count([r for r in stock if r["model"] == m], lambda r: r["value"]) for m in models},
        "stock_use_left_out": {m: count([r for r in stock if r["model"] == m],
                                        lambda r: left_out(r, without_the_use(questions[r["id"]]))) for m in models}}


if __name__ == "__main__":
    (HERE / "later_looks.json").write_text(json.dumps(main(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
