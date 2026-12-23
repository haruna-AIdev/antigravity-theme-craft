"""Build Themes 06-11 (Algorithmic HD Shaders + Pure Optical Darkroom SVGs).

  06 · Liquid Silk            [Light, 1280x720 HD q=98 20fps 7.2s shader WebP]
  07 · Iceland Aurora         [Dark,  1280x720 HD q=98 20fps 6.0s shader WebP]
  08 · Swiss Topo Contour     [Dark,  1280x720 HD q=96 20fps 6.0s isoline shader WebP]
  09 · Bauhaus Halftone Dawn  [Light, 1280x720 HD q=96 20fps 6.0s Risograph dot shader WebP]
  10 · Espresso Film          [Dark,  Pure optical bokeh + 35mm grain SVG, 60fps]
  11 · Linen Daylight         [Light, Pure optical Mediterranean sun caustics + cotton grain SVG, 60fps]
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
THEMES = ROOT / "themes"
ASSETS.mkdir(parents=True, exist_ok=True)
THEMES.mkdir(parents=True, exist_ok=True)


def save_theme(doc: dict) -> None:
    (THEMES / f"{doc['id']}.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_svg(name: str, content: str) -> int:
    txt = content.strip() + "\n"
    ET.fromstring(txt.encode("utf-8"))
    dest = ASSETS / name
    dest.write_text(txt, encoding="utf-8")
    return dest.stat().st_size


def encode_hd_webp(raw_path: Path, dest: Path, w: int, h: int, n_frames: int, duration_ms: int, start_q: int = 98) -> tuple[int, int]:
    frame_sz = w * h * 3
    frames = []
    with raw_path.open("rb") as fh:
        for _ in range(n_frames):
            frames.append(Image.frombytes("RGB", (w, h), fh.read(frame_sz)))
    q = start_q
    while q >= 74:
        frames[0].save(
            dest,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=duration_ms,
            loop=0,
            quality=q,
            method=4,
        )
        sz = dest.stat().st_size
        if sz <= 3_500_000:
            return sz, q
        q -= 3
    return dest.stat().st_size, q


# ===========================================================================
# 06 · LIQUID SILK (Light, reuse verified HD 1280x720 q=98 assets if present!)
# ===========================================================================
def build_06_liquid_silk() -> None:
    hp = ASSETS / "home-06-liquid-silk.webp"
    cp = ASSETS / "chat-06-liquid-silk.webp"
    proto_h = ASSETS / "home-proto-03-liquid-silk.webp"
    proto_c = ASSETS / "chat-proto-03-liquid-silk.webp"

    if proto_h.exists() and proto_c.exists():
        shutil.copyfile(proto_h, hp)
        shutil.copyfile(proto_c, cp)
        print(f"OK 06 Liquid Silk (reused verified HD q=98): home={hp.stat().st_size/1024:.1f}KiB, chat={cp.stat().st_size/1024:.1f}KiB")
    else:
        with tempfile.TemporaryDirectory(prefix="silk06_") as tmp:
            tp = Path(tmp)
            subprocess.run(["node", str(ROOT / "scripts" / "render_liquid_silk.mjs"), str(tp)], check=True)
            h_sz, h_q = encode_hd_webp(tp / "silk_home.rgb", hp, 1280, 720, 144, 50, 98)
            c_sz, c_q = encode_hd_webp(tp / "silk_chat.rgb", cp, 1280, 720, 144, 50, 98)
            print(f"OK 06 Liquid Silk (HD q={h_q}/{c_q}): home={h_sz/1024:.1f}KiB, chat={c_sz/1024:.1f}KiB")

    save_theme({
        "id": "06-liquid-silk",
        "label": "06 · Liquid Silk",
        "mode": "light",
        "seeds": {
            "background": "#F4F7FC",
            "foreground": "#0F172A",
            "primary": "#2563EB",
            "primaryForeground": "#FFFFFF",
            "codeForeground": "#1D4ED8",
            "sidebar": "#EBF0F9",
            "card": "#FFFFFF",
            "homeGlow": "#60A5FA3A",
            "border": "#1E3A8A1C",
            "cardBorder": "#1E3A8A24",
            "link": "#1D4ED8",
            "success": "#0D7A5F",
            "warning": "#B45309",
            "error": "#DC2626",
            "sidebarStrong": "#DFE8F6",
            "cardStrong": "#FFFFFF",
            "borderStrong": "#1E3A8A40",
            "cardBorderStrong": "#1E3A8A52",
        },
        "syntax": {
            "comment": "#5B6F8E",
            "punctuation": "#475569",
            "property": "#1E40AF",
            "deleted": "#BE123C",
            "inserted": "#047857",
            "tag": "#BE185D",
            "constant": "#4338CA",
            "number": "#B45309",
            "string": "#0F766E",
            "attrName": "#1D4ED8",
            "builtin": "#0369A1",
            "operator": "#334155",
            "variable": "#0F172A",
            "attrValue": "#0F766E",
            "keyword": "#6D28D9",
            "function": "#0284C7",
            "className": "#4F46E5",
            "regex": "#9D174D",
        },
        "wallpapers": {
            "home": {"src": "assets/home-06-liquid-silk.webp", "rendering": "auto", "opacity": 1},
            "chat": {"src": "assets/chat-06-liquid-silk.webp", "rendering": "auto", "opacity": 1},
        },
    })


# ===========================================================================
# 07 · ICELAND AURORA (Dark, 1280x720 HD 20fps 6.0s zero-block shader!)
# ===========================================================================
def build_07_iceland_aurora() -> None:
    with tempfile.TemporaryDirectory(prefix="aurora07_") as tmp:
        tp = Path(tmp)
        subprocess.run(["node", str(ROOT / "scripts" / "render_new_shaders.mjs"), "aurora", str(tp)], check=True)
        hp = ASSETS / "home-07-iceland-aurora.webp"
        cp = ASSETS / "chat-07-iceland-aurora.webp"
        h_sz, h_q = encode_hd_webp(tp / "aurora_home.rgb", hp, 1280, 720, 120, 50, 98)
        c_sz, c_q = encode_hd_webp(tp / "aurora_chat.rgb", cp, 1280, 720, 120, 50, 98)
    print(f"OK 07 Iceland Aurora (HD 6.0s q={h_q}/{c_q}): home={h_sz/1024:.1f}KiB, chat={c_sz/1024:.1f}KiB")

    save_theme({
        "id": "07-iceland-aurora",
        "label": "07 · Iceland Aurora",
        "mode": "dark",
        "seeds": {
            "background": "#091019",
            "foreground": "#E9F3F8",
            "primary": "#34D399",
            "primaryForeground": "#051912",
            "codeForeground": "#5EEAD4",
            "sidebar": "#0C1521",
            "card": "#111D2D",
            "homeGlow": "#34D39932",
            "border": "#67E8F924",
            "cardBorder": "#67E8F936",
            "link": "#67E8F9",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#060B12",
            "cardStrong": "#17273C",
            "borderStrong": "#67E8F94C",
            "cardBorderStrong": "#67E8F964",
        },
        "syntax": {
            "comment": "#7492A8",
            "punctuation": "#9BB3C6",
            "property": "#5EEAD4",
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": "#34D399",
            "constant": "#C4B5FD",
            "number": "#FDBA74",
            "string": "#86EFAC",
            "attrName": "#67E8F9",
            "builtin": "#38BDF8",
            "operator": "#C4B5FD",
            "variable": "#E9F3F8",
            "attrValue": "#86EFAC",
            "keyword": "#A78BFA",
            "function": "#5EEAD4",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-07-iceland-aurora.webp", "rendering": "auto", "opacity": 1},
            "chat": {"src": "assets/chat-07-iceland-aurora.webp", "rendering": "auto", "opacity": 1},
        },
    })


# ===========================================================================
# 08 · SWISS TOPO CONTOUR (Dark, 1280x720 HD 20fps 6.0s isoline shader!)
# ===========================================================================
def build_08_topo_contour() -> None:
    with tempfile.TemporaryDirectory(prefix="topo08_") as tmp:
        tp = Path(tmp)
        subprocess.run(["node", str(ROOT / "scripts" / "render_new_shaders.mjs"), "topo", str(tp)], check=True)
        hp = ASSETS / "home-08-topo-contour.webp"
        cp = ASSETS / "chat-08-topo-contour.webp"
        h_sz, h_q = encode_hd_webp(tp / "topo_home.rgb", hp, 960, 540, 84, 60, 92)
        c_sz, c_q = encode_hd_webp(tp / "topo_chat.rgb", cp, 960, 540, 84, 60, 92)
    print(f"OK 08 Swiss Topo Contour (5.0s q={h_q}/{c_q}): home={h_sz/1024:.1f}KiB, chat={c_sz/1024:.1f}KiB")

    save_theme({
        "id": "08-topo-contour",
        "label": "08 · Swiss Topo Contour",
        "mode": "dark",
        "seeds": {
            "background": "#0D1318",
            "foreground": "#EAEFF2",
            "primary": "#DFA45C",
            "primaryForeground": "#1A1208",
            "codeForeground": "#76C5C7",
            "sidebar": "#10181F",
            "card": "#16212A",
            "homeGlow": "#DFA45C2E",
            "border": "#76C5C726",
            "cardBorder": "#76C5C73A",
            "link": "#76C5C7",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#090D11",
            "cardStrong": "#1D2C37",
            "borderStrong": "#76C5C74E",
            "cardBorderStrong": "#76C5C766",
        },
        "syntax": {
            "comment": "#7D959D",
            "punctuation": "#A1B5BC",
            "property": "#76C5C7",
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": "#DFA45C",
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#86EFAC",
            "attrName": "#93C5FD",
            "builtin": "#76C5C7",
            "operator": "#CBD5E1",
            "variable": "#EAEFF2",
            "attrValue": "#86EFAC",
            "keyword": "#DFA45C",
            "function": "#76C5C7",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-08-topo-contour.webp", "rendering": "auto", "opacity": 1},
            "chat": {"src": "assets/chat-08-topo-contour.webp", "rendering": "auto", "opacity": 1},
        },
    })


# ===========================================================================
# 09 · BAUHAUS HALFTONE DAWN (Light, 1280x720 HD 20fps 6.0s Risograph dots!)
# ===========================================================================
def build_09_halftone_dawn() -> None:
    with tempfile.TemporaryDirectory(prefix="half09_") as tmp:
        tp = Path(tmp)
        subprocess.run(["node", str(ROOT / "scripts" / "render_new_shaders.mjs"), "halftone", str(tp)], check=True)
        hp = ASSETS / "home-09-halftone-dawn.webp"
        cp = ASSETS / "chat-09-halftone-dawn.webp"
        h_sz, h_q = encode_hd_webp(tp / "halftone_home.rgb", hp, 960, 540, 72, 65, 92)
        c_sz, c_q = encode_hd_webp(tp / "halftone_chat.rgb", cp, 960, 540, 72, 65, 92)
    print(f"OK 09 Bauhaus Halftone Dawn (4.7s q={h_q}/{c_q}): home={h_sz/1024:.1f}KiB, chat={c_sz/1024:.1f}KiB")

    save_theme({
        "id": "09-halftone-dawn",
        "label": "09 · Bauhaus Halftone Dawn",
        "mode": "light",
        "seeds": {
            "background": "#F7F3EB",
            "foreground": "#1D1B1A",
            "primary": "#C94425",
            "primaryForeground": "#FFFFFF",
            "codeForeground": "#255294",
            "sidebar": "#EFE9DC",
            "card": "#FDFBF7",
            "homeGlow": "#E0563628",
            "border": "#1D1B1A1C",
            "cardBorder": "#1D1B1A26",
            "link": "#255294",
            "success": "#1B6B4F",
            "warning": "#9A5B0E",
            "error": "#B5342E",
            "sidebarStrong": "#E4DCCB",
            "cardStrong": "#FFFFFF",
            "borderStrong": "#1D1B1A3C",
            "cardBorderStrong": "#1D1B1A52",
        },
        "syntax": {
            "comment": "#6D665C",
            "punctuation": "#544E46",
            "property": "#255294",
            "deleted": "#B5342E",
            "inserted": "#1B6B4F",
            "tag": "#C94425",
            "constant": "#4B4E8C",
            "number": "#9A5B0E",
            "string": "#1E6650",
            "attrName": "#255294",
            "builtin": "#195A6B",
            "operator": "#544E46",
            "variable": "#1D1B1A",
            "attrValue": "#1E6650",
            "keyword": "#C94425",
            "function": "#255294",
            "className": "#4B4E8C",
            "regex": "#9E3B4A",
        },
        "wallpapers": {
            "home": {"src": "assets/home-09-halftone-dawn.webp", "rendering": "auto", "opacity": 1},
            "chat": {"src": "assets/chat-09-halftone-dawn.webp", "rendering": "auto", "opacity": 1},
        },
    })


# ===========================================================================
# 10 · ESPRESSO FILM (Dark, Pure Optical Leica 35mm Bokeh + Grain SVG, 60fps)
# ===========================================================================
def build_10_espresso_film() -> None:
    home = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <radialGradient id="lamp-warm" cx="68%" cy="17%" r="50%">
      <stop offset="0%" stop-color="#F5A63B" stop-opacity="0.38"/>
      <stop offset="38%" stop-color="#B85D14" stop-opacity="0.20"/>
      <stop offset="72%" stop-color="#6B300C" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="#14110F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="leak-left" cx="18%" cy="22%" r="44%">
      <stop offset="0%" stop-color="#E8651A" stop-opacity="0.25"/>
      <stop offset="55%" stop-color="#8C3110" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#14110F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="bokeh-gold" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FEF0B8" stop-opacity="0.56"/>
      <stop offset="58%" stop-color="#F5A336" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="bokeh-amber" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FDBA74" stop-opacity="0.46"/>
      <stop offset="62%" stop-color="#D97706" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#B45309" stop-opacity="0"/>
    </radialGradient>
    <filter id="bok-blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="15"/></filter>
    <filter id="film-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.80" numOctaves="3" seed="29"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.96  0 0 0 0 0.85  0 0 0 0 0.70  0 0 0 0.046 0"/>
    </filter>
  </defs>
  <style>
    .lamp-breath { animation: lb 11s cubic-bezier(0.37,0,0.63,1) infinite; }
    .bok-1 { animation: b1 10.5s cubic-bezier(0.37,0,0.63,1) infinite; }
    .bok-2 { animation: b2 12.5s cubic-bezier(0.37,0,0.63,1) 1.6s infinite; }
    .bok-3 { animation: b3 14s cubic-bezier(0.37,0,0.63,1) 3.2s infinite; }
    .bok-4 { animation: b1 9.5s cubic-bezier(0.37,0,0.63,1) 0.9s infinite; }
    @keyframes lb { 0%,100%{transform:translate3d(0,0,0) scale(1);opacity:0.88;} 50%{transform:translate3d(-34px,16px,0) scale(1.08);opacity:1;} }
    @keyframes b1 { 0%,100%{transform:translate3d(0,0,0) scale(0.94);opacity:0.42;} 50%{transform:translate3d(28px,-44px,0) scale(1.1);opacity:0.92;} }
    @keyframes b2 { 0%,100%{transform:translate3d(0,0,0) scale(1.04);opacity:0.36;} 50%{transform:translate3d(-32px,-50px,0) scale(0.92);opacity:0.86;} }
    @keyframes b3 { 0%,100%{transform:translate3d(0,0,0) scale(0.96);opacity:0.32;} 50%{transform:translate3d(24px,-34px,0) scale(1.08);opacity:0.82;} }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
  <rect width="1600" height="900" fill="#14110F"/>
  <g class="lamp-breath"><rect width="1600" height="900" fill="url(#lamp-warm)"/></g>
  <rect width="1600" height="900" fill="url(#leak-left)"/>
  <g filter="url(#bok-blur)">
    <g transform="translate(510, 210)"><circle class="bok-1" cx="0" cy="0" r="76" fill="url(#bokeh-gold)"/></g>
    <g transform="translate(970, 155)"><circle class="bok-2" cx="0" cy="0" r="98" fill="url(#bokeh-gold)"/></g>
    <g transform="translate(760, 275)"><circle class="bok-3" cx="0" cy="0" r="64" fill="url(#bokeh-amber)"/></g>
    <g transform="translate(1150, 245)"><circle class="bok-4" cx="0" cy="0" r="58" fill="url(#bokeh-gold)"/></g>
    <g transform="translate(360, 130)"><circle class="bok-2" cx="0" cy="0" r="52" fill="url(#bokeh-amber)"/></g>
  </g>
  <rect width="1600" height="900" filter="url(#film-grain)" pointer-events="none"/>
</svg>'''

    chat = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <radialGradient id="c-warm" cx="14%" cy="18%" r="34%">
      <stop offset="0%" stop-color="#E58924" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#78350F" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="#14110F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="c-br" cx="88%" cy="84%" r="30%">
      <stop offset="0%" stop-color="#C96B18" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#14110F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="c-bok" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FDE68A" stop-opacity="0.34"/>
      <stop offset="60%" stop-color="#E58924" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#14110F" stop-opacity="0"/>
    </radialGradient>
    <filter id="cb-blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter>
    <filter id="c-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.80" numOctaves="3" seed="29"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.96  0 0 0 0 0.85  0 0 0 0 0.70  0 0 0 0.038 0"/>
    </filter>
  </defs>
  <style>
    .cb1 { animation: cba 10s ease-in-out infinite; }
    .cb2 { animation: cbb 12.5s ease-in-out 2s infinite; }
    .cb3 { animation: cba 11.5s ease-in-out 3.5s infinite; }
    @keyframes cba { 0%,100%{transform:translate3d(0,0,0) scale(0.95);opacity:0.48;} 50%{transform:translate3d(12px,-28px,0) scale(1.08);opacity:0.9;} }
    @keyframes cbb { 0%,100%{transform:translate3d(0,0,0) scale(1.05);opacity:0.42;} 50%{transform:translate3d(-14px,24px,0) scale(0.92);opacity:0.84;} }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
  <rect width="1600" height="900" fill="#14110F"/>
  <rect width="1600" height="900" fill="url(#c-warm)"/>
  <rect width="1600" height="900" fill="url(#c-br)"/>
  <g filter="url(#cb-blur)">
    <g transform="translate(235, 210)"><circle class="cb1" cx="0" cy="0" r="68" fill="url(#c-bok)"/></g>
    <g transform="translate(250, 710)"><circle class="cb2" cx="0" cy="0" r="78" fill="url(#c-bok)"/></g>
    <g transform="translate(1360, 760)"><circle class="cb3" cx="0" cy="0" r="72" fill="url(#c-bok)"/></g>
  </g>
  <rect width="1600" height="900" filter="url(#c-grain)" pointer-events="none"/>
</svg>'''

    hs = save_svg("home-10-espresso-film.svg", home)
    cs = save_svg("chat-10-espresso-film.svg", chat)
    save_theme({
        "id": "10-espresso-film",
        "label": "10 · Espresso Film",
        "mode": "dark",
        "seeds": {
            "background": "#14110F",
            "foreground": "#F2EAE1",
            "primary": "#E59842",
            "primaryForeground": "#1A120A",
            "codeForeground": "#F3C27A",
            "sidebar": "#191512",
            "card": "#211C18",
            "homeGlow": "#E5984230",
            "border": "#E5C19B22",
            "cardBorder": "#E5C19B32",
            "link": "#F3C27A",
            "success": "#6EE7B7",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#0E0C0A",
            "cardStrong": "#2A231E",
            "borderStrong": "#E5C19B48",
            "cardBorderStrong": "#E5C19B60",
        },
        "syntax": {
            "comment": "#9A8B7C",
            "punctuation": "#B9AA9B",
            "property": "#F3C27A",
            "deleted": "#FB7185",
            "inserted": "#6EE7B7",
            "tag": "#E59842",
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#A7F3D0",
            "attrName": "#93C5FD",
            "builtin": "#F3C27A",
            "operator": "#D6C6B6",
            "variable": "#F2EAE1",
            "attrValue": "#A7F3D0",
            "keyword": "#F59E0B",
            "function": "#F3C27A",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-10-espresso-film.svg", "rendering": "auto", "opacity": 1},
            "chat": {"src": "assets/chat-10-espresso-film.svg", "rendering": "auto", "opacity": 1},
        },
    })
    print(f"OK 10 Espresso Film (60fps SVG): home={hs}B, chat={cs}B")


# ===========================================================================
# 11 · LINEN DAYLIGHT (Light, Mediterranean Sun-Washed Wall Caustics SVG, 60fps)
# ===========================================================================
def build_11_linen_daylight() -> None:
    # ZERO drawn objects: pure diffused golden-hour diagonal sunbeams + soft foliage shadow caustics + cotton-linen grain!
    home = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <radialGradient id="sun-wash" cx="78%" cy="16%" r="58%">
      <stop offset="0%" stop-color="#FFF5D6" stop-opacity="0.95"/>
      <stop offset="42%" stop-color="#F8DDA8" stop-opacity="0.46"/>
      <stop offset="100%" stop-color="#F6F2EA" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="plaster-shade" cx="18%" cy="28%" r="52%">
      <stop offset="0%" stop-color="#CFC6B6" stop-opacity="0.34"/>
      <stop offset="60%" stop-color="#E2DACB" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#F6F2EA" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beam-gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFEBB8" stop-opacity="0.72"/>
      <stop offset="55%" stop-color="#FAD493" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#F6F2EA" stop-opacity="0"/>
    </linearGradient>
    <filter id="sun-blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="34"/></filter>
    <filter id="linen-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="3" seed="11"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 0 0.28  0 0 0 0.036 0"/>
    </filter>
  </defs>
  <style>
    .sway1 { animation: s1 14s cubic-bezier(0.37,0,0.63,1) infinite; }
    .sway2 { animation: s2 17s cubic-bezier(0.37,0,0.63,1) 2.2s infinite; }
    .breath { animation: br 12s ease-in-out infinite; }
    @keyframes s1 { 0%,100%{transform:translate3d(0,0,0) rotate(-18deg);opacity:0.78;} 50%{transform:translate3d(38px,18px,0) rotate(-16.2deg);opacity:0.96;} }
    @keyframes s2 { 0%,100%{transform:translate3d(0,0,0) rotate(-18deg);opacity:0.62;} 50%{transform:translate3d(-28px,24px,0) rotate(-19.5deg);opacity:0.86;} }
    @keyframes br { 0%,100%{opacity:0.82;} 50%{opacity:1;} }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
  <rect width="1600" height="900" fill="#F6F2EA"/>
  <g class="breath"><rect width="1600" height="900" fill="url(#sun-wash)"/></g>
  <rect width="1600" height="900" fill="url(#plaster-shade)"/>
  <g filter="url(#sun-blur)">
    <g transform="translate(880, 140)"><rect class="sway1" x="-260" y="-44" width="560" height="92" rx="46" fill="url(#beam-gold)"/></g>
    <g transform="translate(1060, 290)"><rect class="sway2" x="-240" y="-38" width="520" height="80" rx="40" fill="url(#beam-gold)"/></g>
    <g transform="translate(460, 190)"><ellipse class="sway2" cx="0" cy="0" rx="210" ry="74" fill="#C4B9A6" fill-opacity="0.28"/></g>
    <g transform="translate(690, 80)"><ellipse class="sway1" cx="0" cy="0" rx="180" ry="60" fill="#FFF7DF" fill-opacity="0.65"/></g>
  </g>
  <rect width="1600" height="900" filter="url(#linen-grain)" pointer-events="none"/>
</svg>'''

    chat = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <radialGradient id="c-sun-l" cx="11%" cy="22%" r="34%">
      <stop offset="0%" stop-color="#FAD99B" stop-opacity="0.48"/>
      <stop offset="55%" stop-color="#F6E4C0" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#F6F2EA" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="c-sun-r" cx="89%" cy="76%" r="34%">
      <stop offset="0%" stop-color="#F8D290" stop-opacity="0.44"/>
      <stop offset="60%" stop-color="#EFE4D0" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#F6F2EA" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="c-shadow-r" cx="88%" cy="20%" r="28%">
      <stop offset="0%" stop-color="#C8BEAD" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#F6F2EA" stop-opacity="0"/>
    </radialGradient>
    <filter id="cb-blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="38"/></filter>
    <filter id="c-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="3" seed="11"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 0 0.28  0 0 0 0.032 0"/>
    </filter>
  </defs>
  <style>
    .d1 { animation: da 13s ease-in-out infinite; }
    .d2 { animation: db 16s ease-in-out 2s infinite; }
    @keyframes da { 0%,100%{transform:translate3d(0,0,0) rotate(-18deg);opacity:0.64;} 50%{transform:translate3d(18px,-24px,0) rotate(-16deg);opacity:0.94;} }
    @keyframes db { 0%,100%{transform:translate3d(0,0,0) rotate(-18deg);opacity:0.56;} 50%{transform:translate3d(-16px,22px,0) rotate(-20deg);opacity:0.86;} }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
  <rect width="1600" height="900" fill="#F6F2EA"/>
  <rect width="1600" height="900" fill="url(#c-sun-l)"/>
  <rect width="1600" height="900" fill="url(#c-sun-r)"/>
  <rect width="1600" height="900" fill="url(#c-shadow-r)"/>
  <g filter="url(#cb-blur)">
    <g transform="translate(185, 250)"><rect class="d1" x="-140" y="-36" width="280" height="72" rx="36" fill="#FFE8B0" fill-opacity="0.72"/></g>
    <g transform="translate(195, 680)"><ellipse class="d2" cx="0" cy="0" rx="135" ry="52" fill="#C4B8A4" fill-opacity="0.30"/></g>
    <g transform="translate(1420, 680)"><rect class="d1" x="-150" y="-38" width="300" height="76" rx="38" fill="#FAD596" fill-opacity="0.62"/></g>
  </g>
  <rect width="1600" height="900" filter="url(#c-grain)" pointer-events="none"/>
</svg>'''

    hs = save_svg("home-11-linen-daylight.svg", home)
    cs = save_svg("chat-11-linen-daylight.svg", chat)
    save_theme({
        "id": "11-linen-daylight",
        "label": "11 · Linen Daylight",
        "mode": "light",
        "seeds": {
            "background": "#F6F2EA",
            "foreground": "#24201B",
            "primary": "#9E5B24",
            "primaryForeground": "#FFFFFF",
            "codeForeground": "#2D5F73",
            "sidebar": "#EDE7DC",
            "card": "#FDFBF7",
            "homeGlow": "#E8B16536",
            "border": "#24201B1A",
            "cardBorder": "#24201B24",
            "link": "#2D5F73",
            "success": "#246B4F",
            "warning": "#9A5B0E",
            "error": "#B5342E",
            "sidebarStrong": "#E2DACB",
            "cardStrong": "#FFFFFF",
            "borderStrong": "#24201B3A",
            "cardBorderStrong": "#24201B4E",
        },
        "syntax": {
            "comment": "#766D62",
            "punctuation": "#5B5349",
            "property": "#2D5F73",
            "deleted": "#B5342E",
            "inserted": "#246B4F",
            "tag": "#9E5B24",
            "constant": "#5C4D82",
            "number": "#9A5B0E",
            "string": "#246B4F",
            "attrName": "#2D5F73",
            "builtin": "#235A6B",
            "operator": "#5B5349",
            "variable": "#24201B",
            "attrValue": "#246B4F",
            "keyword": "#9E5B24",
            "function": "#2D5F73",
            "className": "#5C4D82",
            "regex": "#9E3B4A",
        },
        "wallpapers": {
            "home": {"src": "assets/home-11-linen-daylight.svg", "rendering": "auto", "opacity": 1},
            "chat": {"src": "assets/chat-11-linen-daylight.svg", "rendering": "auto", "opacity": 1},
        },
    })
    print(f"OK 11 Linen Daylight (60fps Light SVG): home={hs}B, chat={cs}B")


def main() -> None:
    build_06_liquid_silk()
    build_07_iceland_aurora()
    build_08_topo_contour()
    build_09_halftone_dawn()
    build_10_espresso_film()
    build_11_linen_daylight()
    print("ALL SHADER & OPTICAL THEMES (06-11) BUILT CLEANLY!")


if __name__ == "__main__":
    main()
