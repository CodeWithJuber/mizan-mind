#!/usr/bin/env python3
"""Opt-in Ollama collector for the public evaluation cases. No downloads or tool calls."""
import argparse
from collections import Counter
from datetime import date
import http.client
import ipaddress
import json
import os
from pathlib import Path
import sys
from urllib.parse import urlsplit

if __package__:
    from . import evaluate
else:
    import evaluate

LOOPBACK = ipaddress.ip_network("127.0.0.0/8"), ipaddress.ip_network("::1/128")
TEMPLATE_TOKENS = 256  # allowance for what a chat template adds around the messages


class ServerError(ValueError):
    def __init__(self, status, path, detail):
        super().__init__(f"Ollama returned {status} for {path}: {detail}")
        self.status, self.detail = status, detail


def is_loopback(address):
    try:
        return any(ipaddress.ip_address(address) in network for network in LOOPBACK)
    except ValueError:
        return False


def parse_host(value):
    """Host and port from an OLLAMA_HOST value. Anything but this machine is refused."""
    refusal = ValueError(f"OLLAMA_HOST={value!r} is refused: use plain http to 127.0.0.0/8, ::1 or localhost")
    scheme, mark, rest = value.strip().rpartition("://")
    if mark and scheme.lower() != "http":
        raise refusal
    default = 80 if mark else 11434  # the same defaults as the Ollama client
    if is_loopback(rest.strip("[]")):
        return rest.strip("[]"), default
    try:
        parts = urlsplit("//" + rest)
        host, port = parts.hostname or "127.0.0.1", parts.port
    except ValueError:
        raise refusal from None
    if (parts.path not in ("", "/") or parts.query or parts.fragment or parts.username is not None
            or not (host == "localhost" or is_loopback(host))):
        raise refusal
    return host, default if port is None else port


def local_client(host, port):
    def call(path, payload=None):
        conn = http.client.HTTPConnection(host, port, timeout=600)
        try:
            conn.connect()
            if not is_loopback(conn.sock.getpeername()[0]):
                raise ValueError(f"{host} does not resolve to this machine; nothing was sent")
            if payload is None:
                conn.request("GET", path)
            else:
                conn.request("POST", path, json.dumps(payload), {"Content-Type": "application/json"})
            response = conn.getresponse()
            body = response.read()
            if response.status != 200:
                raise ServerError(response.status, path, body[:300].decode("utf-8", "replace"))
            return json.loads(body)
        finally:
            conn.close()
    return call


def token_bounds(messages):
    """Fewest and most tokens the messages can plausibly need.

    A token covers at least one byte, so the upper bound is safe. Eight bytes per token is far
    denser than real text, so a prompt over the limit at that rate cannot fit.
    """
    size = sum(len(m["content"].encode("utf-8")) for m in messages)
    return size // 8, size + TEMPLATE_TOKENS


def context_failure(messages, tokens, context, limit):
    if tokens is not None:
        return "context_overflow" if tokens + limit > context else None
    return None if token_bounds(messages)[1] + limit <= context else "context_unverified"


def ask(call, model, messages, options):
    """One generation as the measured fields of a trial."""
    context, limit = options["num_ctx"], options["num_predict"]
    empty = {"input_tokens": None, "output_tokens": None, "finish_reason": None, "response": ""}
    if token_bounds(messages)[0] + limit > context:
        return {**empty, "failure": "context_overflow"}
    try:
        # Servers that know these two flags return an error where they would cut the prompt silently.
        result = call("/api/chat", {"model": model, "stream": False, "truncate": False, "shift": False,
                                    "messages": messages, "options": options})
    except ServerError as exc:
        if exc.status == 400 and "context" in exc.detail.lower():
            return {**empty, "failure": "context_overflow"}
        raise
    if result.get("remote_model") or result.get("remote_host"):
        raise ValueError("the server passed the request to a remote model")
    text, reason, tokens = result["message"]["content"], result.get("done_reason"), result.get("prompt_eval_count")
    if tokens is not None and tokens < token_bounds(messages)[0]:
        tokens = None  # some versions leave out cached tokens, so a small count proves nothing
    failure = context_failure(messages, tokens, context, limit)
    if not failure and (result.get("done") is not True or reason != "stop"):
        failure = "output_truncated" if reason == "length" else "incomplete_generation"
    if not failure and not text.strip():
        failure = "empty_response"
    return {"input_tokens": tokens, "output_tokens": result.get("eval_count") or None,
            "finish_reason": reason, "response": text, "failure": failure}


def completed(path, planned, settings):
    """Trials already in the file, and the length of its complete lines."""
    data = path.read_bytes()
    end, done = data.rfind(b"\n") + 1, set()
    for number, line in enumerate(data[:end].split(b"\n")[:-1], 1):
        try:
            row = json.loads(line)
            evaluate.mind.fields(row, evaluate.TRIAL)
            request = planned.get((row.get("id"), row.get("arm")))
            if request is None or type(row.get("seed")) is not int:
                raise ValueError("unknown scenario, arm or seed")
            evaluate.check_trial(row, request)
            if any(row[name] != value for name, value in settings.items()):
                raise ValueError("another model, host, temperature, context or output limit")
        except ValueError as exc:
            raise ValueError(f"cannot resume: line {number} of {path}: {exc}") from None
        done.add((row["id"], row["arm"], row["seed"], row["request_id"]))
    return done, end


def collect(model, destination, context, limit, call=None, seeds=(42,), temperature=0,
            resume=False, overflow="refuse"):
    if limit < 1 or context <= limit:
        raise ValueError("require a positive output limit smaller than context")
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("supply distinct seeds")
    if len(seeds) > 1 and not temperature:
        raise ValueError("several seeds at temperature 0 repeat one answer; set a temperature above 0")
    call = call or local_client(*parse_host(os.environ.get("OLLAMA_HOST", "")))
    requests = list(evaluate.requests())
    needed = {}
    for request in requests:
        needed[request["arm"]] = max(needed.get(request["arm"], 0), token_bounds(request["messages"])[0])
    large = {arm: size for arm, size in needed.items() if size + limit > context}
    if large and overflow == "refuse":
        raise ValueError(f"context {context} cannot hold {', '.join(f'{a} (over {n} tokens)' for a, n in large.items())} "
                         f"plus {limit} output tokens; raise --context, or use --overflow fail to record failed trials")

    entry = next((m for m in call("/api/tags")["models"] if m["name"] == model), None)
    if not entry or not entry.get("digest"):
        raise ValueError("select an existing local model by its exact name and tag")
    details = call("/api/show", {"model": model})
    if any(report.get(name) for report in (entry, details) for name in ("remote_model", "remote_host")):
        raise ValueError(f"the server reports that {model} runs on another machine")
    info = details.get("model_info") or {}
    trained = info.get(f"{info.get('general.architecture')}.context_length")
    if trained and context > trained:
        raise ValueError(f"{model} supports {trained} context tokens; a server may cut longer prompts silently")
    settings = {"model": model + "@" + entry["digest"], "host": f"Ollama {call('/api/version')['version']}",
                "temperature": temperature, "context_size": context, "output_limit": limit}
    done = set()
    if resume and destination.exists():
        done, end = completed(destination, {(r["id"], r["arm"]): r for r in requests}, settings)
        if len({key[2] for key in done} | set(seeds)) > 1 and not temperature:
            raise ValueError("cannot resume with another seed at temperature 0: it would repeat the same answers")
        if end < destination.stat().st_size:
            print(f"Dropping an unfinished last line from {destination}", file=sys.stderr)
            os.truncate(destination, end)
    counts = Counter(skipped=0, ok=0, failed=0)
    with destination.open("ab" if resume else "xb") as output:
        for seed in seeds:
            options = {"num_ctx": context, "num_predict": limit, "temperature": temperature, "seed": seed}
            for request in requests:
                if (request["id"], request["arm"], seed, request["request_id"]) in done:
                    counts["skipped"] += 1
                    continue
                trial = ask(call, model, request["messages"], options)
                status = "failed" if trial["failure"] else "ok"
                record = {**{k: request[k] for k in ("id", "arm", "scenario_version", "request_id", "rubric_sha256")},
                          **settings, **trial, "seed": seed, "date": date.today().isoformat(), "status": status,
                          "response_sha256": evaluate.text_digest(trial["response"])}
                output.write(json.dumps({k: record[k] for k in evaluate.TRIAL}, ensure_ascii=False).encode() + b"\n")
                output.flush()
                os.fsync(output.fileno())
                counts[status] += 1
    return counts


def seed_list(text):
    return tuple(int(part) for part in text.split(","))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="exact tag already installed locally")
    parser.add_argument("destination", type=Path, help="new JSONL file of raw trials")
    parser.add_argument("--context", type=int, required=True)
    parser.add_argument("--limit", type=int, required=True, help="output tokens reserved for each answer")
    parser.add_argument("--seeds", type=seed_list, default=(42,), help="comma-separated, for example 1,2,3")
    parser.add_argument("--temperature", type=float, default=0)
    parser.add_argument("--resume", action="store_true", help="keep finished trials in the file and add the rest")
    parser.add_argument("--overflow", choices=("refuse", "fail"), default="refuse",
                        help="refuse a run with prompts that cannot fit, or record them as failed trials")
    args = parser.parse_args()
    try:
        counts = collect(args.model, args.destination, args.context, args.limit, seeds=args.seeds,
                         temperature=args.temperature, resume=args.resume, overflow=args.overflow)
    except (ValueError, OSError, KeyError, TypeError, http.client.HTTPException) as exc:
        parser.error(str(exc))
    print(", ".join(f"{count} {name}" for name, count in counts.items()))
    print("Make a blind review sheet before scoring. No verdicts have been assigned.")


if __name__ == "__main__":
    sys.exit(main())
