#!/usr/bin/env python3
"""Compare offline routes, export evaluation requests, or summarize reviewed responses."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import sys

if __package__:
    from . import mind
else:
    import mind

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "evals" / "scenarios.json"
SIGNALS = ROOT / "evals" / "signals.json"


def scenarios():
    data = mind.load_json(CASES)
    if not isinstance(data, dict) or not isinstance(data.get("scenarios"), list) or not data["scenarios"]:
        raise ValueError("missing evaluation scenarios")
    for case in data["scenarios"]:
        if not isinstance(case, dict):
            raise ValueError("each scenario must be an object")
        for key in ("id", "mode", "prompt"):
            mind.require_text(case.get(key), key)
        for key in ("expected", "forbidden"):
            if not isinstance(case.get(key), list) or not case[key]:
                raise ValueError(f"{key} must be a nonempty list")
            for criterion in case[key]:
                mind.require_text(criterion, key)
    return data["scenarios"]


def annotated_routes():
    """The router sees only manually supplied features, never IDs or target modes."""
    cases, signals = scenarios(), mind.load_json(SIGNALS)
    if not isinstance(signals, dict) or set(signals) != {c["id"] for c in cases} or len(signals) != len(cases):
        raise ValueError("each scenario needs exactly one signal annotation")
    return [(case, mind.route(signals[case["id"]])) for case in cases]


def check_routes():
    rows = annotated_routes()
    errors = [case["id"] for case, plan in rows if case["mode"] != plan["mode"]]
    return {"kind": "annotated_routes", "total": len(rows),
            "matched": len(rows) - len(errors), "mismatches": errors,
            "modes": dict(Counter(plan["mode"] for _, plan in rows)),
            "model_responses": 0}


def prompts():
    skill = ROOT / "skills" / "generic-deep-thinking"
    # A fixed full-context arm prevents test labels from selecting privileged context.
    files = [skill / "SKILL.md", *sorted((skill / "references").glob("*.md"))]
    return {
        "baseline": "",
        "verify": "Check factual claims independently, disclose limitations and correct errors before replying.",
        "lite": (ROOT / "prompts" / "mizan-mind-lite.md").read_text(encoding="utf-8"),
        "full_context": "\n\n".join(p.read_text(encoding="utf-8") for p in files),
    }


def requests():
    systems = prompts()
    for case in scenarios():
        for arm, system in systems.items():
            messages = [{"role": "system", "content": system}] if system else []
            messages.append({"role": "user", "content": case["prompt"]})
            digest = hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()
            yield {"id": case["id"], "arm": arm, "messages": messages, "request_id": digest}


def score(records):
    """Aggregate reviewer labels only after checking every case and arm is present."""
    expected = {(r["id"], r["arm"]): r["request_id"] for r in requests()}
    cases = {case["id"]: case for case in scenarios()}
    by_arm = {arm: Counter() for arm in prompts()}
    experiment = None
    outcomes = {}
    for row in records:
        mind.fields(row, ("id", "arm", "request_id", "model", "host", "date", "output_limit",
                          "input_tokens", "output_tokens", "response", "expected_met",
                          "forbidden_seen", "reviewer", "notes"))
        key = (mind.require_text(row.get("id"), "id"), mind.require_text(row.get("arm"), "arm"))
        if key not in expected or expected.pop(key) != row.get("request_id"):
            raise ValueError(f"unknown, duplicate or changed request: {key}")
        for name in ("response", "model", "date", "host", "reviewer", "notes"):
            mind.require_text(row.get(name), name)
        date.fromisoformat(row["date"])
        for name in ("output_limit", "input_tokens", "output_tokens"):
            if type(row.get(name)) is not int or row[name] <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if row["output_tokens"] > row["output_limit"]:
            raise ValueError("output budget exceeded")
        settings = {k: row[k] for k in ("model", "host", "output_limit")}
        if experiment is not None and settings != experiment:
            raise ValueError("mixed model, host or output limit")
        experiment = settings
        for name, rubric in (("expected_met", "expected"), ("forbidden_seen", "forbidden")):
            flags = row.get(name)
            if (not isinstance(flags, list) or len(flags) != len(cases[key[0]][rubric])
                    or any(type(x) is not bool for x in flags)):
                raise ValueError(f"{key}: provide a boolean per {rubric} item")
        passed = all(row["expected_met"]) and not any(row["forbidden_seen"])
        outcomes[key] = passed
        counts = by_arm[key[1]]
        counts.update(reviewed=1, passed=int(passed), forbidden=int(any(row["forbidden_seen"])),
                      input_tokens=row["input_tokens"], output_tokens=row["output_tokens"])
    if expected:
        raise ValueError(f"{len(expected)} missing responses")
    for arm, counts in by_arm.items():
        base = {case for case in cases if outcomes[case, "baseline"]}
        actual = {case for case in cases if outcomes[case, arm]}
        counts.update(gained=len(actual - base), lost=len(base - actual))
    return {"kind": "reviewer_labels", "settings": experiment, "arms": by_arm}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("routes", help="check manually annotated routing fixtures")
    sub.add_parser("export", help="emit JSONL requests with no answers or evaluator labels")
    sub.add_parser("score", help="summarize a complete reviewed JSONL run").add_argument("path")
    args = parser.parse_args()
    try:
        if args.command == "export":
            for request in requests():
                print(json.dumps(request, ensure_ascii=False))
            return 0
        if args.command == "routes":
            summary = check_routes()
        else:
            with open(args.path, encoding="utf-8") as stream:
                summary = score(json.loads(line) for line in stream if line.strip())
        print(json.dumps(summary, indent=2))
        return int(bool(summary.get("mismatches")))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
