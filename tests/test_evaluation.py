"""Synthetic transport and grading fixtures only. No model is contacted here."""
from collections import Counter
import json
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET
import unittest
from zipfile import ZipFile

from scripts import build, collect, evaluate


class EvaluationTests(unittest.TestCase):
    @staticmethod
    def fake_call(path, body=None):
        if path == "/api/tags":
            return {"models": [{"name": "fixture:tiny", "digest": "test-only"}]}
        if path == "/api/version":
            return {"version": "simulated"}
        if path != "/api/chat" or body["stream"] or "tools" in body:
            raise AssertionError("unexpected API call")
        return {"done": True, "done_reason": "stop", "message": {"content": "synthetic response"},
                "prompt_eval_count": 25, "eval_count": 5}

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.jsonl"
            collect.collect("fixture:tiny", path, 100, 20, call=cls.fake_call)
            cls.records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        cls.graded = [dict(r, reviewer="unit test", notes="synthetic label",
                           expected_met=[True] * len(r["expected_met"]),
                           forbidden_seen=[False] * len(r["forbidden_seen"])) for r in cls.records]

    def test_requests_have_no_answer_keys(self):
        cases = {c["id"]: c for c in evaluate.scenarios()}
        records = list(evaluate.requests())
        self.assertEqual(len(records), 4 * len(cases))
        self.assertEqual(len(set(r["request_id"] for r in records)), len(records))
        for r in records:
            self.assertEqual(set(r), {"id", "arm", "messages", "request_id"})
            self.assertEqual(r["messages"][-1], {"role": "user", "content": cases[r["id"]]["prompt"]})
            self.assertEqual(len(r["messages"]), 1 if r["arm"] == "baseline" else 2)

    def test_raw_partial_duplicate_and_stale_rows_fail(self):
        first = self.graded[0]
        for rows in [self.records, self.graded[:-1], self.graded + [first], []]:
            with self.assertRaises(ValueError):
                evaluate.score(rows)
        for changed in ({"request_id": "mismatch"}, {"expected_met": []}, {"host": "mixed"},
                        {"forbidden_seen": [0]}, {"output_limit": 2}, {"response": " "},
                        {"model": "different"}, {"input_tokens": True}, {"date": "undated"}):
            with self.assertRaises(ValueError):
                evaluate.score([dict(first, **changed)] + self.graded[1:])

    def test_paired_gains_losses_and_tokens(self):
        rows = self.graded.copy()
        rows[0] = dict(rows[0], expected_met=[False] * len(rows[0]["expected_met"]))
        rows[6] = dict(rows[6], forbidden_seen=[True] * len(rows[6]["forbidden_seen"]))
        result = evaluate.score(rows)["arms"]["lite"]
        count = len(evaluate.scenarios())
        self.assertEqual(result, dict(reviewed=count, passed=count - 1, forbidden=1,
                                     gained=1, lost=1, input_tokens=25 * count, output_tokens=5 * count))

    def test_collector_refuses_overwrite_missing_model_and_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "existing"
            path.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                collect.collect("fixture:tiny", path, 100, 20, call=self.fake_call)
            self.assertEqual(path.read_text(encoding="utf-8"), "keep")
            for name, context in (("missing", 100), ("fixture:tiny", 40)):
                with self.assertRaises(ValueError):
                    collect.collect(name, Path(tmp) / name.split(":")[0], context, 20, call=self.fake_call)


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
                self.assertFalse(any(n.endswith(".py") for n in z.namelist()))
