"""What each arm tells the model, and the rule-by-rule design. Standard library only."""
from functools import lru_cache
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import evaluate  # noqa: E402

SKILL = ROOT / "skills" / "generic-deep-thinking"
REFERENCES = {p.name: p for p in sorted((SKILL / "references").glob("*.md"))}

# Every arm may generate the same number of tokens per question. Arms that make several calls split it.
# "No text of the method" is not an empty system prompt everywhere: claude_cli.py then sends "You are a helpful assistant.",
# and some local models have a default text of their own in their template.
ARMS = {
    "baseline": "no text of the method",
    "verify": "one sentence that asks for a check",
    "mini": "prompts/mizan-mind-mini.md",
    "lite": "prompts/mizan-mind-lite.md",
    "full": "SKILL.md and every reference file at once",
    "progressive": "SKILL.md, with a tool that opens reference files on request",
    "consistency": "no text of the method, three answers, majority vote",
    "refine": "no text of the method, draft, critique, final answer",
}
RULES_HEADER = "Apply the rules below silently where they fit the request. Reply with useful reasons and the answer.\n\n"


def system(arm):
    """The system prompt of an arm. 'rules:0110...' names one row of the ablation design."""
    if arm.startswith("rules:"):
        kept = [text for flag, text in zip(arm[6:], rules().values(), strict=True) if flag == "1"]
        return RULES_HEADER + "\n".join(kept) if kept else ""
    if arm in ("consistency", "refine"):
        return ""
    if arm == "progressive":
        return (SKILL / "SKILL.md").read_text(encoding="utf-8")
    return published()[arm]


@lru_cache
def published():
    """The texts scripts/evaluate.py tests, so both tools always measure the same prompts."""
    signals = next(iter(evaluate.annotations()[1].values()))      # only its progressive arm depends on them
    return evaluate.systems(signals)


def rules():
    """R1 to R40 in order, each with its full text."""
    text = REFERENCES["rules-40.md"].read_text(encoding="utf-8")
    found = {int(n): line for line, n in re.findall(r"(?m)^(- R(\d+)\. .+)$", text)}
    if sorted(found) != list(range(1, 41)):
        raise ValueError("rules-40.md must hold R1 to R40, one per line")
    return dict(sorted(found.items()))


def plackett_burman(prime=43):
    """A balanced two-level design: `prime` columns in `prime` + 1 rows, for a prime that is 3 mod 4.

    Any two columns agree in exactly half of the rows, so each column's effect is estimated
    on its own even though every row switches about half of them on.
    """
    squares = {x * x % prime for x in range(1, prime)}
    first = [1] + [1 if j in squares else -1 for j in range(1, prime)]
    return [[first[(j + i) % prime] for j in range(prime)] for i in range(prime)] + [[-1] * prime]


def ablation_arms():
    """44 arms. Columns 1 to 40 are the rules; the last three are empty and show the noise."""
    return ["rules:" + "".join("1" if x > 0 else "0" for x in row[:40]) for row in plackett_burman()]
