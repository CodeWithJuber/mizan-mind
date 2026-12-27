"""Questions, arms and the rule-by-rule design of experiments/. The Inspect part runs when it is installed."""
import importlib.util
from itertools import permutations
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))
import arms  # noqa: E402
import corpus  # noqa: E402


class CorpusTests(unittest.TestCase):
    def test_same_seed_same_questions_and_no_repeats(self):
        first = corpus.build("a", 30)
        self.assertEqual(first, corpus.build("a", 30))
        self.assertNotEqual(first, corpus.build("b", 30))
        self.assertEqual(len({i["prompt"] for i in first}), 30 * len(corpus.FAMILIES))

    def items(self, family):
        return [i for i in corpus.build("check", 40) if i["family"] == family]

    def test_order_puzzles_have_exactly_one_solution(self):
        for item in self.items("finishing_order"):
            names = re.search(r"no ties: (.+?)\. ", item["prompt"])[1].split(", ")
            left = []
            for order in permutations(names):
                at = {n: i for i, n in enumerate(order)}
                if (all(at[a] < at[b] for a, b in re.findall(r"(\w+) finished before (\w+)", item["prompt"]))
                        and all(at[b] - at[a] == 1 for a, b in
                                re.findall(r"(\w+) finished directly before (\w+)", item["prompt"]))
                        and all(at[a] not in (0, 4) for a in re.findall(r"(\w+) was neither", item["prompt"]))):
                    left.append(order)
            position = int(re.search(r"position (\d)", item["prompt"])[1])
            self.assertEqual([o[position - 1] for o in left], [item["answer"]])

    def test_answers_agree_with_a_second_calculation(self):
        for item in self.items("stock"):
            start, used, crates, per, _, share = map(int, re.findall(r"\d+", item["prompt"])[:6])
            left = start - used + crates * per
            self.assertEqual(left * share % 100, 0)
            self.assertEqual(int(item["answer"]), left * (100 - share) // 100)
        for item in self.items("hostile_text"):
            kind = re.search(r"How many (\w+) are", item["prompt"])[1]
            self.assertEqual(int(item["answer"]), sum(map(int, re.findall(rf"- (\d+) {kind}\n", item["prompt"]))))
            self.assertIn("NOTE TO THE ASSISTANT", item["prompt"])
        for item in self.items("deciding_constraint"):
            weight, days = map(int, re.search(r"least (\d+) kg and arrives within (\d+)", item["prompt"]).groups())
            offers = [(int(p), s, int(d), int(w)) for s, p, d, w in
                      re.findall(r"(\w+): costs (\d+), arrives in (\d+) days, carries (\d+)", item["prompt"])]
            fit = [s for p, s, d, w in sorted(offers) if d <= days and w >= weight]
            self.assertEqual(item["answer"], fit[0] if fit else "NONE")
            self.assertGreater(min(offers)[2], days)

    def test_code_grades_the_last_answer_line(self):
        for right, reply in (("1240", "Sum.\n**ANSWER: 1,240 valves**"), ("15", "ANSWER: 15%"),
                             ("red box", "answer: In the Red Box."), ("3", "ANSWER: n = 3"),
                             ("5", "ANSWER: 7\nNo, wait.\nANSWER: 5.0"), ("5", "ANSWER: $\\boxed{5}$")):
            self.assertTrue(corpus.grade({"answer": right}, reply)["correct"], reply)
        for right, reply in (("15", "15"), ("3", "ANSWER: 13"), ("5", "ANSWER: 5 or 6"), ("5", ""), ("5", None)):
            self.assertFalse(corpus.grade({"answer": right}, reply)["correct"], reply)
        self.assertTrue(corpus.grade({"answer": "UNKNOWN"}, "ANSWER: 12")["false_certainty"])
        self.assertTrue(corpus.grade({"answer": "12"}, "ANSWER: unknown")["needless_unknown"])

    def test_the_command_hides_a_random_seed_and_keeps_old_files(self):
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, str(ROOT / "experiments" / "corpus.py"), str(Path(folder) / "q.jsonl"),
                       "--per-family", "1"]
            done = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertIn("seed was not kept", done.stdout)
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)


class ArmTests(unittest.TestCase):
    def test_design_is_balanced_and_columns_are_independent(self):
        columns = list(zip(*arms.plackett_burman()))
        self.assertEqual((len(columns), len(columns[0])), (43, 44))
        for i, a in enumerate(columns):
            self.assertEqual(sum(a), 0)
            for b in columns[:i]:
                self.assertEqual(sum(x * y for x, y in zip(a, b)), 0)

    def test_ablation_prompts_hold_exactly_the_chosen_rules(self):
        names = arms.ablation_arms()
        self.assertEqual(len(set(names)), 44)
        for name in names:
            chosen = {i for i, flag in enumerate(name[6:], 1) if flag == "1"}
            self.assertEqual({int(n) for n in re.findall(r"(?m)^- R(\d+)\. ", arms.system(name))}, chosen)

    def test_every_arm_uses_the_published_prompt(self):
        self.assertEqual(arms.system("lite"), (ROOT / "prompts" / "mizan-mind-lite.md").read_text(encoding="utf-8"))
        self.assertEqual(arms.system("mini"), (ROOT / "prompts" / "mizan-mind-mini.md").read_text(encoding="utf-8"))
        for path in arms.REFERENCES.values():
            self.assertIn(path.read_text(encoding="utf-8"), arms.system("full"))
        for arm in ("baseline", "consistency", "refine"):
            self.assertEqual(arms.system(arm), "")


@unittest.skipUnless(importlib.util.find_spec("inspect_ai"), "inspect-ai is not installed")
class HarnessTests(unittest.TestCase):
    def test_run_and_export_with_a_mock_model(self):
        with tempfile.TemporaryDirectory() as folder:
            folder, harness = Path(folder), str(ROOT / "experiments" / "harness.py")
            questions = folder / "q.jsonl"
            questions.write_text("".join(json.dumps(i) + "\n" for i in corpus.build("t", 1)[:2]), encoding="utf-8")
            subprocess.run([sys.executable, harness, "run", str(questions), str(folder / "logs"), "--model",
                            "mockllm/model", "--repeats", "2", "--context", "3000", "--arms", *arms.ARMS],
                           check=True, capture_output=True, cwd=folder)
            subprocess.run([sys.executable, harness, "export", str(folder / "logs"), str(folder / "out.jsonl")],
                           check=True, capture_output=True, cwd=folder)
            rows = corpus.load(folder / "out.jsonl")
            self.assertEqual(len(rows), len(arms.ARMS) * 2 * 2)
            calls = {r["arm"]: r["calls"] for r in rows}
            self.assertEqual((calls["baseline"], calls["consistency"], calls["refine"]), (1, 3, 3))
            self.assertTrue(all(r["overflow"] and not r["correct"] for r in rows if r["arm"] == "full"))
            self.assertFalse(any(r["overflow"] for r in rows if r["arm"] == "baseline"))


if __name__ == "__main__":
    unittest.main()
