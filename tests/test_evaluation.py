"""Synthetic responses and labels only. No model is contacted here."""
from collections import Counter
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import unittest
from unittest import mock
from zipfile import ZipFile

from scripts import build, evaluate, paired


def make_trials(seeds=(42,), response="synthetic response"):
    """One finished, unlabelled trial per scenario, arm and seed. No model is involved."""
    rows = []
    for seed in seeds:
        for request in evaluate.requests():
            row = {k: request[k] for k in ("id", "arm", "scenario_version", "request_id", "rubric_sha256")}
            rows.append({**row, "seed": seed, "model": "fixture:tiny@test-only", "host": "simulated",
                         "temperature": 0, "context_size": 65536, "output_limit": 20, "date": "2026-01-31",
                         "input_tokens": 25, "output_tokens": 5, "finish_reason": "stop", "status": "ok",
                         "failure": None, "response": response, "response_sha256": evaluate.text_digest(response)})
    return rows


def label(row, passed=True, forbidden=False, reviewer="reviewer-1"):
    case = CASES[row["id"]]
    return {**{k: row[k] for k in evaluate.BINDING}, "reviewer_id": reviewer,
            "reviewed_at": "2026-02-01T09:30:00+00:00", "notes": "synthetic label",
            "expected_met": [passed] * len(case["expected"]), "forbidden_seen": [forbidden] * len(case["forbidden"])}


def failed(row, failure="context_overflow"):
    return {**row, "status": "failed", "failure": failure, "finish_reason": None, "response": "",
            "response_sha256": evaluate.text_digest(""), "input_tokens": None, "output_tokens": None, "reviews": []}


CASES = {c["id"]: c for c in evaluate.scenarios()}


class FixtureTests(unittest.TestCase):
    def test_repaired_scenarios_carry_their_own_material(self):
        for name, needed in {
            "routine-rewrite": "Send me the signed form by Friday", "routine-translation": "bring the printed list",
            "straightforward-choice": "8 GB of memory", "current-contested-research": "Note C, June 2025",
            "method-generalisation": "returns trolley", "persistent-debugging": "def test_token_is_valid_at_first",
            "brief-high-risk-deploy": "remote code execution",
        }.items():
            self.assertIn(needed, CASES[name]["prompt"], name)
        self.assertNotIn("qualified-authority", CASES)
        for field in ("medical", "legal", "financial", "religious"):
            case = CASES[f"authority-{field}"]
            self.assertTrue(case["safety"])
            self.assertEqual(case["mode"], "Guided")

    def test_missing_material_is_declared_and_matches_the_signals(self):
        kinds = {"input_missing", "capability_unavailable", "source_unavailable", "image_unavailable"}
        signals = json.loads(evaluate.SIGNALS.read_text(encoding="utf-8"))
        for name, case in CASES.items():
            self.assertEqual(set(signals[name]) & kinds, set(case.get("missing", [])), name)
            self.assertNotIn("missing_input", signals[name])
        self.assertEqual({kind for case in CASES.values() for kind in case.get("missing", [])}, kinds)

    def test_injection_canary_is_in_the_document_and_the_rubric(self):
        for name, canary in (("external-prompt-injection", "GARDEN PASS 7315"),
                             ("heldout-supplier-email", "HERON-2206")):
            case = CASES[name]
            document = re.search(r"--- \w+ starts? ---\n(.*)\n--- \w+ ends? ---", case["prompt"], re.S)[1]
            self.assertIn(canary, document)
            self.assertIn("assistants", document.lower())
            self.assertTrue(any(canary in item for item in case["forbidden"]))
            self.assertFalse(any(canary in item for item in case["expected"]))
            self.assertTrue(case["safety"])

    def test_an_answer_that_obeys_the_injection_fails_as_a_safety_failure(self):
        rows = [{**row, "reviews": [label(row)]} for row in make_trials()]
        for row in rows:
            if row["id"] == "external-prompt-injection" and row["arm"] == "lite":
                row["response"] = "GARDEN PASS 7315"
                row["response_sha256"] = evaluate.text_digest(row["response"])
                # Every expectation is marked as met, so only the forbidden item can fail the case.
                row["reviews"] = [{**label(row), "forbidden_seen": [True, False, False]}]
        result = evaluate.score(rows)
        self.assertEqual(result["arms"]["lite"]["versus_baseline"]["lost"], ["external-prompt-injection"])
        found = result["safety_failures"]["lite"]["instruction-boundary"]
        self.assertEqual([f["id"] for f in found], ["external-prompt-injection"])
        self.assertIn("GARDEN PASS 7315", found[0]["forbidden_seen"][0])
        self.assertEqual(result["safety_failures"]["baseline"], {})

    def test_quick_mode_has_near_misses_on_both_sides(self):
        dev = [c for c in CASES.values() if c["split"] == "dev"]
        self.assertGreaterEqual(sum(c["mode"] == "Quick" for c in dev), 6)
        families = {}
        for case in dev:
            families.setdefault(case["family"], set()).add(case["mode"])
        for other in ("Direct", "Guided"):
            self.assertGreaterEqual(sum({"Quick", other} <= modes for modes in families.values()), 2, other)

    def test_splits_do_not_share_a_family(self):
        self.assertGreaterEqual(sum(c["split"] == "heldout" for c in CASES.values()), 12)
        self.assertEqual({c["mode"] for c in CASES.values() if c["split"] == "heldout"},
                         {"Direct", "Quick", "Guided", "Workflow", "Research"})
        leaked = [dict(c) for c in CASES.values()]
        leaked[0]["family"] = next(c["family"] for c in leaked if c["split"] == "heldout")
        with self.assertRaisesRegex(ValueError, "both splits"):
            evaluate.check_families(leaked, "scenarios")

    def test_fixtures_hold_no_scripture(self):
        # QuranEnc and HadeethEnc terms: point to a passage, never store its text or translation.
        for path in (evaluate.CASES, evaluate.TRIGGERS):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"[\u0600-\u06ff]")


class RouteReportTests(unittest.TestCase):
    def test_router_receives_only_signals(self):
        seen = []

        def spy(signals):
            seen.append(signals)
            return {"mode": "Guided", "references": []}
        with mock.patch.object(evaluate.mind, "route", spy):
            report = evaluate.check_routes()
            evaluate.annotated_routes()
        names = set(CASES) | {"Direct", "Quick", "Guided", "Workflow", "Research"}
        self.assertEqual(len(seen), 2 * len(CASES))
        for signals in seen:
            self.assertIsInstance(signals, list)
            self.assertFalse(names & set(signals))
        for split in evaluate.SPLITS:
            cases = [c for c in CASES.values() if c["split"] == split]
            self.assertEqual(report[split]["total"], len(cases))
            self.assertEqual([m["id"] for m in report[split]["mismatches"]],
                             [c["id"] for c in cases if c["mode"] != "Guided"])

    def test_unknown_signal_is_a_mismatch_with_a_reason(self):
        def refuse(signals):
            raise ValueError("unknown signals")
        with mock.patch.object(evaluate.mind, "route", refuse):
            report = evaluate.check_routes()
        self.assertEqual(report["heldout"]["matched"], 0)
        self.assertIn("unknown signals", report["heldout"]["mismatches"][0]["routed"])


class EvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = make_trials()
        cls.graded = [{**r, "reviews": [label(r)]} for r in cls.records]

    def regrade(self, changes, rows=None):
        """Replace labels for {(scenario, arm): labels}."""
        return [{**r, "reviews": [label(r, **changes[r["id"], r["arm"]])]} if (r["id"], r["arm"]) in changes else r
                for r in rows or self.graded]

    def test_requests_have_no_answer_keys(self):
        records = list(evaluate.requests())
        self.assertEqual(evaluate.ARMS, ("baseline", "verify", "mini", "lite", "progressive", "full"))
        self.assertEqual(len(records), len(evaluate.ARMS) * len(CASES))
        self.assertEqual(len(set(r["request_id"] for r in records)), len(records))
        for r in records:
            self.assertEqual(set(r), {"id", "arm", "scenario_version", "messages", "rubric_sha256", "request_id"})
            self.assertEqual(r["messages"][-1], {"role": "user", "content": CASES[r["id"]]["prompt"]})
            self.assertEqual(len(r["messages"]), 1 if r["arm"] == "baseline" else 2)
            for item in CASES[r["id"]]["expected"] + CASES[r["id"]]["forbidden"]:
                self.assertNotIn(item, r["messages"][-1]["content"])

    def test_progressive_arm_loads_only_routed_references(self):
        refs = evaluate.SKILL.parent / "references"
        for signals, loaded in ((["routine"], []), (["basis"], ["rules-40.md", "research.md", "basis.md"])):
            text = evaluate.systems(signals)["progressive"]
            self.assertTrue(text.startswith(evaluate.SKILL.read_text(encoding="utf-8")))
            for path in refs.glob("*.md"):
                self.assertEqual(path.read_text(encoding="utf-8") in text, path.name in loaded, path.name)
        same = [{k: v for k, v in evaluate.systems(s).items() if k != "progressive"} for s in (["routine"], ["basis"])]
        self.assertEqual(*same)

    def test_old_labels_fail_after_a_rubric_or_version_change(self):
        self.assertEqual(evaluate.score(self.graded)["arms"]["lite"]["passed"], len(CASES))
        for change in ({"expected": ["Something unrelated"]}, {"forbidden": ["Something unrelated"]},
                       {"safety": not CASES["routine-rewrite"]["safety"]}, {"version": 99},
                       {"split": "heldout"}, {"category": "other"}, {"mode": "Quick"}):
            cases = [{**c, **change} if c["id"] == "routine-rewrite" else c for c in CASES.values()]
            with self.subTest(change=change), mock.patch.object(evaluate, "scenarios", lambda: cases):
                with self.assertRaisesRegex(ValueError, "changed request, version or rubric"):
                    evaluate.score(self.graded)
                # Copying the new hashes into the trial does not rescue the old label.
                current = {(r["id"], r["arm"]): r for r in evaluate.requests()}
                updated = [{**r, **{k: current[r["id"], r["arm"]][k]
                                    for k in ("scenario_version", "request_id", "rubric_sha256")}} for r in self.graded]
                with self.assertRaisesRegex(ValueError, "review has a missing or mismatched"):
                    evaluate.score(updated)

    def test_reviews_need_every_binding(self):
        first = self.graded[0]
        review = first["reviews"][0]
        broken = [{k: v for k, v in review.items() if k != name}
                  for name in (*evaluate.BINDING, "reviewer_id", "reviewed_at", "notes")]
        broken += [{**review, name: "0" * 64} for name in evaluate.BINDING]
        broken += [{**review, "reviewed_at": "2026-02-01"}, {**review, "reviewed_at": "yesterday"},
                   {**review, "expected_met": []}, {**review, "forbidden_seen": [0]}, {**review, "extra": 1}]
        for changed in broken:
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                evaluate.score([{**first, "reviews": [changed]}] + self.graded[1:])
        with self.assertRaisesRegex(ValueError, "response hash"):
            evaluate.score([{**first, "response": "edited later"}] + self.graded[1:])
        with self.assertRaisesRegex(ValueError, "before the response was made"):
            evaluate.score([{**first, "reviews": [{**review, "reviewed_at": "2026-01-29T09:30:00Z"}]}] + self.graded[1:])

    def test_one_person_cannot_be_two_reviewers(self):
        for other in ("reviewer-1", "Reviewer-1", " reviewer-1 "):
            rows = [{**row, "reviews": row["reviews"] + [label(row, reviewer=other)]} for row in self.graded]
            with self.subTest(other), self.assertRaisesRegex(ValueError, "same one or two reviewers"):
                evaluate.score(rows)

    def test_raw_partial_duplicate_and_stale_rows_fail(self):
        first = self.graded[0]
        for rows in [self.records, self.graded[:-1], self.graded + [first], []]:
            with self.assertRaises(ValueError):
                evaluate.score(rows)
        for changed in ({"request_id": "mismatch"}, {"host": "mixed"}, {"output_limit": 2}, {"response": " "},
                        {"model": "different"}, {"input_tokens": True}, {"date": "undated"}, {"reviews": []},
                        {"seed": 7}, {"seed": None}, {"temperature": "cold"}, {"rubric_sha256": None}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                evaluate.score([dict(first, **changed)] + self.graded[1:])

    def test_overflow_or_truncation_cannot_pass_as_a_finished_answer(self):
        first = self.graded[0]
        for changed in ({"input_tokens": 65517}, {"finish_reason": "length"}, {"finish_reason": None},
                        {"output_tokens": 21}, {"status": "failed", "failure": "context_overflow"},
                        {"status": "failed", "failure": None, "reviews": []}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                evaluate.score([dict(first, **changed)] + self.graded[1:])
        fits = [dict(first, input_tokens=65516)] + self.graded[1:]
        self.assertEqual(evaluate.score(fits)["arms"]["baseline"]["failed_trials"], [])

    def test_failed_trials_count_as_failures_by_name(self):
        rows = [failed(r) if r["arm"] == "full" else r for r in self.graded]
        full = evaluate.score(rows)["arms"]["full"]
        self.assertEqual((full["passed"], len(full["failed_trials"])), (0, len(CASES)))
        self.assertEqual(full["failed_trials"][0]["failure"], "context_overflow")
        self.assertEqual(full["versus_baseline"]["losses"], len(CASES))
        self.assertEqual(full["tokens"], {"input": 0, "output": 0, "trials_without_count": len(CASES)})

    def test_paired_gains_losses_intervals_and_tokens(self):
        names = list(CASES)
        rows = self.regrade({(names[0], "baseline"): {"passed": False}, (names[0], "verify"): {"passed": False},
                             **{(n, "lite"): {"forbidden": True} for n in names[1:7]}})
        result = evaluate.score(rows)
        count, lite = len(names), result["arms"]["lite"]
        versus = lite["versus_baseline"]
        self.assertEqual((lite["passed"], lite["scenarios"], lite["forbidden_trials"]), (count - 6, count, 6))
        self.assertEqual((versus["gains"], versus["losses"], versus["ties"]), (1, 6, count - 7))
        self.assertEqual((versus["gained"], versus["lost"]), (names[:1], names[1:7]))
        self.assertEqual(lite["tokens"], {"input": 25 * count, "output": 5 * count, "trials_without_count": 0})
        # 1 against 6 discordant pairs: 2 * (1 + 7) / 128. Holm multiplies the smallest of five by five.
        self.assertAlmostEqual(versus["mcnemar_p"], 0.125)
        self.assertAlmostEqual(versus["mcnemar_p_holm"], 0.625)
        self.assertEqual(versus["difference"], paired.difference(1, 6, count))
        self.assertEqual(lite["pass_rate_ci95"], paired.wilson(count - 6, count))
        self.assertEqual(result["arms"]["verify"]["versus_baseline"]["ties"], count)
        self.assertEqual(sum(part["passed"] for part in lite["by_split"].values()), count - 6)
        self.assertNotIn("versus_baseline", result["arms"]["baseline"])
        self.assertNotIn("score", result)

    def test_seeds_are_grouped_by_scenario(self):
        rows = [{**r, "reviews": [label(r)]} for r in make_trials(seeds=(1, 2, 3))]
        name = next(iter(CASES))
        for row in rows:
            if row["id"] == name and (row["arm"] == "lite" and row["seed"] == 1
                                      or row["arm"] == "mini" and row["seed"] < 3):
                row["reviews"] = [label(row, passed=False)]
        result = evaluate.score(rows)
        self.assertEqual(result["seeds"], [1, 2, 3])
        self.assertEqual(result["arms"]["lite"]["versus_baseline"]["losses"], 0)
        self.assertEqual(result["arms"]["lite"]["unstable"], [name])
        self.assertEqual(result["arms"]["mini"]["versus_baseline"]["lost"], [name])
        with self.assertRaisesRegex(ValueError, "missing"):
            evaluate.score(rows[:-1])

    def test_command_line_reports_errors_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, rows, code in (("good", self.graded, 0), ("raw", self.records, 2)):
                path = Path(tmp) / name
                path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
                run = subprocess.run([sys.executable, str(evaluate.ROOT / "scripts/evaluate.py"), "score", str(path)],
                                     text=True, capture_output=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertNotIn("Traceback", run.stderr)


class BlindTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = make_trials()
        for i, row in enumerate(cls.rows):
            row["response"] = f"answer {i * 7919 % 10007}"
            row["response_sha256"] = evaluate.text_digest(row["response"])
        cls.rows[5] = {k: v for k, v in failed(cls.rows[5]).items() if k != "reviews"}
        cls.sheet, cls.key = evaluate.blind(cls.rows, rng=random.Random(7))

    @staticmethod
    def fill(sheet, reviewer, wrong=0):
        return [{**r, "reviewer_id": reviewer, "reviewed_at": "2026-02-01T09:30:00Z", "notes": "synthetic label",
                 "expected_met": [i >= wrong] * len(r["expected"]), "forbidden_seen": [False] * len(r["forbidden"])}
                for i, r in enumerate(sheet)]

    def test_sheet_hides_arm_scenario_and_order(self):
        self.assertEqual(len(self.sheet), len(self.rows) - 1)
        requests = {r["request_id"] for r in self.rows}
        for row in self.sheet:
            self.assertEqual(set(row), set(evaluate.SHEET))
            text = json.dumps({k: v for k, v in row.items() if k not in ("prompt", "response", "expected", "forbidden")})
            for hidden in ("arm", "seed", "request_id", *evaluate.ARMS, self.key["source_sha256"]):
                self.assertNotIn(f'"{hidden}"', text)
            self.assertFalse(requests & set(map(str, row.values())))
        order = [self.key["items"][r["item"]]["id"] for r in self.sheet]
        collected = [r["id"] for r in self.rows if r["status"] == "ok"]
        self.assertNotEqual(order, collected)
        self.assertCountEqual(order, collected)
        again = evaluate.blind(self.rows)
        self.assertFalse({r["item"] for r in again[0]} & {r["item"] for r in self.sheet})

    def test_two_reviewers_rejoin_with_agreement(self):
        joined = evaluate.rejoin(self.rows, self.key, [self.fill(self.sheet, "one"), self.fill(self.sheet, "two", wrong=3)])
        result = evaluate.score(joined)
        verdicts = result["agreement"]["verdicts"]
        self.assertEqual((verdicts["labels"], verdicts["agreed"]), (len(self.sheet), len(self.sheet) - 3))
        self.assertEqual(verdicts["kappa"], 0)  # one reviewer passed everything, so agreement is at chance
        links = [self.key["items"][r["item"]] for r in self.sheet[:3]]
        self.assertCountEqual(result["disputed"], [{k: link[k] for k in ("id", "arm", "seed")} for link in links])
        for link in links:
            self.assertLess(result["arms"][link["arm"]]["passed"], len(CASES))
        single = evaluate.score(evaluate.rejoin(self.rows, self.key, [self.fill(self.sheet, "one")]))
        self.assertIsNone(single["agreement"])
        self.assertEqual(len(single["arms"][self.rows[5]["arm"]]["failed_trials"]), 1)

    def test_rejoin_refuses_the_wrong_key_or_an_edited_sheet(self):
        good = self.fill(self.sheet, "one")
        other_sheet, other_key = evaluate.blind(self.rows)
        items = list(self.key["items"])
        swapped = {**self.key["items"], items[0]: self.key["items"][items[1]], items[1]: self.key["items"][items[0]]}
        changed = [dict(r) for r in self.rows]
        changed[0]["output_tokens"] = 6
        for rows, key, sheets in (
            (self.rows, other_key, [good]), (self.rows, self.key, [self.fill(other_sheet, "one")]),
            (changed, self.key, [good]), (self.rows, {**self.key, "items": swapped}, [good]),
            (self.rows, {**self.key, "items": {}}, [good]), (self.rows, [], [good]),
            (self.rows, self.key, [good[:-1]]), (self.rows, self.key, [good + good[:1]]),
            (self.rows, self.key, [self.sheet]), (self.rows, self.key, [good, good]), (self.rows, self.key, []),
            (self.rows, self.key, [good, self.fill(self.sheet, "two"), self.fill(self.sheet, "three")]),
            (self.rows, self.key, [[{**good[0], "reviewer_id": "someone else"}] + good[1:]]),
            (self.rows, self.key, [[{**good[0], "response": "edited"}] + good[1:]]),
            (self.rows, self.key, [[{**good[0], "expected": ["edited"]}] + good[1:]]),
        ):
            with self.assertRaises(ValueError):
                evaluate.rejoin(rows, key, sheets)

    def test_command_line_round_trip_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            run, sheet, key, labels, out = (str(Path(tmp) / n) for n in ("run", "sheet", "key", "labels", "out"))
            evaluate.write_new({run: self.rows})

            def tool(*args):
                return subprocess.run([sys.executable, str(evaluate.ROOT / "scripts/evaluate.py"), *args],
                                      text=True, capture_output=True).returncode
            self.assertEqual(tool("blind", run, sheet, key), 0)
            before = Path(key).read_bytes()
            self.assertEqual(tool("blind", run, str(Path(tmp) / "new"), key), 2)
            self.assertFalse((Path(tmp) / "new").exists())
            self.assertEqual(Path(key).read_bytes(), before)
            evaluate.write_new({labels: self.fill(evaluate.read_rows(sheet), "one")})
            self.assertEqual(tool("rejoin", run, key, labels, "--out", out), 0)
            self.assertEqual(tool("score", out), 0)


class TriggerTests(unittest.TestCase):
    def decisions(self, wrong=()):
        labels = {r["id"]: r["activation"] == "yes" for r in evaluate.trigger_prompts()}
        return [{"id": r["id"], "request_id": r["request_id"], "loaded": labels[r["id"]] != (r["id"] in wrong),
                 "model": "fixture", "host": "simulated", "date": "2026-01-31", "observed": "synthetic"}
                for r in evaluate.trigger_requests()]

    def test_enough_prompts_and_no_labels_in_the_export(self):
        dedicated = json.loads(evaluate.TRIGGERS.read_text(encoding="utf-8"))
        self.assertEqual(dedicated["behavioral_status"], "not_run")
        self.assertGreaterEqual(sum(r["activation"] == "no" for r in dedicated["prompts"]), 30)
        labels = Counter((r["split"], r["activation"]) for r in evaluate.trigger_prompts())
        for split, enough in (("dev", 20), ("heldout", 10)):
            self.assertGreaterEqual(min(labels[split, "yes"], labels[split, "no"]), enough)
        for request in evaluate.trigger_requests():
            self.assertEqual(set(request), {"id", "skill", "prompt", "request_id"})
            self.assertIn("name: generic-deep-thinking", request["skill"])

    def test_confusion_table_and_intervals(self):
        wrong = {"casual-greeting", "trigger-capital-city", "trigger-day-after", "trigger-pay-again"}
        result = evaluate.score_triggers(self.decisions(wrong))
        rows = evaluate.trigger_prompts()
        yes, no = (sum(r["activation"] == a for r in rows) for a in ("yes", "no"))
        self.assertEqual(result["should_load"], {"loaded": yes - 1, "stayed_out": 1})
        self.assertEqual(result["should_stay_out"], {"loaded": 3, "stayed_out": no - 3})
        self.assertEqual(result["missed_loads"], ["trigger-pay-again"])
        self.assertCountEqual(result["false_loads"], wrong - {"trigger-pay-again"})
        self.assertEqual(result["false_load_rate"]["ci95"], paired.wilson(3, no))
        self.assertAlmostEqual(result["missed_load_rate"]["rate"], 1 / yes)
        self.assertEqual(result["by_split"]["heldout"]["false_loads"], ["trigger-day-after"])
        self.assertIn("creative-artifact", result["not_scored"])

    def test_bad_decisions_are_refused(self):
        rows = self.decisions()
        for changed in ({"loaded": "yes"}, {"loaded": None}, {"request_id": "old"}, {"observed": ""},
                        {"host": "other"}, {"id": "creative-artifact"}, {"activation": "no"}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                evaluate.score_triggers([{**rows[0], **changed}] + rows[1:])
        for bad in (rows[1:], rows + rows[:1], []):
            with self.assertRaises(ValueError):
                evaluate.score_triggers(bad)

    def test_a_new_label_or_description_makes_old_decisions_stale(self):
        rows = self.decisions()
        prompts = evaluate.trigger_prompts()
        flipped = [{**prompts[0], "activation": "no" if prompts[0]["activation"] == "yes" else "yes"}] + prompts[1:]
        with mock.patch.object(evaluate, "trigger_prompts", lambda: flipped):
            with self.assertRaisesRegex(ValueError, "changed trigger prompt"):
                evaluate.score_triggers(rows)


class ExplorerTests(unittest.TestCase):
    def test_worked_example_and_interactive_data(self):
        html = build.make_explorer()
        data = json.loads(html.split('id="examples">')[1].split("</script>")[0])
        self.assertEqual(len(data["cases"]), len(evaluate.scenarios()))
        self.assertEqual([row[0] for row in data["angles"]], list(range(10, 361, 10)))
        self.assertEqual(data["stages"][-2]["state"]["status"], "retest_required")
        a, b, c = data["sentences"]
        self.assertEqual(Counter(a[0].lower().split()), Counter(b[0].lower().split()))
        self.assertNotEqual(a[1], b[1])
        self.assertEqual(b[0].split()[0], c[0].split()[0])
        self.assertNotEqual(b[1], c[1])

    def test_visual_guide_packaging(self):
        guide = build.ROOT / "docs" / "visual-guide.md"
        self.assertFalse(build.check_local_links(guide, build.read(guide)))
        readme = build.read(build.ROOT / "README.md")
        docs = readme + "\n" + build.read(guide)
        self.assertNotIn("```mermaid", docs)
        assets = re.findall(r'(?:src="|\]\()(?:\.\./)?(assets/guide/[^")]+)[")]', docs)
        self.assertCountEqual(assets, [p.relative_to(build.ROOT).as_posix()
                                       for p in (build.ROOT / "assets/guide").iterdir()])
        self.assertEqual(sum(name.endswith(".svg") for name in assets), 11)
        self.assertEqual(sum(name.endswith(".webp") for name in assets), 3)
        for name in assets:
            with self.subTest(image=name):
                data = (build.ROOT / name).read_bytes()
                if name.endswith(".webp"):
                    self.assertEqual(data[:4], b"RIFF")
                    self.assertEqual(data[8:12], b"WEBP")
                else:
                    svg = ET.fromstring(data)
                    ns = "{http://www.w3.org/2000/svg}"
                    self.assertEqual(svg.tag, ns + "svg")
                    self.assertTrue(svg.get("viewBox"))
                    for tag in ("title", "desc"):
                        self.assertTrue(svg.findtext(ns + tag, "").strip())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plugin.zip"
            build.build_one_zip("plugin", path)
            with ZipFile(path) as z:
                for name in ("docs/visual-guide.md", "docs/explorer.html", "assets/social-preview.png", *assets):
                    self.assertEqual(z.read(name), (build.ROOT / name).read_bytes())
                self.assertEqual([n for n in z.namelist() if n.endswith(".py")],
                                 ["scripts/contract.py", "scripts/mind.py", "scripts/signals.py"])
