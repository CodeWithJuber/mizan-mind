import contextlib
import hashlib
import http.server
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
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
        for path in (build.CLAUDE_PLUGIN, build.CURSOR_PLUGIN, build.GEMINI_MANIFEST, build.KIMI_PLUGIN):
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


class CopiedTreeTests(unittest.TestCase):
    """Run the real command line on a throwaway copy, so each attack is end to end."""

    SECRET = "SYNTHETIC_OUTSIDE_SECRET"

    def copy(self):
        base = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, base)
        tree = base / "tree"
        shutil.copytree(ROOT, tree, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
        (base / "secret.md").write_text(self.SECRET, encoding="utf-8")
        return tree

    def run_build(self, tree, *command):
        done = subprocess.run([sys.executable, str(tree / "scripts" / "build.py"), *command],
                              capture_output=True, text=True, cwd=tree)
        return done.returncode, done.stdout + done.stderr

    def assert_refused(self, tree, command, *words):
        code, output = self.run_build(tree, command)
        self.assertEqual(code, 1, f"{command}: {output}")
        self.assertNotIn("Traceback", output)
        for word in words:
            self.assertIn(word, output)


class PackagingAttackTests(CopiedTreeTests):
    REFERENCES = Path("skills/generic-deep-thinking/references")
    MIRROR = Path(".agents/skills/generic-deep-thinking")

    def assert_nothing_packaged(self, tree):
        self.assertEqual([path for path in (tree / "dist").glob("*.zip")], [])

    def test_symlink_to_an_outside_file_is_never_packaged(self):
        for name in ("extra.md", "basis.md"):
            with self.subTest(name):
                tree = self.copy()
                link = tree / self.REFERENCES / name
                link.unlink(missing_ok=True)
                link.symlink_to(tree.parent / "secret.md")
                for command in ("generate", "check", "zip"):
                    self.assert_refused(tree, command, name)
                self.assert_nothing_packaged(tree)
                self.assertNotIn(self.SECRET, "".join(
                    path.read_text(encoding="utf-8") for path in (tree / self.MIRROR).rglob("*.md")))

    def test_symlinked_folder_is_refused_even_when_it_stays_inside(self):
        tree = self.copy()
        folder = tree / self.REFERENCES
        folder.rename(tree / "moved")
        folder.symlink_to(tree / "moved", target_is_directory=True)
        for command in ("generate", "check", "zip"):
            self.assert_refused(tree, command, "references")
        self.assert_nothing_packaged(tree)

    def test_plugin_package_has_the_same_protection(self):
        for name, link in (("commands/extra.md", False), ("assets/guide/extra.svg", False),
                           ("commands/mizan-quick.md", True), ("assets/guide/angles.svg", True),
                           ("README.md", True), ("assets/social-preview.png", True)):
            with self.subTest(name):
                tree = self.copy()
                target = tree / name
                if link:
                    target.unlink()
                    target.symlink_to(tree.parent / "secret.md")
                else:
                    target.write_text("unlisted", encoding="utf-8")
                self.assert_refused(tree, "check", Path(name).name)
                self.assert_refused(tree, "zip", Path(name).name)
                self.assertFalse((tree / "dist" / "mizan-mind-agent-plugin.zip").exists())

    def test_unlisted_canonical_file_stops_every_command(self):
        for name in ("references/draft.md", ".hidden", "scripts/run.sh"):
            with self.subTest(name):
                tree = self.copy()
                extra = tree / "skills" / "generic-deep-thinking" / name
                extra.parent.mkdir(exist_ok=True)
                extra.write_text("unlisted", encoding="utf-8")
                for command in ("generate", "check", "zip"):
                    self.assert_refused(tree, command, extra.name)
                self.assert_nothing_packaged(tree)

    def test_a_host_folder_may_hold_only_what_is_listed(self):
        for name in ("skills/extra/SKILL.md", ".agents/skills/extra/SKILL.md", ".agents/hooks.json", "rules/extra.mdc",
                     "hooks/hooks.json", "agents/extra.md", ".mcp.json"):
            with self.subTest(name):
                tree = self.copy()
                (tree / name).parent.mkdir(parents=True, exist_ok=True)
                (tree / name).write_text("extra", encoding="utf-8")
                self.assert_refused(tree, "check", "unlisted" if "extra" in name and "agents/extra" not in name
                                    or name == ".agents/hooks.json" else "ships none")

    def test_a_packaged_page_links_only_to_what_is_in_the_package(self):
        tree = self.copy()
        readme = tree / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8") + "\n[Rules](CONTRIBUTING.md)\n", encoding="utf-8")
        self.assert_refused(tree, "check", "README.md links to CONTRIBUTING.md, which is not in it")

    def test_missing_canonical_file_stops_every_command(self):
        tree = self.copy()
        (tree / self.REFERENCES / "examples.md").unlink()
        for command in ("generate", "check", "zip"):
            self.assert_refused(tree, command, "examples.md")
        self.assert_nothing_packaged(tree)

    def test_stale_mirror_file_fails_check_and_does_not_survive_generate(self):
        tree = self.copy()
        for name in ("references/retired.md", "old/notes.md"):
            stale = tree / self.MIRROR / name
            stale.parent.mkdir(exist_ok=True)
            stale.write_text("stale", encoding="utf-8")
        self.assert_refused(tree, "check", "retired.md", "notes.md")
        self.assertEqual(self.run_build(tree, "generate")[0], 0)
        files = {path.relative_to(tree / self.MIRROR).as_posix()
                 for path in (tree / self.MIRROR).rglob("*") if not path.is_dir()}
        self.assertEqual(files, {"SKILL.md", *(f"references/{name}" for name in build.REFERENCE_NAMES)})
        self.assertEqual([path.name for path in (tree / self.MIRROR).parent.iterdir()], [self.MIRROR.name])
        code, output = self.run_build(tree, "check")
        self.assertEqual(code, 0, output)

    def test_generated_output_is_not_written_through_a_symlink(self):
        tree = self.copy()
        outside = tree.parent / "secret.md"
        prompt = tree / "prompts" / "mizan-mind-lite.md"
        prompt.unlink()
        prompt.symlink_to(outside)
        self.assert_refused(tree, "check", "mizan-mind-lite.md")
        self.assertEqual(self.run_build(tree, "generate")[0], 0)
        self.assertEqual(outside.read_text(encoding="utf-8"), self.SECRET)
        self.assertFalse(prompt.is_symlink())
        mirror = tree / self.MIRROR
        shutil.rmtree(mirror)
        (tree.parent / "elsewhere").mkdir()
        mirror.symlink_to(tree.parent / "elsewhere", target_is_directory=True)
        self.assert_refused(tree, "generate", "generic-deep-thinking")
        self.assertEqual(list((tree.parent / "elsewhere").iterdir()), [])

    def test_unsafe_zip_entry_names_are_refused(self):
        for name in ("/etc/passwd", "../up.md", "a/../b.md", "a/./b.md", "a//b.md", "C:/x.md",
                     "a\\b.md", "", "a/", "new\nline.md", "caf\u00e9.md", ".."):
            with self.subTest(name), self.assertRaises(ValueError):
                build.check_members([name])
        with self.assertRaises(ValueError):
            build.check_members(["README.md", "readme.md"])
        build.check_members(["plugin.json", "skills/generic-deep-thinking/SKILL.md"])


class ReproducibleBuildTests(CopiedTreeTests):
    ZIPS = ("generic-deep-thinking.zip", "mizan-mind-agent-plugin.zip")

    def digests(self, tree):
        code, output = self.run_build(tree, "zip")
        self.assertEqual(code, 0, output)
        return {name: hashlib.sha256((tree / "dist" / name).read_bytes()).hexdigest() for name in self.ZIPS}

    def test_times_and_modes_do_not_change_the_zip_bytes(self):
        first, second = self.copy(), self.copy()
        for number, path in enumerate(sorted(second.rglob("*"))):
            if path.is_file():
                path.chmod(0o755 if number % 2 else 0o600)
                os.utime(path, (1_000_000_000 + number * 60,) * 2)
        self.assertEqual(self.digests(first), self.digests(second))

    def test_repeated_builds_give_the_same_bytes(self):
        tree = self.copy()
        first = self.digests(tree)
        self.assertEqual(first, self.digests(tree))
        shutil.rmtree(tree / "dist")
        self.assertEqual(first, self.digests(tree))

    def test_entries_are_sorted_regular_files_with_one_time_and_mode(self):
        tree = self.copy()
        self.digests(tree)
        for name in self.ZIPS:
            with zipfile.ZipFile(tree / "dist" / name) as archive:
                entries = archive.infolist()
                self.assertEqual([e.filename for e in entries], sorted(e.filename for e in entries))
                self.assertEqual({e.date_time for e in entries}, {(1980, 1, 1, 0, 0, 0)})
                self.assertEqual({e.create_system for e in entries}, {3})
                for entry in entries:
                    script = archive.read(entry).startswith(b"#!")
                    self.assertEqual(entry.external_attr >> 16, 0o100755 if script else 0o100644, entry.filename)

    def test_unpacked_plugin_runs_every_script_its_skill_names(self):
        tree = self.copy()
        self.digests(tree)
        plugin = tree.parent / "plugin"
        with zipfile.ZipFile(tree / "dist" / "mizan-mind-agent-plugin.zip") as archive:
            archive.extractall(plugin)
        named = {name for page in (plugin / "skills").rglob("*.md")
                 for name in re.findall(r"\bscripts/(\w+\.py)", page.read_text(encoding="utf-8"))}
        self.assertIn("mind.py", named)
        self.assertLessEqual(named, set(build.SCRIPT_NAMES))

        def run(name, *args, text=""):
            done = subprocess.run([sys.executable, "-B", str(plugin / "scripts" / name), *args], input=text,
                                  capture_output=True, encoding="utf-8", cwd=tree.parent)
            self.assertEqual(done.returncode, 0, done.stderr)
            return done.stdout

        self.assertIn("write", json.loads(run("mind.py", "signals", text="Delete the old logs."))["signals"])
        self.assertIn("## Operating contract", run("mind.py", "prompt", "current"))
        (tree.parent / "question.json").write_text('{"question": "Is the cache faster?"}', encoding="utf-8")
        run("contract.py", "export", "question.json", "--kind", "handoff", "--out", "handoff.json")
        run("contract.py", "check", "handoff.json")


class ParserTests(unittest.TestCase):
    def fields(self, body):
        return build.frontmatter(f"---\n{body}\n---\n# Title\n")

    def table_errors(self, text):
        return build.check_tables(build.SKILL, text)

    def test_frontmatter_reads_quoted_and_block_values(self):
        self.assertEqual(self.fields("# note\nname: a-b\ndescription: One; two."),
                         {"name": "a-b", "description": "One; two."})
        self.assertEqual(self.fields('name: "a: \\"b\\""')["name"], 'a: "b"')
        self.assertEqual(self.fields("name: 'it''s: fine'")["name"], "it's: fine")
        self.assertEqual(self.fields("description: >-\n  One line\n  goes on.\n\n  New part.\nname: x"),
                         {"description": "One line goes on.\nNew part.", "name": "x"})
        self.assertEqual(self.fields("description: |\n  One: a\n    two\n\n  three")["description"],
                         "One: a\n  two\n\nthree\n")
        self.assertIsNone(build.frontmatter("# No frontmatter\n"))

    def test_frontmatter_refuses_what_it_cannot_read(self):
        for body in ("name", " name: x", "name:x", "name: x\nname: y", 'name: "open', "name: 'a'b'",
                     'name: "a" b', "description: one\n  two", "metadata:\n  version: 1", "list:\n- a",
                     "name: [a, b]", "name: {a: b}", "name: &a b", "name: *a", "name: !tag b",
                     "description: a: b", "description: a #b", "description: |+\n  a", "description: >2\n  a",
                     "description: >\n  a\n    b", "description: |\n    a\n  b", "description: |", "name: @a"):
            with self.subTest(body), self.assertRaises(ValueError):
                self.fields(body)

    def test_check_measures_the_real_description(self):
        for body in ('"' + "a" * 1025 + '"', ">-\n  " + "a " * 520, '"<b>"', '""'):
            text = f"---\nname: {build.SKILL_NAME}\ndescription: {body}\n---\n"
            self.assertTrue(build.check_frontmatter(text), body[:20])
        self.assertTrue(build.check_frontmatter("---\nname: other\ndescription: x\n---\n"))
        self.assertTrue(build.check_frontmatter("---\nname: [x]\n---\n"))
        self.assertEqual(build.check_frontmatter(build.read(build.SKILL)), [])

    def test_table_check_ignores_pipes_that_do_not_split_cells(self):
        for text in ("| a | b |\n| --- | --- |\n| `x \\| y` | 1 |",
                     "| a | b |\n| --- | --- |\n| x \\| y | 1 |",
                     "```\n| a |\n| b | c |\n```",
                     "~~~~ text\n| a |\n~~~\n| b | c |\n~~~~",
                     "| a |\n```\n| b | c |\n```\n| d | e |"):
            with self.subTest(text):
                self.assertEqual(self.table_errors(text), [])

    def test_table_check_still_finds_broken_rows(self):
        for text, line in (("| a | b |\n| --- | --- |\n| x |", 3),
                           # GitHub splits a cell at a bare pipe inside a code span too
                           ("| a | b |\n| --- | --- |\n| `x | y` | 1 |", 3),
                           ("| a | b |\n| --- | --- |\n| \\` | ` | 2 |", 3),
                           ("```\ncode\n```\n| a |\n| b | c |", 5)):
            with self.subTest(text):
                errors = self.table_errors(text)
                self.assertEqual(len(errors), 1)
                self.assertIn(f"line {line}:", errors[0])

    def test_basis_coverage_needs_a_citation_row(self):
        head = "| Ref | Meaning | Rules |\n| --- | --- | --- |\n"
        row = "| [1:1](https://example.org/1) | text | {} |\n"
        self.assertEqual(build.basis_coverage(head + row.format("R1, R12")), {1, 12})
        for text in ("R12 is mentioned here.",
                     head + "| [1:1](https://example.org/1) | about R12 | R1 |",
                     head + "| no link | text | R12 |",
                     "```\n" + head + row.format("R12") + "```\n",
                     "| Ref | Meaning |\n| --- | --- |\n| [1:1](https://example.org/1) | R12 |"):
            with self.subTest(text):
                self.assertNotIn(12, build.basis_coverage(text))

    def test_every_rule_has_a_citation_row(self):
        basis = build.read(build.REFS / "basis.md")
        self.assertEqual(build.basis_coverage(basis), set(range(1, build.RULE_COUNT + 1)))
        rows = [line for line in basis.splitlines() if not (line.startswith("| [") and "R25" in line)]
        self.assertNotIn(25, build.basis_coverage("\n".join(rows) + "\nR25 is still mentioned."))


class ExplorerSourceTests(CopiedTreeTests):
    PROMPTS = Path("skills/generic-deep-thinking/references/scientific-research-agent-prompts.md")

    def payload(self, html):
        return json.loads(html.split('id="examples">')[1].split("</script>")[0])

    def rewrite(self, tree, change):
        path = tree / self.PROMPTS
        text = path.read_text(encoding="utf-8")
        head, mark, example = text.partition("## Worked example")
        path.write_text(head + mark + change(example), encoding="utf-8")

    def test_worked_example_may_use_any_names_and_more_rows(self):
        tree = self.copy()
        self.rewrite(tree, lambda text: text.replace("Mina", "Zoya").replace("Ali", "Omar").replace(
            "| Omar helps Zoya |", "| Nobody helps here | none | Nobody |\n| Omar helps Zoya |", 1))
        code, output = self.run_build(tree, "generate")
        self.assertEqual(code, 0, output)
        data = self.payload((tree / "docs" / "explorer.html").read_text(encoding="utf-8"))
        rows = data["sentences"]
        self.assertEqual(len(rows), 4)
        counts = [rows[i] for i in data["pairs"]["counts"]]
        first = [rows[i] for i in data["pairs"]["first"]]
        self.assertEqual(counts, [["Zoya helps Omar", "Zoya"], ["Omar helps Zoya", "Omar"]])
        self.assertEqual(first, [["Omar helps Zoya", "Omar"], ["Omar is helped by Zoya", "Zoya"]])

    def test_worked_example_without_a_failing_pair_is_refused(self):
        tree = self.copy()
        self.rewrite(tree, lambda text: text.replace("| Ali helps Mina | Ali | Ali |\n", ""))
        self.assert_refused(tree, "generate", "worked example")

    def test_all_36_angles_are_required(self):
        tree = self.copy()
        path = tree / "skills/generic-deep-thinking/references/research.md"
        path.write_text(path.read_text(encoding="utf-8").replace("20° ", "25° ", 1), encoding="utf-8")
        self.assert_refused(tree, "generate", "36 angles")

    def test_each_angle_has_its_own_output(self):
        angles = self.payload(build.make_explorer())["angles"]
        self.assertEqual([row[0] for row in angles], list(range(10, 361, 10)))
        self.assertEqual(angles[16][1:3], ["Assumptions", "vary two correlated factors independently"])
        for column, name in enumerate(("prompt", "question", "evidence", "next action"), 2):
            self.assertEqual(len({row[column] for row in angles}), 36, name)
            self.assertTrue(all(row[column].strip() for row in angles), name)

    def test_page_keeps_its_policy_and_safe_writes(self):
        html = build.make_explorer()
        # Scenario texts may mention a web address. They are JSON data, which the page shows as text.
        page, blocks = re.subn(r'(?s)<script type="application/json" id="examples">.*?</script>', "", html)
        self.assertEqual(blocks, 1)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'", html)
        for word in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "http://", "https://",
                     "fetch(", "url(", "@import", " src="):
            self.assertNotIn(word, page)
        self.assertIn(":focus-visible", html)


class MiniHeadroomTests(CopiedTreeTests):
    def test_mini_prompt_keeps_its_headroom(self):
        tree = self.copy()
        skill = tree / "skills/generic-deep-thinking/SKILL.md"
        text = skill.read_text(encoding="utf-8")
        body = build.mini_body(text)
        limit = build.MINI_LIMIT - build.MINI_HEADROOM
        frame = len(build.make_mini(text)) - len(body)
        for size, code in ((limit, 0), (limit + 1, 1)):
            with self.subTest(size):
                skill.write_text(text.replace(body.strip(), "x" * (size - frame), 1), encoding="utf-8")
                self.assertEqual(self.run_build(tree, "generate")[0], 0)
                mini = (tree / "prompts/mizan-mind-mini.md").read_text(encoding="utf-8")
                self.assertEqual(len(mini.strip()), size)
                result, output = self.run_build(tree, "check")
                self.assertEqual(result, code, output)


class ReleaseTests(CopiedTreeTests):
    VERSION = json.loads(build.read(build.PLUGIN))["version"]

    def git(self, folder, *args):
        return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                               "-c", "commit.gpgsign=false", *args],
                              cwd=folder, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, folder):
        self.git(folder, "init", "-q")
        self.git(folder, "add", "-A")
        self.git(folder, "commit", "-q", "-m", "test")
        return self.git(folder, "rev-parse", "HEAD")

    def provenance(self, tree):
        code, output = self.run_build(tree, "zip")
        self.assertEqual(code, 0, output)
        return json.loads((tree / "dist" / "provenance.json").read_text(encoding="utf-8"))

    def edit(self, tree, name, old, new):
        path = tree / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_every_version_field_is_checked(self):
        tree = self.copy()
        for name in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", ".cursor-plugin/marketplace.json",
                     ".github/plugin/marketplace.json", "gemini-extension.json", "kimi.plugin.json",
                     "CITATION.cff", "README.md", "CHANGELOG.md"):
            path = tree / name
            original = path.read_text(encoding="utf-8")
            pattern = {"CHANGELOG.md": r"(?<=^## \[)%s", "CITATION.cff": r"(?<=^version: )%s",
                       "README.md": r"(?<=version-)%s(?=-teal)|(?<=Version )%s"}.get(name, r'(?<="version": ")%s')
            spots = list(re.finditer(pattern.replace("%s", re.escape(self.VERSION)), original, re.M))
            self.assertTrue(spots, name)
            for spot in spots:
                with self.subTest(f"{name} at {spot.start()}"):
                    path.write_text(original[:spot.start()] + "9.9.9" + original[spot.end():], encoding="utf-8")
                    self.assert_refused(tree, "check", self.VERSION)
            path.write_text(original, encoding="utf-8")

    def test_unreleased_version_claims_no_date_or_link(self):
        heading = f"## [{self.VERSION}] - Unreleased"
        if heading not in build.read(ROOT / "CHANGELOG.md"):
            self.skipTest("this version is released")
        tree = self.copy()
        citation = (tree / "CITATION.cff").read_text(encoding="utf-8")
        (tree / "CITATION.cff").write_text(citation + "date-released: 2026-12-01\n", encoding="utf-8")
        self.assert_refused(tree, "check", "CITATION.cff")
        (tree / "CITATION.cff").write_text(citation, encoding="utf-8")
        with (tree / "CHANGELOG.md").open("a", encoding="utf-8") as stream:
            stream.write(f"\n[{self.VERSION}]: {build.REPO_URL}/releases/tag/v{self.VERSION}\n")
        self.assert_refused(tree, "check", "CHANGELOG.md")

    def test_release_check_needs_tag_date_and_clean_commit(self):
        tree, tag = self.copy(), f"v{self.VERSION}"
        changelog = (tree / "CHANGELOG.md").read_text(encoding="utf-8")
        (tree / "CHANGELOG.md").write_text(re.sub(
            rf"(?m)^(## \[{re.escape(self.VERSION)}\] - ).*$", r"\g<1>Unreleased", changelog), encoding="utf-8")
        citation = re.sub(r"(?m)^date-released: .*\n", "", (tree / "CITATION.cff").read_text(encoding="utf-8"))
        (tree / "CITATION.cff").write_text(citation, encoding="utf-8")
        self.commit(tree)
        code, output = self.run_build(tree, "release-check", tag)
        self.assertEqual(code, 1)
        self.assertIn("Unreleased", output)
        self.edit(tree, "CHANGELOG.md", f"## [{self.VERSION}] - Unreleased", f"## [{self.VERSION}] - 2027-01-02")
        self.assert_refused(tree, "check", "CITATION.cff")
        self.edit(tree, "CITATION.cff", f"version: {self.VERSION}\n",
                  f"version: {self.VERSION}\ndate-released: 2027-01-02\n")
        if build.NO_RELEASE in (tree / "SECURITY.md").read_text(encoding="utf-8"):
            self.assert_refused(tree, "check", "SECURITY.md")
            self.edit(tree, "SECURITY.md", build.NO_RELEASE, "A release is published")
        code, output = self.run_build(tree, "release-check", tag)
        self.assertEqual(code, 1)
        self.assertIn("uncommitted", output)
        self.commit(tree)
        self.assertEqual(self.run_build(tree, "release-check", tag)[0], 0)
        self.assertEqual(self.run_build(tree, "release-check", "v0.0.1")[0], 1)
        self.assertEqual(self.run_build(tree, "release-check")[0], 2)

    def test_provenance_and_checksums_describe_the_packages(self):
        tree = self.copy()
        record = self.provenance(tree)
        self.assertEqual(record["version"], self.VERSION)
        self.assertEqual(record["manifest_schema"], build.AGENT_PLUGIN_SCHEMA)
        self.assertIsNone(record["source_commit"])
        self.assertIsNone(record["dirty"])
        sums = (tree / "dist" / "SHA256SUMS").read_text(encoding="utf-8")
        lines = []
        for package in record["packages"]:
            data = (tree / "dist" / package["file"]).read_bytes()
            self.assertEqual(package["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(package["size"], len(data))
            lines.append(f"{package['sha256']}  {package['file']}\n")
        self.assertEqual(sums, "".join(lines))
        self.assertEqual(len(lines), 2)

    def test_provenance_names_the_commit_without_changing_the_zips(self):
        tree = self.copy()
        plain = self.provenance(tree)
        commit = self.commit(tree)
        clean = self.provenance(tree)
        self.assertEqual((clean["source_commit"], clean["dirty"]), (commit, False))
        (tree / "notes.txt").write_text("not packaged", encoding="utf-8")
        dirty = self.provenance(tree)
        self.assertEqual((dirty["source_commit"], dirty["dirty"]), (commit, True))
        self.assertEqual(plain["packages"], clean["packages"])
        self.assertEqual(plain["packages"], dirty["packages"])

    def test_provenance_ignores_an_unrelated_parent_repository(self):
        tree = self.copy()
        self.commit(tree.parent)
        record = self.provenance(tree)
        self.assertEqual((record["source_commit"], record["dirty"]), (None, None))

    def test_kimi_manifest_uses_documented_fields_and_is_packaged(self):
        manifest = json.loads(build.read(build.KIMI_PLUGIN))
        self.assertLessEqual(set(manifest), build.KIMI_FIELDS)
        self.assertEqual((manifest["skills"], manifest["commands"]), ("./skills/", "./commands/"))
        self.assertNotIn("sessionStart", manifest)
        members = [member.as_posix() for _, member in build.package_files("plugin")]
        for name in ("kimi.plugin.json", "commands/mizan-quick.md", "skills/generic-deep-thinking/SKILL.md"):
            self.assertIn(name, members)
        tree = self.copy()
        self.edit(tree, "kimi.plugin.json", "./skills/", "../skills/")
        self.assert_refused(tree, "check", "kimi.plugin.json")
        self.edit(tree, "kimi.plugin.json", "../skills/", "./skills/")
        self.edit(tree, "kimi.plugin.json", '"homepage"', '"hooks"')
        self.assert_refused(tree, "check", "kimi.plugin.json")


class WorkflowTests(unittest.TestCase):
    FOLDER = ROOT / ".github" / "workflows"

    def test_actions_are_pinned_and_do_not_keep_credentials(self):
        for path in self.FOLDER.glob("*.yml"):
            text = build.read(path)
            uses = re.findall(r"uses: (\S+)(.*)", text)
            self.assertTrue(uses, path)
            for name, comment in uses:
                if not name.startswith("./"):
                    self.assertRegex(name + comment, r"@[0-9a-f]{40} # v\d+\.\d+\.\d+$", path)
            self.assertEqual(text.count("actions/checkout@"), text.count("persist-credentials: false"), path)

    def test_only_the_publish_job_can_write(self):
        validate, release = (build.read(self.FOLDER / name) for name in ("validate.yml", "release.yml"))
        self.assertNotIn("write", re.sub(r"#.*", "", validate))
        self.assertIn("\npermissions: {}\n", release)
        before, publish = release.split("\n  publish:\n")
        self.assertNotIn(": write", before)
        self.assertIn("workflow_dispatch:", before)
        self.assertTrue(publish.startswith("    if: github.event_name == 'release'\n    needs: [validate, ready]\n"))
        self.assertEqual(set(re.findall(r"([\w-]+): write", publish)), {"contents", "id-token", "attestations"})

    def test_official_validators_are_pinned_in_ci(self):
        validate = build.read(self.FOLDER / "validate.yml")
        self.assertIn("scripts/build.py schema", validate)
        self.assertIn("--require-hashes", validate)
        for folder in ("skills/generic-deep-thinking", ".agents/skills/generic-deep-thinking"):
            self.assertRegex(validate, rf"skills_ref\.cli validate {re.escape(folder)}\n")
        self.assertRegex(validate, r"repository: agentskills/agentskills\n +ref: [0-9a-f]{40}\n")


class DownloadTests(unittest.TestCase):
    """A real server on this machine, so the errors are the ones Python raises."""

    def fetch(self, *answers):
        asked = []

        class Site(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                code = answers[min(len(asked), len(answers) - 1)]
                asked.append(code)
                self.send_response(code)
                self.end_headers()
                self.wfile.write(b"schema" if code == 200 else b"")

            def log_message(self, *_):
                pass

        with http.server.HTTPServer(("127.0.0.1", 0), Site) as site:
            threading.Thread(target=site.serve_forever, daemon=True).start()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    return build.download(f"http://127.0.0.1:{site.server_port}/", wait=0), asked
            except OSError as exc:
                return exc.code, asked
            finally:
                site.shutdown()

    def test_a_busy_site_is_asked_again(self):
        self.assertEqual(self.fetch(503, 429, 200), (b"schema", [503, 429, 200]))

    def test_a_site_that_stays_down_is_an_error(self):
        self.assertEqual(self.fetch(503), (503, [503] * 4))

    def test_a_refusal_is_not_asked_again(self):
        self.assertEqual(self.fetch(404), (404, [404]))


if __name__ == "__main__":
    unittest.main()
