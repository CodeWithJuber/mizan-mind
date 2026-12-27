"""Write and check evidence statements, the format shared with BurhanKit (contracts/). Standard library only.

A statement from here always has the standing "reported": this script runs no test and looks up no source."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

try:
    from . import mind
except ImportError:
    import mind

# ---- the shared contract: this block is the same text in BurhanKit and in Mizan Mind ----

STATEMENT = "https://in-toto.io/Statement/v1"
PREDICATE = "https://github.com/CodeWithJuber/burhankit/blob/main/docs/evidence-v1.md"
KINDS = ("handoff", "replay", "evaluation", "receipt", "review")
STANDINGS = ("reported", "observed", "verified")
MAX_BYTES, MAX_TEXT, MAX_ITEMS = 1_000_000, 4000, 1000
_NAMED = {"sha256": (r"[0-9a-f]{64}", "a lower-case hex sha256"),
          "id": (r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", "an id of letters, digits, '_', '.' or '-'"),
          "producer": (r"[a-z0-9][a-z0-9-]{0,63}", "a lower-case tool name"),
          "version": (r"[0-9A-Za-z][0-9A-Za-z.+-]{0,63}", "a version"),
          "time": (r"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]Z",
                   "a UTC time like 2026-01-31T09:30:00Z")}
_LINK = re.compile(r"https?://[A-Za-z0-9][!#-;=?-\[\]_a-z~]*")
_CONTROL = re.compile("[\0-\x08\x0b-\x1f\x7f-\x9f\ud800-\udfff]")


def parse(raw):
    """Read a statement as strict JSON: UTF-8, no NaN, no repeated key, a limit on size. ValueError otherwise."""
    def refuse(word):
        raise ValueError("%s is not a JSON number" % word)

    def once(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("an object repeats a key")
        return dict(pairs)

    if len(raw) > MAX_BYTES:
        raise ValueError("the file is larger than %d bytes" % MAX_BYTES)
    try:
        return json.loads(raw.decode("utf-8"), parse_constant=refuse, object_pairs_hook=once)
    except RecursionError:
        raise ValueError("the JSON is nested too deeply") from None


def problems_in(statement):
    """Every way a parsed statement breaks the contract, one line each. An empty list means it holds."""
    out = []

    def shape(x, where, *keys):
        if not isinstance(x, dict):
            out.append("%s must be an object" % where)
            return False
        out.extend("%s has no field '%s'" % (where, k) for k in keys if k not in x)
        out.extend("%s has an unknown field %.60r" % (where, k) for k in x if k not in keys)
        return all(k in x for k in keys)

    def items(x, where, most, least=0):
        if not isinstance(x, list) or not least <= len(x) <= most:
            out.append("%s must be a list of %d to %d entries" % (where, least, most))
            return []
        return [("%s[%d]" % (where, i), v) for i, v in enumerate(x)]

    def named(x, where, kind):
        pattern, meaning = _NAMED[kind]
        if not isinstance(x, str) or not re.fullmatch(pattern, x):
            out.append("%s must be %s" % (where, meaning))

    def text(x, where, words=True):
        if not isinstance(x, str) or len(x) > MAX_TEXT or _CONTROL.search(x):
            out.append("%s must be text of at most %d characters, with no control characters" % (where, MAX_TEXT))
        elif words and not x.strip(" \t\n"):
            out.append("%s is empty" % where)

    def file(x, where):
        ok = isinstance(x, str) and len(x) <= 1000 and not _CONTROL.search(x) and not re.search(r"[\\:\t\n]", x)
        if not ok or x.startswith("~") or any(part in ("", ".", "..") for part in x.split("/")):
            out.append("%s must be a file name below the producer's folder, with no '..', drive or leading '/'" % where)

    def unique(rows, key, where):
        seen = [v.get(key) for _, v in rows if isinstance(v, dict)]
        out.extend("%s uses the %s %.60r more than once" % (where, key, k) for k in {str(k) for k in seen if seen.count(k) > 1})

    def data(x, where, depth):
        if isinstance(x, str):
            text(x, where, words=False)
        elif isinstance(x, (dict, list)):
            if depth == 0 or len(x) > MAX_ITEMS:
                out.append("%s is nested too deeply or holds more than %d entries" % (where, MAX_ITEMS))
                return
            for k in x if isinstance(x, dict) else ():
                text(k, "a key in " + where, words=False)
            for v in x.values() if isinstance(x, dict) else x:
                data(v, where, depth - 1)
        elif isinstance(x, (int, float)) and not -1e300 <= x <= 1e300:
            out.append("%s holds a number that is not finite or too large" % where)

    if not shape(statement, "the statement", "_type", "subject", "predicateType", "predicate"):
        return out
    if statement["_type"] != STATEMENT:
        out.append("_type must be %s" % STATEMENT)
    if statement["predicateType"] != PREDICATE:
        out.append("predicateType must be %s" % PREDICATE)
    subject = items(statement["subject"], "subject", 200, least=1)
    for where, s in subject:
        if shape(s, where, "name", "digest"):
            file(s["name"], where + ".name")
            if shape(s["digest"], where + ".digest", "sha256"):
                named(s["digest"]["sha256"], where + ".digest.sha256", "sha256")
    unique(subject, "name", "subject")

    p = statement["predicate"]
    if not shape(p, "predicate", "producer", "created", "kind", "standing", "question", "claim", "tests", "evidence",
                 "limits", "data"):
        return out
    named(p["created"], "created", "time")
    text(p["question"], "question")
    text(p["claim"], "claim", words=False)
    for field, allowed in (("kind", KINDS), ("standing", STANDINGS)):
        if p[field] not in allowed:
            out.append("%s must be one of: %s" % (field, ", ".join(allowed)))
    if shape(p["producer"], "producer", "name", "version"):
        named(p["producer"]["name"], "producer.name", "producer")
        named(p["producer"]["version"], "producer.version", "version")
        if p["producer"]["name"] != "burhankit" and p["standing"] != "reported":
            out.append("only burhankit runs evaluations: the standing of any other producer is 'reported'")
    if p["kind"] in ("handoff", "replay", "review") and p["standing"] != "reported":
        out.append("the standing of a %s is 'reported'" % p["kind"])
    if p["standing"] == "verified" and p["kind"] != "evaluation":
        out.append("only an evaluation can be 'verified'")
    tests, evidence = items(p["tests"], "tests", 200), items(p["evidence"], "evidence", 500)
    for where, t in tests:
        if shape(t, where, "id", "text", "verdict"):
            named(t["id"], where + ".id", "id")
            text(t["text"], where + ".text")
            if t["verdict"] not in ("pass", "fail", "unknown"):
                out.append("%s.verdict must be pass, fail or unknown" % where)
    for where, e in evidence:
        if shape(e, where, "id", "source", "sha256", "locator", "note"):
            named(e["id"], where + ".id", "id")
            link = isinstance(e["source"], str) and len(e["source"]) <= 2000 and _LINK.fullmatch(e["source"])
            if not link:
                file(e["source"], where + ".source")
            if e["sha256"] is not None:
                named(e["sha256"], where + ".sha256", "sha256")
            for field in ("locator", "note"):
                if e[field] is not None:
                    text(e[field], "%s.%s" % (where, field))
    unique(tests, "id", "tests")
    unique(evidence, "id", "evidence")
    for where, line in items(p["limits"], "limits", 200):
        text(line, where)
    if not isinstance(p["data"], dict):
        out.append("data must be an object")
    else:
        data(p["data"], "data", 4)
    return out

# ---- end of the shared contract ----


# ---- the Mizan Mind side ----

ROOT = Path(__file__).resolve().parents[1]
RECORD = """A question record is a JSON object:
  question   what should be tested, in one or two sentences (required)
  claim      what you expect to be true
  known      a list of {"note", "source", "locator", "sha256"}: what is already known and where it stands
             (note and source are required; source is a web address or a file name)
  tests      a list of sentences, each a check that could settle the question
  limits     a list of sentences: what is open, untested or doubtful"""
VERDICTS = {"supported": "pass", "refuted": "fail"}


def handoff(record):
    """The question, claim, tests, evidence, limits and data of a question record."""
    if not isinstance(record, dict):
        raise ValueError("a question record is a JSON object")
    mind.fields(record, ["question", "claim", "known", "tests", "limits"])
    known, tests, limits = (record.get(key, []) for key in ("known", "tests", "limits"))
    for key, value in (("known", known), ("tests", tests), ("limits", limits)):
        if not isinstance(value, list):
            raise ValueError(f"{key} must be a list")
    evidence = []
    for number, item in enumerate(known, 1):
        if not isinstance(item, dict):
            raise ValueError("each entry in known is an object with a note and a source")
        mind.fields(item, ["note", "source", "locator", "sha256"])
        evidence.append({"id": f"F{number}", "source": mind.require_text(item.get("source"), "source"), "sha256": item.get("sha256"),
                         "locator": item.get("locator"), "note": mind.require_text(item.get("note"), "note")})
    return {"question": mind.require_text(record.get("question"), "question"), "claim": record.get("claim", ""),
            "tests": [{"id": f"T{n}", "text": text, "verdict": "unknown"} for n, text in enumerate(tests, 1)],
            "evidence": evidence,
            "limits": ["Reported by the author of the question record. No test was run and no source was looked up.", *limits],
            "data": {}}


def replay(log, name, sha):
    """The same fields from a research log. The log is replayed first, so one that breaks its rules is refused."""
    done = mind.replay(log)
    events = log if isinstance(log, list) else log["events"]
    opened = [event for event in events if event["event"] == "open"]
    ids = {event["id"]: f"Q{n}" for n, event in enumerate(opened, 1)}
    # A question that is open, paused or taken up again has no answer now, whatever was reported before.
    waiting = {item["id"] for key in ("open", "paused") for item in done.get(key, [])}
    latest = {item["id"]: item for item in done["results"] if not item.get("superseded_by")}
    answers = {key: VERDICTS[item["verdict"]] for key, item in latest.items() if key not in waiting}

    def note(item):
        given = [f"{label}: {item[key]}" for key, label in (("source", "source given"), ("as_of", "as of"),
                                                             ("reconciliation", "why it differs")) if key in item]
        given += ["replaced by a later report"] if item.get("superseded_by") else []
        return f"{ids[item['id']]} reported {item['verdict']}: {item['evidence']}" + "".join(f" ({x})" for x in given)

    evidence = [{"id": f"R{n}", "source": name, "sha256": sha, "locator": item.get("observation", item["id"]), "note": note(item)}
                for n, item in enumerate(done["results"], 1)]
    limits = ["Reported in a research log. The export checked the order of the log, not whether anything in it is true."]
    limits += [f"{ids[event['id']]} has no answer yet: {event['question']}" for event in opened if event["id"] not in answers]
    root = opened[0]
    return {"question": root["question"], "claim": "",
            "tests": [{"id": ids[event["id"]], "text": f"Question: {event['question']}\nTest: {event['test']}",
                       "verdict": answers.get(event["id"], "unknown")} for event in opened],
            "evidence": evidence, "limits": limits + [str(line) for line in done.get("warnings", [])],
            "data": {"status": done["status"], "ids": {short: key for key, short in ids.items()}}}


def export(path, kind):
    """A statement about the file at `path`. Text that does not fit is refused, never cut."""
    raw = Path(path).read_bytes()
    content, sha, name = parse(raw), hashlib.sha256(raw).hexdigest(), Path(path).name
    said = handoff(content) if kind == "handoff" else replay(content, name, sha)
    version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    statement = {"_type": STATEMENT, "subject": [{"name": name, "digest": {"sha256": sha}}], "predicateType": PREDICATE,
                 "predicate": {"producer": {"name": "mizan-mind", "version": version},
                               "created": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "kind": kind, "standing": "reported", **said}}
    found = problems_in(statement)
    if found:
        raise ValueError("the file does not fit the contract:\n  " + "\n  ".join(found))
    return statement


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, epilog=RECORD, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    writer = commands.add_parser("export", help="write a question record or a replay log as a statement", epilog=RECORD,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    writer.add_argument("input", help="JSON file")
    writer.add_argument("--kind", choices=["handoff", "replay"], required=True)
    writer.add_argument("--out", required=True, help="a new file, or an older statement to replace")
    commands.add_parser("check", help="check that a file keeps to the contract").add_argument("file")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            raw = Path(args.file).read_bytes()
            try:
                found = problems_in(parse(raw))
            except ValueError as exc:
                found = [str(exc)]
            for line in found:
                print(f"FAIL  {line}")
            if not found:
                print("The file keeps to the contract. This says nothing about whether its content is true.")
            return 1 if found else 0
        out = Path(args.out)
        if out.exists():
            try:
                old = parse(out.read_bytes())
            except ValueError:
                old = None
            if not isinstance(old, dict) or old.get("predicateType") != PREDICATE:
                raise ValueError(f"{out} exists and is not an evidence statement: choose another name")
        statement = export(args.input, args.kind)
        out.write_text(json.dumps(statement, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {out}: a {args.kind}, standing reported. The export ran no test and looked up no source.")
        return 0
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
