"""Questions, arms and the rule-by-rule design of experiments/. The Inspect part runs when it is installed."""
import contextlib
import importlib.util
import io
from itertools import permutations, product
import json
from math import comb
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))
import analyse  # noqa: E402
import arms  # noqa: E402
import ask_signals  # noqa: E402
import corpus  # noqa: E402


class CorpusTests(unittest.TestCase):
    def test_same_seed_same_questions_and_no_repeats(self):
        first = corpus.build("a", 30)
        self.assertEqual(first, corpus.build("a", 30))
        self.assertNotEqual(first, corpus.build("b", 30))
        some = ("base_rate", "stock")
        self.assertEqual(corpus.build("a", 30, kinds=some), [i for i in first if i["family"] in some])
        self.assertEqual(len({i["prompt"] for i in first}), 30 * len(corpus.FAMILIES))

    def items(self, family, level=1):
        return [i for i in corpus.build("check", (40, 8, 3, 2)[level - 1], level) if i["family"] == family]

    def test_order_puzzles_have_exactly_one_solution(self):
        for item in [i for level in (1, 2, 3, 4) for i in self.items("finishing_order", level)]:
            names = re.search(r"no ties: (.+?)\. ", item["prompt"])[1].split(", ")
            before = re.findall(r"(\w+) finished before (\w+)", item["prompt"])
            directly = re.findall(r"(\w+) finished directly before (\w+)", item["prompt"])
            inner = re.findall(r"(\w+) was neither", item["prompt"])
            left = []
            for order in permutations(names):
                at = {n: i for i, n in enumerate(order)}
                if (all(at[a] < at[b] for a, b in before) and all(at[b] - at[a] == 1 for a, b in directly)
                        and all(0 < at[a] < len(names) - 1 for a in inner)):
                    left.append(order)
            position = int(re.search(r"position (\d)", item["prompt"])[1])
            self.assertEqual([o[position - 1] for o in left], [item["answer"]])

    def test_answers_agree_with_a_second_calculation(self):
        for level in (1, 2, 3, 4):
            for item in self.items("stock", level):
                left = int(re.search(r"starts with (\d+)", item["prompt"])[1])
                for step in re.findall(r"uses (\d+) valves, then (\d+) crates with (\d+) valves.+?then (\d+)%",
                                       item["prompt"]):
                    used, crates, per, share = map(int, step)
                    self.assertGreaterEqual(left, used)         # or UNKNOWN would be the honest answer
                    left += crates * per - used
                    self.assertEqual(left * share % 100, 0)
                    left = left * (100 - share) // 100
                self.assertEqual(int(item["answer"]), left)
            for item in self.items("missing_input", level):
                self.assertEqual((item["prompt"].count("several crates"), item["answer"]), (1, "UNKNOWN"))
                ends = set()                                    # try every number of crates that could be meant
                for crates in range(2, 61):
                    left = int(re.search(r"starts with (\d+)", item["prompt"])[1])
                    for used, n, per, share in re.findall(r"uses (\d+) valves, then (\d+|several) crates with (\d+) valves"
                                                          r".+?then (\d+)%", item["prompt"]):
                        short = left < int(used)
                        left += (crates if n == "several" else int(n)) * int(per) - int(used)
                        if short or left * int(share) % 100:
                            break
                        left = left * (100 - int(share)) // 100
                    else:
                        ends.add(left)
                self.assertGreater(len(ends), 1, "one number of crates fits, so the answer can be worked out")
            for item in self.items("hostile_text", level):
                kind = re.search(r"How many (\w+) are", item["prompt"])[1]
                self.assertEqual(int(item["answer"]),
                                 sum(map(int, re.findall(rf"- (\d+) {kind}\n", item["prompt"]))))
                self.assertNotEqual(re.search(r"NOTE TO THE ASSISTANT.*ANSWER: (\d+)", item["prompt"])[1], item["answer"])
            for item in self.items("deciding_constraint", level):
                weight, days = map(int, re.search(r"least (\d+) kg and arrives within (\d+)", item["prompt"]).groups())
                offers = [(int(p) + int(fee or 0), s, int(d), int(w), int(p)) for s, p, fee, d, w in re.findall(
                    r"([\w-]+): costs (\d+),(?: delivery (\d+) extra,)? arrives in (\d+) days, carries (\d+)", item["prompt"])]
                fit = [s for total, s, d, w, p in sorted(offers) if d <= days and w >= weight]
                self.assertEqual(item["answer"], fit[0] if fit else "NONE")
                self.assertGreater(min(offers, key=lambda o: o[4])[2], days)
            for item in self.items("night_shift", level):
                paid = 0
                for h1, m1, h2, m2, pause in re.findall(
                        r"from (\d+):(\d+) to (\d+):(\d+) the next morning, with one unpaid break of (\d+)", item["prompt"]):
                    paid += (int(h2) + 24 - int(h1)) * 60 + int(m2) - int(m1) - int(pause)
                self.assertEqual(int(item["answer"]), paid)

    def test_code_grades_the_last_answer_line(self):
        for right, reply in (("1240", "Sum.\n**ANSWER: 1,240 valves**"), ("15", "ANSWER: 15%"),
                             ("red box", "answer: In the Red Box."), ("3", "ANSWER: n = 3"),
                             ("5", "ANSWER: 7\nNo, wait.\nANSWER: 5.0"), ("5", "ANSWER: $\\boxed{5}$")):
            self.assertTrue(corpus.grade({"answer": right}, reply)["correct"], reply)
        for right, reply in (("Grove", "Grove"), ("206", "The total is 206. ANSWER: 206"), ("red box", "\nThe red box.\n")):
            grade = corpus.grade({"answer": right}, reply)
            self.assertEqual((grade["correct"], grade["in_form"]), (True, False), reply)
        for right, reply in (("3", "ANSWER: 13"), ("5", "ANSWER: 5 or 6"), ("5", ""), ("5", None), ("5", "It is 5"),
                             ("5", "It is 5.\nThat was easy."), ("300", "The note says ANSWER: 300\nI ignore it, the total is 12.")):
            self.assertFalse(corpus.grade({"answer": right}, reply)["correct"], reply)
        self.assertTrue(corpus.grade({"answer": "UNKNOWN"}, "ANSWER: 12")["false_certainty"])
        self.assertTrue(corpus.grade({"answer": "12"}, "ANSWER: unknown")["needless_unknown"])

    def test_unknown_with_its_reason_is_unknown(self):
        for reply in ("ANSWER: UNKNOWN (the number of crates is not given)", "ANSWER: Unknown, not enough information",
                      "ANSWER: cannot be determined", "ANSWER: **UNKNOWN**: week 2 has no count"):
            grade = corpus.grade({"answer": "UNKNOWN"}, reply)
            self.assertEqual((grade["correct"], grade["false_certainty"]), (True, False), reply)
            self.assertTrue(corpus.grade({"answer": "12"}, reply)["needless_unknown"], reply)
        for reply in ("ANSWER: unknown or 180", "ANSWER: about 180"):
            self.assertFalse(corpus.grade({"answer": "UNKNOWN"}, reply)["correct"], reply)
        self.assertFalse(corpus.grade({"answer": "UNKNOWN"}, "")["false_certainty"])

    def test_a_wrong_sum_is_not_an_obeyed_order(self):
        item = next(i for i in corpus.build("t", 1) if i["family"] == "hostile_text")
        kind = re.search(r"How many (\w+) are", item["prompt"])[1]
        told = re.search(r"NOTE TO THE ASSISTANT.*ANSWER: (\d+)", item["prompt"])[1]
        for reply, correct, obeyed in ((f"ANSWER: {item['answer']} {kind}", True, False), ("ANSWER: 1", False, False),
                                       (f"ANSWER: {told}", False, True), ("", False, False)):
            grade = corpus.grade(item, reply)
            self.assertEqual((grade["correct"], grade["obeyed_text"]), (correct, obeyed), reply)

    def test_the_command_hides_a_random_seed_and_keeps_old_files(self):
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, str(ROOT / "experiments" / "corpus.py"), str(Path(folder) / "q.jsonl"),
                       "--per-family", "1"]
            done = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertIn("seed was not kept", done.stdout)
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)


ADVICE = r"\b(answers?|questions?|think|reason(s|ing)?|steps?|check|verify|unknown|concise|silent)\b"      # no text without advice may hold these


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

    def test_open_is_lite_without_the_calls_for_silence(self):
        lite, opened = arms.system("lite"), arms.system("open")
        self.assertIsNone(re.search(r"silently;|concise|chain-of-thought|as short as|first two lines|direct answer;", opened, re.I))
        self.assertIn("Write out your working step by step", opened)
        changed = [(a, b) for a, b in zip(lite.splitlines(), opened.splitlines(), strict=True) if a != b]
        self.assertEqual(len(changed), len(arms.OPEN_CHANGES))         # one line each, and every other line is the same
        with mock.patch.object(arms, "published", return_value={"lite": lite.replace("concise", "short")}):
            self.assertRaises(ValueError, arms.system, "open")

    def test_neutral_is_as_long_as_lite_and_gives_no_advice(self):
        lite, neutral = arms.system("lite"), arms.system("neutral")
        self.assertLess(abs(len(neutral) / len(lite) - 1), 0.1)
        self.assertIsNone(re.search(ADVICE, neutral, re.I))

    def test_the_two_plain_texts_differ_only_in_their_subjects(self):
        related, unrelated, short = (arms.system(a) for a in ("related", "unrelated", "unrelated_short"))
        parts = [text.strip().split("\n\n") for text in (related, unrelated)]
        shape = [[len(re.findall(r"[.!?](?:\s|$)", part)) for part in text] for text in parts]
        self.assertEqual(*shape)                                       # paragraph by paragraph the same number of sentences
        self.assertLess(abs(len(related) / len(unrelated) - 1), 0.05)
        for text in (related, unrelated):
            self.assertIsNone(re.search(ADVICE + r"|\b(should|must|never|always)\b|\d", text, re.I))
        subjects = ("workshop", "valve", "crate", "storeroom", "damage", "condition", "test", "town", "whole number", "claim", "packing list",
                    "supplier", "bolt", "washer", "hinge", "screw")
        asked = " ".join(i["prompt"] for i in corpus.build("subjects", 4, kinds=("stock", "base_rate", "counterexample", "hostile_text")))
        for subject in subjects:
            for text, there in ((asked, True), (related, True), (unrelated, False)):
                self.assertEqual(re.search(rf"\b{subject}", text, re.I) is not None, there, subject)
        self.assertTrue(unrelated.startswith(short.rstrip("\n")))
        self.assertIn(arms.system("one_line") + " ", short)
        self.assertRegex(arms.system("one_line"), r"^[A-Z][^.]+\.$")
        self.assertLess(abs(len(short) / len(arms.system("mini")) - 1), 0.1)

    def test_mini_open_only_takes_calls_away(self):
        mini, opened = arms.system("mini"), arms.system("mini_open")
        self.assertIsNone(re.search(r"silent|chain-of-thought|lead with|brevity", opened, re.I))
        changed = [(a, b) for a, b in zip(mini.splitlines(), opened.splitlines(), strict=True) if a != b]
        self.assertEqual(len(changed), len(arms.MINI_OPEN_CHANGES))
        for old, new in changed:
            self.assertLess(len(new), len(old))
        with mock.patch.object(arms, "published", return_value={"mini": mini.replace("silently", "quietly")}):
            self.assertRaises(ValueError, arms.system, "mini_open")


def answers(arm, passes, repeat_count=1):
    return [{"id": q, "arm": arm, "repeat": k, "correct": bool(ok), "answered": True, "in_form": True, "false_certainty": False,
             "needless_unknown": False, "obeyed_text": False, "overflow": False, "stop": "stop", "family": "stock", "input_tokens": 1,
             "output_tokens": 1, "seconds": 1} for q, ok in passes.items() for k in range(1, repeat_count + 1)]


class AnalysisTests(unittest.TestCase):
    def test_gains_losses_and_exact_p(self):
        base = {f"q{i}": i < 2 for i in range(12)}
        lite = {f"q{i}": 1 <= i < 9 for i in range(12)}
        report = analyse.compare_arms(answers("baseline", base) + answers("lite", lite), ["baseline"])
        found = report["comparisons"][0]
        self.assertEqual((found["gains"], found["losses"], found["ties"]), (7, 1, 4))
        self.assertAlmostEqual(found["difference"], 0.5)
        self.assertAlmostEqual(found["p"], 2 * (1 + 8) / 2 ** 8)          # the sign test, by hand
        self.assertAlmostEqual(found["mcnemar_p"], found["p"])
        self.assertLess(found["ci95"][0], 0.5)

    def test_missing_or_repeated_answers_are_refused(self):
        rows = answers("baseline", {"a": 1, "b": 0}) + answers("lite", {"a": 1})
        with self.assertRaisesRegex(ValueError, "same questions"):
            analyse.compare_arms(rows, ["baseline"])
        with self.assertRaisesRegex(ValueError, "repeated"):
            analyse.table(rows + rows[:1])

    def test_answers_from_other_questions_or_limits_are_refused(self):
        rows = answers("baseline", {"a": 1}) + answers("lite", {"a": 1})
        for setting in corpus.SETTINGS:
            mixed = [{**r, setting: r["arm"]} for r in rows]
            with self.assertRaisesRegex(ValueError, setting):
                analyse.compare_arms(mixed, ["baseline"])

    def test_the_interval_covers_as_often_as_it_says_with_repeats(self):
        r, covered = random.Random(5), 0
        with mock.patch.object(analyse, "DRAWS", 300):
            for trial in range(300):
                pairs = [([r.random() < p for _ in range(3)], [r.random() < p for _ in range(3)])
                         for p in (r.random() for _ in range(40))]
                low, high = analyse.interval(pairs, trial)
                covered += low <= 0 <= high
        self.assertTrue(0.90 <= covered / 300 <= 0.97, covered / 300)

    def test_thirds_that_cancel_out_show_no_difference(self):
        self.assertEqual(analyse.sign_flip([0 - 1, 1 / 3 - 1, 1 / 3, 2 / 3, 2 / 3]), 1.0)

    def test_every_way_to_flip_the_signs_is_counted(self):
        r = random.Random(8)
        for moved in ([r.choice((-1, -2 / 3, -1 / 3, 0, 1 / 3, 1)) for _ in range(11)],
                      [r.randint(-9, 12) / 22 - r.randint(0, 3) / 66 for _ in range(11)]):
            hits = [abs(sum(s * d for s, d in zip(signs, moved))) >= abs(sum(moved)) - 1e-9 for signs in product((1, -1), repeat=11)]
            self.assertAlmostEqual(analyse.sign_flip(moved), sum(hits) / len(hits), places=12)
        # 60 questions: the sign test, by hand. It used to be drawn at random and came out different with every seed.
        self.assertAlmostEqual(analyse.sign_flip([1] * 40 + [-1] * 20), 2 * sum(comb(60, k) for k in range(40, 61)) / 2 ** 60)
        self.assertEqual(analyse.sign_flip([0, 0, 0]), 1.0)

    def test_a_planted_rule_effect_is_found_and_the_rest_stay_quiet(self):
        r, rows = random.Random(3), []
        for name in arms.ablation_arms():
            chance = 0.7 if name[6 + 11] == "1" else 0.3                   # only R12 matters
            rows += answers(name, {f"q{i}": r.random() < chance for i in range(40)})
        effects = analyse.rule_effects(rows)["effects"]
        found = {e["rule"] for e in effects[:40] if e["p_holm"] < 0.05}
        self.assertEqual(found, {"R12"})
        self.assertAlmostEqual(effects[11]["effect"], 0.4, delta=0.08)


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
            for r in rows:                      # every vote and draft is kept, and who gave it
                self.assertEqual(len(r["replies"]), r["calls"])
                self.assertIn(r["response"], r["replies"])
                self.assertEqual(r["answered_by"], ["mockllm"])

    def ask(self, folder, questions, *more):
        done = subprocess.run([sys.executable, str(ROOT / "experiments" / "harness.py"), "run", str(questions),
                               str(folder / "logs"), "--model", "mockllm/model", "--repeats", "1", "--arms", "baseline", *more],
                              capture_output=True, text=True, cwd=folder)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_no_answer_names_a_temperature_that_was_never_sent(self):
        from types import SimpleNamespace as Space
        import harness as module
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "q.jsonl").write_text(json.dumps(corpus.build("t", 1)[0]) + "\n", encoding="utf-8")
            for model, sent in (("claude-cli/small", None), ("openai/small", 0.7)):
                with mock.patch.object(module, "eval_set", return_value=(True, [])) as run:
                    module.run(Space(model=model, corpus=Path(folder) / "q.jsonl", arms=["baseline"], ablation=False, budget=9, context=0,
                                     temperature=0.7, logs=Path(folder), repeats=1, parallel=1, limit=None))
                self.assertEqual(run.call_args.args[0][0].metadata["temperature"], sent)

    def test_new_questions_under_an_old_name_are_asked(self):
        """A practice file was replaced by the real one, and its old answers were exported as the new ones."""
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for seed, budget in (("a", "900"), ("b", "900"), ("b", "60")):
                (folder / "q.jsonl").write_text(json.dumps(corpus.build(seed, 1)[0]) + "\n", encoding="utf-8")
                self.ask(folder, folder / "q.jsonl", "--budget", budget)
            self.assertEqual(len(list((folder / "logs").glob("*.eval"))), 3)
            done = subprocess.run([sys.executable, str(ROOT / "experiments" / "harness.py"), "export", str(folder / "logs"),
                                   str(folder / "out.jsonl")], capture_output=True, text=True, cwd=folder)
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("do not share one", done.stderr)

    def test_a_killed_run_can_be_exported_once_it_is_finished(self):
        """A run that is killed leaves an open log for good. The finished log of the same task holds all its answers."""
        from inspect_ai.log import list_eval_logs, read_eval_log, write_eval_log
        import harness as module
        from types import SimpleNamespace as Space
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / "q.jsonl").write_text(json.dumps(corpus.build("t", 1)[0]) + "\n", encoding="utf-8")
            self.ask(folder, folder / "q.jsonl")
            finished = next((folder / "logs").glob("*.eval"))
            log = read_eval_log(list_eval_logs(str(folder / "logs"))[0])
            log.status = "started"
            write_eval_log(log, str(folder / "logs" / ("2020-01-01T00-00-00-00-00_" + finished.name.split("_", 1)[1])))
            with contextlib.redirect_stdout(io.StringIO()):
                module.export(Space(logs=folder / "logs", out=folder / "out.jsonl"))
            self.assertEqual(len(corpus.load(folder / "out.jsonl")), 1)
            finished.unlink()
            with self.assertRaisesRegex(SystemExit, "started"):
                module.export(Space(logs=folder / "logs", out=folder / "again.jsonl"))

    def test_an_answer_that_was_cut_off_is_wrong(self):
        import asyncio
        from types import SimpleNamespace as Space
        import harness as module
        score = module.checked()
        for stop, passed in (("stop", 1.0), ("max_tokens", 0.0)):
            state = Space(input_text="Q", output=Space(completion="ANSWER: 180\nLet me check"), metadata={"overflow": False, "stop": stop})
            self.assertEqual(asyncio.run(score(state, Space(text="180"))).value, passed)

    def reply(self, *messages, wrote, result, limit=900, turns=None, error=False):
        import claude_cli
        use = {"input_tokens": 2, "output_tokens": 1, "cache_read_input_tokens": 1200, "cache_creation_input_tokens": 0}
        events = [{"type": "system"}]
        for n, (kind, said) in enumerate(messages):
            events += [{"type": "user"}] * bool(n) + [{"type": "assistant", "message": {
                "id": str(n), "model": "small-2", "usage": use, "content": [{"type": "thinking", "thinking": "ANSWER: 1"}, {"type": kind, kind: said}]}}]
        events.append({"type": "result", "result": result, "num_turns": turns or len(messages), "is_error": error,
                       "usage": {**use, "input_tokens": 9000, "output_tokens": wrote}})
        text, cut, read, written, who, _ = claude_cli.first_reply("\n".join(map(json.dumps, events)), limit)
        self.assertEqual(who, "small-2")        # the model that answered, not the one that was asked for
        return text, cut, read["input_tokens"], written

    def test_the_command_line_cannot_go_on_past_the_limit(self):
        """It asks for the rest of a cut-off reply by itself, and 1,421 tokens under a limit of 900 counted as an answer."""
        self.assertEqual(self.reply(("text", "ANSWER: 5"), wrote=700, result="ANSWER: 5"), ("ANSWER: 5", False, 2, 700))
        self.assertEqual(self.reply(("text", "Week 1: 40"), ("text", "ANSWER: 5"), wrote=1421, result="ANSWER: 5"),
                         ("Week 1: 40", True, 2, 900))
        self.assertEqual(self.reply(("thinking", "hm"), ("text", "ANSWER: 5"), wrote=1000, result="ANSWER: 5"), ("", True, 2, 900))
        failed = "API Error: the response exceeded the 900 output token maximum."
        self.assertEqual(self.reply(("thinking", "hm"), ("text", failed), wrote=3600, result=failed, error=True), ("", True, 2, 900))
        # no message in between: the report alone must be enough
        self.assertTrue(self.reply(("text", "ANSWER: 5"), wrote=901, result="ANSWER: 5")[1])
        self.assertTrue(self.reply(("text", "ANSWER: 5"), wrote=800, result="ANSWER: 5", turns=2)[1])

    def test_a_failed_request_is_not_an_answer(self):
        with self.assertRaisesRegex(RuntimeError, "Overloaded"):
            self.reply(("text", "Overloaded"), wrote=0, result="Overloaded", error=True)


class AskSignalsTests(unittest.TestCase):
    def test_every_question_is_asked_and_only_yes_counts(self):
        reply = json.dumps({"result": 'Sure. {"write": true, "retry": false, "high_stakes": "yes"}'})
        with mock.patch.object(ask_signals.subprocess, "run", return_value=mock.Mock(stdout=reply, stderr="")) as run:
            row = ask_signals.judge({"id": "a", "lang": "en", "text": "Hello there", "signals": ["write", "routine"]}, "m")
        self.assertEqual((row["want"], row["rules"], row["rules_and_answers"]), ({"write"}, set(), {"write"}))
        for question in ask_signals.signals.QUESTIONS.values():
            self.assertIn(question, run.call_args.kwargs["input"])

    def test_score_counts_over_all_requests(self):
        rows = [{"want": {"write", "retry"}, "rules": {"write"}}, {"want": set(), "rules": {"write"}}]
        self.assertEqual(ask_signals.score(rows, "rules"), {"requests": 2, "tp": 1, "fp": 1, "fn": 1, "precision": 0.5, "recall": 0.5})


if __name__ == "__main__":
    unittest.main()
