"""The frozen evaluation of the third pilot. It asks the models, exports every answer and writes results.json.

    python3 evaluate.py QUESTIONS OUT

QUESTIONS is a question file. OUT is a new or half-finished folder: finished answers are kept, so a run that stopped
goes on with the same command. PILOT_PYTHON names a Python with experiments/requirements.txt installed. The models
run in Ollama on this computer. The code, the prompts and the model builds are pinned in pinned.json.
"""
import gzip
import hashlib
import json
import os
from pathlib import Path
from statistics import fmean
import subprocess
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
ARMS = ("baseline", "one_line", "unrelated_short", "unrelated", "related", "mini", "mini_open")
LIMIT, CONTEXT, BRIEF = 900, 6144, 15                      # tokens; an answer of BRIEF or fewer shows no working
PAIRS = {"loss": ("unrelated", "baseline"), "presence": ("one_line", "baseline"), "length": ("unrelated_short", "unrelated"),
         "subject": ("related", "unrelated"), "silence": ("mini_open", "mini"), "advice": ("mini_open", "unrelated_short"),
         "short_loss": ("unrelated_short", "baseline"), "related_loss": ("related", "baseline"),
         "mini_loss": ("mini", "baseline"), "mini_open_loss": ("mini_open", "baseline"),
         "short_after_one_line": ("unrelated_short", "one_line"), "long_after_one_line": ("unrelated", "one_line"),
         "mini_words": ("mini", "unrelated_short")}
CAUSES = ("presence", "length", "subject", "silence", "advice")     # five looks for a cause, so their p-values are also adjusted
NO_DEFAULT = "llama3.2:3b"                                          # granite4 puts a line of its own where there is no prompt


def pinned():
    """Stop when code, prompts or models differ from the ones that were frozen. Returns the models."""
    frozen = json.loads((HERE / "pinned.json").read_text(encoding="utf-8"))
    for name, sha in frozen["files"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{name} is not the file that was frozen")
    here = {m["name"]: m["digest"] for m in server("/api/tags")["models"]}
    for name, digest in frozen["models"].items():
        if here.get(name) != digest:
            raise SystemExit(f"{name} is not the build that was frozen: {here.get(name, 'not installed')}")
    return list(frozen["models"])


def server(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434" + path, data), timeout=300) as reply:
        return json.load(reply)


def room(model):
    """Stop when the server gives the model less context than the evaluation counts on: it would cut prompts without a word."""
    server("/api/generate", {"model": model, "stream": False})                     # loads the model and asks nothing
    found = next(m["context_length"] for m in server("/api/ps")["models"] if m["name"] == model)
    if found != CONTEXT:
        raise SystemExit(f"{model} gets {found} tokens of context, not {CONTEXT}: start the server with OLLAMA_CONTEXT_LENGTH={CONTEXT}")


def ask(out, model, questions, arms):
    """All answers of one model. A part that stops is started again, and finished answers are kept."""
    room(model)
    name = model.replace(":", "-")
    harness = [os.environ.get("PILOT_PYTHON", sys.executable), str(ROOT / "experiments" / "harness.py")]
    env = {**os.environ, "PYTHONPATH": str(ROOT / "experiments"), "OPENAI_API_KEY": "none", "OLLAMA_API_KEY": "none"}
    answers = out / f"{name}.jsonl"
    if not answers.exists():
        for _ in range(3):
            with (out / f"{name}.log").open("a") as log:
                done = subprocess.run([*harness, "run", str(questions), str(out / f"logs_{name}"), "--model", f"ollama/{model}",
                                       "--arms", *ARMS, "--repeats", "1", "--budget", str(LIMIT), "--context", str(CONTEXT)],
                                      env=env, stdout=log, stderr=log)
            if done.returncode == 0:
                break
        half = answers.with_suffix(".half")                                        # an export that stops leaves no answers file
        half.unlink(missing_ok=True)
        subprocess.run([*harness, "export", str(out / f"logs_{name}"), str(half)], env=env, check=True)
        half.rename(answers)
    rows = [json.loads(line) for line in answers.read_text(encoding="utf-8").splitlines()]
    sha, asked = hashlib.sha256(questions.read_bytes()).hexdigest(), len(questions.read_text(encoding="utf-8").splitlines())
    if any(r["corpus_sha"] != sha for r in rows) or sorted({r["arm"] for r in rows}) != sorted(ARMS) or len(rows) != asked * len(ARMS):
        raise SystemExit(f"{answers.name} does not hold one answer for each of these questions and versions")
    if any(r["prompt_sha"] != hashlib.sha256(arms.system(r["arm"]).encode()).hexdigest()[:12] for r in rows):
        raise SystemExit(f"{answers.name} holds answers to other prompts: remove {out.name} if it is a rehearsal")
    for row in rows:
        row["model"] = model
    with gzip.GzipFile(out / f"{name}.jsonl.gz", "wb", mtime=0) as stream:
        stream.write("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode())
    print(f"{name}: {len(rows)} answers", flush=True)
    return rows


def matched(rows, arm, other, field):
    """For each question the answers of both arms. The answers of both models to one question count as one observation."""
    found = {a: {} for a in (arm, other)}
    for row in rows:
        if row["arm"] in found:
            found[row["arm"]].setdefault(row["id"], []).append(int(row[field]))
    return [(found[arm][q], found[other][q]) for q in sorted(found[arm])]


def points(analyse, rows, arm, other, field="correct"):
    """Arm minus other, in points of the share of answers that are `field`, with its 95% interval over questions."""
    pairs = matched(rows, arm, other, field)
    low, high = analyse.interval(pairs)
    return {"points": 100 * fmean(fmean(a) - fmean(b) for a, b in pairs), "low": 100 * low, "high": 100 * high}


def both_show_it(alone, name):
    """Whether both models show a difference: the same direction, and the smaller one at least a quarter of the larger."""
    small, large = sorted((a[name]["points"] for a in alone.values()), key=abs)
    return small * large > 0 and abs(small) >= abs(large) / 4


def bare_answer(corpus, row, right):
    """The kinder reading: without an ANSWER line, a last line that is nothing but the right answer counts too."""
    lines = [line for line in row["response"].splitlines() if line.strip()]
    return row["correct"] or (row["stop"] != "max_tokens" and not row["overflow"] and not row["answered"] and bool(lines)
                              and corpus.plain(lines[-1]) == corpus.plain(right))


def answer_first(corpus, response):
    """Whether the first line already gives the answer, before any working."""
    lines = [line for line in response.splitlines() if line.strip()]
    return bool(lines) and corpus.answer_line(lines[0]) is not None


def main():
    questions, out = (Path(a).resolve() for a in sys.argv[1:3])
    models = pinned()
    import analyse
    import arms
    import corpus
    from scripts import paired
    out.mkdir(exist_ok=True)
    rows = [row for model in models for row in ask(out, model, questions, arms)]
    right = {q["id"]: q["answer"] for q in corpus.load(questions)}
    for row in rows:
        row.update(brief=row["output_tokens"] <= BRIEF, kinder=bare_answer(corpus, row, right[row["id"]]),
                   answer_first=answer_first(corpus, row["response"]))

    def every_pair(some, field="correct"):
        return {name: points(analyse, some, *pair, field) for name, pair in PAIRS.items()}

    by_model = {m: [r for r in rows if r["model"] == m] for m in models}
    looked_at = {name: by_model[NO_DEFAULT] if name == "presence" else rows for name in CAUSES}
    chance = [analyse.sign_flip([fmean(a) - fmean(b) for a, b in matched(looked_at[name], *PAIRS[name], "correct")]) for name in CAUSES]
    alone = {m: every_pair(mine) for m, mine in by_model.items()}
    results = {
        **every_pair(rows), "presence_without_default": alone[NO_DEFAULT]["presence"],
        "cut_off_percent_worst": max(100 * fmean(r["stop"] == "max_tokens" for r in mine if r["arm"] == arm)
                                     for mine in by_model.values() for arm in ARMS),
        "causes": {name: {"p": p, "p_holm": h, "both_models_show_it": both_show_it(alone, name)}
                   for name, p, h in zip(CAUSES, chance, paired.holm(chance), strict=True)},
        "kinder_reading": every_pair(rows, "kinder"), "needless_unknown": every_pair(rows, "needless_unknown"),
        "brief": every_pair(rows, "brief"), "answer_first": every_pair(rows, "answer_first"),
        "by_model": {m: {"right": alone[m], "brief": every_pair(mine, "brief")} for m, mine in by_model.items()},
        "counts": {arm: {field: sum(r[field] for r in rows if r["arm"] == arm)
                         for field in ("correct", "brief", "answer_first", "needless_unknown")} for arm in ARMS},
        "reports": {m: analyse.compare_arms(mine, ["baseline", "unrelated"]) for m, mine in by_model.items()},
        "answers": len(rows)}
    (HERE / ("results.json" if out.name == "results" else f"results_{out.name}.json")).write_text(
        json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
