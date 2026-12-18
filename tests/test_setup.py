import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def profiles():
    rows = []
    for line in (ROOT / "profiles.conf").read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            rows.append(line.split())
    return rows


def frontmatter(path):
    head = path.read_text().split("---\n")[1]
    return dict(re.findall(r"^(\w+): (.*)$", head, re.M))


class SetupTest(unittest.TestCase):
    def install(self, profile):
        target = Path(tempfile.mkdtemp())
        subprocess.run(["sh", str(ROOT / "setup.sh"), "--target", str(target), "--profile", profile],
                       check=True, capture_output=True, text=True)
        return target

    def test_every_profile_renders(self):
        for name, root, root_eff, ex, ex_eff, rv, rv_eff, par in profiles():
            with self.subTest(profile=name):
                t = self.install(name)
                c = t / ".claude"
                for f in c.rglob("*"):
                    if f.is_file():
                        self.assertNotIn("{{", f.read_text(), f)
                s = json.loads((c / "settings.json").read_text())
                self.assertEqual(s["model"], root)
                self.assertEqual(s["effortLevel"], "xhigh" if root_eff == "max" else root_eff)
                self.assertEqual(s["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], par)
                for role in ("explorer", "worker", "tester", "researcher"):
                    fm = frontmatter(c / "agents" / f"{role}.md")
                    self.assertEqual((fm["model"], fm["effort"]), (ex, ex_eff), role)
                fm = frontmatter(c / "agents" / "reviewer.md")
                self.assertEqual((fm["model"], fm["effort"]), (rv, rv_eff))
                self.assertEqual(frontmatter(c / "agents" / "kiro-worker.md")["model"], "haiku")
                orw = frontmatter(c / "agents" / "openrouter-worker.md")
                self.assertEqual(orw["model"], "haiku")
                self.assertNotIn("Edit", orw["tools"])
                self.assertTrue((c / "hooks" / "readonly-bash.sh").stat().st_mode & 0o111)
                self.assertIn(f"at most {par} at a time", (c / "skills/astra-orchestrator/SKILL.md").read_text())

    def test_no_keys_in_repo(self):
        import re, subprocess
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        pat = re.compile(r"sk-or-v1-[0-9a-f]{16,}|sk-ant-[A-Za-z0-9_-]{16,}|KIRO_API_KEY=[A-Za-z0-9]")
        for f in files:
            p = ROOT / f
            if p.is_file():
                self.assertIsNone(pat.search(p.read_text(errors="ignore")), f)

    def test_openrouter_worker_reads_key_from_env(self):
        text = (self.install("pro") / ".claude/agents/openrouter-worker.md").read_text()
        self.assertIn('ANTHROPIC_AUTH_TOKEN="$OPENROUTER_API_KEY"', text)
        self.assertIn('ANTHROPIC_API_KEY=""', text)
        self.assertIn("--disallowedTools", text)

    def test_read_only_roles_have_guard(self):
        t = self.install("pro")
        for role in ("explorer", "reviewer"):
            text = (t / ".claude/agents" / f"{role}.md").read_text()
            self.assertIn("readonly-bash.sh", text)
            self.assertIn("permissionMode: dontAsk", text)
            self.assertNotIn("Edit", frontmatter(t / ".claude/agents" / f"{role}.md")["tools"])

    def test_existing_claude_md_is_appended_once(self):
        t = Path(tempfile.mkdtemp())
        (t / "CLAUDE.md").write_text("# mine\n")
        for _ in range(2):
            subprocess.run(["sh", str(ROOT / "setup.sh"), "--target", str(t), "--profile", "plus", "--yes"],
                           check=True, capture_output=True)
        text = (t / "CLAUDE.md").read_text()
        self.assertTrue(text.startswith("# mine"))
        self.assertEqual(text.count("astra-orchestrator"), 1)

    def test_unknown_profile_fails(self):
        r = subprocess.run(["sh", str(ROOT / "setup.sh"), "--target", tempfile.mkdtemp(), "--profile", "nope"],
                           capture_output=True)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
