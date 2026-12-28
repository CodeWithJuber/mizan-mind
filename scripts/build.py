#!/usr/bin/env python3
"""Generate and validate mizan-mind packages.

    python3 scripts/build.py generate  # regenerate every derived adapter (or use legacy "lite")
    python3 scripts/build.py check     # run deterministic offline checks
    python3 scripts/build.py zip       # build both ZIPs, SHA256SUMS and provenance.json in dist/
    python3 scripts/build.py schema    # validate plugin.json against the official online schema
    python3 scripts/build.py release-check TAG  # is this commit ready to be released as TAG?

The offline commands use only the Python standard library. The schema command also
requires jsonschema and network access to the pinned Agent Plugins 1.0.0 schema.
"""

import hashlib
import io
import json
import os
import posixpath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

if __name__ == "__main__" and not __package__:
    import evaluate
else:
    from scripts import evaluate

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "generic-deep-thinking"
SKILL_DIR = ROOT / "skills" / SKILL_NAME
SKILL = SKILL_DIR / "SKILL.md"
REFS = SKILL_DIR / "references"
REFERENCE_NAMES = (
    "rules-40.md",
    "rule-application.md",
    "routing.md",
    "situations.md",
    "workflows.md",
    "research.md",
    "scientific-research-agent-prompts.md",
    "research-failure-loop.md",
    "examples.md",
    "basis.md",
)
COMMANDS_DIR = ROOT / "commands"
COMMAND_NAMES = ("mizan-quick", "mizan-research", "mizan-steps", "mizan-workflow")
GUIDE_ASSETS_DIR = ROOT / "assets" / "guide"
GUIDE_ASSET_NAMES = (
    "angles.svg", "architecture.svg", "evidence.webp", "helper.svg", "method.webp",
    "overview.svg", "principle.svg", "research.webp", "retest.svg", "retry.svg",
    "routing.svg", "seven-steps.svg", "source-checks.svg", "specialists.svg",
)
# The offline tools that routing.md and docs/offline-tools.md tell an installed copy to run.
SCRIPT_NAMES = ("contract.py", "mind.py", "signals.py")
PLUGIN_FILES = (
    "plugin.json", "kimi.plugin.json", "LICENSE", "NOTICE.md", "README.md", "CHANGELOG.md",
    "docs/visual-guide.md", "docs/explorer.html", "docs/offline-tools.md",
    "assets/social-preview.png", *(f"scripts/{name}" for name in SCRIPT_NAMES),
)
# Several hosts install from the repository itself and load what they find in these places.
HOST_FOLDERS = {"skills": {SKILL_NAME}, ".agents": {"skills"}, ".agents/skills": {SKILL_NAME}, "rules": {"mizan-mind.mdc"}}
NOT_SHIPPED = ("hooks", "hooks.json", "agents", "bin", "monitors", "output-styles", "themes", ".mcp.json", "mcp.json", ".lsp.json")
LITE = ROOT / "prompts" / "mizan-mind-lite.md"
MINI = ROOT / "prompts" / "mizan-mind-mini.md"
MINI_LIMIT = 1500
MINI_HEADROOM = 100
AGENTS = ROOT / "integrations" / "AGENTS.md"
GEMINI = ROOT / "GEMINI.md"
CURSOR = ROOT / "integrations" / "cursor" / "mizan-mind.mdc"
CURSOR_RULE = ROOT / "rules" / "mizan-mind.mdc"
MODELFILE = ROOT / "integrations" / "ollama" / "Modelfile"
CODEX_SKILL_DIR = ROOT / ".agents" / "skills" / SKILL_NAME
PLUGIN = ROOT / "plugin.json"
CLAUDE_PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
CLAUDE_MARKET = ROOT / ".claude-plugin" / "marketplace.json"
CURSOR_PLUGIN = ROOT / ".cursor-plugin" / "plugin.json"
CURSOR_MARKET = ROOT / ".cursor-plugin" / "marketplace.json"
COPILOT_MARKET = ROOT / ".github" / "plugin" / "marketplace.json"
GEMINI_MANIFEST = ROOT / "gemini-extension.json"
KIMI_PLUGIN = ROOT / "kimi.plugin.json"
# Harmless fields from https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins.html
# (read 27 December 2026). Hooks, MCP servers, agents and prompt injection are left out on purpose.
KIMI_FIELDS = {
    "name", "version", "description", "keywords", "author", "homepage", "license",
    "interface", "skills", "commands",
}
CITATION = ROOT / "CITATION.cff"
CHANGELOG = ROOT / "CHANGELOG.md"
SECURITY = ROOT / "SECURITY.md"
NO_RELEASE = "No release has been published yet"
EVALS = ROOT / "evals" / "scenarios.json"
RULE_COUNT = 40
REPO_URL = "https://github.com/CodeWithJuber/mizan-mind"
AGENT_PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
# The same file in the specification's own repository, pinned by commit and content.
AGENT_PLUGIN_SCHEMA_SOURCE = ("https://raw.githubusercontent.com/agentplugins/agent-plugins-spec/"
                              "3d00b03add3144cf21697ece5b233cb2af41d886/schemas/1.0.0/plugin.schema.json")
AGENT_PLUGIN_SCHEMA_SHA256 = "0a4aad95ce337878ad38802ebf0daa3fde76abe3f65400c86bcbb1ec0b3ab883"
AGENT_PLUGIN_FIELDS = {
    "$schema", "name", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "extensions",
}
RULES_SHA256 = "7a76227164121054ead1f7c598705fd03d1153a84db4d949b3f43bfad8b7a166"
BASIS_SHA256 = "37b2fda77e93a3d927f2f67bff61c35e7ccc79e91f1faec91ffec4686b692d72"

GENERATED_NOTE = (
    f"<!-- Generated from skills/{SKILL_NAME}/SKILL.md by scripts/build.py. "
    "Do not edit by hand. -->"
)
WHEN_TO_USE = (
    "Use this method for consequential questions, decisions, plans, debugging, research, "
    "reliable tool execution, or generalising a method. For routine edits, translations, "
    "simple lookups, and casual chat, do the task directly."
)


def read(path):
    return path.read_text(encoding="utf-8")


def refuse_links(path):
    """ROOT is resolved, so any difference means a symlink or an escape on the way."""
    if os.path.realpath(path) != str(path):
        raise ValueError(f"symlink or path outside the repository refused: {path}")


def plain_file(path):
    refuse_links(path)
    if not path.is_file():
        raise ValueError(f"missing or not a regular file: {path.relative_to(ROOT)}")
    return path


def exact_files(folder, expected):
    """Return the expected files, or refuse the folder if anything is extra, missing or linked."""
    found = {path for path in folder.rglob("*") if path.is_symlink() or not path.is_dir()}
    problems = [f"{label} {', '.join(sorted(path.relative_to(ROOT).as_posix() for path in paths))}"
                for label, paths in (("unlisted", found - set(expected)), ("missing", set(expected) - found))
                if paths]
    if problems:
        raise ValueError(f"{folder.relative_to(ROOT)} does not match its file list: {'; '.join(problems)}")
    return [plain_file(path) for path in expected]


def skill_files(folder):
    return [folder / "SKILL.md", *(folder / "references" / name for name in REFERENCE_NAMES)]


def block_scalar(style, strip, lines):
    """Take the indented lines of a | or > value off the front of lines."""
    body = []
    while lines and (not lines[0].strip() or lines[0].startswith(" ")):
        body.append(lines.pop(0))
    while body and not body[-1]:
        body.pop()
    indent = len(body[0]) - len(body[0].lstrip(" ")) if body else 0
    if not indent or any(line and (not line.startswith(" " * indent) or line != line.rstrip()) for line in body):
        raise ValueError("frontmatter: a block value is empty, badly indented or has trailing spaces")
    body = [line[indent:] for line in body]
    text = "\n".join(body)
    if style == ">":
        if any(line.startswith(" ") for line in body):
            raise ValueError("frontmatter: extra indentation in a folded value is not supported")
        text = re.sub(r"\n+", lambda run: "\n" * (len(run[0]) - 1) or " ", text)
    return text if strip else text + "\n"


def scalar(value, lines):
    block = re.fullmatch(r"([|>])(-?)", value)
    if block:
        return block_scalar(block[1], block[2], lines)
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'"):
        if not re.fullmatch(r"'(?:[^']|'')*'", value):
            raise ValueError(f"frontmatter: bad quoting: {value}")
        return value[1:-1].replace("''", "'")
    if re.match(r"[\[\]{}&*!|>%@`,#]|[-?:](\s|$)", value) or re.search(r":(\s|$)|\s#", value):
        raise ValueError(f"frontmatter: quote this value or use a block: {value}")
    return value


def frontmatter(text):
    """Read the small part of YAML a skill needs. Anything else is refused, never guessed."""
    match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    if not match:
        return None
    fields = {}
    lines = match.group(1).split("\n")
    while lines:
        line = lines.pop(0)
        if not line.strip() or line.startswith("#"):
            continue
        entry = re.fullmatch(r"([A-Za-z][\w-]*):(?:\s+(.*))?", line)
        if not entry or entry[1] in fields:
            raise ValueError(f"frontmatter: unsupported or repeated line: {line}")
        fields[entry[1]] = scalar((entry[2] or "").strip(), lines)
    return fields


def check_frontmatter(text):
    try:
        fields = frontmatter(text)
    except ValueError as exc:
        return [f"SKILL.md: {exc}"]
    if fields is None:
        return ["SKILL.md: frontmatter missing"]
    errors = []
    if fields.get("name") != SKILL_NAME:
        errors.append(f"SKILL.md: name must be {SKILL_NAME!r} to match its folder")
    description = fields.get("description", "")
    if not description.strip():
        errors.append("SKILL.md: description missing")
    if len(description) > 1024:
        errors.append("SKILL.md: description longer than 1024 characters")
    if "<" in description or ">" in description:
        errors.append("SKILL.md: description must not contain angle brackets")
    return errors


def marked_body(skill_text, name, closing_marker):
    start = f"<!-- {name}:START"
    if skill_text.count(start) != 1 or skill_text.count(closing_marker) != 1:
        raise ValueError(f"SKILL.md must contain exactly one {name} block")
    return skill_text.split(start, 1)[1].split(closing_marker, 1)[0].strip(" -\n") + "\n"


def portable_body(skill_text):
    start = "<!-- PORTABLE:START -->"
    end = "<!-- PORTABLE:END -->"
    if skill_text.count(start) != 1 or skill_text.count(end) != 1:
        raise ValueError("SKILL.md must contain exactly one PORTABLE block")
    return skill_text.split(start, 1)[1].split(end, 1)[0].strip() + "\n"


def mini_body(skill_text):
    return marked_body(skill_text, "MINI", "MINI:END -->")


def make_lite(skill_text):
    return (
        "# mizan-mind (lite)\n\n"
        f"{GENERATED_NOTE}\n\n"
        f"{WHEN_TO_USE} This self-contained core omits the numbered rules and Basis. "
        f"Use the full skill for progressive references: {REPO_URL}\n\n"
        + portable_body(skill_text)
    )


def make_mini(skill_text):
    return (
        "# mizan-mind (mini)\n\n"
        f"{GENERATED_NOTE}\n\n"
        + mini_body(skill_text)
    )


def make_agents(skill_text):
    return (
        "# Mizan Mind — portable operating method\n\n"
        f"{GENERATED_NOTE}\n\n"
        f"{WHEN_TO_USE} Full skill and sourced Basis: {REPO_URL}\n\n"
        + portable_body(skill_text)
    )


def make_gemini(skill_text):
    return make_agents(skill_text).replace(
        "# Mizan Mind — portable operating method",
        "# Mizan Mind — Gemini CLI context",
        1,
    )


def make_cursor(skill_text):
    return (
        "---\n"
        "description: Adaptive thinking and verification for decisions, research, debugging, plans, and agent workflows.\n"
        "globs:\n"
        "alwaysApply: false\n"
        "---\n\n"
        + make_agents(skill_text)
    )


def make_modelfile(skill_text):
    system = make_lite(skill_text)
    if '\"\"\"' in system:
        raise ValueError("the lite prompt contains triple quotes, which a Modelfile cannot hold")
    return (
        f"# mizan-mind for Ollama. Generated from skills/{SKILL_NAME}/SKILL.md by scripts/build.py.\n"
        "# Replace the FROM placeholder with a model already available on your machine.\n"
        "# No model is downloaded or selected by this repository.\n"
        "#   ollama create mizan-mind -f Modelfile\n"
        "#   ollama run mizan-mind\n"
        "FROM your-local-model\n"
        "# Increase the context if your chosen model truncates the operating method.\n"
        "PARAMETER num_ctx 8192\n"
        f'SYSTEM \"\"\"{system}\"\"\"\n'
    )


def failing_pair(rows, visible):
    """Two rows that look the same to a shortcut but need different answers."""
    for i, (first, answer) in enumerate(rows):
        for j, (second, other) in enumerate(rows[i + 1:], i + 1):
            if visible(first) == visible(second) and answer != other:
                return [i, j]
    raise ValueError("the worked example needs two inputs that defeat each language shortcut")


def make_explorer():
    template = read(ROOT / "scripts" / "explorer.html.in")
    cases = [{"id": c["id"], "prompt": c["prompt"], "plan": plan}
             for c, plan in evaluate.annotated_routes()]
    events = json.loads(read(ROOT / "examples" / "research.json"))
    stages = [{"event": event, "state": evaluate.mind.replay(events[:i])}
              for i, event in enumerate(events, start=1)]
    prompts = [(int(n), cells[1], text.strip()) for table in tables(read(REFS / "research.md"))
               for _, cells in table if len(cells) > 3
               for n, text in re.findall(r"(\d+)° ([^·]+)", cells[2])]
    guide = json.loads(template.split('id="guide">', 1)[1].split("</script>", 1)[0])
    if [n for n, *_ in prompts] != list(range(10, 361, 10)) or [int(n) for n in guide] != [n for n, *_ in prompts]:
        raise ValueError("research.md and the explorer guide must both list the 36 angles from 10 to 360 in order")
    angles = [[n, family, text, *guide[str(n)]] for n, family, text in prompts]
    example = tables(read(REFS / "scientific-research-agent-prompts.md").partition("## Worked example")[2])
    if not example:
        raise ValueError("the worked example table is missing")
    sentences = [cells[1:3] for _, cells in example[0][2:]]
    pairs = {"counts": failing_pair(sentences, lambda text: sorted(text.lower().split())),
             "first": failing_pair(sentences, lambda text: text.split()[0])}
    payload = dict(cases=cases, stages=stages, angles=angles, sentences=sentences, pairs=pairs)
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = re.sub(r'<script type="application/json" id="guide">.*?</script>\n', "", template, flags=re.S)
    return page.replace("__MIZAN_DATA__", data)


def generated(skill_text):
    outputs = {
        ROOT / "docs" / "explorer.html": make_explorer(),
        LITE: make_lite(skill_text),
        MINI: make_mini(skill_text),
        AGENTS: make_agents(skill_text),
        GEMINI: make_gemini(skill_text),
        CURSOR: make_cursor(skill_text),
        CURSOR_RULE: make_cursor(skill_text),
        MODELFILE: make_modelfile(skill_text),
        CODEX_SKILL_DIR / "SKILL.md": skill_text,
    }
    for name in REFERENCE_NAMES:
        source = REFS / name
        if source.exists():
            outputs[CODEX_SKILL_DIR / "references" / name] = read(source)
    return outputs


def unfenced_lines(text):
    """The lines of text, with fenced code blanked so that line numbers stay true."""
    lines, fence = [], None
    for line in text.splitlines():
        mark = re.match(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})", line)
        if fence:
            if mark and mark[1].startswith(fence) and not line[mark.end():].strip():
                fence = None
            line = ""
        elif mark:
            fence, line = mark[1], ""
        lines.append(line)
    return lines


def table_cells(line):
    """Split a table row the way GitHub does: only a backslash keeps a pipe inside its cell, also in code."""
    return [cell.strip() for cell in re.split(r"(?<!\\)(?:\\\\)*\|", line)]


def tables(text):
    """Every table as a list of (line number, cells)."""
    found, current = [], None
    for number, line in enumerate(unfenced_lines(text), 1):
        if not line.startswith("|"):
            current = None
            continue
        if current is None:
            current = []
            found.append(current)
        current.append((number, table_cells(line)))
    return found


def check_tables(path, text):
    return [f"{path.relative_to(ROOT)} line {number}: inconsistent table columns"
            for table in tables(text) for number, cells in table if len(cells) != len(table[0][1])]


def basis_coverage(text):
    """Rules named in the Rules column of a row whose first cell links a source."""
    covered = set()
    for (_, header), *rows in tables(text):
        if "Rules" in header:
            for _, cells in rows:
                if len(cells) == len(header) and "](https://" in cells[1]:
                    covered.update(int(n) for n in re.findall(r"\bR(\d+)\b", cells[header.index("Rules")]))
    return covered


def check_local_links(path, text):
    errors = []
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if target.startswith(("https://", "http://", "#", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        if clean and not (path.parent / clean).resolve().exists():
            errors.append(f"{path.relative_to(ROOT)}: broken local link {target}")
    return errors


def load_json(path, errors):
    try:
        return json.loads(read(path))
    except (OSError, ValueError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return {}


def check_manifests(errors):
    agent = load_json(PLUGIN, errors)
    claude = load_json(CLAUDE_PLUGIN, errors)
    cursor = load_json(CURSOR_PLUGIN, errors)
    gemini = load_json(GEMINI_MANIFEST, errors)
    kimi = load_json(KIMI_PLUGIN, errors)
    citation = read(CITATION) if CITATION.exists() else ""
    if not agent:
        return
    unknown = sorted(set(agent) - AGENT_PLUGIN_FIELDS)
    if unknown:
        errors.append(f"plugin.json: nonstandard top-level fields {unknown}")
    if "skills" in agent:
        errors.append("plugin.json: skills are discovered by convention; remove the top-level skills field")
    if agent.get("$schema") != AGENT_PLUGIN_SCHEMA:
        errors.append("plugin.json: $schema must identify Agent Plugins 1.0.0")
    version = agent.get("version", "")
    for label, manifest in (("Claude", claude), ("Cursor", cursor), ("Gemini", gemini), ("Kimi", kimi)):
        if manifest.get("name") != agent.get("name"):
            errors.append(f"{label} manifest name must match plugin.json")
        if manifest.get("version") != version:
            errors.append(f"{label} manifest version must match plugin.json {version}")
    for label, path in (
        ("Claude", CLAUDE_MARKET),
        ("Cursor", CURSOR_MARKET),
        ("Copilot", COPILOT_MARKET),
    ):
        market = load_json(path, errors)
        entries = market.get("plugins", [])
        if len(entries) != 1 or entries[0].get("name") != agent.get("name"):
            errors.append(f"{label} marketplace must contain one matching plugin entry")
            continue
        entry = entries[0]
        if label in {"Cursor", "Copilot"}:
            extra_owner_fields = set(market.get("owner", {})) - {"name", "email"}
            if extra_owner_fields:
                errors.append(f"{label} marketplace owner has unsupported fields {sorted(extra_owner_fields)}")
            if not entry.get("version") == market.get("metadata", {}).get("version") == version:
                errors.append(f"{label} marketplace versions must match plugin.json {version}")
    if set(cursor.get("author", {})) - {"name", "email"}:
        errors.append("Cursor plugin author supports only name and email")
    unknown = sorted(set(kimi) - KIMI_FIELDS)
    if unknown or (kimi.get("skills"), kimi.get("commands")) != ("./skills/", "./commands/"):
        errors.append(f"kimi.plugin.json: use only ./skills/, ./commands/ and display fields; unexpected {unknown}")
    if not re.search(rf"^version: {re.escape(version)}$", citation, flags=re.M):
        errors.append(f"CITATION.cff version must match plugin.json {version}")
    readme = read(ROOT / "README.md") if (ROOT / "README.md").exists() else ""
    if f'version-{version}-teal.svg" alt="Version {version}"' not in readme:
        errors.append(f"README.md version badge must match plugin.json {version}")
    date = release_date(version)
    if date is None:
        errors.append(f"CHANGELOG.md needs a heading '## [{version}] - Unreleased' or with a release date")
        return
    cited = re.search(r"^date-released: (.*)$", citation, flags=re.M)
    if (cited[1] if cited else "Unreleased") != date:
        errors.append(f"CITATION.cff date-released must agree with CHANGELOG.md, which says {date} for {version}")
    if date == "Unreleased" and f"/releases/tag/v{version}" in read(CHANGELOG):
        errors.append(f"CHANGELOG.md links to a {version} release that does not exist")
    if date != "Unreleased" and NO_RELEASE in read(SECURITY):
        errors.append(f"SECURITY.md still says: {NO_RELEASE}")


def release_date(version):
    """The date in the changelog heading, "Unreleased", or None without such a heading."""
    heading = re.search(rf"^## \[{re.escape(version)}\] - (Unreleased|\d{{4}}-\d\d-\d\d)$",
                        read(CHANGELOG), flags=re.M)
    return heading[1] if heading else None


def check_evals(errors):
    data = load_json(EVALS, errors)
    if not data:
        return
    if data.get("behavioral_status") != "not_run":
        errors.append("evals/scenarios.json must not imply behavioral tests were run")
    scenarios = data.get("scenarios")
    if not isinstance(scenarios, list) or not scenarios:
        errors.append("evals/scenarios.json: scenarios must be a non-empty list")
        return
    ids = []
    for index, scenario in enumerate(scenarios):
        for field in ("id", "category", "activation", "mode", "prompt", "expected", "forbidden"):
            if field not in scenario:
                errors.append(f"eval scenario {index}: missing {field}")
        if not isinstance(scenario.get("expected"), list) or not isinstance(scenario.get("forbidden"), list):
            errors.append(f"eval scenario {index}: expected and forbidden must be lists")
        ids.append(scenario.get("id"))
    duplicates = [item for item, count in Counter(ids).items() if count > 1]
    if duplicates:
        errors.append(f"eval scenario IDs must be unique: {duplicates}")


def check():
    text = read(SKILL)
    errors = check_frontmatter(text)
    if len(text.splitlines()) > 500:
        errors.append("SKILL.md: main skill exceeds 500 lines")

    errors += check_hosts()
    for kind in ("skill", "plugin"):
        try:
            errors += check_package_links(kind)
        except ValueError as exc:
            errors.append(f"{kind} package: {exc}")
    try:
        portable_body(text)
        mini_body(text)
    except ValueError as exc:
        errors.append(str(exc))

    rules_path = REFS / "rules-40.md"
    basis_path = REFS / "basis.md"
    rules_text = read(rules_path) if rules_path.exists() else ""
    basis_text = read(basis_path) if basis_path.exists() else ""
    defined = [int(n) for n in re.findall(r"^- R(\d+)\. \*\*", rules_text, flags=re.M)]
    if defined != list(range(1, RULE_COUNT + 1)):
        duplicates = [n for n, count in Counter(defined).items() if count > 1]
        missing = sorted(set(range(1, RULE_COUNT + 1)) - set(defined))
        errors.append(f"rules must be R1 to R{RULE_COUNT} in order; missing {missing}, repeated {duplicates}")
    unbacked = sorted(set(range(1, RULE_COUNT + 1)) - basis_coverage(basis_text))
    if unbacked:
        errors.append(f"rules with no citation row in the Basis: {unbacked}")
    for path, marker, expected in (
        (rules_path, "## How to think: seven steps", RULES_SHA256),
        (basis_path, "## Basis", BASIS_SHA256),
    ):
        if path.exists():
            content = read(path)
            if marker not in content:
                errors.append(f"{path.name}: preserved section marker missing")
            else:
                digest = hashlib.sha256(content[content.index(marker):].encode()).hexdigest()
                if digest != expected:
                    errors.append(f"{path.name}: authored text differs from the preservation hash; review deliberately")

    all_skill_text = "\n".join(read(path) for path in [SKILL] + [REFS / n for n in REFERENCE_NAMES if (REFS / n).exists()])
    cited = {int(n) for n in re.findall(r"\bR(\d+)\b", all_skill_text)}
    out_of_range = sorted(n for n in cited if not 1 <= n <= RULE_COUNT)
    if out_of_range:
        errors.append(f"references to rules that do not exist: {out_of_range}")

    markdown_paths = [SKILL] + [REFS / n for n in REFERENCE_NAMES if (REFS / n).exists()]
    urls = []
    for path in markdown_paths:
        content = read(path)
        errors.extend(check_tables(path, content))
        errors.extend(check_local_links(path, content))
        urls.extend(re.findall(r"\]\((\S+?)\)", content))
    insecure = [url for url in urls if not url.startswith(("https://", "references/"))
                and url.partition("#")[0] not in REFERENCE_NAMES]
    if insecure:
        errors.append(f"external links must use HTTPS and local links must resolve: {insecure}")

    try:
        outputs = generated(text)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
        outputs = {}
    for path, content in outputs.items():
        name = path.relative_to(ROOT)
        if not path.exists():
            errors.append(f"{name} missing: run python3 scripts/build.py generate")
            continue
        try:
            stale = read(plain_file(path)) != content
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if stale:
            errors.append(f"{name} is out of date: run python3 scripts/build.py generate")
    try:
        exact_files(CODEX_SKILL_DIR, skill_files(CODEX_SKILL_DIR))
    except ValueError as exc:
        errors.append(f"{exc}: run python3 scripts/build.py generate")
    if MINI.exists() and len(read(MINI).strip()) > MINI_LIMIT - MINI_HEADROOM:
        errors.append(f"mini prompt must leave {MINI_HEADROOM} of its {MINI_LIMIT} characters free")

    check_manifests(errors)
    check_evals(errors)
    for name in ("README.md", "docs/visual-guide.md", "docs/offline-tools.md"):
        path = ROOT / name
        if path.is_file():
            errors.extend(check_local_links(path, read(path)))
        else:
            errors.append(f"missing guide: {name}")
    if errors:
        print("Checks failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(
        f"All offline checks passed: {RULE_COUNT} preserved rules, {len(REFERENCE_NAMES)} references, "
        f"{len(outputs)} generated files in sync, mini prompt {len(read(MINI).strip())}/{MINI_LIMIT} characters."
    )
    return 0


def replace_file(path, data):
    """Swap in the whole file. An existing symlink is replaced, never followed."""
    staged = path.with_name(path.name + ".tmp")
    staged.unlink(missing_ok=True)
    with staged.open("xb") as stream:
        stream.write(data)
    os.replace(staged, path)


def replace_mirror(files):
    """Build the whole mirror beside the old one, then swap, so no old file is left over."""
    parent = CODEX_SKILL_DIR.parent
    parent.mkdir(parents=True, exist_ok=True)
    refuse_links(CODEX_SKILL_DIR)
    staging = Path(tempfile.mkdtemp(prefix=f".{SKILL_NAME}-", dir=parent))
    try:
        fresh = staging / "new"
        for path, content in files.items():
            target = fresh / path.relative_to(CODEX_SKILL_DIR)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode())
        if CODEX_SKILL_DIR.exists():
            CODEX_SKILL_DIR.rename(staging / "old")
        fresh.rename(CODEX_SKILL_DIR)
    finally:
        shutil.rmtree(staging)


def generate():
    package_files("skill")
    outputs = generated(read(SKILL))
    mirror = {path: content for path, content in outputs.items() if CODEX_SKILL_DIR in path.parents}
    replace_mirror(mirror)
    for path, content in outputs.items():
        if path not in mirror:
            path.parent.mkdir(parents=True, exist_ok=True)
            refuse_links(path.parent)
            replace_file(path, content.encode())
        print(f"Wrote {path.relative_to(ROOT)}")
    return 0


def package_files(kind):
    files = exact_files(SKILL_DIR, skill_files(SKILL_DIR))
    base = SKILL_DIR.parent
    if kind == "plugin":
        base = ROOT
        commands = exact_files(COMMANDS_DIR, [COMMANDS_DIR / f"{name}{suffix}"
                                              for name in COMMAND_NAMES for suffix in (".md", ".toml")])
        files += [path for path in commands if path.suffix == ".md"]
        files += exact_files(GUIDE_ASSETS_DIR, [GUIDE_ASSETS_DIR / name for name in GUIDE_ASSET_NAMES])
        files += [plain_file(ROOT / name) for name in PLUGIN_FILES]
    return sorted(((path, path.relative_to(base)) for path in files), key=lambda item: item[1].as_posix())


def check_hosts():
    """A host would load an extra skill, hook, agent or server from the repository, listed or not."""
    errors = [f"{folder}: unlisted {', '.join(sorted(extra))}" for folder, names in HOST_FOLDERS.items()
              if (extra := {path.name for path in (ROOT / folder).iterdir()} - names)]
    return errors + [f"{name}: this project ships none" for name in NOT_SHIPPED if (ROOT / name).exists()]


def check_package_links(kind):
    """A relative link in a packaged page must lead to a file in the same package."""
    files = package_files(kind)
    names, errors = {name.as_posix() for _, name in files}, []
    for path, name in files:
        if path.suffix == ".md":
            for target in re.findall(r"\]\(([^)#\s]+)[^)]*\)", "\n".join(unfenced_lines(read(path)))):
                if "://" not in target and not target.startswith("mailto:"):
                    goal = posixpath.normpath(posixpath.join(name.parent.as_posix(), target))
                    if goal not in names and not any(n.startswith(goal + "/") for n in names):
                        errors.append(f"{kind} package: {name.as_posix()} links to {target}, which is not in it")
    return errors


def check_members(names):
    for name in names:
        if not re.fullmatch(r"[\w.-]+(/[\w.-]+)*", name, flags=re.A) or {".", ".."} & set(name.split("/")):
            raise ValueError(f"unsafe ZIP member: {name!r}")
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("ZIP members collide")


def zip_bytes(members):
    """Pack {name: content} so the bytes depend on nothing else.

    Entries are stored because deflate output differs between zlib builds.
    A script is known by its first line, because file modes differ between checkouts.
    """
    check_members(members)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        for name in sorted(members):
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | (0o755 if members[name].startswith(b"#!") else 0o644)) << 16
            archive.writestr(entry, members[name])
    with zipfile.ZipFile(buffer) as archive:
        if {name: archive.read(name) for name in archive.namelist()} != members:
            raise ValueError("the ZIP does not hold the files it was given")
    return buffer.getvalue()


def build_one_zip(kind, target):
    replace_file(target, zip_bytes({member.as_posix(): path.read_bytes()
                                    for path, member in package_files(kind)}))
    try:
        display = target.relative_to(ROOT)
    except ValueError:
        display = target
    print(f"Wrote {display} ({target.stat().st_size} bytes)")


def git_state():
    """Commit and dirty flag of this checkout. Unknown outside a git checkout of this folder."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout.strip()
    try:
        if Path(git("rev-parse", "--show-toplevel")).resolve() != ROOT:
            return None, None
        return git("rev-parse", "HEAD"), bool(git("status", "--porcelain", "--untracked-files=normal"))
    except (OSError, subprocess.CalledProcessError):
        return None, None


def build_zip():
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    refuse_links(dist)
    packages = []
    for kind, name in (("skill", f"{SKILL_NAME}.zip"), ("plugin", "mizan-mind-agent-plugin.zip")):
        build_one_zip(kind, dist / name)
        data = (dist / name).read_bytes()
        packages.append({"file": name, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)})
    commit, dirty = git_state()
    # Kept beside the ZIPs: inside them it would make their bytes depend on the checkout.
    provenance = {
        "name": "mizan-mind",
        "version": json.loads(read(PLUGIN))["version"],
        "source_repository": REPO_URL,
        "source_commit": commit,
        "dirty": dirty,
        "manifest_schema": AGENT_PLUGIN_SCHEMA,
        "packages": packages,
    }
    replace_file(dist / "SHA256SUMS", "".join(f"{p['sha256']}  {p['file']}\n" for p in packages).encode())
    replace_file(dist / "provenance.json", (json.dumps(provenance, indent=2) + "\n").encode())
    print("Wrote dist/SHA256SUMS and dist/provenance.json")
    return 0


def release_check(tag):
    version = json.loads(read(PLUGIN))["version"]
    commit, dirty = git_state()
    problems = []
    if tag != f"v{version}":
        problems.append(f"the tag must be v{version}, not {tag}")
    if release_date(version) in (None, "Unreleased"):
        problems.append(f"CHANGELOG.md still lists {version} as Unreleased")
    if commit is None or dirty:
        problems.append("the source is not a git checkout, or it has uncommitted changes")
    if check() or problems:
        for problem in problems:
            print(f"  - {problem}")
        print(f"Not ready to release {tag}")
        return 1
    print(f"Ready to release {tag} from {commit}")
    return 0


def download(url, tries=4, wait=5):
    """The bytes at a web address. A site that is busy or down for a moment gets more tries; a refusal does not."""
    import time
    from urllib.error import HTTPError
    from urllib.request import urlopen
    for left in reversed(range(tries)):
        try:
            with urlopen(url, timeout=30) as response:
                return response.read()
        except OSError as exc:      # HTTPError and a lost connection are both of this kind
            refused = isinstance(exc, HTTPError) and exc.code not in (429, 500, 502, 503, 504)
            if refused or not left:
                raise
            print(f"{url} did not answer ({exc}). Trying again in {wait} seconds.")
            time.sleep(wait)
            wait *= 3


def schema():
    try:
        import jsonschema
    except ImportError:
        print("The schema command requires jsonschema; offline checks do not.")
        return 2
    try:
        content = download(AGENT_PLUGIN_SCHEMA_SOURCE)
        if hashlib.sha256(content).hexdigest() != AGENT_PLUGIN_SCHEMA_SHA256:
            raise ValueError("the downloaded schema does not match its recorded hash")
        specification = json.loads(content)
        validator_class = jsonschema.validators.validator_for(specification)
        validator_class.check_schema(specification)
        validator_class(specification).validate(json.loads(read(PLUGIN)))
    except Exception as exc:
        print(f"Official Agent Plugins schema validation failed: {exc}")
        return 1
    print(f"Official Agent Plugins schema validation passed: {AGENT_PLUGIN_SCHEMA}")
    return 0


def main():
    commands = {"check": check, "generate": generate, "lite": generate, "zip": build_zip, "schema": schema}
    release = len(sys.argv) == 3 and sys.argv[1] == "release-check"
    if not release and (len(sys.argv) != 2 or sys.argv[1] not in commands):
        print(__doc__)
        return 2
    try:
        return release_check(sys.argv[2]) if release else commands[sys.argv[1]]()
    except (OSError, ValueError) as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
