"""The evidence format shared with BurhanKit, and the statements this repository writes in it."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

try:
    import jsonschema
except ImportError:
    jsonschema = None

from scripts import contract, mind

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"
VECTORS = CONTRACTS / "vectors"


def problems(raw):
    try:
        return contract.problems_in(contract.parse(raw))
    except ValueError as exc:
        return [str(exc)]


class ContractTests(unittest.TestCase):
    def test_the_folder_is_the_one_both_repositories_agreed_on(self):
        """BurhanKit's tests hold the same hash. A changed format needs a new version, and a change in both."""
        self.assertEqual(hashlib.sha256((CONTRACTS / "SHA256SUMS").read_bytes()).hexdigest(),
                         "8cd3349f538259ee0102f7fd4a3e91c1d97a16639bebc442645bb5e230c36910")

    def test_files_match_sha256sums(self):
        listed = dict(reversed(line.split("  ", 1)) for line in (CONTRACTS / "SHA256SUMS").read_text().splitlines())
        found = {path.relative_to(CONTRACTS).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                 for path in CONTRACTS.rglob("*") if path.is_file() and path.name != "SHA256SUMS"}
        self.assertEqual(listed, found)

    def test_checker_agrees_with_every_vector(self):
        for kind in ("valid", "invalid"):
            files = sorted((VECTORS / kind).glob("*.json"))
            self.assertGreater(len(files), 10)
            for path in files:
                with self.subTest(vector=f"{kind}/{path.name}"):
                    self.assertEqual(problems(path.read_bytes()) == [], kind == "valid")

    @unittest.skipUnless(jsonschema, "jsonschema is not installed")
    def test_schema_agrees_with_every_vector(self):
        schema = json.loads((CONTRACTS / "evidence-v1.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)
        for path in sorted(VECTORS.glob("*/*.json")):
            with self.subTest(vector=path.name):
                try:
                    accepted = validator.is_valid(contract.parse(path.read_bytes()))
                except ValueError:
                    accepted = False
                self.assertEqual(accepted, path.parent.name == "valid")

    def test_one_id_cannot_name_two_tests(self):
        statement = json.loads((VECTORS / "valid" / "evaluation-observed.json").read_text(encoding="utf-8"))
        statement["predicate"]["tests"].append({"id": "S1", "text": "another test", "verdict": "fail"})
        self.assertIn("more than once", contract.problems_in(statement)[0])

    def test_large_or_deep_files_are_refused(self):
        for raw in (b" " * (contract.MAX_BYTES + 1), b"[" * 200_000):
            with self.assertRaises(ValueError):
                contract.parse(raw)


class ExportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, content, name="input.json"):
        path = self.folder / name
        path.write_text(json.dumps(content), encoding="utf-8")
        return path

    def call(self, *args):
        """Exit code, stdout and stderr of the command."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = contract.main([str(arg) for arg in args])
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_replay_example(self):
        source, out = ROOT / "examples" / "research.json", self.folder / "out.json"
        self.assertEqual(self.call("export", source, "--kind", "replay", "--out", out)[0], 0)
        self.assertEqual(self.call("check", out)[0], 0)
        statement = json.loads(out.read_text(encoding="utf-8"))
        predicate = statement["predicate"]
        sha = hashlib.sha256(source.read_bytes()).hexdigest()
        self.assertEqual(statement["subject"], [{"name": "research.json", "digest": {"sha256": sha}}])
        self.assertEqual((predicate["kind"], predicate["standing"], predicate["producer"]["name"]),
                         ("replay", "reported", "mizan-mind"))
        self.assertEqual({t["id"]: t["verdict"] for t in predicate["tests"]}, {"Q1": "fail", "Q2": "pass"})
        self.assertEqual(predicate["data"], {"status": "reported_refuted", "ids": {"Q1": "helper", "Q2": "passive"}})
        self.assertIn("not whether anything in it is true", predicate["limits"][0])

    def test_open_and_paused_questions_have_no_verdict(self):
        log = json.loads((ROOT / "examples" / "research.json").read_text(encoding="utf-8"))
        paused = [*log[:3], {"event": "pause", "id": "helper", "reopen_when": "A third annotator has replied."}]
        for events in (log[:3], paused):
            predicate = contract.export(self.write(events), "replay")["predicate"]
            self.assertEqual({t["id"]: t["verdict"] for t in predicate["tests"]}, {"Q1": "unknown", "Q2": "pass"})
            self.assertTrue(any(line.startswith("Q1 has no answer yet") for line in predicate["limits"]))

    def test_a_replaced_report_and_a_question_taken_up_again(self):
        """The result of a replay with branches, where a question can be answered twice."""
        def result(observation, key, verdict, superseded_by=None, **extra):
            return {"observation": observation, "id": key, "verdict": verdict, "evidence": f"text of {observation}",
                    "superseded_by": superseded_by, **extra}
        opened = [{"event": "open", "id": key, "question": f"{key}?", "test": f"look at {key}"} for key in ("a", "b", "c")]
        done = {"status": "retest_required", "open": [{"id": "b"}], "paused": [{"id": "c"}], "warnings": ["a warning"],
                "results": [result("o1", "a", "supported", "o3"), result("o2", "b", "supported"),
                            result("o3", "a", "refuted", source="file:notes.md", as_of="2026-01-31")]}
        with mock.patch.object(mind, "replay", return_value=done):
            predicate = contract.export(self.write({"schema": "mizan.replay/v2", "events": opened}), "replay")["predicate"]
        self.assertEqual([t["verdict"] for t in predicate["tests"]], ["fail", "unknown", "unknown"])
        notes = [e["note"] for e in predicate["evidence"]]
        self.assertIn("replaced by a later report", notes[0])
        self.assertIn("(source given: file:notes.md) (as of: 2026-01-31)", notes[2])
        self.assertIn("a warning", predicate["limits"])

    def test_handoff(self):
        record = {"question": "Is the second method more accurate?", "claim": "It is, on long inputs.",
                  "known": [{"note": "One earlier comparison, on short inputs.", "source": "https://example.org/paper", "locator": "table 2"}],
                  "tests": ["Compare both on inputs nobody has used."], "limits": ["Long inputs are untested."]}
        path, out = self.write(record), self.folder / "out.json"
        code, said, _ = self.call("export", path, "--kind", "handoff", "--out", out)
        self.assertEqual(code, 0)
        self.assertIn("ran no test", said)
        predicate = json.loads(out.read_text(encoding="utf-8"))["predicate"]
        self.assertEqual(predicate["standing"], "reported")
        self.assertEqual(predicate["tests"], [{"id": "T1", "text": record["tests"][0], "verdict": "unknown"}])
        self.assertEqual(predicate["evidence"][0]["locator"], "table 2")
        self.assertIsNone(predicate["evidence"][0]["sha256"])
        self.assertIn("No test was run", predicate["limits"][0])
        self.assertIn("Long inputs are untested.", predicate["limits"])
        self.assertEqual(self.call("check", out)[0], 0)
        minimal = contract.export(self.write({"question": "Is it so?"}), "handoff")
        self.assertEqual(contract.problems_in(minimal), [])

    def test_a_handoff_cannot_claim_more_than_it_may(self):
        for extra, words in (({"standing": "verified"}, "unexpected fields"), ({"tests": [{"text": "t", "verdict": "pass"}]}, "tests[0].text"),
                             ({"question": "x" * 4001}, "4000 characters"), ({"question": ""}, "nonempty"), ({"known": "a"}, "must be a list"),
                             ({"known": [{"note": "n", "source": "../secret"}]}, "file name below"),
                             ({"known": [{"note": "n"}]}, "source must be"), ({"claim": 3}, "claim must be text")):
            with self.subTest(**{k: str(v)[:20] for k, v in extra.items()}):
                out = self.folder / "refused.json"
                code, _, err = self.call("export", self.write({"question": "Is it so?", **extra}), "--kind", "handoff", "--out", out)
                self.assertEqual(code, 2)
                self.assertIn(words, err)
                self.assertFalse(out.exists())

    def test_a_log_that_breaks_the_rules_is_refused(self):
        log = json.loads((ROOT / "examples" / "research.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            contract.export(self.write(log[1:]), "replay")
        twice = self.folder / "twice.json"
        twice.write_text('{"question": "a?", "question": "b?"}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "repeats a key"):
            contract.export(twice, "handoff")

    def test_other_files_are_not_overwritten(self):
        path = self.write({"question": "Is it so?"})
        before = path.read_bytes()
        code, _, err = self.call("export", path, "--kind", "handoff", "--out", path)
        self.assertEqual((code, path.read_bytes()), (2, before))
        self.assertIn("not an evidence statement", err)
        out = self.folder / "out.json"
        for _ in range(2):
            self.assertEqual(self.call("export", path, "--kind", "handoff", "--out", out)[0], 0)

    def test_check_exit_codes(self):
        self.assertEqual(self.call("check", VECTORS / "valid" / "replay.json")[0], 0)
        code, said, _ = self.call("check", VECTORS / "invalid" / "standing-observed-by-mizan-mind.json")
        self.assertEqual(code, 1)
        self.assertIn("only burhankit runs evaluations", said)
        self.assertEqual(self.call("check", VECTORS / "invalid" / "nan.json")[0], 1)
        self.assertEqual(self.call("check", self.folder / "nothing.json")[0], 2)


if __name__ == "__main__":
    unittest.main()
