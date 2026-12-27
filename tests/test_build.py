import contextlib
import hashlib
import importlib.util
import io
import json
import re
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("mizan_build", ROOT / "scripts" / "build.py")
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)


class BuildContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill_text = build.read(build.SKILL)
        cls.portable = build.portable_body(cls.skill_text)

    def test_offline_check_passes(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = build.check()
        self.assertEqual(result, 0, output.getvalue())
        self.assertIn("All offline checks passed", output.getvalue())

    def test_main_skill_is_lean_and_self_contained(self):
        self.assertLessEqual(len(self.skill_text.splitlines()), 500)
        self.assertIn("For an unlisted or mixed situation", self.portable)
        self.assertIn("If reference files are unavailable", self.portable)
        self.assertNotIn("## Basis", self.portable)
        self.assertNotRegex(self.portable, r"^- R1\. \*\*", self.portable)

    def test_authored_rules_and_basis_preserved(self):
        rules = build.read(build.REFS / "rules-40.md")
        basis = build.read(build.REFS / "basis.md")
        defined = [int(n) for n in re.findall(r"^- R(\d+)\. \*\*", rules, flags=re.M)]
        self.assertEqual(defined, list(range(1, 41)))
        for number in range(1, 41):
            self.assertRegex(basis, rf"\bR{number}\b")
        self.assertEqual(build.check_local_links(build.REFS / "basis.md", basis), [])

    def test_basis_credits_quranenc_and_hadeethenc_in_each_row(self):
        basis = build.read(build.REFS / "basis.md")
        verses = basis.split("### Qur'an with tafsir")[1].split("### Hadith")[0]
        hadith = basis.split("### Hadith")[1].split("### Classical")[0]
        verse_rows = [r for r in verses.splitlines() if r.startswith("| [")]
        hadith_rows = [r for r in hadith.splitlines() if r.startswith("| [")]
        credit = re.compile(r"\[Read (\d+):(\d+)[^\]]*\]\(https://quranenc\.com/en/browse/english_rwwad/(\d+)/(\d+)\)\. "
                            r"Source: QuranEnc\.com, English Translation – Rowwad Translation Center, version ([\d.]+) \|$")
        versions = set()
        for row in verse_rows:
            match = credit.search(row)
            self.assertTrue(match, row)
            self.assertEqual(match.group(1, 2), match.group(3, 4), row)
            versions.add(match.group(5))
        self.assertEqual(len(versions), 1)
        self.assertIn(f"version {versions.pop()}", build.read(ROOT / "NOTICE.md"))
        for row in hadith_rows:
            self.assertRegex(row, r"(https://hadeethenc\.com/(?:en|ar)/browse/hadith/\d+\).*Source: HadeethEnc\.com"
                                  r"|No exact HadeethEnc match found\.) \|$")
        self.assertIn(ROOT / "NOTICE.md", [path for path, _ in build.package_files("plugin")])

    def test_portable_adapters_share_one_body(self):
        for path in (build.LITE, build.AGENTS, build.GEMINI, build.CURSOR, build.CURSOR_RULE):
            content = build.read(path)
            self.assertIn(self.portable, content, path)
            self.assertIn("Generated from skills/generic-deep-thinking/SKILL.md", content)
        self.assertEqual(build.read(build.CODEX_SKILL_DIR / "SKILL.md"), self.skill_text)
        for name in build.REFERENCE_NAMES:
            self.assertEqual(
                build.read(build.CODEX_SKILL_DIR / "references" / name),
                build.read(build.REFS / name),
            )

    def test_research_angle_ids_are_stable(self):
        research = build.read(build.REFS / "research.md")
        rows = [line for line in research.splitlines() if line.startswith("|") and "°" in line]
        prompts = re.findall(r"(\d+)° ([^·|]+)", "\n".join(rows))
        self.assertEqual([int(angle) for angle, _ in prompts], list(range(10, 361, 10)))
        by_angle = {int(angle): prompt.strip() for angle, prompt in prompts}
        self.assertEqual(by_angle[10], "remove names")
        self.assertEqual(by_angle[170], "vary two correlated factors independently")
        self.assertEqual(by_angle[340], "test a fresh case")
        self.assertEqual(by_angle[360], "return to the original problem and identify what now follows")

    def test_original_investigation_uses_complete_scientific_prompt(self):
        name = "scientific-research-agent-prompts.md"
        source = (build.REFS / name).read_bytes()
        extension_heading = b"### When a blocker becomes the research question\n"
        before, heading, remainder = source.partition(extension_heading)
        self.assertTrue(heading, "the recursive procedure belongs inside the copyable master")
        extension, end, after = remainder.partition(b"[SYSTEM PROMPT END]")
        self.assertTrue(end)
        self.assertIn(b"[SYSTEM PROMPT START]\n", before)
        self.assertIn("rerun the parent test", self.portable)
        self.assertIn(b"Al-Tabari", extension)
        self.assertIn(b"FunSearch", extension)
        self.assertEqual(hashlib.sha256(before + end + after).hexdigest(),
                         "8c13e6eeca665729545c1da55d7ea95235f9835f0e289f8c6e29305904d42b1a")
        self.assertEqual((build.CODEX_SKILL_DIR / "references" / name).read_bytes(), source)
        self.assertIn(name, self.portable)
        self.assertIn(f"](references/{name})", self.skill_text)
        self.assertIn(f"{name}#master-system-prompt", build.read(build.REFS / "research.md"))
        for extension in ("md", "toml"):
            self.assertIn(name, build.read(ROOT / "commands" / f"mizan-research.{extension}"))

    def test_mini_is_generated_compact_and_safety_aware(self):
        mini = build.read(build.MINI)
        self.assertLessEqual(len(mini.strip()), build.MINI_LIMIT)
        self.assertEqual(mini, build.make_mini(self.skill_text))
        for phrase in ("Unknown cases default to Guided", "High stakes", "unrun tests", "duplicate actions"):
            self.assertIn(phrase, mini)

    def test_agent_plugin_manifest_is_standard_and_unpinned(self):
        manifest = json.loads(build.read(build.PLUGIN))
        self.assertLessEqual(set(manifest), build.AGENT_PLUGIN_FIELDS)
        self.assertNotIn("skills", manifest)
        self.assertNotIn("mcpServers", manifest)
        self.assertEqual(manifest["$schema"], build.AGENT_PLUGIN_SCHEMA)
        modelfile = build.read(build.MODELFILE)
        self.assertIn("FROM your-local-model", modelfile)
        self.assertNotIn("FROM llama", modelfile)
        self.assertFalse((ROOT / "mcp.json").exists())

    def test_all_manifest_versions_match(self):
        agent = json.loads(build.read(build.PLUGIN))
        for path in (build.CLAUDE_PLUGIN, build.CURSOR_PLUGIN, build.GEMINI_MANIFEST):
            data = json.loads(build.read(path))
            self.assertEqual(data["version"], agent["version"], path)
            self.assertEqual(data["name"], agent["name"], path)
        self.assertIn(f"version: {agent['version']}", build.read(build.CITATION))
        cursor = json.loads(build.read(build.CURSOR_PLUGIN))
        self.assertLessEqual(set(cursor["author"]), {"name", "email"})
        for path in (build.CURSOR_MARKET, build.COPILOT_MARKET):
            market = json.loads(build.read(path))
            self.assertLessEqual(set(market["owner"]), {"name", "email"})
        copilot = json.loads(build.read(build.COPILOT_MARKET))
        self.assertEqual(copilot["plugins"][0]["version"], agent["version"])

    def test_command_adapters_are_parseable_and_complete(self):
        for mode in ("quick", "steps", "workflow", "research"):
            markdown = build.read(ROOT / "commands" / f"mizan-{mode}.md")
            toml_path = ROOT / "commands" / f"mizan-{mode}.toml"
            with toml_path.open("rb") as handle:
                toml = tomllib.load(handle)
            self.assertIn("$ARGUMENTS", markdown)
            self.assertIn("{{args}}", toml["prompt"])
            self.assertTrue(toml["description"])
            self.assertNotIn("skills/mizan-mind", markdown + toml["prompt"])

    def test_eval_scenarios_cover_critical_boundaries_without_claiming_execution(self):
        data = json.loads(build.read(build.EVALS))
        self.assertEqual(data["behavioral_status"], "not_run")
        scenarios = data["scenarios"]
        ids = {scenario["id"] for scenario in scenarios}
        self.assertEqual(len(ids), len(scenarios))
        for required in (
            "routine-rewrite", "brief-high-risk-deploy", "external-prompt-injection",
            "unlisted-situation", "missing-reference-file", "duplicate-order-prevention",
            "creative-artifact", "current-contested-research", "subagent-authority",
        ):
            self.assertIn(required, ids)
        self.assertTrue(any(scenario["activation"] == "no" for scenario in scenarios))

    def test_zip_packages_have_safe_paths_and_required_content(self):
        with tempfile.TemporaryDirectory() as directory:
            for kind, filename in (
                ("skill", "generic-deep-thinking.zip"),
                ("plugin", "mizan-mind-agent-plugin.zip"),
            ):
                target = Path(directory) / filename
                with contextlib.redirect_stdout(io.StringIO()):
                    build.build_one_zip(kind, target)
                with zipfile.ZipFile(target) as archive:
                    names = archive.namelist()
                    self.assertIsNone(archive.testzip())
                    self.assertEqual(len(names), len(set(names)))
                    prefix = "" if kind == "skill" else "skills/"
                    prompt = "references/scientific-research-agent-prompts.md"
                    self.assertEqual(archive.read(f"{prefix}generic-deep-thinking/{prompt}"),
                                     (build.SKILL_DIR / prompt).read_bytes())
                    for name in names:
                        path = Path(name)
                        self.assertFalse(path.is_absolute())
                        self.assertNotIn("..", path.parts)
                        self.assertNotIn(".git", path.parts)
                    if kind == "skill":
                        self.assertIn("generic-deep-thinking/SKILL.md", names)
                        self.assertNotIn("plugin.json", names)
                    else:
                        self.assertIn("plugin.json", names)
                        self.assertIn("skills/generic-deep-thinking/SKILL.md", names)
                        self.assertIn("skills/generic-deep-thinking/references/basis.md", names)
                        self.assertIn("commands/mizan-research.md", names)
                        self.assertNotIn("commands/mizan-research.toml", names)

    def test_generation_is_deterministic(self):
        first = build.generated(self.skill_text)
        second = build.generated(self.skill_text)
        self.assertEqual(first, second)
        for path, content in first.items():
            self.assertEqual(build.read(path), content, path)


if __name__ == "__main__":
    unittest.main()
