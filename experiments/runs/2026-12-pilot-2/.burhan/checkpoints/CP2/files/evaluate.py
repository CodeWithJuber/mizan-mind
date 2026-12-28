"""The frozen evaluation of the second pilot. It asks the models, exports every answer and writes results.json.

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
ARMS = ("baseline", "mini", "lite", "neutral", "open")
LIMIT, CONTEXT, BRIEF = 900, 6144, 15                      # tokens; an answer of BRIEF or fewer shows no working
PAIRS = {"loss": ("lite", "baseline"), "length": ("neutral", "baseline"), "content": ("lite", "neutral"),
         "working": ("open", "lite"), "short": ("mini", "baseline"), "shorter": ("mini", "lite"), "repaired": ("open", "baseline")}


def pinned():
    """Stop when code, prompts or models differ from the ones that were frozen. Returns the models."""
    frozen = json.loads((HERE / "pinned.json").read_text(encoding="utf-8"))
    for name, sha in frozen["files"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{name} is not the file that was frozen")
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=30) as reply:
        here = {m["name"]: m["digest"] for m in json.load(reply)["models"]}
    for name, digest in frozen["models"].items():
        if here.get(name) != digest:
            raise SystemExit(f"{name} is not the build that was frozen: {here.get(name, 'not installed')}")
    return list(frozen["models"])


def ask(out, model, questions):
    """All answers of one model. A part that stops is started again, and finished answers are kept."""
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
        subprocess.run([*harness, "export", str(out / f"logs_{name}"), str(answers)], env=env, check=True)
    rows = [json.loads(line) for line in answers.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["model"] = model
    with gzip.GzipFile(out / f"{name}.jsonl.gz", "wb", mtime=0) as stream:
        stream.write("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode())
    print(f"{name}: {len(rows)} answers", flush=True)
    return rows


def points(analyse, rows, arm, other, field="correct"):
    """Arm minus other, in points of the share of answers that are `field`, with its 95% interval over questions.
    The answers of both models to one question count as one observation."""
    found = {a: {} for a in (arm, other)}
    for row in rows:
        if row["arm"] in found:
            found[row["arm"]].setdefault(row["id"], []).append(int(row[field]))
    pairs = [(found[arm][q], found[other][q]) for q in sorted(found[arm])]
    low, high = analyse.interval(pairs)
    return {"points": 100 * fmean(fmean(a) - fmean(b) for a, b in pairs), "low": 100 * low, "high": 100 * high}


def main():
    questions, out = (Path(a).resolve() for a in sys.argv[1:3])
    models = pinned()
    import analyse
    out.mkdir(exist_ok=True)
    rows = [row for model in models for row in ask(out, model, questions)]
    for row in rows:
        row["brief"] = row["output_tokens"] <= BRIEF
    found = {name: points(analyse, rows, *pair) for name, pair in PAIRS.items()}
    results = {
        **found, "length_minus_half_loss": found["length"]["points"] - found["loss"]["points"] / 2,
        "needless_unknown": {name: points(analyse, rows, *pair, "needless_unknown") for name, pair in PAIRS.items()},
        "brief": {name: points(analyse, rows, *pair, "brief") for name, pair in PAIRS.items()},
        "brief_answers": {arm: sum(r["brief"] for r in rows if r["arm"] == arm) for arm in ARMS},
        "reports": {m: analyse.compare_arms([r for r in rows if r["model"] == m], ["baseline", "lite", "neutral"]) for m in models},
        "answers": len(rows)}
    (HERE / ("results.json" if out.name == "results" else f"results_{out.name}.json")).write_text(
        json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
