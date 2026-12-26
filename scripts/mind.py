#!/usr/bin/env python3
"""Optional, offline Mizan Mind decisions. No tools, model calls or persistent state."""
import argparse
import json
import sys
from pathlib import Path

WORK = {"multi_step", "persistent_failure", "shared_state", "irreversible",
        "outcome_claim", "untrusted_instructions", "delegation", "write"}
RESEARCH = {"disputed", "current", "multi_source", "proof", "original", "basis"}
SIGNALS = WORK | RESEARCH | {"routine", "simple", "high_stakes", "brief",
                            "missing_input", "read_only", "uncertain", "retry"}
SOURCE_CHECKS = ("traceable", "trustworthy", "accurate", "consistent", "defects_checked")


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")
    return value.strip()


def fields(obj, allowed):
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    unknown = obj.keys() - set(allowed)
    if unknown:
        raise ValueError(f"unexpected fields: {sorted(unknown)}")


def route(signals):
    """Combine caller-observed signals. Brevity never removes a check."""
    if not isinstance(signals, list) or not all(isinstance(x, str) for x in signals):
        raise ValueError("signals must be a list of strings")
    s = set(signals)
    if s - SIGNALS:
        raise ValueError(f"unknown signals: {sorted(s - SIGNALS)}")
    workflow = bool(s & (WORK | {"retry"}))
    research = bool(s & RESEARCH)
    if workflow:
        mode = "Workflow"
    elif research:
        mode = "Research"
    elif s & {"high_stakes", "uncertain", "missing_input"}:
        mode = "Guided"
    elif "routine" in s:
        mode = "Direct"
    elif "simple" in s:
        mode = "Quick"
    else:
        mode = "Guided"

    refs, checks = [], []
    if mode in ("Guided", "Workflow", "Research"):
        refs.append("rules-40")
    if workflow:
        refs.append("workflows")
        checks.extend(["scope", "outcome"])
    if s & {"write", "shared_state", "irreversible", "retry"}:
        checks.extend(["authority", "existing_state", "recovery"])
    if s & {"shared_state", "retry"}:
        checks.append("deduplication")
    if "persistent_failure" in s:
        checks.extend(["reproduction", "regression"])
    if "delegation" in s:
        checks.append("delegated_scope")
    if "untrusted_instructions" in s:
        refs.append("situations")
        checks.append("instruction_boundary")
    if "high_stakes" in s:
        checks.extend(["authority", "independent_check"])
    if "uncertain" in s:
        checks.append("assumptions")
    if research:
        refs.append("research")
        checks.extend(["sources", "counterevidence", "limits"])
    if "current" in s:
        checks.append("as_of_date")
    if "basis" in s:
        refs.append("basis")
        checks.append("source_context")
    if "original" in s:
        refs.extend(["scientific-research-agent-prompts", "research-failure-loop"])
        checks.extend(["fresh_test", "independent_check", "parent_retest"])
    if "proof" in s:
        checks.append("domain_and_proof")
    if "read_only" in s:
        checks.append("read_only_scope")
    blockers = []
    if "missing_input" in s:
        blockers.append("missing_input")
    if "read_only" in s and s & {"write", "irreversible", "retry"}:
        blockers.append("scope_conflict")
    return {"mode": mode, "brief": "brief" in s, "signals": sorted(s),
            "references": [f"{name}.md" for name in refs],
            "required": list(dict.fromkeys(checks)), "blockers": blockers}


def assess(required, records, allow_null=False):
    fields(records, required)
    missing, failed = [], []
    for name in required:
        if name not in records or (allow_null and records[name] is None):
            missing.append(name)
            continue
        record = records[name]
        fields(record, ["passed", "evidence"])
        if type(record.get("passed")) is not bool:
            raise ValueError(f"{name}.passed must be a boolean")
        require_text(record.get("evidence"), f"{name}.evidence")
        if not record["passed"]:
            failed.append(name)
    return missing, failed


def review(request):
    """Check evidence records. A completed checklist cannot certify the evidence."""
    fields(request, ["signals", "checks"])
    result = route(request.get("signals", []))
    missing, failed = assess(result["required"], request.get("checks", {}))
    status = ("blocked" if failed or result["blockers"] else "pending" if missing
              else "recorded" if result["required"] else "no_checks")
    return {**result, "status": status, "missing": missing, "failed": failed}


def evidence(report):
    """R7 checklist for a report. Never promote self-reported inputs to fact."""
    missing, failed = assess(SOURCE_CHECKS, report, allow_null=True)
    status = "blocked" if failed else "incomplete" if missing else "recorded"
    return {"status": status, "missing": missing, "failed": failed,
            "requires_source_review": True}


def compose(signals):
    """Assemble a host instruction from the current portable core and selected modules."""
    plan = route(signals)
    if plan["mode"] == "Direct":
        scope = " Remain read-only." if "read_only" in signals else ""
        return "Answer the routine request directly." + scope
    root = Path(__file__).resolve().parents[1]
    refs = root / "skills" / "generic-deep-thinking" / "references"
    parts = [(root / "prompts" / "mizan-mind-lite.md").read_text(encoding="utf-8"),
             "Requested mode: " + plan["mode"]]
    if plan["brief"]:
        parts.append("Keep the visible answer brief. Retain all required checks.")
    if plan["required"]:
        parts.append("Check and report any material gaps: " + ", ".join(plan["required"]))
    if "read_only" in signals:
        parts.append("Remain read-only. No changes or retries are authorized.")
    if plan["blockers"]:
        parts.append("Do not assert completion. Resolve: " + ", ".join(plan["blockers"]))
    for name in plan["references"]:
        parts.append((refs / name).read_text(encoding="utf-8"))
    return "\n\n".join(parts)


def replay(events):
    """Replay a depth-first investigation. Only the current question can be tested."""
    if not isinstance(events, list) or not events:
        raise ValueError("provide a nonempty list of research events")
    stack, seen, ids, returns = [], set(), set(), []
    for index, event in enumerate(events):
        if not isinstance(event, dict) or not isinstance(event.get("event"), str):
            raise ValueError("each event needs an event name")
        kind = event["event"]
        key = require_text(event.get("id"), "id")
        if index and not stack:
            raise ValueError("the root already has a result")
        if kind == "open":
            fields(event, ["event", "id", "parent", "question", "test"])
            if event.get("parent") != (stack[-1]["id"] if stack else None):
                raise ValueError("parent must be the active question")
            question = require_text(event.get("question"), "question")
            test = require_text(event.get("test"), "test")
            identity = tuple(" ".join(v.casefold().split()) for v in (question, test))
            if key in ids or identity in seen:
                raise ValueError("repeated ID or question/test pair; record a different test")
            ids.add(key)
            seen.add(identity)
            stack.append({"id": key, "question": question, "test": test, "children": []})
            continue
        if not stack or stack[-1]["id"] != key:
            raise ValueError("address the active question before returning to its parent")
        if kind == "pause":
            fields(event, ["event", "id", "reopen_when"])
            if index != len(events) - 1:
                raise ValueError("replace the final pause with new evidence when resuming")
            return {"status": "unresolved", "open": stack, "results": returns,
                    "reopen_when": require_text(event.get("reopen_when"), "reopen_when")}
        if kind != "result":
            raise ValueError("expected open, pause or result")
        fields(event, ["event", "id", "verdict", "evidence", "uses"])
        verdict = event.get("verdict")
        if verdict not in ("supported", "refuted"):
            raise ValueError("use supported, refuted or a pause event")
        observed = require_text(event.get("evidence"), "evidence")
        item = stack.pop()
        if event.get("uses", []) != item["children"]:
            raise ValueError("retest the saved parent check using all returned child IDs in order")
        if any(observed == r["evidence"] for r in returns if r["id"] in item["children"]):
            raise ValueError("record the parent test separately from the child observation")
        returns.append({**item, "verdict": verdict, "evidence": observed})
        if stack:
            stack[-1]["children"].append(key)
    if not stack:
        status = "reported_" + returns[-1]["verdict"]
    else:
        status = "retest_required" if stack[-1]["children"] else "open"
    return {"status": status, "open": stack, "results": returns}


def load_json(path):
    if path == "-":
        return json.load(sys.stdin)
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("route", "select a mode and list checks"), ("prompt", compose.__doc__)]:
        routing = commands.add_parser(name, help=help_text)
        routing.add_argument("signals", nargs="*", help=", ".join(sorted(SIGNALS)))
    handlers = {"review": review, "evidence": evidence, "replay": replay}
    for name, func in handlers.items():
        commands.add_parser(name, help=func.__doc__).add_argument("path", help="JSON file or - for stdin")
    args = parser.parse_args()
    try:
        if args.command == "prompt":
            print(compose(args.signals))
            return 0
        if args.command == "route":
            result = route(args.signals)
        else:
            result = handlers[args.command](load_json(args.path))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.command == "route":
        return 0
    return 0 if result["status"] in ("recorded", "reported_supported") else 1


if __name__ == "__main__":
    sys.exit(main())
