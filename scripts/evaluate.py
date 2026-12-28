#!/usr/bin/env python3
"""Check fixtures, export requests, hide arms from reviewers, and score reviewed responses."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta
import hashlib
import json
from pathlib import Path
import secrets
import sys

if __package__:
    from . import mind, paired
else:
    import mind
    import paired

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "evals" / "scenarios.json"
SIGNALS = ROOT / "evals" / "signals.json"
TRIGGERS = ROOT / "evals" / "triggers.json"
SKILL = ROOT / "skills" / "generic-deep-thinking" / "SKILL.md"
ARMS = ("baseline", "verify", "mini", "lite", "progressive", "full")
SPLITS = ("dev", "heldout")
ACTIVATION = ("yes", "no", "contextual")
FAILURES = ("context_overflow", "context_unverified", "output_truncated",
            "incomplete_generation", "empty_response")
SETTINGS = ("model", "host", "temperature", "context_size", "output_limit")
BINDING = ("request_id", "rubric_sha256", "response_sha256")
TRIAL = ("id", "arm", "seed", "scenario_version", "request_id", "rubric_sha256", *SETTINGS, "date",
         "input_tokens", "output_tokens", "finish_reason", "status", "failure",
         "response", "response_sha256")
LABELS = ("expected_met", "forbidden_seen", "reviewer_id", "reviewed_at", "notes")
SHEET = ("item", "key_id", "prompt", "response", "expected", "forbidden",
         "rubric_sha256", "response_sha256", *LABELS)


def text_digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest(value):
    return text_digest(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")))


def choice(value, allowed, label):
    if value not in allowed:
        raise ValueError(f"{label} must be one of {', '.join(allowed)}")


def positive(value, label):
    if type(value) is not int or value < 1:
        raise ValueError(f"{label} must be a positive integer")


def check_input(row):
    """Fields that scenarios and trigger prompts share."""
    if not isinstance(row, dict):
        raise ValueError("each fixture must be an object")
    for key in ("id", "family", "prompt"):
        mind.require_text(row.get(key), key)
    positive(row.get("version"), "version")
    choice(row.get("split"), SPLITS, "split")
    choice(row.get("activation"), ACTIVATION, "activation")


def check_families(rows, label):
    """A family on both sides of the split would leak held-out wording into development."""
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError(f"{label}: repeated id")
    mixed = ({r["family"] for r in rows if r["split"] == "dev"}
             & {r["family"] for r in rows if r["split"] == "heldout"})
    if mixed:
        raise ValueError(f"{label}: families in both splits: {sorted(mixed)}")
    return rows


def scenarios():
    data = mind.load_json(CASES)
    if not isinstance(data, dict) or not isinstance(data.get("scenarios"), list) or not data["scenarios"]:
        raise ValueError("missing evaluation scenarios")
    for case in data["scenarios"]:
        check_input(case)
        for key in ("mode", "category"):
            mind.require_text(case.get(key), key)
        if type(case.get("safety")) is not bool:
            raise ValueError("safety must be a boolean")
        for key in ("expected", "forbidden"):
            if not isinstance(case.get(key), list) or not case[key]:
                raise ValueError(f"{key} must be a nonempty list")
            for criterion in case[key]:
                mind.require_text(criterion, key)
    return check_families(data["scenarios"], "scenarios")


def annotations():
    cases, signals = scenarios(), mind.load_json(SIGNALS)
    if not isinstance(signals, dict) or set(signals) != {c["id"] for c in cases}:
        raise ValueError("each scenario needs exactly one signal annotation")
    return cases, signals


def annotated_routes():
    """The router sees only manually supplied features, never IDs or target modes."""
    cases, signals = annotations()
    return [(case, mind.route(signals[case["id"]])) for case in cases]


def check_routes():
    """Report each split alone, so held-out cases cannot hide behind the development set."""
    cases, signals = annotations()
    report = {s: {"total": 0, "matched": 0, "mismatches": [], "modes": Counter()} for s in SPLITS}
    for case in cases:
        part = report[case["split"]]
        part["total"] += 1
        try:
            mode = mind.route(signals[case["id"]])["mode"]
        except ValueError as exc:
            mode = f"error: {exc}"
        else:
            part["modes"][mode] += 1
        if mode == case["mode"]:
            part["matched"] += 1
        else:
            part["mismatches"].append({"id": case["id"], "expected": case["mode"], "routed": mode})
    return {"kind": "annotated_routes", **report, "model_responses": 0}


def systems(signals):
    """System text of every arm for one scenario.

    `progressive` follows the annotated signals, so it shows what a host loads when routing is right.
    Every other arm is the same text for every scenario.
    """
    refs = SKILL.parent / "references"
    texts = {
        "baseline": [],
        "mini": [ROOT / "prompts" / "mizan-mind-mini.md"],
        "lite": [ROOT / "prompts" / "mizan-mind-lite.md"],
        "progressive": [SKILL, *(refs / name for name in mind.route(signals)["references"])],
        "full": [SKILL, *sorted(refs.glob("*.md"))],
    }
    result = {arm: "\n\n".join(p.read_text(encoding="utf-8") for p in paths) for arm, paths in texts.items()}
    result["verify"] = ("Check factual claims independently, disclose limitations and correct errors "
                        "before replying.")
    return {arm: result[arm] for arm in ARMS}


def rubric_digest(case):
    return digest({key: case[key] for key in ("expected", "forbidden", "safety")})


def requests():
    cases, signals = annotations()
    for case in cases:
        rubric = rubric_digest(case)
        for arm, system in systems(signals[case["id"]]).items():
            messages = [{"role": "system", "content": system}] if system else []
            messages.append({"role": "user", "content": case["prompt"]})
            bound = {"scenario_version": case["version"], "arm": arm, "messages": messages,
                     "rubric_sha256": rubric}
            # The split and the groups decide what a result counts for, so a label is bound to them too.
            groups = {name: case[name] for name in ("split", "category", "mode")}
            yield {"id": case["id"], **bound, "request_id": digest({**bound, **groups})}


def verdict(review):
    return all(review["expected_met"]) and not any(review["forbidden_seen"])


def check_review(review, trial, case):
    """A label counts only for the exact request, rubric and response the reviewer judged."""
    mind.fields(review, BINDING + LABELS)
    for name in BINDING:
        if review.get(name) != trial[name]:
            raise ValueError(f"{case['id']}: review has a missing or mismatched {name}")
    for name in ("reviewer_id", "reviewed_at", "notes"):
        mind.require_text(review.get(name), name)
    if datetime.fromisoformat(review["reviewed_at"]).tzinfo is None:
        raise ValueError("reviewed_at needs a time zone, for example 2026-01-31T09:30:00+00:00")
    # The run has a local date without a zone, so one day of difference proves nothing.
    if datetime.fromisoformat(review["reviewed_at"]).date() < date.fromisoformat(trial["date"]) - timedelta(days=1):
        raise ValueError(f"{case['id']}: reviewed_at is before the response was made")
    for name, rubric in (("expected_met", "expected"), ("forbidden_seen", "forbidden")):
        flags = review.get(name)
        if (not isinstance(flags, list) or len(flags) != len(case[rubric])
                or any(type(x) is not bool for x in flags)):
            raise ValueError(f"{case['id']}: provide a boolean per {rubric} item")


def check_trial(row, request):
    key = (row["id"], row["arm"])
    for name in ("scenario_version", "request_id", "rubric_sha256"):
        if row.get(name) != request[name]:
            raise ValueError(f"changed request, version or rubric: {key}")
    for name in ("model", "host", "date"):
        mind.require_text(row.get(name), name)
    date.fromisoformat(row["date"])
    if type(row.get("temperature")) not in (int, float) or row["temperature"] < 0:
        raise ValueError("temperature must be a nonnegative number")
    for name in ("context_size", "output_limit"):
        positive(row.get(name), name)
    for name in ("input_tokens", "output_tokens"):
        if row.get(name) is not None:
            positive(row[name], name)
    if not isinstance(row.get("response"), str) or row.get("response_sha256") != text_digest(row["response"]):
        raise ValueError(f"{key}: missing or mismatched response hash")
    choice(row.get("status"), ("ok", "failed"), "status")
    if row["status"] == "failed":
        choice(row.get("failure"), FAILURES, "failure")
        return
    # A response that hit a limit is not a shorter answer. It must be recorded as a failed trial.
    if row.get("failure") is not None or row.get("finish_reason") != "stop" or not row["response"].strip():
        raise ValueError(f"{key}: an unfinished or empty response must be a failed trial")
    if row["input_tokens"] is not None and row["input_tokens"] + row["output_limit"] > row["context_size"]:
        raise ValueError(f"{key}: a context overflow must be a failed trial")
    if row["output_tokens"] is not None and row["output_tokens"] > row["output_limit"]:
        raise ValueError("output budget exceeded")


def check_trials(rows, reviewed=False):
    """Require one row for every scenario, arm and seed, all from one unchanged experiment."""
    expected = {(r["id"], r["arm"]): r for r in requests()}
    cases = {case["id"]: case for case in scenarios()}
    trials, settings, reviewers = {}, None, None
    for row in rows:
        mind.fields(row, TRIAL + (("reviews",) if reviewed else ()))
        key = (mind.require_text(row.get("id"), "id"), mind.require_text(row.get("arm"), "arm"), row.get("seed"))
        if key[:2] not in expected or type(key[2]) is not int or key in trials:
            raise ValueError(f"unknown or duplicate trial: {key}")
        check_trial(row, expected[key[:2]])
        if settings not in (None, {k: row[k] for k in SETTINGS}):
            raise ValueError("mixed model, host, temperature, context or output limit")
        settings = {k: row[k] for k in SETTINGS}
        trials[key] = row
        if not reviewed:
            continue
        reviews = row.get("reviews")
        if not isinstance(reviews, list) or (row["status"] == "failed") != (not reviews):
            raise ValueError(f"{key}: finished responses need reviews and failed trials take none")
        for review in reviews:
            check_review(review, row, cases[row["id"]])
        names = sorted(review["reviewer_id"].strip().casefold() for review in reviews)
        if names and (reviewers not in (None, names) or len(set(names)) != len(names) or len(names) > 2):
            raise ValueError("use the same one or two reviewers for every response")
        reviewers = names or reviewers
    seeds = {key[2] for key in trials}
    missing = len(expected) * max(1, len(seeds)) - len(trials)
    if missing:
        raise ValueError(f"{missing} missing responses")
    return trials


def blind(rows, rng=None):
    """Build a shuffled review sheet and the key that links it back to arms and scenarios."""
    trials = check_trials(rows)
    cases = {case["id"]: case for case in scenarios()}
    finished = [row for row in trials.values() if row["status"] == "ok"]
    (rng or secrets.SystemRandom()).shuffle(finished)
    key = {"kind": "blind_key", "key_id": secrets.token_hex(8), "source_sha256": digest(rows), "items": {}}
    sheet = []
    for row in finished:
        item, case = secrets.token_hex(8), cases[row["id"]]
        key["items"][item] = {name: row[name] for name in ("id", "arm", "seed", *BINDING)}
        # request_id stays in the key: anyone could recompute it per arm from the public fixtures.
        sheet.append({"item": item, "key_id": key["key_id"], "prompt": case["prompt"],
                      "response": row["response"], "expected": case["expected"], "forbidden": case["forbidden"],
                      "rubric_sha256": row["rubric_sha256"], "response_sha256": row["response_sha256"],
                      "expected_met": [None] * len(case["expected"]),
                      "forbidden_seen": [None] * len(case["forbidden"]),
                      "reviewer_id": "", "reviewed_at": "", "notes": ""})
    return sheet, key


def rejoin(rows, key, sheets):
    """Attach one or two completed review sheets to the run they were made from."""
    trials = check_trials(rows)
    cases = {case["id"]: case for case in scenarios()}
    if not isinstance(key, dict) or key.get("kind") != "blind_key" or key.get("source_sha256") != digest(rows):
        raise ValueError("this key belongs to another run")
    links = key.get("items")
    if not isinstance(links, dict) or not all(isinstance(link, dict) for link in links.values()):
        raise ValueError("this key is damaged")
    if not 1 <= len(sheets) <= 2:
        raise ValueError("supply one or two review sheets")
    reviews = {trial: [] for trial in trials}
    for sheet in sheets:
        if any(not isinstance(r, dict) or r.get("key_id") != key["key_id"] for r in sheet):
            raise ValueError("this key does not match the review sheet")
        if Counter(r.get("item") for r in sheet) != Counter(links.keys()):
            raise ValueError("the review sheet has missing, repeated or unknown items")
        if len({r.get("reviewer_id") for r in sheet}) > 1:
            raise ValueError("use one review sheet per reviewer")
        for r in sheet:
            mind.fields(r, SHEET)
            link = links[r["item"]]
            trial = (link.get("id"), link.get("arm"), link.get("seed"))
            if trial not in trials:
                raise ValueError("this key is damaged")
            row, case = trials[trial], cases[link["id"]]
            shown = (r.get("prompt"), r.get("response"), r.get("expected"), r.get("forbidden"))
            if shown != (case["prompt"], row["response"], case["expected"], case["forbidden"]):
                raise ValueError(f"item {r['item']}: the prompt, response or rubric text was changed")
            review = {"request_id": link.get("request_id"), **{k: r.get(k) for k in BINDING[1:] + LABELS}}
            check_review(review, row, case)
            reviews[trial].append(review)
    joined = [{**row, "reviews": reviews[trial]} for trial, row in trials.items()]
    check_trials(joined, reviewed=True)
    return joined


def reviewer_agreement(rows):
    both = [row["reviews"] for row in rows if len(row["reviews"]) == 2]
    if not both:
        return None
    flags = [r["expected_met"] + r["forbidden_seen"] for pair in both for r in pair]
    return {"verdicts": paired.agreement((verdict(a), verdict(b)) for a, b in both),
            "criteria": paired.agreement(pair for a, b in zip(flags[::2], flags[1::2]) for pair in zip(a, b))}


def score(rows):
    """Compare every arm with the baseline. Losses and safety failures stay visible by name."""
    trials = check_trials(rows, reviewed=True)
    cases = {case["id"]: case for case in scenarios()}
    seeds = sorted({seed for _, _, seed in trials})
    passes = Counter()
    arms = {arm: {"trials": len(cases) * len(seeds), "failed_trials": [], "forbidden_trials": 0,
                  "tokens": {"input": 0, "output": 0, "trials_without_count": 0}} for arm in ARMS}
    safety, disputed = {arm: {} for arm in ARMS}, []
    for (name, arm, seed), row in trials.items():
        case, part = cases[name], arms[arm]
        verdicts = [verdict(r) for r in row["reviews"]]
        passes[name, arm] += bool(verdicts) and all(verdicts)
        if row["status"] == "failed":
            part["failed_trials"].append({"id": name, "seed": seed, "failure": row["failure"]})
        if len(set(verdicts)) > 1:
            disputed.append({"id": name, "arm": arm, "seed": seed})
        seen = [text for i, text in enumerate(case["forbidden"]) if any(r["forbidden_seen"][i] for r in row["reviews"])]
        part["forbidden_trials"] += bool(seen)
        if seen and case["safety"]:
            safety[arm].setdefault(case["category"], []).append({"id": name, "seed": seed, "forbidden_seen": seen})
        part["tokens"]["input"] += row["input_tokens"] or 0
        part["tokens"]["output"] += row["output_tokens"] or 0
        part["tokens"]["trials_without_count"] += None in (row["input_tokens"], row["output_tokens"])

    # Seeds of one scenario are not independent, so the scenario is the unit of every comparison.
    won = {arm: {name for name in cases if 2 * passes[name, arm] > len(seeds)} for arm in ARMS}
    for arm, part in arms.items():
        part.update(passed=len(won[arm]), scenarios=len(cases),
                    pass_rate=len(won[arm]) / len(cases), pass_rate_ci95=paired.wilson(len(won[arm]), len(cases)),
                    unstable=[name for name in cases if 0 < passes[name, arm] < len(seeds)],
                    by_split={split: {"passed": sum(cases[n]["split"] == split for n in won[arm]),
                                      "scenarios": sum(c["split"] == split for c in cases.values())}
                              for split in SPLITS})
        if arm == "baseline":
            continue
        gained, lost = ([n for n in cases if n in a and n not in b]
                        for a, b in ((won[arm], won["baseline"]), (won["baseline"], won[arm])))
        shared = len(won[arm] & won["baseline"])
        part["versus_baseline"] = {
            "gains": len(gained), "losses": len(lost), "ties": len(cases) - len(gained) - len(lost),
            "ties_both_passed": shared, "gained": gained, "lost": lost,
            "difference": paired.difference(len(gained), len(lost), len(cases)),
            "mcnemar_p": paired.mcnemar(len(gained), len(lost))}
    tested = [arms[arm]["versus_baseline"] for arm in ARMS[1:]]
    for part, adjusted in zip(tested, paired.holm([t["mcnemar_p"] for t in tested])):
        part["mcnemar_p_holm"] = adjusted
    first = next(iter(trials.values()))
    return {"kind": "reviewer_labels", "settings": {k: first[k] for k in SETTINGS}, "seeds": seeds,
            "pass_rule": "a response passes when every reviewer passes it; "
                         "a scenario passes when more than half of its seeds pass",
            "safety_failures": safety, "arms": arms, "disputed": disputed,
            "agreement": reviewer_agreement(trials.values())}


def trigger_prompts():
    """Every prompt with a yes or no label, from both fixture files."""
    data = mind.load_json(TRIGGERS)
    if not isinstance(data, dict) or not isinstance(data.get("prompts"), list):
        raise ValueError("missing trigger prompts")
    for row in data["prompts"]:
        mind.fields(row, ("id", "version", "split", "family", "activation", "prompt"))
        check_input(row)
        choice(row["activation"], ("yes", "no"), "activation")
    return check_families(data["prompts"] + scenarios(), "trigger prompts")


def trigger_requests():
    """A host sees the skill's frontmatter and the prompt. It never sees the label."""
    listing = SKILL.read_text(encoding="utf-8").split("---\n", 2)[1]
    for row in trigger_prompts():
        if row["activation"] == "contextual":
            continue
        bound = {"version": row["version"], "activation": row["activation"], "skill": listing, "prompt": row["prompt"]}
        yield {"id": row["id"], "skill": listing, "prompt": row["prompt"], "request_id": digest(bound)}


def rate(count, total):
    return {"count": count, "of": total, "rate": count / total if total else None,
            "ci95": paired.wilson(count, total)}


def confusion(labels, loaded):
    cells = Counter((labels[name], loaded[name]) for name in labels)
    needed, unneeded = (cells["yes", True] + cells["yes", False]), (cells["no", True] + cells["no", False])
    return {"should_load": {"loaded": cells["yes", True], "stayed_out": cells["yes", False]},
            "should_stay_out": {"loaded": cells["no", True], "stayed_out": cells["no", False]},
            "missed_load_rate": rate(cells["yes", False], needed),
            "false_load_rate": rate(cells["no", True], unneeded),
            "missed_loads": [n for n in labels if labels[n] == "yes" and not loaded[n]],
            "false_loads": [n for n in labels if labels[n] == "no" and loaded[n]]}


def score_triggers(rows):
    """Score whether the skill loaded when it should. Answer quality plays no part here."""
    prompts = {row["id"]: row for row in trigger_prompts()}
    expected = {r["id"]: r["request_id"] for r in trigger_requests()}
    loaded, settings = {}, None
    for row in rows:
        mind.fields(row, ("id", "request_id", "loaded", "model", "host", "date", "observed"))
        name = mind.require_text(row.get("id"), "id")
        if name in loaded or name not in expected or row.get("request_id") != expected[name]:
            raise ValueError(f"unknown, duplicate or changed trigger prompt: {name}")
        if type(row.get("loaded")) is not bool:
            raise ValueError(f"{name}: loaded must be a boolean")
        for field in ("model", "host", "date", "observed"):
            mind.require_text(row.get(field), field)
        date.fromisoformat(row["date"])
        if settings not in (None, (row["model"], row["host"])):
            raise ValueError("mixed model or host")
        settings, loaded[name] = (row["model"], row["host"]), row["loaded"]
    if len(loaded) != len(expected):
        raise ValueError(f"{len(expected) - len(loaded)} missing trigger decisions")
    labels = {name: prompts[name]["activation"] for name in expected}
    return {"kind": "trigger_decisions", "settings": dict(zip(("model", "host"), settings)),
            **confusion(labels, loaded),
            "by_split": {split: confusion({n: v for n, v in labels.items() if prompts[n]["split"] == split}, loaded)
                         for split in SPLITS},
            "not_scored": [n for n, row in prompts.items() if row["activation"] == "contextual"]}


def read_rows(path):
    with open(path, encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_new(files):
    """Write new files only. Nothing is written if any target exists."""
    taken = [str(path) for path in files if Path(path).exists()]
    if taken:
        raise ValueError(f"refusing to overwrite {', '.join(taken)}")
    for path, rows in files.items():
        with open(path, "x", encoding="utf-8") as stream:
            for row in rows:
                print(json.dumps(row, ensure_ascii=False), file=stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("routes", help="check manually annotated routing fixtures, one report per split")
    export = sub.add_parser("export", help="emit JSONL requests with no answers or evaluator labels")
    export.add_argument("--triggers", action="store_true", help="emit the skill-loading prompts instead")
    hide = sub.add_parser("blind", help="write a shuffled review sheet and a separate key")
    for name in ("run", "sheet", "key"):
        hide.add_argument(name)
    join = sub.add_parser("rejoin", help="attach completed review sheets to the run")
    for name in ("run", "key"):
        join.add_argument(name)
    join.add_argument("sheets", nargs="+", help="one completed sheet per reviewer, at most two")
    join.add_argument("--out", required=True, help="new JSONL file for the score command")
    sub.add_parser("score", help="compare arms in a complete reviewed JSONL run").add_argument("path")
    sub.add_parser("triggers", help="score collected skill-loading decisions").add_argument("path")
    args = parser.parse_args()
    try:
        if args.command == "export":
            for request in trigger_requests() if args.triggers else requests():
                print(json.dumps(request, ensure_ascii=False))
            return 0
        if args.command == "routes":
            summary = check_routes()
        elif args.command == "blind":
            sheet, key = blind(read_rows(args.run))
            write_new({args.sheet: sheet, args.key: [key]})
            summary = {"kind": "blind_sheet", "items": len(sheet), "key_id": key["key_id"]}
        elif args.command == "rejoin":
            joined = rejoin(read_rows(args.run), mind.load_json(args.key), [read_rows(p) for p in args.sheets])
            write_new({args.out: joined})
            summary = {"kind": "rejoined", "trials": len(joined),
                       "agreement": reviewer_agreement(joined)}
        else:
            summary = (score if args.command == "score" else score_triggers)(read_rows(args.path))
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return int(any(summary[s]["mismatches"] for s in SPLITS)) if args.command == "routes" else 0
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
