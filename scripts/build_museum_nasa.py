"""Build Themes 12-15 (CC0 Museum Masterpieces & NASA Deep Space, Full-Bleed Veil + 18fps Living Motion).

Dogfoods our own skills/theme-craft/scripts/compose_theme.py for every theme!
  12 · Hokusai Great Wave    [Light, 1831 Met/Wikimedia PD, Edo breeze + sea spray]
  13 · Monet Water Lilies    [Light, 1905 Wikimedia PD W1679, Giverny dappled pond shimmer]
  14 · Song Dynasty Ink      [Light, c.1200 Ma Yuan Mountain Path in Spring, drifting mist & spring petals]
  15 · James Webb Nebula     [Dark,  NASA JWST Cosmic Cliffs, 6-point diffraction starlight twinkle]
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPOSE = ROOT / "skills" / "theme-craft" / "scripts" / "compose_theme.py"
SRC = ROOT / "sources" / "cc0"


def run_compose(
    src_file: str,
    theme_id: str,
    label: str,
    mode: str,
    bg: str,
    accent: str,
    motion: str,
    veil_center: str = "0.935",
    veil_edge: str = "0.50",
    home_blend: str = "0.24",
) -> None:
    p = SRC / src_file
    assert p.exists(), f"Missing CC0 source: {p}"
    cmd = [
        "python", str(COMPOSE),
        "--input", str(p),
        "--id", theme_id,
        "--label", label,
        "--mode", mode,
        "--layout", "full-bleed-veil",
        "--motion", motion,
        "--bg", bg,
        "--accent", accent,
        "--veil-center", veil_center,
        "--veil-edge", veil_edge,
        "--home-blend", home_blend,
        "--target-plugin", str(ROOT),
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    # 12 · Hokusai Great Wave (Light, Edo Washi + Prussian Blue, breeze motion)
    run_compose(
        "hokusai-great-wave-1831.jpg",
        "12-hokusai-great-wave",
        "12 · Hokusai Great Wave",
        "light",
        "#EFEBE0",
        "#1B4B72",
        "breeze",
        veil_center="0.935",
        veil_edge="0.50",
        home_blend="0.26",
    )

    # 13 · Monet Water Lilies (Light, French Giverny Mist + Pond Indigo, pond shimmer)
    run_compose(
        "monet-nympheas-w1679.jpg",
        "13-monet-water-lilies",
        "13 · Monet Water Lilies",
        "light",
        "#ECF2F6",
        "#29587A",
        "shimmer",
        veil_center="0.93",
        veil_edge="0.46",
        home_blend="0.24",
    )

    # 14 · Song Dynasty Ink (Light, Antique Xuan Silk + Warm Ink Umber, drifting mist & spring petals)
    run_compose(
        "song-ma-yuan-spring-path.jpg",
        "14-song-dynasty-ink",
        "14 · Song Dynasty Ink",
        "light",
        "#F2ECE0",
        "#6B4828",
        "mist",
        veil_center="0.935",
        veil_edge="0.48",
        home_blend="0.26",
    )

    # 15 · James Webb Nebula (Dark, Deep Space Obsidian + Cosmic Cliffs Gold & Starlight Blue)
    run_compose(
        "nasa-jwst-carina-cliffs.jpg",
        "15-james-webb-nebula",
        "15 · James Webb Nebula",
        "dark",
        "#0B0E14",
        "#E89B4C",
        "stardust",
        veil_center="0.925",
        veil_edge="0.44",
        home_blend="0.20",
    )
    # Polish JWST secondary accents to NASA Carina Starlight Blue + Cosmic Gold
    import json
    jwst_p = ROOT / "themes" / "15-james-webb-nebula.json"
    jwst = json.loads(jwst_p.read_text(encoding="utf-8"))
    jwst["seeds"].update({
        "codeForeground": "#7CC4FA", "link": "#7CC4FA",
        "sidebar": "#10141C", "card": "#161C27", "cardStrong": "#1E2635",
        "homeGlow": "#E89B4C34",
        "border": "#94B8DC24", "cardBorder": "#94B8DC34",
        "borderStrong": "#94B8DC4C", "cardBorderStrong": "#94B8DC60",
    })
    jwst["syntax"].update({
        "comment": "#7D8FA8", "punctuation": "#A5B4C9",
        "property": "#7CC4FA", "function": "#7CC4FA",
        "tag": "#F0A858", "keyword": "#F0A858",
    })
    jwst_p.write_text(json.dumps(jwst, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("ALL MUSEUM & NASA THEMES (12-15) BUILT CLEANLY!")


if __name__ == "__main__":
    main()
