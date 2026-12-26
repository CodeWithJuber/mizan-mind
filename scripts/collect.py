#!/usr/bin/env python3
"""Opt-in Ollama collector for the public evaluation cases. No downloads or tool calls."""
import argparse
from datetime import date
import http.client
import json
from pathlib import Path
import sys

if __package__:
    from . import evaluate
else:
    import evaluate


def local_request(path, payload=None):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=600)
    try:
        if payload is None:
            conn.request("GET", path)
        else:
            conn.request("POST", path, json.dumps(payload), {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama returned {response.status} for {path}")
        return json.load(response)
    finally:
        conn.close()


def collect(model, destination, context, limit, call=local_request):
    if limit < 1 or context <= limit:
        raise ValueError("require a positive output limit smaller than context")
    entries = call("/api/tags")["models"]
    entry = next((m for m in entries if m["name"] == model), None)
    if not entry or not entry.get("digest") or entry.get("remote_model") or "cloud" in model.lower():
        raise ValueError("select an existing local model by its exact name and tag")
    settings = {"num_ctx": context, "num_predict": limit, "temperature": 0, "seed": 42}
    host = f"Ollama {call('/api/version')['version']} / ctx={context} / seed=42 / temperature=0"
    cases = {c["id"]: c for c in evaluate.scenarios()}
    with destination.open("x", encoding="utf-8") as output:
        for request in evaluate.requests():
            case = cases[request["id"]]
            result = call("/api/chat", {"model": model, "stream": False,
                                        "messages": request["messages"], "options": settings})
            if result.get("done") is not True or result.get("done_reason") != "stop":
                raise ValueError("incomplete generation; check the context and output budget")
            answer = evaluate.mind.require_text(result["message"]["content"], "response")
            if result["prompt_eval_count"] + limit >= context:
                raise ValueError("insufficient context headroom; rerun with larger context")
            record = {key: request[key] for key in ("id", "arm", "request_id")}
            record.update(model=model + "@" + entry["digest"], host=host, date=date.today().isoformat(),
                          output_limit=limit, input_tokens=result["prompt_eval_count"],
                          output_tokens=result["eval_count"], response=answer, reviewer="", notes="",
                          expected_met=[None] * len(case["expected"]),
                          forbidden_seen=[None] * len(case["forbidden"]))
            print(json.dumps(record, ensure_ascii=False), file=output, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="exact tag already installed locally")
    parser.add_argument("destination", type=Path, help="new JSONL file for human review")
    parser.add_argument("--context", type=int, required=True)
    parser.add_argument("--limit", type=int, required=True)
    args = parser.parse_args()
    try:
        collect(args.model, args.destination, args.context, args.limit)
    except (ValueError, OSError, KeyError, TypeError, http.client.HTTPException) as exc:
        parser.error(str(exc))
    print("Review the responses before scoring. No verdicts have been assigned.")


if __name__ == "__main__":
    sys.exit(main())
