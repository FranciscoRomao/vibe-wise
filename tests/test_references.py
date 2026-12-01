"""Every plugin file that an instruction or the hook points Claude to must exist.

A broken path fails silently at runtime: Claude can't read the guide and improvises.
"""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
GUIDES = sorted([*ROOT.glob("skills/**/*.md"), *ROOT.glob("guides/*.md")])

# [text](relative.md) links, ignoring URLs and in-page anchors.
LINK = re.compile(r"\]\((?!https?:|#)([^)#\s]+)")
# ${CLAUDE_PLUGIN_ROOT}/some/path, as used in skill commands and instructions.
PLUGIN_PATH = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)")
# `../dir/file.md` paths that Codex notes give relative to their own file.
RELATIVE = re.compile(r"`(\.\./[\w./-]+)`")
# PLUGIN_ROOT / 'path' in the hook's restoration message.
HOOK_PATH = re.compile(r"PLUGIN_ROOT / '([^']+)'")


class ReferenceTests(unittest.TestCase):
    def test_guides_were_found(self):
        names = {path.relative_to(ROOT).as_posix() for path in GUIDES}
        self.assertIn("skills/create/SKILL.md", names)
        self.assertIn("guides/behavior.md", names)

    def test_instruction_references_resolve(self):
        for guide in GUIDES:
            text = guide.read_text(encoding="utf-8")
            targets = [guide.parent / m for m in LINK.findall(text)]
            targets += [guide.parent / m for m in RELATIVE.findall(text)]
            targets += [ROOT / m for m in PLUGIN_PATH.findall(text)]
            for target in targets:
                with self.subTest(guide=guide.relative_to(ROOT).as_posix(), target=str(target)):
                    self.assertTrue(target.resolve().is_file())

    def test_commands_run_only_when_the_user_invokes_them(self):
        # Learning mode must never start because the model decided it should.
        skills = sorted(ROOT.glob("skills/*/SKILL.md"))
        self.assertEqual({p.parent.name for p in skills}, {"create", "change", "reset"})
        for skill in skills:
            with self.subTest(skill=skill.parent.name):
                self.assertIn("disable-model-invocation: true", skill.read_text())
                codex = skill.parent / "agents/openai.yaml"
                self.assertIn("allow_implicit_invocation: false", codex.read_text())

    def test_hook_references_resolve(self):
        text = (ROOT / "hooks/session_start.py").read_text(encoding="utf-8")
        paths = HOOK_PATH.findall(text)
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())


if __name__ == "__main__":
    unittest.main()
