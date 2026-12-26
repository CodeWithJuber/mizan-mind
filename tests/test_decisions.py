import json
import subprocess
import sys
import unittest
from itertools import combinations
from pathlib import Path

from scripts import evaluate, mind

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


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
        plan = mind.route(["routine", "current", "shared_state", "retry", "read_only"])
        self.assertEqual(plan["mode"], "Workflow")
        self.assertIn("scope_conflict", plan["blockers"])
        self.assertTrue({"sources", "as_of_date", "deduplication", "authority"} <= set(plan["required"]))
        self.assertTrue({"research.md", "workflows.md"} <= set(plan["references"]))

    def test_prompt_uses_only_relevant_detail(self):
        self.assertNotIn("## Basis", mind.compose(["write"]))
        self.assertIn("## Basis", mind.compose(["basis"]))
        self.assertIn("[SYSTEM PROMPT START]", mind.compose(["original"]))
        self.assertIn("missing_input", mind.compose(["current", "missing_input"]))
        self.assertIn("directly", mind.compose(["routine"]))
        self.assertIn("read-only", mind.compose(["routine", "read_only"]))

    def test_checks_require_an_observation_and_boolean(self):
        data = mind.load_json(EXAMPLES / "retry.json")
        self.assertEqual(mind.review(data)["failed"], ["deduplication"])
        for value in ({"passed": "false", "evidence": "trace"}, {"passed": True, "evidence": " "},
                      None, [], {"passed": True, "evidence": "trace", "extra": 1}):
            with self.assertRaises(ValueError):
                mind.review({"signals": ["write"], "checks": {"scope": value}})
        with self.assertRaises(ValueError):
            mind.review({"signals": ["simple"], "checks": {"fake": True}})

    def test_missing_input_survives_complete_self_reports(self):
        signals = ["write", "read_only", "missing_input"]
        checks = {k: {"passed": True, "evidence": "test record"} for k in mind.route(signals)["required"]}
        result = mind.review({"signals": signals, "checks": checks})
        self.assertEqual(result["status"], "blocked")
        self.assertCountEqual(result["blockers"], ["scope_conflict", "missing_input"])
        self.assertEqual(mind.review({"signals": ["write"]})["status"], "pending")
        self.assertEqual(mind.review({"signals": ["simple"]})["status"], "no_checks")

    def test_source_records_do_not_auto_confirm_claims(self):
        report = mind.load_json(EXAMPLES / "report.json")
        self.assertEqual(mind.evidence(report)["missing"], ["consistent", "defects_checked"])
        complete = {k: {"passed": True, "evidence": "observation"} for k in mind.SOURCE_CHECKS}
        self.assertTrue(mind.evidence(complete)["requires_source_review"])
        self.assertEqual(mind.evidence(complete)["status"], "recorded")
        complete["accurate"]["passed"] = False
        self.assertEqual(mind.evidence(complete)["status"], "blocked")

    def test_cli_codes_and_standard_input(self):
        for content, expected in [("{}", 1), ('{"signal": []}', 2), ("{", 2),
                                  ('{"signals":["uncertain"],"checks":{"assumptions":'
                                   '{"passed":true,"evidence":"observed A and B"}}}', 0)]:
            run = subprocess.run([sys.executable, str(ROOT / "scripts/mind.py"), "review", "-"],
                                 input=content, text=True, capture_output=True)
            self.assertEqual(run.returncode, expected)
            self.assertNotIn("Traceback", run.stderr)
            if expected != 2:
                self.assertIn("status", json.loads(run.stdout))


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
