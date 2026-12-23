"""Validate and copy this plugin bundle into the local Antigravity plugins directory.

Usage:
    python scripts/deploy_local.py                  # installs to ~/.gemini/config/plugins/antigravity-theme-craft
    python scripts/deploy_local.py --dir theme-lab  # updates an existing ~/.gemini/config/plugins/theme-lab directory
"""

import argparse
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def validate_repo() -> list[dict]:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert "name" in manifest and "description" in manifest
    skill_md = ROOT / "skills" / "theme-craft" / "SKILL.md"
    assert skill_md.exists() and "name: theme-craft" in skill_md.read_text(encoding="utf-8")

    themes = []
    for tf in sorted((ROOT / "themes").glob("*.json")):
        raw = tf.read_bytes()
        assert len(raw) <= 64 * 1024, f"Theme JSON exceeds 64 KiB: {tf.name}"
        t = json.loads(raw.decode("utf-8"))
        for slot, cfg in t.get("wallpapers", {}).items():
            ap = ROOT / cfg["src"]
            assert ap.exists(), f"Missing asset {cfg['src']} in {tf.name}"
            size = ap.stat().st_size
            if ap.suffix == ".svg":
                assert size <= 512 * 1024
                txt = ap.read_text(encoding="utf-8")
                ET.fromstring(txt.encode("utf-8"))
                assert "prefers-reduced-motion" in txt, f"Missing reduced-motion in {ap.name}"
            elif ap.suffix == ".webp":
                assert size <= 4 * 1024 * 1024
                with Image.open(ap) as im:
                    im.verify()
        themes.append(t)
    assert themes, "No theme JSON files found in themes/"
    return themes


def deploy(target_dir_name: str) -> None:
    themes = validate_repo()
    dest = Path.home() / ".gemini" / "config" / "plugins" / target_dir_name
    for sub in ("themes", "assets", "skills"):
        if (dest / sub).exists():
            shutil.rmtree(dest / sub)
        shutil.copytree(ROOT / sub, dest / sub)
    shutil.copyfile(ROOT / "plugin.json", dest / "plugin.json")
    print(f"Deployed {len(themes)} themes + theme-craft skill -> {dest}")
    print(f"Open plugin link in Antigravity: customization://{target_dir_name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default="antigravity-theme-craft", help="Install folder name under ~/.gemini/config/plugins/")
    args = parser.parse_args()
    deploy(args.dir)


if __name__ == "__main__":
    main()
