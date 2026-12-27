"""What each arm tells the model, and the rule-by-rule design. Standard library only."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import evaluate  # noqa: E402

SKILL = ROOT / "skills" / "generic-deep-thinking"
REFERENCES = {p.name: p for p in sorted((SKILL / "references").glob("*.md"))}

# Every arm may generate the same number of tokens per question. Arms that make several calls split it.
ARMS = {
    "baseline": "no system prompt",
    "verify": "one sentence that asks for a check",
    "mini": "prompts/mizan-mind-mini.md",
    "lite": "prompts/mizan-mind-lite.md",
    "full": "SKILL.md and every reference file at once",
    "progressive": "SKILL.md, with a tool that opens reference files on request",
    "consistency": "no system prompt, three answers, majority vote",
    "refine": "no system prompt, draft, critique, final answer",
}
RULES_HEADER = "Apply the rules below silently where they fit the request. Reply with useful reasons and the answer.\n\n"


def system(arm):
    """The system prompt of an arm. 'rules:0110...' names one row of the ablation design."""
    if arm.startswith("rules:"):
        kept = [text for flag, text in zip(arm[6:], rules().values(), strict=True) if flag == "1"]
        return RULES_HEADER + "\n".join(kept) if kept else ""
    if arm in ("baseline", "consistency", "refine"):
        return ""
    if arm == "mini":
        return (ROOT / "prompts" / "mizan-mind-mini.md").read_text(encoding="utf-8")
    if arm == "progressive":
        return (SKILL / "SKILL.md").read_text(encoding="utf-8")
    return evaluate.prompts()["full_context" if arm == "full" else arm]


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
