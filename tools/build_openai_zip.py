"""Build the ZIP uploaded to the OpenAI plugin dashboard (platform.openai.com/plugins).

It holds the portable manifest, the script-free skill and the icon. Usage:
    python tools/build_openai_zip.py [output.zip]
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def manifest():
    old = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    interface = old["interface"]
    interface["supportURL"] = old["repository"] + "/issues"
    for field, limit in (("displayName", 30), ("shortDescription", 30), ("longDescription", 4000)):
        if len(interface[field]) > limit:
            raise SystemExit(f"{field} is over {limit} characters")
    keys = ("name", "version", "description", "author", "homepage", "repository", "license", "keywords")
    return {"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            **{k: old[k] for k in keys if k in old},
            "extensions": {"com.openai": {"interface": interface}}}


def main(out):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("plugin.json", json.dumps(manifest(), ensure_ascii=False, indent=2) + "\n")
        z.write(ROOT / "claude-directory/SKILL.md", "skills/humanizer-bn/SKILL.md")
        z.write(ROOT / "assets/icon.png", "assets/icon.png")
        z.write(ROOT / "LICENSE", "LICENSE")
    print(out)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / f"humanizer-bn-openai-{manifest()['version']}.zip")
