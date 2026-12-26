"""Build claude-directory/: the script-free plugin folder for the Claude plugin directory.

The directory refuses scripts from unverified publishers, so its copy of the skill
checks by hand. Run after changing SKILL.md, the manifest, the icon or the licence.
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "claude-directory"
BY_HAND = ("5. For long text, several pages or a file, compare numbers, dates and links with the original\n"
           "   one by one, and check that all pages use the same words and the same form of address. In a legal\n"
           "   document, look for চলিত forms left in সাধু text.\n")


def skill_text():
    source = (ROOT / "skills/humanizer-bn/SKILL.md").read_text(encoding="utf-8")
    text, count = re.subn(r"(?ms)^5\. For long text.*?(?=^\nReturn only)", BY_HAND, source)
    if count != 1:
        raise SystemExit("step 5 of section 8 not found in SKILL.md")
    return text


def main():
    (OUT / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (OUT / "SKILL.md").write_text(skill_text(), encoding="utf-8", newline="\n")
    shutil.copyfile(ROOT / ".claude-plugin/plugin.json", OUT / ".claude-plugin/plugin.json")
    shutil.copyfile(ROOT / "assets/icon.png", OUT / ".claude-plugin/icon.png")
    shutil.copyfile(ROOT / "LICENSE", OUT / "LICENSE")


if __name__ == "__main__":
    main()
