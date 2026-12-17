import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import token_usage  # noqa: E402


def line(mid, req, model, inp, out, cr=0, cw=0, ts="2026-12-17T01:00:00Z"):
    return json.dumps({"type": "assistant", "requestId": req, "timestamp": ts,
                       "message": {"id": mid, "model": model, "usage": {
                           "input_tokens": inp, "output_tokens": out,
                           "cache_read_input_tokens": cr, "cache_creation_input_tokens": cw}}})


class TokenUsageTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()) / "projects"
        proj = self.root / "-home-me-app"
        sub = proj / "abc123" / "subagents"
        sub.mkdir(parents=True)
        (proj / "abc123.jsonl").write_text("\n".join([
            json.dumps({"type": "user", "timestamp": "2026-12-17T00:59:00Z"}),
            line("m1", "r1", "claude-opus-5-5", 10, 1, cr=100),
            line("m1", "r1", "claude-opus-5-5", 10, 50, cr=100),   # same response, final usage
            line("m2", "r2", "claude-opus-5-5", 5, 20, cw=30),
            "not json",
        ]) + "\n")
        (sub / "agent-x1.jsonl").write_text(line("s1", "q1", "claude-sonnet-5-5", 7, 9) + "\n")
        (sub / "agent-x1.meta.json").write_text(json.dumps({"agentType": "explorer"}))

    def test_dedupe_and_roles(self):
        threads = token_usage.analyze(self.root / "-home-me-app" / "abc123.jsonl")
        main, sub = threads
        self.assertEqual(main["responses"], 2)
        self.assertEqual(main["usage"]["output_tokens"], 70)
        self.assertEqual(main["usage"]["cache_read_input_tokens"], 100)
        self.assertEqual(main["usage"]["cache_creation_input_tokens"], 30)
        self.assertEqual(sub["role"], "explorer")
        self.assertEqual(sub["models"]["claude-sonnet-5-5"]["output_tokens"], 9)

    def test_cli_latest_json(self):
        from io import StringIO
        from contextlib import redirect_stdout
        buf = StringIO()
        with redirect_stdout(buf):
            rc = token_usage.main(["--projects-dir", str(self.root), "--latest", "--format", "json"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["session"], "abc123")
        self.assertEqual(len(data["threads"]), 2)

    def test_markdown(self):
        out = token_usage.render_md(self.root / "-home-me-app" / "abc123.jsonl",
                                    token_usage.analyze(self.root / "-home-me-app" / "abc123.jsonl"))
        self.assertIn("| **total** |", out)
        self.assertIn("subagents: 1", out)


if __name__ == "__main__":
    unittest.main()
