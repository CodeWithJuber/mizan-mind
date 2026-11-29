#!/usr/bin/env python3
"""Checks and builds for mizan-mind. Standard library only.

    python3 scripts/build.py check   # run every check (CI runs this)
    python3 scripts/build.py lite    # regenerate the lite prompt and the integration files from SKILL.md
    python3 scripts/build.py zip     # build dist/generic-deep-thinking.zip for Claude apps
"""

import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "generic-deep-thinking"
SKILL_DIR = ROOT / "skills" / SKILL_NAME
SKILL = SKILL_DIR / "SKILL.md"
LITE = ROOT / "prompts" / "mizan-mind-lite.md"
MINI = ROOT / "prompts" / "mizan-mind-mini.md"
MINI_LIMIT = 1500
AGENTS = ROOT / "integrations" / "AGENTS.md"
CURSOR = ROOT / "integrations" / "cursor" / "mizan-mind.mdc"
MODELFILE = ROOT / "integrations" / "ollama" / "Modelfile"
PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
MARKET = ROOT / ".claude-plugin" / "marketplace.json"
CITATION = ROOT / "CITATION.cff"
RULE_COUNT = 40
REPO_URL = "https://github.com/CodeWithJuber/mizan-mind"

LITE_HEADER = f"""# mizan-mind (lite)

<!-- Generated from skills/{SKILL_NAME}/SKILL.md by scripts/build.py. Do not edit by hand. -->

A thinking method for any input: a problem, a decision, a plan, a post, a dispute, an idea. Answer in plain language with the essence in one line, the principles that decide the case, numbered steps, checks and limits.

This is the short version, for small instruction boxes and local models. It leaves out the Basis section (the sources behind each rule), so do not cite scripture or any other source unless you opened the page in this conversation. The full version with sources is at {REPO_URL}

"""


def read(path):
    return path.read_text(encoding="utf-8")


def frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    if not match:
        return None
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


WHEN_TO_USE = (
    "Use this method when the user asks you to think something through, solve a problem, "
    "weigh a decision, plan, review, or find the generic version of something. "
    "For routine edits and simple questions, just do the task."
)


def lite_body(skill_text):
    start = skill_text.index("## What to produce")
    end = skill_text.index("## The method as an algorithm")
    return skill_text[start:end].rstrip() + "\n"


def make_lite(skill_text):
    return LITE_HEADER + lite_body(skill_text)


def make_agents(skill_text):
    return (
        "# Thinking method: mizan-mind\n\n"
        f"<!-- Generated from skills/{SKILL_NAME}/SKILL.md by scripts/build.py. -->\n\n"
        f"{WHEN_TO_USE} Do not cite scripture or any other source unless you opened the page "
        f"in this session. Full version with sources: {REPO_URL}\n\n"
        + lite_body(skill_text)
    )


def make_cursor(skill_text):
    return (
        "---\n"
        "description: Thinking method for problems, decisions, plans, reviews and generic versions. "
        "Gives essence, principles, steps, checks and limits.\n"
        "globs:\n"
        "alwaysApply: false\n"
        "---\n\n"
        + make_agents(skill_text)
    )


def make_modelfile(skill_text):
    system = make_lite(skill_text)
    if '"""' in system:
        raise ValueError("the lite prompt contains triple quotes, which a Modelfile cannot hold")
    return (
        f"# mizan-mind for Ollama. Generated from skills/{SKILL_NAME}/SKILL.md by scripts/build.py.\n"
        "# Change FROM to any model you have pulled, then run:\n"
        "#   ollama create mizan-mind -f Modelfile\n"
        "#   ollama run mizan-mind\n"
        "FROM llama3.2\n"
        "# The method is about 3,000 tokens, so the context window must be larger than the default.\n"
        "PARAMETER num_ctx 8192\n"
        f'SYSTEM """{system}"""\n'
    )


def generated(skill_text):
    return {
        LITE: make_lite(skill_text),
        AGENTS: make_agents(skill_text),
        CURSOR: make_cursor(skill_text),
        MODELFILE: make_modelfile(skill_text),
    }


def check():
    errors = []
    text = read(SKILL)

    fields = frontmatter(text)
    if fields is None:
        errors.append("SKILL.md: frontmatter missing")
        fields = {}
    if fields.get("name") != SKILL_NAME:
        errors.append(f"SKILL.md: name must be {SKILL_NAME!r} to match its folder")
    description = fields.get("description", "")
    if not description:
        errors.append("SKILL.md: description missing")
    if len(description) > 1024:
        errors.append("SKILL.md: description longer than 1024 characters")
    if "<" in description or ">" in description:
        errors.append("SKILL.md: description must not contain angle brackets")

    defined = [int(n) for n in re.findall(r"^- R(\d+)\. \*\*", text, flags=re.M)]
    if defined != list(range(1, RULE_COUNT + 1)):
        dupes = [n for n, c in Counter(defined).items() if c > 1]
        missing = sorted(set(range(1, RULE_COUNT + 1)) - set(defined))
        errors.append(f"rules must be R1 to R{RULE_COUNT} in order; missing {missing}, repeated {dupes}")

    cited = {int(n) for n in re.findall(r"\bR(\d+)\b", text)}
    out_of_range = sorted(n for n in cited if not 1 <= n <= RULE_COUNT)
    if out_of_range:
        errors.append(f"references to rules that do not exist: {out_of_range}")

    if "## Basis" not in text:
        errors.append("SKILL.md: Basis section missing")
    else:
        basis = text[text.index("## Basis"):]
        backed = {int(n) for n in re.findall(r"\bR(\d+)\b", basis)}
        unbacked = [n for n in range(1, RULE_COUNT + 1) if n not in backed]
        if unbacked:
            errors.append(f"rules with no row in the Basis section: {unbacked}")

    width = None
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("|"):
            cells = line.count("|")
            if width is None:
                width = cells
            elif cells != width:
                errors.append(f"SKILL.md line {number}: table row has a different number of columns")
        else:
            width = None

    urls = re.findall(r"\]\((\S+?)\)", text)
    insecure = [u for u in urls if not u.startswith("https://")]
    if insecure:
        errors.append(f"links must use https: {insecure}")

    for path, content in generated(text).items():
        name = path.relative_to(ROOT)
        if not path.exists():
            errors.append(f"{name} missing: run python3 scripts/build.py lite")
        elif read(path) != content:
            errors.append(f"{name} is out of date: run python3 scripts/build.py lite")

    if not MINI.exists():
        errors.append("prompts/mizan-mind-mini.md missing")
    elif len(read(MINI).strip()) > MINI_LIMIT:
        errors.append(f"prompts/mizan-mind-mini.md must stay within {MINI_LIMIT} characters")

    try:
        plugin = json.loads(read(PLUGIN))
        market = json.loads(read(MARKET))
        entries = market.get("plugins", [])
        if not entries or entries[0].get("name") != plugin.get("name"):
            errors.append("marketplace.json plugin name must match plugin.json name")
        version = plugin.get("version", "")
        if f"version: {version}" not in read(CITATION):
            errors.append(f"CITATION.cff version must match plugin.json version {version}")
    except (OSError, ValueError) as exc:
        errors.append(f"plugin files: {exc}")

    if errors:
        print("Checks failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"All checks passed: {RULE_COUNT} rules, {len(urls)} links, generated files in sync, "
          f"mini prompt {len(read(MINI).strip())} characters.")
    return 0


def lite():
    for path, content in generated(read(SKILL)).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)}")
    return 0


def build_zip():
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    target = dist / f"{SKILL_NAME}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SKILL_DIR.rglob("*")):
            if path.is_file():
                archive.write(path, Path(SKILL_NAME) / path.relative_to(SKILL_DIR))
    print(f"Wrote {target.relative_to(ROOT)}")
    return 0


def main():
    commands = {"check": check, "lite": lite, "zip": build_zip}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print(__doc__)
        return 2
    return commands[sys.argv[1]]()


if __name__ == "__main__":
    sys.exit(main())
