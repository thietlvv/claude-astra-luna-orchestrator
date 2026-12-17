import json
import shutil
import subprocess
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "template/hooks/readonly-bash.sh"

ALLOWED = [
    "git diff HEAD~1 --stat", "git -C /repo log --oneline -5", "git status --porcelain",
    "ls -la src && cat a.txt | head -20", "grep -rn foo src 2>/dev/null", "rg TODO",
    "sed -n '10,40p' main.go", 'find . -name "*.go"', "wc -l a b", "git branch --show-current",
]
BLOCKED = [
    "rm -rf build", "echo hi > f", "git checkout .", "git commit -am x", "find . -delete",
    "find . -exec rm {} +", "sed -i 's/a/b/' f", "cat $(echo x)", "npm test", "FOO=1 ls",
    "git log --output=x", "sort -o out in", "ls; rm x", "git branch -D main", "python3 x.py",
    "ls | xargs rm", "cp a b", "curl https://example.com",
]


@unittest.skipUnless(shutil.which("jq") and shutil.which("bash"), "needs jq and bash")
class HookTest(unittest.TestCase):
    def run_hook(self, cmd):
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
        return subprocess.run(["bash", str(HOOK)], input=payload, capture_output=True, text=True).returncode

    def test_allowed(self):
        for c in ALLOWED:
            with self.subTest(c=c):
                self.assertEqual(self.run_hook(c), 0)

    def test_blocked(self):
        for c in BLOCKED:
            with self.subTest(c=c):
                self.assertEqual(self.run_hook(c), 2)


if __name__ == "__main__":
    unittest.main()
