"""Notes are created on demand and stay invisible to Git without touching the repo."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/init_state.py"


@unittest.skipIf(shutil.which("git") is None, "git is required")
class InitStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="vibe-wise-init-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project with spaces"
        self.project.mkdir()
        self.git("init", "-q")
        (self.project / "app.py").write_text("print('hi')\n")
        self.git("add", "app.py")
        self.git("commit", "-q", "-m", "init")

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "commit.gpgsign=false", "-C", str(self.project), *args],
            capture_output=True, text=True, check=True,
        ).stdout

    def run_init(self, cwd=None):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--cwd", str(cwd or self.project)],
            capture_output=True, text=True, cwd=self.root,
        )
        self.assertEqual(result.stderr, "")
        output = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0 if output["status"] == "ok" else 1)
        return output

    def test_creates_notes_at_repo_root_and_git_never_sees_them(self):
        nested = self.project / "src" / "deep"
        nested.mkdir(parents=True)
        result = self.run_init(nested)
        state = self.project / ".vibe-wise"
        self.assertEqual(result["state"], str(state))
        self.assertTrue(result["created"])
        self.assertEqual(result["ignore"], "added")
        self.assertEqual(result["tracked"], [])
        # Notes, area files, and backups written later are all ignored too.
        (state / "profile.md").write_text("Learning mode: active\n")
        (state / "map").mkdir()
        (state / "map" / "billing.md").write_text("# Area: billing\n")
        (state / "backups").mkdir()
        (state / "backups" / "old.md").write_text("x\n")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=all"), "")
        self.git("add", "-A")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        # The repository's own ignore configuration is never touched.
        self.assertFalse((self.project / ".gitignore").exists())
        self.assertEqual((self.project / ".git/info/exclude").read_text().count("vibe"), 0)

    def test_repeat_runs_change_nothing(self):
        first = self.run_init()
        ignore = Path(first["state"]) / ".gitignore"
        before = ignore.read_bytes()
        second = self.run_init()
        self.assertFalse(second["created"])
        self.assertEqual(second["ignore"], "present")
        self.assertEqual(ignore.read_bytes(), before)

    def test_existing_and_legacy_notes_get_ignored_in_place(self):
        legacy = self.project / ".sensible-vibes"
        legacy.mkdir()
        (legacy / "profile.md").write_text("Learning mode: active\n")
        result = self.run_init()
        self.assertEqual(result["state"], str(legacy))
        self.assertFalse(result["created"])
        self.assertFalse((self.project / ".vibe-wise").exists())
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=all"), "")

    def test_custom_ignore_file_is_left_alone(self):
        state = self.project / ".vibe-wise"
        state.mkdir()
        (state / ".gitignore").write_text("backups/\n")
        self.assertEqual(self.run_init()["ignore"], "custom")
        self.assertEqual((state / ".gitignore").read_text(), "backups/\n")

    def test_already_committed_notes_are_reported_not_untracked(self):
        state = self.project / ".vibe-wise"
        state.mkdir()
        (state / "profile.md").write_text("Learning mode: active\n")
        self.git("add", ".vibe-wise/profile.md")
        self.git("commit", "-q", "-m", "oops")
        result = self.run_init()
        self.assertEqual(result["tracked"], [".vibe-wise/profile.md"])
        # Untracking is the learner's decision; the helper leaves the index alone.
        self.assertIn(".vibe-wise/profile.md", self.git("ls-files"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_symlinks_are_refused_without_changes(self):
        outside = self.root / "outside"
        outside.mkdir()
        (self.project / ".vibe-wise").symlink_to(outside, target_is_directory=True)
        result = self.run_init()
        self.assertEqual(result["status"], "error")
        self.assertEqual(list(outside.iterdir()), [])
        (self.project / ".vibe-wise").unlink()
        (self.project / ".vibe-wise").mkdir()
        target = outside / "rules"
        target.write_text("keep\n")
        (self.project / ".vibe-wise" / ".gitignore").symlink_to(target)
        self.assertEqual(self.run_init()["status"], "error")
        self.assertEqual(target.read_text(), "keep\n")

    def test_without_git_notes_go_in_the_starting_folder_only(self):
        plain = self.root / "plain"
        plain.mkdir()
        result = self.run_init(plain)
        self.assertEqual(result["state"], str(plain / ".vibe-wise"))
        self.assertIsNone(result["tracked"])
        self.assertTrue((plain / ".vibe-wise" / ".gitignore").is_file())

    def test_relative_path_is_rejected(self):
        self.assertEqual(self.run_init("relative/path")["status"], "error")


if __name__ == "__main__":
    unittest.main()
