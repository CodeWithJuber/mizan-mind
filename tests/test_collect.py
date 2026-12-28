"""The collector against a small fake server on loopback. No model is contacted here."""
import contextlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

from scripts import collect, evaluate

MODEL = "fixture-cloud:tiny"  # a local model may have "cloud" in its name
ARMS = len(evaluate.ARMS)


class FakeOllama(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.calls, self.tag, self.show = [], {"name": MODEL, "digest": "abc"}, {}
        self.reply = lambda number, body: {}
        threading.Thread(target=self.serve_forever, args=(0.01,), daemon=True).start()

    def chats(self):
        return [body for path, body in self.calls if path == "/api/chat"]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.answer(None)

    def do_POST(self):
        self.answer(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))

    def answer(self, body):
        server, status = self.server, 200
        server.calls.append((self.path, body))
        if self.path == "/api/tags":
            result = {"models": [{"name": "other:tiny", "digest": "def"}, server.tag]}
        elif self.path == "/api/version":
            result = {"version": "0.0-test"}
        elif self.path == "/api/show":
            result = server.show
        elif self.path == "/api/chat":
            size = sum(len(m["content"].encode()) for m in body["messages"])
            result = {"done": True, "done_reason": "stop", "message": {"content": f"answer of {size}"},
                      "prompt_eval_count": size // 4 + 8, "eval_count": 5}
            for name, value in server.reply(len(server.chats()), body).items():
                if name == "status":
                    status = value
                elif value is None:
                    result.pop(name)
                else:
                    result[name] = value
        else:
            status, result = 404, {"error": "unexpected call"}
        data = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.server = FakeOllama()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "raw.jsonl"
        # Two scenarios keep each run short. The fixtures themselves are tested elsewhere.
        kept = ("casual-greeting", "exact-verse-text")
        cases = [c for c in evaluate.scenarios() if c["id"] in kept]
        signals = {name: value for name, value in evaluate.annotations()[1].items() if name in kept}
        for name, value in (("scenarios", lambda: cases), ("annotations", lambda: (cases, signals))):
            patch = mock.patch.object(evaluate, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        environment = mock.patch.dict(os.environ, OLLAMA_HOST=f"127.0.0.1:{self.server.server_port}")
        environment.start()
        self.addCleanup(environment.stop)

    def run_collect(self, context=65536, limit=20, **options):
        with contextlib.redirect_stderr(io.StringIO()):
            return collect.collect(options.pop("model", MODEL), self.path, context, limit, **options)

    def rows(self):
        return evaluate.read_rows(self.path)

    def test_complete_run_uses_only_read_calls_and_no_tools(self):
        self.assertEqual(self.run_collect(), {"skipped": 0, "ok": 2 * ARMS, "failed": 0})
        self.assertEqual({path for path, _ in self.server.calls},
                         {"/api/tags", "/api/show", "/api/version", "/api/chat"})
        for body in self.server.chats():
            self.assertEqual(body["model"], MODEL)
            self.assertNotIn("tools", body)
            self.assertIs(body["stream"], False)
            self.assertIs(body["truncate"], False)
            self.assertEqual(body["options"], {"num_ctx": 65536, "num_predict": 20, "temperature": 0, "seed": 42})
        row = self.rows()[0]
        self.assertEqual(set(row), set(evaluate.TRIAL))
        self.assertEqual((row["model"], row["host"], row["context_size"], row["finish_reason"]),
                         (MODEL + "@abc", "Ollama 0.0-test", 65536, "stop"))
        self.assertGreater(row["input_tokens"], 0)
        evaluate.check_trials(self.rows())
        self.assertEqual(len(evaluate.blind(self.rows())[0]), 2 * ARMS)

    def test_never_overwrites_without_resume(self):
        self.path.write_text("keep", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            self.run_collect()
        self.assertEqual(self.path.read_text(encoding="utf-8"), "keep")

    def test_model_must_exist_locally_under_its_exact_name(self):
        for name in ("fixture-cloud", "fixture-cloud:latest", "FIXTURE-CLOUD:tiny"):
            with self.assertRaisesRegex(ValueError, "exact name"):
                self.run_collect(model=name)
        self.assertEqual(self.server.chats(), [])
        self.assertFalse(self.path.exists())

    def test_remote_models_are_rejected_by_what_the_server_reports(self):
        remote = {"remote_host": "https://models.example", "remote_model": "big"}
        for field in ("tag", "show"):
            for name, value in remote.items():
                with self.subTest(field=field, name=name):
                    old = getattr(self.server, field)
                    setattr(self.server, field, {**old, name: value})
                    with self.assertRaisesRegex(ValueError, "another machine"):
                        self.run_collect()
                    setattr(self.server, field, old)
        self.assertEqual(self.server.chats(), [])
        self.server.reply = lambda number, body: {"remote_host": "https://models.example"}
        with self.assertRaisesRegex(ValueError, "remote model"):
            self.run_collect()
        self.assertEqual(self.path.read_bytes(), b"")

    def test_resume_after_a_crash_and_a_half_written_line(self):
        self.server.reply = lambda number, body: {"status": 500} if number == 5 else {}
        with self.assertRaisesRegex(ValueError, "500"):
            self.run_collect()
        whole = self.path.read_bytes()
        self.assertEqual(whole.count(b"\n"), 4)
        self.path.write_bytes(whole + whole[:60])
        self.server.reply = lambda number, body: {}
        self.assertEqual(self.run_collect(resume=True), {"skipped": 4, "ok": 2 * ARMS - 4, "failed": 0})
        self.assertTrue(self.path.read_bytes().startswith(whole))
        evaluate.check_trials(self.rows())
        sent = len(self.server.chats())
        self.assertEqual(self.run_collect(resume=True)["skipped"], 2 * ARMS)
        self.assertEqual(len(self.server.chats()), sent)

    def test_resume_adds_seeds_and_starts_a_missing_file(self):
        self.run_collect(resume=True, seeds=(1,), temperature=0.7)
        self.assertEqual(self.run_collect(resume=True, seeds=(1, 2), temperature=0.7),
                         {"skipped": 2 * ARMS, "ok": 2 * ARMS, "failed": 0})
        self.assertEqual({key[2] for key in evaluate.check_trials(self.rows())}, {1, 2})
        self.assertEqual({body["options"]["seed"] for body in self.server.chats()}, {1, 2})

    def test_resume_refuses_another_experiment_and_keeps_the_file(self):
        self.run_collect()
        whole = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "another seed at temperature 0"):
            self.run_collect(resume=True, seeds=(43,))
        self.assertEqual(self.path.read_bytes(), whole)
        first, rest = whole.split(b"\n", 1)
        row = json.loads(first)
        edited = [json.dumps({**row, **change}).encode() + b"\n" + rest + b"{half" for change in (
            {"request_id": "old"}, {"response": "edited"}, {"id": "unknown"}, {"seed": "42"}, {"context_size": 1000})]
        for data in (*edited, b"not json\n" + rest, b"{}\n"):
            self.path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "cannot resume: line 1"):
                self.run_collect(resume=True)
            self.assertEqual(self.path.read_bytes(), data)
        self.path.write_bytes(whole)
        for options in ({"context": 32768}, {"limit": 30}, {"temperature": 0.5}):
            with self.assertRaisesRegex(ValueError, "another model, host"):
                self.run_collect(resume=True, **options)
        self.server.tag["digest"] = "changed"
        with self.assertRaisesRegex(ValueError, "another model, host"):
            self.run_collect(resume=True)

    def test_prompts_that_cannot_fit_stop_the_run_or_fail(self):
        with self.assertRaisesRegex(ValueError, r"context 13000 cannot hold full \(over \d+ tokens\)"):
            self.run_collect(context=13000)
        self.assertEqual(self.server.calls, [])
        self.assertFalse(self.path.exists())
        self.run_collect(context=13000, overflow="fail")
        rows = {(r["id"], r["arm"]): r for r in self.rows()}
        full = rows["casual-greeting", "full"]
        self.assertEqual((full["status"], full["failure"], full["response"]), ("failed", "context_overflow", ""))
        self.assertEqual(rows["casual-greeting", "baseline"]["status"], "ok")
        self.assertFalse(any(len(b["messages"][0]["content"]) > 100_000 for b in self.server.chats()))
        evaluate.check_trials(self.rows())

    def test_server_counts_decide_overflow(self):
        # A server that cuts the prompt reports a count that leaves no room for the answer.
        for count, failure in ((65517, "context_overflow"), (65516, None)):
            self.server.reply = lambda number, body: {"prompt_eval_count": count}
            self.run_collect()
            self.assertEqual({(r["failure"], r["input_tokens"]) for r in self.rows()}, {(failure, count)})
            self.path.unlink()

    def test_context_error_from_the_server_is_a_failed_trial(self):
        self.server.reply = lambda number, body: (
            {"status": 400, "error": "the prompt is longer than the context length"} if number == 1 else {})
        self.assertEqual(self.run_collect()["failed"], 1)
        self.assertEqual(self.rows()[0]["failure"], "context_overflow")
        self.path.unlink()
        self.server.reply = lambda number, body: {"status": 400, "error": "bad request"}
        with self.assertRaisesRegex(ValueError, "400"):
            self.run_collect()

    def test_missing_or_partial_prompt_count(self):
        for count in (None, 1):
            self.server.reply = lambda number, body: {"prompt_eval_count": count, "eval_count": None}
            self.run_collect()
            for row in self.rows():
                self.assertIsNone(row["output_tokens"])
                self.assertIsNone(row["input_tokens"])
            # These prompts have more bytes than the context has tokens, so nothing proves that they fit.
            self.assertEqual({(r["id"], r["arm"]) for r in self.rows() if r["failure"] == "context_unverified"},
                             {("casual-greeting", "full"), ("exact-verse-text", "full"),
                              ("exact-verse-text", "progressive")})
            self.assertEqual(sum(r["status"] == "ok" for r in self.rows()), 2 * ARMS - 3)
            evaluate.check_trials(self.rows())
            self.path.unlink()

    def test_unfinished_and_empty_answers_are_failed_trials(self):
        for reply, failure in (({"done_reason": "length"}, "output_truncated"), ({"done": False}, "incomplete_generation"),
                               ({"done_reason": None}, "incomplete_generation"),
                               ({"message": {"content": " \n"}}, "empty_response")):
            self.server.reply = lambda number, body: reply
            self.assertEqual(self.run_collect(), {"skipped": 0, "ok": 0, "failed": 2 * ARMS})
            self.assertEqual({r["failure"] for r in self.rows()}, {failure})
            self.assertEqual(evaluate.blind(self.rows())[0], [])
            self.path.unlink()

    def test_context_above_the_trained_length_is_refused(self):
        self.server.show = {"model_info": {"general.architecture": "tiny", "tiny.context_length": 8192}}
        with self.assertRaisesRegex(ValueError, "supports 8192"):
            self.run_collect()
        self.assertEqual(self.server.chats(), [])

    def test_seed_and_size_arguments(self):
        for options in ({"seeds": ()}, {"seeds": (1, 1), "temperature": 1}, {"seeds": (1, 2)},
                        {"context": 40, "limit": 40}, {"context": 40}, {"limit": 0}):
            with self.assertRaises(ValueError):
                self.run_collect(**options)
        self.assertEqual(self.server.calls, [])

    def test_command_line_never_contacts_another_machine(self):
        run = subprocess.run([sys.executable, str(evaluate.ROOT / "scripts/collect.py"), MODEL, str(self.path),
                              "--context", "65536", "--limit", "20"], text=True, capture_output=True,
                             env={**os.environ, "OLLAMA_HOST": "http://models.example:11434"})
        self.assertEqual(run.returncode, 2)
        self.assertIn("is refused", run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        self.assertFalse(self.path.exists())


class HostTests(unittest.TestCase):
    def test_loopback_forms(self):
        for value, expected in {
            "": ("127.0.0.1", 11434), "127.0.0.1": ("127.0.0.1", 11434), "127.8.9.1:80": ("127.8.9.1", 80),
            ":5000": ("127.0.0.1", 5000), "localhost": ("localhost", 11434), "LOCALHOST:7": ("localhost", 7),
            "::1": ("::1", 11434), "[::1]": ("::1", 11434), "[::1]:9": ("::1", 9),
            "http://127.0.0.1:11434/": ("127.0.0.1", 11434), "http://localhost": ("localhost", 80), "http://": ("127.0.0.1", 80),
        }.items():
            with self.subTest(value=value):
                self.assertEqual(collect.parse_host(value), expected)

    def test_everything_else_is_refused(self):
        for value in ("0.0.0.0", "0.0.0.0:11434", "::", "10.0.0.5", "192.168.1.2:11434", "models.example",
                      "localhost.models.example", "127.0.0.1.models.example", "http://127.0.0.1@models.example",
                      "https://127.0.0.1", "ftp://127.0.0.1", "http://127.0.0.1/proxy?to=x", "127.1", "2130706433",
                      "127.0.0.1:port", "127.0.0.1:99999", "::ffff:10.0.0.5"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "is refused"):
                    collect.parse_host(value)

    def test_a_name_that_resolves_elsewhere_receives_nothing(self):
        near, far = socket.socketpair()
        self.addCleanup(far.close)
        spoofed = mock.Mock(wraps=near)
        spoofed.getpeername.return_value = ("10.0.0.5", 11434)
        spoofed.close.side_effect = near.close
        with mock.patch("http.client.HTTPConnection.connect", lambda conn: setattr(conn, "sock", spoofed)):
            with self.assertRaisesRegex(ValueError, "nothing was sent"):
                collect.local_client("localhost", 11434)("/api/tags")
        self.assertEqual(far.recv(100), b"")


if __name__ == "__main__":
    unittest.main()
