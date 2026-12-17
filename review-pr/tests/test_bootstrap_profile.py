import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
import bootstrap_profile  # noqa: E402


class BootstrapProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "AGENTS.md").write_text("guidance", encoding="utf-8")
        (self.root / "package.json").write_text(
            '{"scripts":{"test":"jest","build":"tsc"}}', encoding="utf-8")
        workflows = self.root / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (workflows / "ci.yml").write_text("name: CI", encoding="utf-8")
        (self.root / "pnpm-lock.yaml").write_text("lockfileVersion: 9", encoding="utf-8")

    def test_detects_inputs_and_is_deterministic(self):
        first = bootstrap_profile.bootstrap(str(self.root), "acme/widget")[1]
        second = bootstrap_profile.bootstrap(str(self.root), "acme/widget")[1]
        self.assertEqual(first, second)
        self.assertIn("npm run build", first)
        self.assertIn("npm run test", first)
        self.assertIn(".github/workflows/ci.yml", first)
        self.assertIn("AGENTS.md", first)
        self.assertIn("pnpm-lock.yaml", first)
        self.assertIn("not detected", first)

    def test_write_refuses_existing_profile(self):
        state = Path(self.temp.name) / "state"
        profile = state / "repos" / "acme__widget.md"
        profile.parent.mkdir(parents=True)
        profile.write_text("keep me", encoding="utf-8")
        old = os.environ.get("REVIEW_PR_HOME")
        os.environ["REVIEW_PR_HOME"] = str(state)
        self.addCleanup(lambda: os.environ.pop("REVIEW_PR_HOME", None) if old is None
                        else os.environ.__setitem__("REVIEW_PR_HOME", old))
        env = os.environ.copy()
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT_DIR / "bootstrap_profile.py"),
             "--repo-dir", str(self.root), "--repo", "acme/widget", "--write"],
            env=env, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refusing to overwrite", result.stderr)
        self.assertEqual(profile.read_text(encoding="utf-8"), "keep me")


if __name__ == "__main__":
    unittest.main()
