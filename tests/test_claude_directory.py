import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build_claude_directory as build  # noqa: E402


class ClaudeDirectoryTest(unittest.TestCase):
    def test_copies_match_their_sources(self):
        out = ROOT / "claude-directory"
        self.assertEqual((out / "SKILL.md").read_text(encoding="utf-8"), build.skill_text(),
                         "run: python tools/build_claude_directory.py")
        for copy, source in ((".claude-plugin/plugin.json", ".claude-plugin/plugin.json"),
                             (".claude-plugin/icon.png", "assets/icon.png"), ("LICENSE", "LICENSE")):
            self.assertEqual((out / copy).read_bytes().replace(b"\r\n", b"\n"),
                             (ROOT / source).read_bytes().replace(b"\r\n", b"\n"), copy)

    def test_no_skill_file_is_left_out(self):
        skill = ROOT / "skills/humanizer-bn"
        extra = [p.relative_to(skill).as_posix() for p in skill.rglob("*")
                 if p.is_file() and p.name != "SKILL.md" and p.suffix not in (".py", ".pyc")]
        self.assertEqual(extra, [], "new skill files must be copied by tools/build_claude_directory.py")


if __name__ == "__main__":
    unittest.main()
