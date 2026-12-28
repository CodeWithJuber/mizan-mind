import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from itertools import combinations
from pathlib import Path

from scripts import evaluate, mind

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SCRIPT = ROOT / "scripts" / "mind.py"
OK = {"passed": True, "evidence": "file:logs/run.txt"}


def run(*args, text="", script=SCRIPT, cwd=None):
    return subprocess.run([sys.executable, str(script), *args], input=text, encoding="utf-8",
                          capture_output=True, cwd=cwd)


class RouteTests(unittest.TestCase):
    def test_annotated_routes(self):
        rows = evaluate.annotated_routes()
        self.assertGreaterEqual(len(rows), 29)
        for case, plan in rows:
            with self.subTest(case=case["id"]):
                self.assertEqual(plan["mode"], case["mode"])
                for ref in plan["references"]:
                    self.assertTrue((ROOT / "skills/generic-deep-thinking/references" / ref).is_file())

    def test_minimal_default_and_invalid_features(self):
        self.assertEqual(mind.route([])["mode"], "Guided")
        self.assertEqual(mind.route(["brief"])["mode"], "Guided")
        self.assertEqual(mind.route(["routine", "high_stakes"])["mode"], "Guided")
        self.assertEqual(mind.route(["simple", "current"])["mode"], "Research")
        for invalid in ("write", None, ["routnie"], [True]):
            with self.assertRaises(ValueError):
                mind.route(invalid)

    def test_brief_never_drops_gates_and_order_does_not_matter(self):
        for a, b in combinations(sorted(mind.SIGNALS), 2):
            before = mind.route([a, b])
            after = mind.route([b, "brief", a, a])
            for field in ("mode", "required", "blockers", "references"):
                self.assertEqual(before[field], after[field], (a, b, field))

    def test_mixed_route_keeps_both_sets_of_checks(self):
        plan = mind.route(["routine", "current", "shared_state", "retry", "read_only", "write"])
        self.assertEqual(plan["mode"], "Workflow")
        self.assertIn("scope_conflict", plan["blockers"])
        self.assertTrue({"sources", "as_of_date", "deduplication", "authority"} <= set(plan["required"]))
        self.assertTrue({"research.md", "workflows.md"} <= set(plan["references"]))

    def test_old_name_of_a_missing_input_still_works(self):
        self.assertEqual(mind.route(["missing_input"]), mind.route(["input_missing"]))
        self.assertEqual(mind.route(["missing_input"])["blockers"], ["input_missing"])

    def test_each_missing_thing_has_its_own_name(self):
        for name in ("input_missing", "source_unavailable", "image_unavailable"):
            self.assertEqual(mind.route([name])["blockers"], [name])
            self.assertEqual(mind.route([name])["mode"], "Guided")
        plan = mind.route(["capability_unavailable"])
        self.assertEqual(plan["blockers"], [])
        self.assertIn("capability_limit", plan["required"])

    def test_source_lookup_is_light_and_basis_is_not(self):
        plan = mind.route(["source_lookup"])
        self.assertEqual(plan["mode"], "Quick")
        self.assertEqual(plan["required"], ["exact_text", "locator", "edition", "range_complete"])
        self.assertEqual(plan["references"], [])
        both = mind.route(["source_lookup", "basis"])
        self.assertEqual(both["mode"], "Research")
        self.assertTrue({"exact_text", "source_context", "counterevidence"} <= set(both["required"]))

    def test_read_only_allows_a_capped_retry(self):
        plan = mind.route(["read_only", "retry"])
        self.assertEqual(plan["blockers"], [])
        self.assertTrue({"read_only_scope", "attempt_cap"} <= set(plan["required"]))
        for extra in ("delegation", "shared_state"):
            plan = mind.route(["read_only", extra])
            self.assertEqual(plan["blockers"], [], extra)
            self.assertFalse({"recovery", "deduplication"} & set(plan["required"]), extra)
        for change in ("write", "irreversible"):
            plan = mind.route(["read_only", "retry", change])
            self.assertEqual(plan["blockers"], ["scope_conflict"])
            self.assertTrue({"recovery", "deduplication"} <= set(plan["required"]))

    def test_hard_cases_load_the_page_on_applying_rules(self):
        for name in ("high_stakes", "irreversible", "multi_source"):
            self.assertEqual(mind.route([name])["references"][:2], ["rules-40.md", "rule-application.md"])
        self.assertNotIn("rule-application.md", mind.route(["write"])["references"])

    def test_every_check_and_blocker_has_help(self):
        for pair in combinations(sorted(mind.SIGNALS), 2):
            plan = mind.route(list(pair))
            self.assertLessEqual(set(plan["required"]), mind.CHECKS.keys())
            self.assertLessEqual(set(plan["blockers"]), mind.BLOCKERS.keys())

    def test_prompt_uses_only_relevant_detail(self):
        self.assertNotIn("## Basis", mind.compose(["write"]))
        self.assertIn("## Basis", mind.compose(["basis"]))
        original = mind.compose(["original"])
        self.assertIn("## Master system prompt", original)
        self.assertNotIn("[SYSTEM PROMPT", original)
        self.assertIn("input_missing", mind.compose(["current", "missing_input"]))
        self.assertIn("directly", mind.compose(["routine"]))
        self.assertIn("read-only", mind.compose(["routine", "read_only"]))

    def test_checks_require_an_observation_and_boolean(self):
        data = mind.load_json(EXAMPLES / "retry.json")
        self.assertEqual(mind.review(data)["failed"], ["deduplication"])
        for value in (dict(OK, passed="false"), dict(OK, evidence=" "), None, [], dict(OK, extra=1)):
            with self.assertRaises(ValueError):
                mind.review({"signals": ["write"], "checks": {"scope": value}})
        with self.assertRaises(ValueError):
            mind.review({"signals": ["simple"], "checks": {"fake": True}})

    def test_missing_input_survives_complete_self_reports(self):
        signals = ["write", "read_only", "missing_input"]
        checks = {k: OK for k in mind.route(signals)["required"]}
        result = mind.review({"signals": signals, "checks": checks})
        self.assertEqual(result["status"], "blocked")
        self.assertCountEqual(result["blockers"], ["scope_conflict", "input_missing"])
        self.assertEqual(mind.review({"signals": ["write"]})["status"], "pending")
        self.assertEqual(mind.review({"signals": ["simple"]})["status"], "no_checks")

    def test_source_records_do_not_auto_confirm_claims(self):
        report = mind.load_json(EXAMPLES / "report.json")
        self.assertEqual(mind.evidence(report)["missing"], ["consistent", "defects_checked"])
        complete = {k: dict(OK) for k in mind.SOURCE_CHECKS}
        self.assertTrue(mind.evidence(complete)["requires_source_review"])
        self.assertEqual(mind.evidence(complete)["status"], "recorded")
        complete["accurate"]["passed"] = False
        self.assertEqual(mind.evidence(complete)["status"], "blocked")

    def test_evidence_must_name_a_file_command_or_link(self):
        def record(evidence):
            return mind.review({"signals": ["uncertain"], "checks": {
                "assumptions": {"passed": True, "evidence": evidence}}})["status"]
        for good in ("file:logs/a.txt", "cmd:python3 -m unittest", "url:https://example.com/a",
                     {"file": "logs/a.txt"}, {"cmd": "ls", "url": "http://localhost:8000"}):
            self.assertEqual(record(good), "recorded", good)
        for bad in (".", "yes", "tests passed", "", "file:", "file:.", "file:a/..", "file: ", "cmd:-", "cmd:n/a",
                    "url:example.com", "url:ftp://example.com", "url:https://", "url:https://[", "link:https://a.example",
                    {}, {"file": "."}, {"path": "a.txt"}, {"file": None}, ["file:a.txt"], 1, True, None):
            with self.assertRaises(ValueError, msg=bad):
                record(bad)

    def test_review_does_not_claim_that_it_opened_the_evidence(self):
        out = mind.review({"signals": ["uncertain"], "checks": {
            "assumptions": {"passed": True, "evidence": "file:no/such/file.txt"}}})
        self.assertEqual(out["status"], "recorded")
        self.assertIs(out["evidence_checked"], False)
        self.assertNotIn("verified", json.dumps(out))

    def test_review_can_compare_the_signals_with_the_request(self):
        text = "Delete the old users table in production."
        out = mind.review({"signals": ["routine"], "request": text})
        self.assertEqual(out["status"], "pending")
        self.assertEqual(out["undeclared"], ["high_stakes", "irreversible", "shared_state", "write"])
        self.assertIsNone(mind.review({"signals": ["routine"]})["undeclared"])
        self.assertIn("retry", out["unanswered"])
        self.assertIsNone(mind.review({"signals": ["routine"]})["unanswered"])
        answered = mind.review({"signals": ["routine"], "request": "Hello there", "answered_no": sorted(mind.extractor().RISK)})
        self.assertEqual(answered["unanswered"], [])
        with self.assertRaises(ValueError):
            mind.review({"signals": ["routine"], "answered_no": ["retry"]})
        out = mind.review({"signals": [], "request": "Delete it.",
                           "dropped": {"irreversible": "the table is a copy", "write": "a dry run"}})
        self.assertEqual((out["status"], out["undeclared"]), ("no_checks", []))
        self.assertEqual([x["reason"] for x in out["dropped"]], ["the table is a copy", "a dry run"])
        for bad in ({"write": ""}, {"retry": "not there"}, {"typo": "x"}):
            with self.assertRaises(ValueError):
                mind.review({"signals": [], "request": "Delete it.", "dropped": bad})
        with self.assertRaises(ValueError):
            mind.review({"signals": [], "dropped": {"write": "no request text"}})

    def test_cli_codes_and_standard_input(self):
        done = json.dumps({"signals": ["uncertain"], "checks": {"assumptions": OK}})
        failed = json.dumps({"signals": ["uncertain"], "checks": {"assumptions": dict(OK, passed=False)}})
        for content, expected, status in [
                ("{}", 0, "no_checks"), (done, 0, "recorded"),
                ('{"signals": ["write"]}', 1, "pending"), (failed, 1, "blocked"),
                ('{"signals": ["input_missing"]}', 1, "blocked"),
                ('{"signal": []}', 2, None), ("{", 2, None), ('{"signals": [], "signals": ["write"]}', 2, None),
                ("[" * 200000, 2, None)]:
            with self.subTest(content=content[:60]):
                out = run("review", "-", text=content)
                self.assertEqual(out.returncode, expected)
                self.assertNotIn("Traceback", out.stderr)
                if status:
                    self.assertEqual(json.loads(out.stdout)["status"], status)

    def test_cli_codes_of_the_other_commands(self):
        open_log = json.dumps(mind.load_json(EXAMPLES / "research.json")[:1])
        for args, text, expected in [
                (["replay", str(EXAMPLES / "research.json")], "", 0),
                (["replay", str(EXAMPLES / "research-branches.json")], "", 0),
                (["replay", "-"], open_log, 1), (["replay", "-"], "[]", 2),
                (["evidence", str(EXAMPLES / "report.json")], "", 1),
                (["evidence", "-"], json.dumps({k: OK for k in mind.SOURCE_CHECKS}), 0),
                (["review", str(EXAMPLES / "retry.json")], "", 1), (["review", "no-such-file.json"], "", 2),
                (["migrate", str(EXAMPLES / "research.json")], "", 0),
                (["route", "write"], "", 0), (["route", "wirte"], "", 2),
                (["prompt", "write", "--budget", "100"], "", 1), (["prompt", "write", "--budget", "0"], "", 2)]:
            with self.subTest(args=args):
                out = run(*args, text=text)
                self.assertEqual(out.returncode, expected, out.stderr)
                self.assertNotIn("Traceback", out.stderr)


class PromptTests(unittest.TestCase):
    # Characters. The bundled references set these, so raise one only on purpose.
    LIMITS = {"Direct": 600, "Quick": 4000, "Guided": 25000, "Workflow": 34000, "Research": 32000}
    ORIGINAL, BASIS = 44000, 36000

    def test_every_route_stays_under_its_size_limit(self):
        for size in (1, 2):
            for chosen in combinations(sorted(mind.SIGNALS), size):
                stages = mind.STAGES if "original" in chosen else (None,)
                limit = self.ORIGINAL if "original" in chosen else self.LIMITS[mind.route(list(chosen))["mode"]]
                for stage in stages:
                    length = len(mind.compose(list(chosen), stage=stage))
                    self.assertLessEqual(length, limit + self.BASIS * ("basis" in chosen), (chosen, stage))

    def test_research_loads_by_stage(self):
        built = {stage: mind.build_prompt(["original"], stage=stage) for stage in mind.STAGES}
        self.assertEqual(mind.build_prompt(["original"])["stage"], "frame")
        text = {stage: item["prompt"] for stage, item in built.items()}
        self.assertIn("### 1. Find the smallest case", text["frame"])
        self.assertIn("### 7. Design a test", text["test"])
        self.assertIn("### 8. Report the finding", text["report"])
        self.assertNotIn("### 7. Design a test", text["frame"])
        for item in built.values():
            self.assertTrue(any(x["reason"] == "stage" for x in item["left_out"]))

    def test_the_section_table_matches_the_references(self):
        folder = mind.skill_folder()
        self.assertEqual(set(mind.SECTIONS), {ref for name in mind.SIGNALS
                                              for ref in mind.route([name])["references"]})
        for name, rows in mind.SECTIONS.items():
            text = (folder / "references" / name).read_text(encoding="utf-8")
            headings = [part.splitlines()[0].lstrip("# ") for part in mind.split_sections(text)]
            matched = [next((row[0] for row in rows if heading.startswith(row[0])), heading) for heading in headings]
            self.assertEqual(matched, [row[0] for row in rows], name)
        for name, heading in mind.LENS_SECTIONS:
            self.assertIn(heading, [row[0] for row in mind.SECTIONS[name]])

    def test_a_budget_keeps_the_core_and_every_check(self):
        for signals in (["write"], ["original", "high_stakes"], ["basis"], ["read_only", "write", "input_missing"]):
            plan = mind.route(signals)
            everything = len(mind.build_prompt(signals, budget=10 ** 6)["prompt"])
            for budget in range(17000, everything, 3000):
                built = mind.build_prompt(signals, budget=budget)
                self.assertLessEqual(built["size"], budget)
                self.assertEqual(built["size"], len(built["prompt"]))
                self.assertIn("## Operating contract", built["prompt"])
                for name in plan["required"] + plan["blockers"]:
                    self.assertIn(f"- {name}: ", built["prompt"])
                listed = {(x["file"], x["section"]) for x in built["included"] + built["left_out"]}
                self.assertGreaterEqual(len(listed), len(built["included"]))
                self.assertTrue(built["left_out"])
                self.assertTrue(all(x["reason"] in ("budget", "stage", "host", "lens") for x in built["left_out"]))

    def test_a_section_is_left_out_only_when_it_does_not_fit(self):
        built = mind.build_prompt(["write"], budget=19000)
        out = [x for x in built["left_out"] if x["reason"] == "budget"]
        self.assertTrue(out)
        self.assertIn("Not loaded here:", built["prompt"])
        room = built["budget"] - built["size"]
        # 150 covers the file line and a longer list of names.
        self.assertTrue(all(x["characters"] > room - 150 for x in out), (room, out))

    def test_a_budget_below_the_minimum_is_refused(self):
        with self.assertRaisesRegex(mind.BudgetTooSmall, "Nothing was cut"):
            mind.build_prompt(["write"], budget=3000)
        out = run("prompt", "write", "--budget", "3000")
        self.assertEqual((out.returncode, out.stdout), (1, ""))
        self.assertIn("blocked: the smallest safe prompt for this route needs", out.stderr)

    def test_quick_uses_the_mini_core(self):
        text = mind.compose(["simple"], budget=4000)
        self.assertIn("Quick: low risk.", text)
        self.assertNotIn("## Operating contract", text)
        self.assertIn("- locator: ", mind.compose(["source_lookup"], budget=4000))

    def test_a_budget_can_count_tokens(self):
        built = mind.build_prompt(["write"], budget=5500, measure=mind.estimate_tokens)
        self.assertEqual(built["size"], math.ceil(len(built["prompt"]) / mind.CHARS_PER_TOKEN))
        self.assertLessEqual(built["size"], 5500)
        self.assertEqual(json.loads(run("prompt", "write", "--budget", "5500", "--tokens", "--json").stdout), built)

    def test_a_budget_can_use_a_count_command(self):
        words = f'"{sys.executable}" -c "import sys; print(len(sys.stdin.read().split()))"'
        out = run("prompt", "write", "--budget", "3000", "--count-cmd", words, "--json")
        built = json.loads(out.stdout)
        self.assertEqual(built["size"], len(built["prompt"].split()))
        self.assertLessEqual(built["size"], 3000)
        for bad in (f'"{sys.executable}" -c "print(1.5)"', f'"{sys.executable}" -c "raise SystemExit(3)"',
                    "no-such-tokenizer", ""):
            out = run("prompt", "write", "--budget", "3000", "--count-cmd", bad)
            self.assertEqual(out.returncode, 2, bad)
            self.assertNotIn("Traceback", out.stderr)

    def test_an_emergency_is_never_told_to_wait(self):
        """R23 says to wait. A signal that was missed must not leave that rule standing alone."""
        for signals in ([], ["write"], ["original"], ["high_stakes"], ["irreversible"], ["multi_source"]):
            for budget in (None, 60000):
                with self.subTest(signals=signals, budget=budget):
                    prompt = mind.build_prompt(signals, budget=budget)["prompt"]
                    self.assertRegex(prompt, r"call the emergency service")

    def test_the_lens_can_be_turned_off(self):
        on = mind.compose(["original"], stage="explore")
        self.assertIn("Quranic lens: on. Use it once at the root question", on)
        self.assertIn("### 6. When you get stuck", on)
        self.assertIn("## The Quranic lens\n\nThe lens is on by default in an open investigation", on)
        for stage in mind.STAGES:
            built = mind.build_prompt(["original", "delegation"], stage=stage, lens="none")
            self.assertIn("Quranic lens: off", built["prompt"])
            self.assertNotIn("on by default", built["prompt"])
            self.assertNotIn("### 6. ", built["prompt"])
            self.assertNotIn("Consult deep tafsir", built["prompt"])
            self.assertNotIn("quran.com/", built["prompt"])
        self.assertIn("Quranic lens: off", mind.compose(["current"], lens="none"))
        self.assertIn("## Basis", mind.compose(["basis"], lens="none"))
        with self.assertRaises(ValueError):
            mind.compose(["original"], lens="child")

    def test_the_command_says_what_it_left_out(self):
        out = run("prompt", "original", "--stage", "explore", "--lens", "none")
        self.assertEqual(out.returncode, 0)
        self.assertIn("left out (belongs to another --stage): ", out.stderr)
        self.assertIn("left out (lens is none): research.md: The Quranic lens", out.stderr)
        self.assertNotIn("left out", out.stdout)

    def test_it_runs_outside_the_checkout(self):
        skill = ROOT / "skills" / "generic-deep-thinking"
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copy(SCRIPT, tmp / "mind.py")
            alone = run("prompt", "write", script=tmp / "mind.py", cwd=tmp)
            self.assertEqual(alone.returncode, 2)
            self.assertIn("missing file: SKILL.md of generic-deep-thinking", alone.stderr)
            self.assertNotIn("Traceback", alone.stderr)
            self.assertEqual(run("route", "write", script=tmp / "mind.py", cwd=tmp).returncode, 0)
            self.assertEqual(run("prompt", "routine", script=tmp / "mind.py", cwd=tmp).returncode, 0)
            self.assertIn("missing file: signals.py",
                          run("signals", text="Delete it.", script=tmp / "mind.py", cwd=tmp).stderr)
            expected = run("prompt", "write").stdout
            for root in (ROOT, skill):
                out = run("prompt", "write", "--root", str(root), script=tmp / "mind.py", cwd=tmp)
                self.assertEqual(out.stdout, expected)
            shutil.copytree(skill, tmp / "generic-deep-thinking")
            self.assertEqual(run("prompt", "write", script=tmp / "mind.py", cwd=tmp).stdout, expected)
            (tmp / "generic-deep-thinking/references/workflows.md").unlink()
            broken = run("prompt", "write", script=tmp / "mind.py", cwd=tmp)
            self.assertEqual(broken.returncode, 2)
            self.assertIn("workflows.md", broken.stderr)


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.log = mind.load_json(EXAMPLES / "research.json")

    def test_successful_child_still_needs_parent_test(self):
        result = mind.replay(self.log[:-1])
        self.assertEqual(result["status"], "retest_required")
        self.assertEqual(result["open"][0]["test"], self.log[0]["test"])
        self.assertEqual(mind.replay(self.log)["status"], "reported_refuted")

    def test_no_skipping_or_copying_child(self):
        for ending in (self.log[:2] + self.log[-1:], self.log[:3] + [dict(self.log[-1], uses=[])],
                       self.log[:3] + [dict(self.log[-1], evidence=self.log[2]["evidence"])]):
            with self.assertRaises(ValueError):
                mind.replay(ending)

    def test_nested_return_siblings_and_refuted_child(self):
        nested = [
            dict(self.log[1], id="nested", parent="passive", question="A third question"),
            dict(self.log[2], id="nested", verdict="refuted", evidence="Control differs"),
        ]
        sibling = [dict(self.log[1], id="other", question="Other observation"),
                   dict(self.log[2], id="other", evidence="Control matched")]
        log = self.log[:2] + nested + [dict(self.log[2], uses=["nested"])] + sibling
        self.assertEqual(mind.replay(log)["open"][0]["children"], ["passive", "other"])
        self.assertEqual(mind.replay(log + [dict(self.log[3], uses=["passive", "other"])]
                                     )["status"], "reported_refuted")

    def test_stalled_investigation_and_invalid_transitions(self):
        pause = {"event": "pause", "id": "passive", "reopen_when": "annotation available"}
        self.assertEqual(mind.replay(self.log[:2] + [pause])["status"], "unresolved")
        cycle = dict(self.log[0], id="new", parent="helper", test=self.log[0]["test"].upper())
        for invalid in ([], self.log + self.log, self.log[:1] + [cycle], self.log[:2] + [pause] + self.log[2:],
                        self.log[:1] + [dict(self.log[1], parent="missing")], self.log[1:],
                        self.log[:2] + [dict(pause, reopen_when="")]):
            with self.assertRaises(ValueError):
                mind.replay(invalid)

    def test_old_logs_still_replay_and_convert(self):
        new = mind.migrate(self.log)
        self.assertEqual(new["schema"], mind.REPLAY_SCHEMA)
        self.assertEqual(mind.replay(new), dict(mind.replay(self.log), warnings=[]))
        self.assertEqual(new["events"][-1]["uses"], ["passive/observation"])
        with self.assertRaisesRegex(ValueError, "version 1 log"):
            mind.replay(self.log + [{"event": "resume", "id": "helper"}])

    def test_an_old_log_gets_a_warning_for_a_newer_rule(self):
        old = self.log[:2] + [dict(self.log[2], verdict="refuted"), dict(self.log[3], verdict="supported")]
        out = mind.replay(old)
        self.assertEqual(out["status"], "reported_supported")
        self.assertIn("reconciliation", out["warnings"][0])
        with self.assertRaisesRegex(ValueError, "reconciliation"):
            mind.replay(mind.migrate(old))


def opened(name, parent=None, **extra):
    row = {"event": "open", "id": name, "question": f"Question {name}?", "test": f"Test {name}", **extra}
    return row if parent is None else {**row, "parent": parent}


def closed(name, observation, verdict="supported", **extra):
    return {"event": "result", "id": name, "observation": observation, "verdict": verdict,
            "evidence": f"Seen in {observation}", **extra}


def paused(name, **extra):
    return {"event": "pause", "id": name, "reopen_when": "new data", **extra}


def resumed(name, attempt=2, **extra):
    return {"event": "resume", "id": name, "attempt": attempt, "resume_basis": f"Data set {attempt} arrived", **extra}


class BranchTests(unittest.TestCase):
    def play(self, *events, **limits):
        return mind.replay({"schema": mind.REPLAY_SCHEMA, "events": list(events),
                            **({"limits": limits} if limits else {})})

    def refuse(self, words, *events, **limits):
        with self.assertRaisesRegex(ValueError, words):
            self.play(*events, **limits)

    def test_another_branch_moves_while_one_is_paused(self):
        log = [opened("root"), opened("a", "root"), paused("a"), opened("b", "root")]
        out = self.play(*log)
        self.assertEqual((out["status"], out["paused"][0]["id"]), ("open", "a"))
        out = self.play(*log, closed("b", "b1"))
        self.assertEqual((out["status"], out["open"][0]["children"]), ("retest_required", ["b"]))
        self.refuse("a is paused", *log, closed("a", "a1"))
        self.refuse("a is paused", *log, opened("c", "a"))
        out = self.play(*log, closed("b", "b1"), resumed("a"), closed("a", "a1"),
                        closed("root", "r1", uses=["a1", "b1"]))
        self.assertEqual(out["status"], "reported_supported")
        self.assertEqual({r["id"]: r["attempt"] for r in out["results"]}, {"a": 2, "b": 1, "root": 1})
        self.assertEqual(out["evidence_class"], "reported")

    def test_a_retry_is_numbered_and_needs_new_evidence(self):
        log = [opened("root"), paused("root")]
        self.assertEqual(self.play(*log)["status"], "unresolved")
        self.assertEqual(self.play(*log, resumed("root"))["open"][0]["attempt"], 2)
        for words, event in [("next attempt of root is number 2", resumed("root", 3)),
                             ("next attempt", resumed("root", True)), ("next attempt", resumed("root", "2")),
                             ("new evidence", resumed("root", resume_basis="New   DATA!")),
                             ("resume_basis", resumed("root", resume_basis=" ")),
                             ("no observation to supersede", resumed("root", supersedes="r0")),
                             ("unexpected fields", resumed("root", why="x"))]:
            self.refuse(words, *log, event)
        again = [*log, resumed("root"), paused("root", reopen_when="more data")]
        self.refuse("new evidence", *again, resumed("root", 3, resume_basis="data set 2 arrived."))
        self.refuse("max_attempts 2", *again, resumed("root", 3), max_attempts=2)
        self.assertEqual(self.play(*again, resumed("root", 3))["status"], "open")
        self.refuse("max_attempts 3", *again, resumed("root", 3), paused("root", reopen_when="yet more"),
                    resumed("root", 4))

    def test_a_new_observation_supersedes_the_old_one(self):
        log = [opened("root"), closed("root", "r1")]
        self.refuse("root is answered", *log, closed("root", "r2"))
        self.refuse("supersedes must name the latest observation of root: r1", *log, resumed("root"))
        self.refuse("supersedes", *log, resumed("root", supersedes="r9"))
        log.append(resumed("root", supersedes="r1"))
        self.refuse("already used", *log, closed("root", "r1", evidence="Something else"))
        self.refuse("already used", *log, closed("root", "root"))
        self.refuse("repeats the earlier observation", *log, closed("root", "r2", evidence="SEEN in r1."))
        out = self.play(*log, closed("root", "r2", "refuted"))
        self.assertEqual(out["status"], "reported_refuted")
        self.assertEqual([(r["observation"], r["status"], r["superseded_by"]) for r in out["results"]],
                         [("r1", "reported_supported", "r2"), ("r2", "reported_refuted", None)])

    def test_the_parent_records_its_own_observation(self):
        log = [opened("root"), opened("a", "root"), closed("a", "a1")]
        self.refuse("already used", *log, closed("root", "a1", uses=["a1"], evidence="Own words"))
        self.refuse("observation must be nonempty", *log, dict(closed("root", None), uses=["a1"]))
        self.refuse("every returned child observation", *log, closed("root", "r1"))
        self.refuse("every returned child observation", *log, closed("root", "r1", uses=["a"]))
        for copied in ("Seen in a1", "seen in A1.", "  SEEN,  in a1!", "Seen\u00a0in\u2014a1"):
            self.refuse("separately from the child", *log, closed("root", "r1", uses=["a1"], evidence=copied))

    def test_a_copied_question_is_found_after_a_cosmetic_edit(self):
        first = opened("root", question="Does it fail?", test="Run it twice.")
        for question, test in [("does it FAIL", "run it twice"), ("Does it  fail ?", "`Run` it, twice!")]:
            self.refuse("same question and test as root", first, opened("a", "root", question=question, test=test))
        for test in ("Run it at -5.", "Run it at 5.", "Run it at 0.5."):
            others = [opened(x, "root", question="Does it fail?", test=t) for x, t in
                      [("a", "Run it at 5"), ("b", "Run it at -5"), ("c", "Run it at 0.5")] if t != test.rstrip(".")]
            self.assertEqual(len(self.play(first, *[y for x in others for y in (x, paused(x["id"]))])["paused"]), 2)

    def test_support_with_a_refuted_child_needs_a_reason(self):
        log = [opened("root"), opened("a", "root"), closed("a", "a1", "refuted")]
        self.refuse("add a reconciliation", *log, closed("root", "r1", uses=["a1"]))
        self.refuse("reconciliation", *log, closed("root", "r1", uses=["a1"], reconciliation=" . "))
        out = self.play(*log, closed("root", "r1", uses=["a1"], reconciliation="The root test does not need a."))
        self.assertEqual(out["results"][-1]["reconciliation"], "The root test does not need a.")
        self.assertEqual(self.play(*log, closed("root", "r1", "refuted", uses=["a1"]))["status"], "reported_refuted")

    def test_limits_have_defaults_and_can_be_set(self):
        chain = [opened("q0")] + [opened(f"q{i}", f"q{i - 1}") for i in range(1, 6)]
        self.assertEqual(mind.REPLAY_LIMITS, {"max_depth": 3, "max_questions": 8, "max_attempts": 3})
        self.assertEqual(self.play(*chain[:4])["open"][-1]["depth"], 3)
        self.refuse("over max_depth 3", *chain[:5])
        self.assertEqual(len(self.play(*chain, max_depth=5)["open"]), 6)
        wide = [opened("root")] + [e for i in range(9) for e in (opened(f"a{i}", "root"), paused(f"a{i}"))]
        self.assertEqual(len(self.play(*wide[:-2])["paused"]), 8)
        self.refuse("over max_questions 8", *wide)
        for bad in ({"max_depth": 0}, {"max_depth": True}, {"max_depth": "3"}, {"max_depth": 10 ** 9}, {"depth": 2}):
            with self.assertRaises(ValueError):
                self.play(opened("root"), **bad)

    def test_reports_stay_apart_from_verified_results(self):
        self.refuse("verdict must be supported or refuted", opened("root"), closed("root", "r1", "verified_supported"))
        self.refuse("unexpected fields", opened("root"), closed("root", "r1", verified=True))
        example = mind.replay(mind.load_json(EXAMPLES / "research-branches.json"))
        self.assertTrue(all(r["status"].startswith("reported_") for r in example["results"]))
        self.assertNotIn("verified", json.dumps(example))

    def test_source_and_date_have_a_checked_form(self):
        out = self.play(opened("root"), closed("root", "r1", source="url:https://example.com/a", as_of="2026-01-31"))
        self.assertEqual(out["results"][0]["as_of"], "2026-01-31")
        for bad in ({"source": "."}, {"as_of": "31/01/2026"}, {"as_of": "2026-02-30"}, {"as_of": 20260131}):
            with self.assertRaises(ValueError):
                self.play(opened("root"), closed("root", "r1", **bad))

    def test_the_branch_example_states_true_arithmetic(self):
        def divisor(n):
            value = n * n + n + 41
            return next((d for d in range(2, math.isqrt(value) + 1) if value % d == 0), None)
        self.assertEqual([n for n in range(41) if divisor(n)], [40])
        self.assertEqual([n * n + n + 41 for n in (*range(10), 10, 20, 30, 39)],
                         [41, 43, 47, 53, 61, 71, 83, 97, 113, 131, 151, 461, 971, 1601])
        self.assertEqual(mind.replay(mind.load_json(EXAMPLES / "research-branches.json"))["status"],
                         "reported_refuted")


class DocsTests(unittest.TestCase):
    def test_every_signal_option_and_field_is_documented(self):
        text = (ROOT / "docs" / "offline-tools.md").read_text(encoding="utf-8")
        example = mind.load_json(EXAMPLES / "research-branches.json")
        shown = mind.replay({**example, "events": example["events"][:4]})
        names = {*mind.SIGNALS, *mind.BLOCKERS, *mind.FINISHED, *mind.STAGES, *mind.REPLAY_LIMITS,
                 mind.REPLAY_SCHEMA, "schema", "events", *(k for e in example["events"] for k in e if k != "event"),
                 *(e["event"] for e in example["events"]), *mind.replay(example), *shown["open"][0], *shown["paused"][0],
                 *mind.replay(example)["results"][0], "reconciliation", "source", "as_of", "attempt_cap",
                 "pending", "blocked", "incomplete", "open", "unresolved", "retest_required", "undeclared",
                 "dropped", "evidence_checked", "--json", "found", "ignored", "added", "confidence"}
        for name in sorted(names):
            self.assertRegex(text, rf"`[^`\n]*(?<![\w-]){name}(?!\w)[^`\n]*`", name)
        for option in ("--budget", "--tokens", "--count-cmd", "--stage", "--lens", "--root", "--add", "--drop"):
            self.assertIn(option, text)
        self.assertIn("not a security boundary", text)


class FuzzTests(unittest.TestCase):
    """Broken input may raise ValueError and nothing else. The seed is fixed, so a failure repeats."""
    JUNK = [None, True, False, 0, -1, 2, 10 ** 30, 1.5, float("nan"), "", " ", ".", "root", "a", "a1", "\x00", "\ud800",
            "\u0661", "file:.", "file:x", "url:http://[", [], [[]], {}, {"file": "a"}, ["a1"], ["a1", "a1"], [None],
            "supported", "refuted", "open", "pause", "resume", "result", "write", "input_missing"]

    def damage(self, rng, value):
        """Change one random place inside a value."""
        if isinstance(value, dict) and value and rng.random() < 0.85:
            key = rng.choice(list(value))
            out = dict(value)
            action = rng.random()
            if action < 0.15:
                del out[key]
            elif action < 0.25:
                out[rng.choice(["x", "id", "uses", "supersedes", "parent", "note"])] = rng.choice(self.JUNK)
            else:
                out[key] = self.damage(rng, value[key])
            return out
        if isinstance(value, list) and value and rng.random() < 0.85:
            out, i = list(value), rng.randrange(len(value))
            action = rng.random()
            if action < 0.15:
                del out[i]
            elif action < 0.3:
                out.insert(rng.randrange(len(out) + 1), out[i])
            elif action < 0.4:
                rng.shuffle(out)
            else:
                out[i] = self.damage(rng, out[i])
            return out
        return rng.choice(self.JUNK)

    def attack(self, function, seeds, rounds, seed):
        rng, passed = random.Random(seed), 0
        for _ in range(rounds):
            value = rng.choice(seeds)
            for _ in range(rng.randint(1, 3)):
                value = self.damage(rng, value)
            try:
                out = function(value)
            except ValueError:
                continue
            except Exception as exc:
                self.fail(f"{type(exc).__name__}: {exc} for {value!r}")
            json.dumps(out, ensure_ascii=False).encode("utf-8")
            passed += 1
        self.assertGreater(passed, 0)

    def test_replay_and_migrate(self):
        old = mind.load_json(EXAMPLES / "research.json")
        new = mind.load_json(EXAMPLES / "research-branches.json")
        self.attack(mind.replay, [old, new, mind.migrate(old)], 4000, 1)
        self.attack(mind.migrate, [old], 1000, 2)

    def test_review_evidence_and_route(self):
        self.attack(mind.review, [mind.load_json(EXAMPLES / "retry.json"),
                                  {"signals": ["write"], "request": "Delete it.",
                                   "dropped": {"irreversible": "a copy"}}], 3000, 3)
        self.attack(mind.evidence, [mind.load_json(EXAMPLES / "report.json")], 1000, 4)
        self.attack(mind.route, [["write", "read_only"], ["original"]], 1000, 5)


if __name__ == "__main__":
    unittest.main()
