"""Contracts for the written method: report order, lens, limits, turns, mini prompt and Basis map."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "generic-deep-thinking"
REFS = SKILL_DIR / "references"
VERSE = re.compile(r"https://quranenc\.com/en/browse/english_rwwad/(\d+)/(\d+)")


def read(path):
    return path.read_text(encoding="utf-8")


def section(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]


class MethodTextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = read(SKILL_DIR / "SKILL.md")
        cls.basis = read(REFS / "basis.md")
        cls.prompts = read(REFS / "scientific-research-agent-prompts.md")
        cls.commands = {p.name: read(p) for p in (ROOT / "commands").glob("mizan-research.*")}

    def test_report_puts_the_deciding_failure_in_the_first_two_lines(self):
        order = section(self.skill, "## Produce the useful answer", "Use verified sources")
        first, second = (re.search(rf"^{n}\. (.+)$", order, re.M)[1] for n in (1, 2))
        self.assertRegex(first, r"(?i)first two lines.*failure or unknown that would change the decision")
        self.assertRegex(second, r"(?i)other failures")
        self.assertIn("lead with the artifact", order)
        example = section(read(REFS / "examples.md"), "## Example", "## Brief request")
        self.assertLess(example.index("nothing that touches checkout"), example.index("**Real question:**"))

    def test_lens_is_disclosed_bounded_and_can_be_turned_off(self):
        places = {"SKILL.md": self.skill, "README.md": read(ROOT / "README.md"), **self.commands,
                  **{n: read(REFS / n) for n in ("research.md", "research-failure-loop.md",
                                                  "scientific-research-agent-prompts.md")}}
        for name, text in places.items():
            with self.subTest(name):
                self.assertIn("lens=none", text)
                self.assertNotIn("religion-neutral", text)
                self.assertRegex(text, r"(?i)root question")
                self.assertRegex(text, r"(?i)real stuck point")
        for text in (self.prompts, read(REFS / "research.md")):
            self.assertNotRegex(text, r"(?i)at every new blocker|its own local tafsir inquiry")

    def test_recursive_research_has_limits(self):
        block = section(self.prompts, "### When a blocker becomes the research question", "[SYSTEM PROMPT END]")
        for name in ("max_depth", "max_questions", "source_budget", "time_budget"):
            self.assertIn(name, block)
            self.assertIn(name, read(REFS / "research-failure-loop.md"))
        self.assertIn("**Stop", block)

    def test_one_turn_is_one_small_recorded_change(self):
        for name in ("research.md", "research-failure-loop.md", "scientific-research-agent-prompts.md"):
            text = read(REFS / name)
            with self.subTest(name):
                self.assertIn("one small, recorded change", text)
                self.assertNotRegex(text, r"(?i)ten-percent|ten-degree|10%")
        self.assertRegex(read(REFS / "research.md"), r"`burhan adjust`")

    def test_rule_application_is_linked_and_covers_the_six_rules(self):
        text = read(REFS / "rule-application.md")
        for rule in ("R7", "R14", "R21", "R23", "R28", "R32"):
            self.assertRegex(text, rf"(?m)^## .*\b{rule}\b|^\| {rule}\b")
        self.assertIn("](references/rule-application.md)", self.skill)
        self.assertIn("](rule-application.md)", read(REFS / "rules-40.md").split("## How to think")[0])

    def test_mini_prompt_is_short_and_bars_scripture_from_memory(self):
        mini = read(ROOT / "prompts" / "mizan-mind-mini.md")
        self.assertLessEqual(len(mini.strip()), 1400)
        self.assertRegex(mini, r"(?i)never quote scripture from memory")
        for phrase in ("pass/fail check", "Stop on failure", "never invent evidence", "permission gates",
                       "Protect secrets", "expand authority", "unread references", "within capacity and authority"):
            self.assertIn(phrase, mini)

    def test_skill_names_the_shared_signals(self):
        for name in ("input_missing", "capability_unavailable", "source_unavailable", "image_unavailable",
                     "source_lookup", "basis", "read_only"):
            self.assertIn(f"`{name}`", self.skill)
        self.assertIn("Burhan", self.skill)
        self.assertIn("Burhan", read(ROOT / "README.md"))

    def test_every_verse_range_links_each_verse(self):
        verses = section(self.basis, "### Qur'an with tafsir", "### Hadith")
        ranges = 0
        for row in re.findall(r"^\| \[.+$", verses, re.M):
            surah, first, last = re.match(r"\| \[(\d+):(\d+)(?:-(\d+))?\]", row).groups()
            wanted = [(surah, str(n)) for n in range(int(first), int(last or first) + 1)]
            ranges += bool(last)
            self.assertEqual(VERSE.findall(row), wanted, row[:40])
        self.assertEqual(ranges, 8)

    def test_source_map_covers_every_rule(self):
        header = "| Rule | Source | Locator | Supports | Opened |\n"
        self.assertEqual(self.basis.count(header), 1)
        table = self.basis.split(header, 1)[1].split("\n\n", 1)[0].splitlines()[1:]
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in table]
        self.assertEqual([len(r) for r in rows if len(r) != 5], [])
        self.assertEqual({r[0] for r in rows}, {f"R{n}" for n in range(1, 41)})
        for rule, source, locator, supports, opened in rows:
            with self.subTest(rule=rule, source=source):
                self.assertIn("](https://", locator)
                self.assertTrue(supports)
                self.assertIn(opened, ("yes", "no"))
                verse = re.fullmatch(r"Qur'an (\d+):(\d+)(?:-(\d+))?", source)
                if verse:
                    surah, first, last = verse.groups()
                    self.assertEqual(VERSE.findall(locator),
                                     [(surah, str(n)) for n in range(int(first), int(last or first) + 1)])

    def test_basis_and_map_agree_on_rules(self):
        body = self.basis.split("## Basis\n", 1)[1].split("### Source map by rule")[0]
        listed = set()
        for row in re.findall(r"^\| \[.+$", body, re.M):
            listed.update(re.findall(r"\bR\d+\b", row.split("|")[4]))
        table = self.basis.split("### Source map by rule", 1)[1]
        self.assertEqual(listed, set(re.findall(r"^\| (R\d+) \|", table, re.M)))

    def test_notice_separates_terms_reply_and_policy(self):
        notice = read(ROOT / "NOTICE.md")
        heads = re.findall(r"^## (.+)$", notice, re.M)
        self.assertEqual(len(heads), 3, heads)
        self.assertRegex(heads[0], "public terms")
        self.assertRegex(heads[1], "reply")
        self.assertRegex(heads[2], "policy")


if __name__ == "__main__":
    unittest.main()
