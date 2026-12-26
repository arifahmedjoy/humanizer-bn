import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build_directory  # noqa: E402


class DirectoryFolderTest(unittest.TestCase):
    def test_copies_match_their_sources(self):
        out = ROOT / "directory"
        self.assertEqual((out / "SKILL.md").read_text(encoding="utf-8"), build_directory.skill_text(),
                         "run: python tools/build_directory.py")
        for copy, source in ((".claude-plugin/plugin.json", ".claude-plugin/plugin.json"),
                             (".claude-plugin/icon.png", "assets/icon.png"), ("LICENSE", "LICENSE")):
            self.assertEqual((out / copy).read_bytes().replace(b"\r\n", b"\n"),
                             (ROOT / source).read_bytes().replace(b"\r\n", b"\n"), copy)


if __name__ == "__main__":
    unittest.main()
