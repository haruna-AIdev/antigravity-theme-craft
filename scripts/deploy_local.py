"""Safely validate and copy Antigravity Theme Craft into the local Antigravity plugins directory.

Upgrade-safe: NEVER deletes user-created themes or wallpaper assets inside themes/ or assets/.

Usage:
    python scripts/deploy_local.py                  # full 15 themes + skill -> ~/.gemini/config/plugins/antigravity-theme-craft
    python scripts/deploy_local.py --lite           # lite 7 themes (~650 KB) + skill
    python scripts/deploy_local.py --dir theme-lab  # updates an existing ~/.gemini/config/plugins/theme-lab directory
    python scripts/deploy_local.py --target <path>  # install/upgrade into a specific target folder
"""

import argparse
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

LITE_THEMES = {
    "01-kyoto-pixel-rain.json",
    "02-citypop-highway.json",
    "03-nordic-hearth.json",
    "04-retro-phosphor-crt.json",
    "05-braun-te-field.json",
    "10-espresso-film.json",
    "11-linen-daylight.json",
}

SKILL_FILES = (
    "skills/theme-craft/SKILL.md",
    "skills/theme-craft/scripts/compose_theme.py",
    "skills/theme-craft/scripts/generate_procedural.py",
)


def validate_repo(lite: bool = False) -> tuple[list[Path], list[str], set[str]]:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert "name" in manifest and "description" in manifest
    for sf in SKILL_FILES:
        assert (ROOT / sf).exists(), f"Missing skill file: {sf}"
    assert "name: theme-craft" in (ROOT / "skills" / "theme-craft" / "SKILL.md").read_text(encoding="utf-8")

    all_builtin = {tf.name for tf in (ROOT / "themes").glob("*.json")}
    selected_files = sorted(
        tf for tf in (ROOT / "themes").glob("*.json")
        if (not lite) or (tf.name in LITE_THEMES)
    )
    assert selected_files, "No theme JSON files matched!"

    asset_rels: set[str] = {"assets/logo.svg"}
    for tf in selected_files:
        raw = tf.read_bytes()
        assert len(raw) <= 64 * 1024, f"Theme JSON exceeds 64 KiB: {tf.name}"
        t = json.loads(raw.decode("utf-8"))
        for cfg in t.get("wallpapers", {}).values():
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
            asset_rels.add(cfg["src"])
    return selected_files, sorted(asset_rels), all_builtin


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def deploy(dest: Path, lite: bool = False) -> None:
    selected_files, asset_rels, all_builtin = validate_repo(lite=lite)
    dest.mkdir(parents=True, exist_ok=True)

    # Detect existing user-crafted themes before copying (NEVER delete themes/ or assets/!)
    existing_custom = []
    if (dest / "themes").exists():
        existing_custom = sorted(
            f.name for f in (dest / "themes").glob("*.json") if f.name not in all_builtin
        )

    copy_file(ROOT / "plugin.json", dest / "plugin.json")
    copy_file(ROOT / "README.md", dest / "README.md")
    for sf in SKILL_FILES:
        copy_file(ROOT / sf, dest / sf)
    for tf in selected_files:
        copy_file(tf, dest / "themes" / tf.name)
    for rel in asset_rels:
        copy_file(ROOT / rel, dest / rel)

    if existing_custom:
        print(f"[PRESERVED] Kept {len(existing_custom)} custom user theme(s) untouched: {', '.join(existing_custom)}")
    tier = "Lite Starter Pack" if lite else "Full Pack"
    print(f"Deployed {tier} ({len(selected_files)} themes + theme-craft skill) -> {dest}")
    print(f"Open plugin link in Antigravity: customization://{dest.name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default="antigravity-theme-craft", help="Install folder name under ~/.gemini/config/plugins/")
    parser.add_argument("--target", type=Path, help="Optional explicit target plugin path")
    parser.add_argument("--lite", action="store_true", help="Install Lite 7-theme starter pack (~650 KB) + skill")
    args = parser.parse_args()
    dest = args.target.resolve() if args.target else (Path.home() / ".gemini" / "config" / "plugins" / args.dir)
    deploy(dest, lite=args.lite)


if __name__ == "__main__":
    main()
