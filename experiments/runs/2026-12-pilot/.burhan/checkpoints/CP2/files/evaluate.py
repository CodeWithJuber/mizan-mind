"""The frozen evaluation of the pilot. It asks the models, exports every answer and writes results.json.

    python3 evaluate.py HOSTED LOCAL RULES OUT

HOSTED, LOCAL and RULES are question files. OUT is a new or half-finished folder. Two settings come from the
environment: PILOT_PYTHON, a Python with experiments/requirements.txt installed, and PILOT_HOSTED, the
hosted model as Inspect names it. The code and the prompts outside this folder are pinned in pinned.json.
"""
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import os
from pathlib import Path
from statistics import fmean
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
LOCAL = ("ollama/granite4:3b", "ollama/llama3.2:3b")
ALL_ARMS = ("baseline", "verify", "mini", "lite", "consistency", "refine")
TIGHT, MIDDLE, ROOMY = 900, 1100, 2700


def pinned():
    """Stop when code or prompts differ from the ones that were frozen."""
    for name, sha in json.loads((HERE / "pinned.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{name} is not the file that was frozen")


def ask(out, name, questions, model, budget, *more):
    """One part of the run. A part that stops is started again, and finished answers are kept."""
    harness = [os.environ.get("PILOT_PYTHON", sys.executable), str(ROOT / "experiments" / "harness.py")]
    env = {**os.environ, "PYTHONPATH": str(ROOT / "experiments"), "OPENAI_API_KEY": "none", "OLLAMA_API_KEY": "none"}
    answers = out / f"{name}.jsonl"
    if not answers.exists():
        for _ in range(3):
            with (out / f"{name}.log").open("a") as log:
                done = subprocess.run([*harness, "run", str(questions), str(out / f"logs_{name}"), "--model", model,
                                       "--budget", str(budget), *map(str, more)], env=env, stdout=log, stderr=log)
            if done.returncode == 0:
                break
        subprocess.run([*harness, "export", str(out / f"logs_{name}"), str(answers)], env=env, check=True)
    rows = [json.loads(line) for line in answers.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["model"] = "hosted" if name.startswith("hosted") or name == "rules" else row["model"].split("/")[-1]
    with gzip.GzipFile(out / f"{name}.jsonl.gz", "wb", mtime=0) as stream:
        stream.write("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode())
    print(f"{name}: {len(rows)} answers", flush=True)
    return rows


def points(analyse, rows, arm, other):
    """Arm minus other, in points of pass rate, with its 95% interval over questions. Models are pooled per question."""
    passes = {a: {} for a in (arm, other)}
    for row in rows:
        if row["arm"] in passes:
            passes[row["arm"]].setdefault(row["id"], []).append(int(row["correct"]))
    pairs = [(passes[arm][q], passes[other][q]) for q in sorted(passes[arm])]
    low, high = analyse.interval(pairs)
    return {"points": 100 * fmean(fmean(a) - fmean(b) for a, b in pairs), "low": 100 * low, "high": 100 * high}


def main():
    hosted_file, local_file, rules_file, out = (Path(a).resolve() for a in sys.argv[1:5])
    pinned()
    import analyse
    out.mkdir(exist_ok=True)
    hosted = os.environ["PILOT_HOSTED"]

    def on_hosted():
        return (ask(out, "hosted_tight", hosted_file, hosted, TIGHT, "--arms", *ALL_ARMS, "--repeats", 3, "--parallel", 4),
                ask(out, "hosted_roomy", hosted_file, hosted, ROOMY, "--arms", "baseline", "lite", "consistency", "refine",
                    "--repeats", 3, "--parallel", 4, "--limit", 30),
                ask(out, "rules", rules_file, hosted, MIDDLE, "--ablation", "--repeats", 1, "--parallel", 4))

    def on_local():
        return [row for model in LOCAL for row in ask(
            out, model.split("/")[-1].replace(":", "-"), local_file, model, TIGHT, "--arms", "baseline", "lite", "consistency",
            "--repeats", 3, "--parallel", 1, "--context", 6144)]

    with ThreadPoolExecutor(2) as pool:
        first, second = pool.submit(on_hosted), pool.submit(on_local)
        (tight, roomy, rules), local = first.result(), second.result()
    effects = analyse.rule_effects(rules)
    results = {
        "tight": points(analyse, tight, "lite", "baseline"),
        "roomy": points(analyse, roomy, "lite", "baseline"),
        "local": points(analyse, local, "lite", "baseline"),
        "local_strong": points(analyse, local, "lite", "consistency"),
        "tight_consistency": points(analyse, tight, "consistency", "baseline"),
        "smallest_rule_p_holm": min(e["p_holm"] for e in effects["effects"][:40]),
        "reports": {"hosted_tight": analyse.compare_arms(tight, ["baseline"]),
                    "hosted_roomy": analyse.compare_arms(roomy, ["baseline"]),
                    **{m: analyse.compare_arms([r for r in local if r["model"] == m], ["baseline", "consistency"])
                       for m in sorted({r["model"] for r in local})},
                    "rules": effects},
        "answers": {"hosted_tight": len(tight), "hosted_roomy": len(roomy), "rules": len(rules), "local": len(local)},
        "cost_usd": round(sum(r["cost_usd"] for r in tight + roomy + rules), 4)}
    (HERE / ("results.json" if out.name == "results" else f"results_{out.name}.json")).write_text(
        json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
