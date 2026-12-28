"""Write pinned.json: the hash of every file outside this folder that the evaluation uses, and of the two models."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / "skills" / "generic-deep-thinking"
MODELS = ("granite4:3b", "llama3.2:3b")
FILES = ["experiments/corpus.py", "experiments/harness.py", "experiments/arms.py", "experiments/analyse.py",
         "experiments/claude_cli.py", "experiments/unrelated.txt", "experiments/related.txt", "experiments/requirements.txt",
         "scripts/paired.py", "scripts/evaluate.py", "scripts/mind.py", "scripts/signals.py", "prompts/mizan-mind-lite.md",
         "prompts/mizan-mind-mini.md", "skills/generic-deep-thinking/SKILL.md",
         *sorted(str(p.relative_to(ROOT)) for p in (SKILL / "references").glob("*.md")),
         *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "evals").rglob("*.json"))]

if __name__ == "__main__":
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=30) as reply:
        here = {m["name"]: m["digest"] for m in json.load(reply)["models"]}
    pins = {"files": {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in FILES}, "models": {m: here[m] for m in MODELS}}
    Path(__file__).with_name("pinned.json").write_text(json.dumps(pins, indent=1) + "\n", encoding="utf-8")
    print(f"{len(FILES)} files and {len(MODELS)} models pinned")
