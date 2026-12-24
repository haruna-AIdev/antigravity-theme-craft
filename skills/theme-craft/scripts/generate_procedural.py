"""Procedural theme generator for text-only custom requests (no input image needed).

Bundled inside skills/theme-craft/scripts/ so users can craft custom themes
even from pure text instructions (choosing Dark/Light, Animated/Static, and
any custom color palette):
  - optical : 60fps pure optical darkroom bokeh or sunlit plaster SVG (~3 KiB, zero drawn objects)
  - silk    : smooth HD flowing optical silk (1280x720 animated WebP or static HD WebP)
  - aurora  : polar aurora borealis curtains over starry sky (1280x720 animated or static WebP)

Example:
    python generate_procedural.py --style optical --mode dark --bg "#12161F" --accent "#4FA8D8" \
        --id midnight-studio --label "Midnight Studio" --target-plugin ~/.gemini/config/plugins/antigravity-theme-craft
"""

from __future__ import annotations

import argparse
import colorsys
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def mix_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(round(a[i] * (1.0 - t) + b[i] * t)) for i in range(3))


def rel_lum(rgb: tuple[int, int, int]) -> float:
    vals = []
    for c in rgb:
        s = c / 255.0
        vals.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1, l2 = rel_lum(c1), rel_lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, clamp(l), clamp(s))
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def tune_contrast(h: float, s: float, bg: tuple[int, int, int], is_dark: bool, min_ratio: float) -> tuple[int, int, int]:
    lo, hi = (0.52, 0.88) if is_dark else (0.14, 0.46)
    best = hsl_to_rgb(h, s, hi if is_dark else lo)
    for i in range(40):
        t = i / 39.0
        l = (lo + (hi - lo) * t) if is_dark else (hi - (hi - lo) * t)
        cand = hsl_to_rgb(h, s, l)
        if contrast_ratio(cand, bg) >= min_ratio:
            return cand
        best = cand
    return best


def build_palette(mode: str, bg_hex: str | None, accent_hex: str | None):
    is_dark = mode == "dark"
    accent = hex_to_rgb(accent_hex) if accent_hex else ((96, 165, 250) if is_dark else (37, 99, 235))
    ah, _, asat = colorsys.rgb_to_hls(accent[0] / 255.0, accent[1] / 255.0, accent[2] / 255.0)
    asat = clamp(asat, 0.42, 0.80)
    bg = hex_to_rgb(bg_hex) if bg_hex else (hsl_to_rgb(ah, 0.24, 0.065) if is_dark else hsl_to_rgb(ah, 0.20, 0.955))

    if is_dark:
        fg = mix_rgb((242, 245, 249), hsl_to_rgb(ah, 0.2, 0.92), 0.25)
        sidebar = mix_rgb(bg, (255, 255, 255), 0.03)
        card = mix_rgb(bg, (255, 255, 255), 0.06)
        primary = tune_contrast(ah, asat, bg, True, 5.4)
        pri_fg = (12, 14, 18) if contrast_ratio((12, 14, 18), primary) >= contrast_ratio((250, 250, 252), primary) else (250, 250, 252)
        code_fg = tune_contrast((ah + 0.07) % 1.0, min(asat, 0.72), bg, True, 6.0)
        link = tune_contrast((ah - 0.04) % 1.0, min(asat, 0.76), bg, True, 5.8)
        comm = tune_contrast(ah, 0.16, bg, True, 4.2)
        b_base = rgb_to_hex(hsl_to_rgb(ah, 0.35, 0.76))
        seeds = {
            "background": rgb_to_hex(bg), "foreground": rgb_to_hex(fg),
            "primary": rgb_to_hex(primary), "primaryForeground": rgb_to_hex(pri_fg),
            "codeForeground": rgb_to_hex(code_fg), "sidebar": rgb_to_hex(sidebar),
            "card": rgb_to_hex(card), "homeGlow": f"{rgb_to_hex(primary)}32",
            "border": f"{b_base}24", "cardBorder": f"{b_base}36", "link": rgb_to_hex(link),
            "success": "#4ADE80", "warning": "#FBBF24", "error": "#FB7185",
            "sidebarStrong": rgb_to_hex(mix_rgb(bg, (0, 0, 0), 0.28)),
            "cardStrong": rgb_to_hex(mix_rgb(bg, (255, 255, 255), 0.10)),
            "borderStrong": f"{b_base}4C", "cardBorderStrong": f"{b_base}62",
        }
        syntax = {
            "comment": rgb_to_hex(comm), "punctuation": rgb_to_hex(mix_rgb(comm, fg, 0.4)),
            "property": rgb_to_hex(code_fg), "deleted": "#FB7185", "inserted": "#4ADE80",
            "tag": rgb_to_hex(primary), "constant": "#FDE68A", "number": "#FDBA74",
            "string": "#86EFAC", "attrName": "#93C5FD", "builtin": "#67E8F9",
            "operator": "#C4B5FD", "variable": rgb_to_hex(fg), "attrValue": "#86EFAC",
            "keyword": rgb_to_hex(link), "function": rgb_to_hex(code_fg),
            "className": "#FDE68A", "regex": "#FDA4AF",
        }
    else:
        fg = mix_rgb((18, 24, 34), hsl_to_rgb(ah, 0.22, 0.14), 0.30)
        sidebar = mix_rgb(bg, (0, 0, 0), 0.04)
        card = mix_rgb(bg, (255, 255, 255), 0.72)
        primary = tune_contrast(ah, asat, bg, False, 5.2)
        pri_fg = (255, 255, 255) if contrast_ratio((255, 255, 255), primary) >= contrast_ratio((16, 20, 26), primary) else (16, 20, 26)
        code_fg = tune_contrast((ah + 0.05) % 1.0, min(asat, 0.68), bg, False, 5.8)
        link = tune_contrast((ah - 0.03) % 1.0, min(asat, 0.70), bg, False, 5.6)
        comm = tune_contrast(ah, 0.16, bg, False, 4.2)
        b_base = rgb_to_hex(hsl_to_rgb(ah, 0.30, 0.24))
        seeds = {
            "background": rgb_to_hex(bg), "foreground": rgb_to_hex(fg),
            "primary": rgb_to_hex(primary), "primaryForeground": rgb_to_hex(pri_fg),
            "codeForeground": rgb_to_hex(code_fg), "sidebar": rgb_to_hex(sidebar),
            "card": rgb_to_hex(card), "homeGlow": f"{rgb_to_hex(primary)}28",
            "border": f"{b_base}1C", "cardBorder": f"{b_base}28", "link": rgb_to_hex(link),
            "success": "#1B6B4F", "warning": "#9A5B0E", "error": "#B5342E",
            "sidebarStrong": rgb_to_hex(mix_rgb(bg, (0, 0, 0), 0.09)),
            "cardStrong": "#FFFFFF", "borderStrong": f"{b_base}3E", "cardBorderStrong": f"{b_base}54",
        }
        syntax = {
            "comment": rgb_to_hex(comm), "punctuation": rgb_to_hex(mix_rgb(comm, fg, 0.35)),
            "property": rgb_to_hex(code_fg), "deleted": "#B5342E", "inserted": "#1B6B4F",
            "tag": rgb_to_hex(primary), "constant": "#4B4E8C", "number": "#9A5B0E",
            "string": "#1E6650", "attrName": rgb_to_hex(link), "builtin": "#195A6B",
            "operator": rgb_to_hex(mix_rgb(comm, fg, 0.35)), "variable": rgb_to_hex(fg),
            "attrValue": "#1E6650", "keyword": rgb_to_hex(primary),
            "function": rgb_to_hex(code_fg), "className": "#4B4E8C", "regex": "#9E3B4A",
        }
    return bg, ah, asat, seeds, syntax


def build_optical_svgs(bg: tuple[int, int, int], ah: float, asat: float, is_dark: bool, animated: bool) -> tuple[str, str]:
    bg_hex = rgb_to_hex(bg)
    c1 = rgb_to_hex(hsl_to_rgb(ah, min(asat + 0.1, 0.85), 0.62 if is_dark else 0.78))
    c2 = rgb_to_hex(hsl_to_rgb((ah + 0.09) % 1.0, min(asat, 0.78), 0.56 if is_dark else 0.82))
    c3 = rgb_to_hex(hsl_to_rgb((ah - 0.08) % 1.0, min(asat, 0.72), 0.66 if is_dark else 0.85))
    grain_r, grain_g, grain_b, grain_a = (0.94, 0.90, 0.85, 0.042) if is_dark else (0.38, 0.35, 0.30, 0.032)
    anim_css = """
    .g1 { animation: f1 11s ease-in-out infinite; }
    .g2 { animation: f2 14s ease-in-out 1.5s infinite; }
    .g3 { animation: f1 13s ease-in-out 3s infinite; }
    @keyframes f1 { 0%,100%{transform:translate3d(0,0,0) scale(0.95);opacity:0.55;} 50%{transform:translate3d(26px,-34px,0) scale(1.08);opacity:0.95;} }
    @keyframes f2 { 0%,100%{transform:translate3d(0,0,0) scale(1.05);opacity:0.48;} 50%{transform:translate3d(-28px,26px,0) scale(0.93);opacity:0.88;} }
    """ if animated else ""

    home = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <radialGradient id="w1" cx="72%" cy="18%" r="52%"><stop offset="0%" stop-color="{c1}" stop-opacity="0.42"/><stop offset="60%" stop-color="{c2}" stop-opacity="0.14"/><stop offset="100%" stop-color="{bg_hex}" stop-opacity="0"/></radialGradient>
    <radialGradient id="w2" cx="22%" cy="22%" r="46%"><stop offset="0%" stop-color="{c3}" stop-opacity="0.34"/><stop offset="100%" stop-color="{bg_hex}" stop-opacity="0"/></radialGradient>
    <radialGradient id="orb" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="{c1}" stop-opacity="0.58"/><stop offset="62%" stop-color="{c2}" stop-opacity="0.18"/><stop offset="100%" stop-color="{bg_hex}" stop-opacity="0"/></radialGradient>
    <filter id="bl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="24"/></filter>
    <filter id="gr" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.76" numOctaves="3" seed="17"/><feColorMatrix type="matrix" values="0 0 0 0 {grain_r}  0 0 0 0 {grain_g}  0 0 0 0 {grain_b}  0 0 0 {grain_a} 0"/></filter>
  </defs>
  <style>{anim_css}@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}</style>
  <rect width="1600" height="900" fill="{bg_hex}"/>
  <rect width="1600" height="900" fill="url(#w1)"/>
  <rect width="1600" height="900" fill="url(#w2)"/>
  <g filter="url(#bl)">
    <g transform="translate(480,210)"><circle class="g1" cx="0" cy="0" r="110" fill="url(#orb)"/></g>
    <g transform="translate(990,170)"><circle class="g2" cx="0" cy="0" r="135" fill="url(#orb)"/></g>
    <g transform="translate(760,290)"><circle class="g3" cx="0" cy="0" r="95" fill="url(#orb)"/></g>
  </g>
  <rect width="1600" height="900" filter="url(#gr)" pointer-events="none"/>
</svg>'''

    chat = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <radialGradient id="cl" cx="12%" cy="20%" r="34%"><stop offset="0%" stop-color="{c1}" stop-opacity="0.34"/><stop offset="100%" stop-color="{bg_hex}" stop-opacity="0"/></radialGradient>
    <radialGradient id="cr" cx="89%" cy="80%" r="34%"><stop offset="0%" stop-color="{c2}" stop-opacity="0.30"/><stop offset="100%" stop-color="{bg_hex}" stop-opacity="0"/></radialGradient>
    <radialGradient id="co" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="{c3}" stop-opacity="0.40"/><stop offset="100%" stop-color="{bg_hex}" stop-opacity="0"/></radialGradient>
    <filter id="cb" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="28"/></filter>
    <filter id="cg" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.76" numOctaves="3" seed="17"/><feColorMatrix type="matrix" values="0 0 0 0 {grain_r}  0 0 0 0 {grain_g}  0 0 0 0 {grain_b}  0 0 0 {grain_a * 0.85} 0"/></filter>
  </defs>
  <style>{anim_css}@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}</style>
  <rect width="1600" height="900" fill="{bg_hex}"/>
  <rect width="1600" height="900" fill="url(#cl)"/>
  <rect width="1600" height="900" fill="url(#cr)"/>
  <g filter="url(#cb)">
    <g transform="translate(215,240)"><circle class="g1" cx="0" cy="0" r="88" fill="url(#co)"/></g>
    <g transform="translate(230,700)"><circle class="g2" cx="0" cy="0" r="95" fill="url(#co)"/></g>
    <g transform="translate(1390,720)"><circle class="g3" cx="0" cy="0" r="92" fill="url(#co)"/></g>
  </g>
  <rect width="1600" height="900" filter="url(#cg)" pointer-events="none"/>
</svg>'''
    ET.fromstring(home.encode("utf-8"))
    ET.fromstring(chat.encode("utf-8"))
    return home, chat


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3.0 - 2.0 * t)


def render_silk_webp(bg: tuple[int, int, int], ah: float, asat: float, is_dark: bool, animated: bool, home_path: Path, chat_path: Path) -> None:
    """Pure-Python smooth optical silk shader (works with Pillow only, zero external deps)."""
    W, H = (960, 540) if animated else (1280, 720)
    N = 48 if animated else 1
    c1 = hsl_to_rgb(ah, min(asat + 0.12, 0.88), 0.46 if is_dark else 0.72)
    c2 = hsl_to_rgb((ah + 0.10) % 1.0, min(asat + 0.06, 0.82), 0.40 if is_dark else 0.76)
    c3 = hsl_to_rgb((ah + 0.22) % 1.0, min(asat, 0.78), 0.48 if is_dark else 0.80)

    # Render at 1/2 resolution for speed then smooth Lanczos upscale -> naturally buttery zero-block gradients!
    rw, rh = W // 2, H // 2
    home_frames, chat_frames = [], []
    chat_veil = [0.0] * (rw * rh)
    home_fade = [0.0] * (rw * rh)
    for y in range(rh):
        ny = y / float(rh - 1)
        hf = 1.0 - smoothstep(0.36, 0.74, ny)
        for x in range(rw):
            nx = x / float(rw - 1)
            k = 0.0 if nx <= 0.12 else (smoothstep(0.12, 0.25, nx) if nx < 0.25 else (1.0 if nx <= 0.75 else (1.0 - smoothstep(0.75, 0.88, nx) if nx < 0.88 else 0.0)))
            chat_veil[y * rw + x] = 0.34 + (0.92 - 0.34) * k
            home_fade[y * rw + x] = hf

    for f in range(N):
        th = (2.0 * math.pi * f) / max(1, N)
        sT, cT = math.sin(th), math.cos(th)
        h_buf = bytearray(rw * rh * 3)
        c_buf = bytearray(rw * rh * 3)
        p = 0
        for y in range(rh):
            ny = y / float(rh)
            for x in range(rw):
                nx = x / float(rw)
                px = nx * 2.2 + ny * 0.8
                py = ny * 2.0 - nx * 0.65
                w1 = math.sin(px * 1.5 + 0.45 * sT) * math.cos(py * 1.3 - 0.45 * cT)
                w2 = math.sin(py * 2.1 - px * 1.0 + 0.55 * cT + 1.1 * w1)
                fold = 0.5 + 0.5 * math.sin(px * 1.8 + py * 1.2 - th + 1.4 * w2)
                hm = 0.5 + 0.5 * math.sin(nx * 2.4 - ny * 1.2 + 0.8 * w1 - 0.5 * th)
                if hm < 0.55:
                    t = hm / 0.55
                    r, g, b = c1[0] + (c2[0] - c1[0]) * t, c1[1] + (c2[1] - c1[1]) * t, c1[2] + (c2[2] - c1[2]) * t
                else:
                    t = (hm - 0.55) / 0.45
                    r, g, b = c2[0] + (c3[0] - c2[0]) * t, c2[1] + (c3[1] - c2[1]) * t, c2[2] + (c3[2] - c2[2]) * t
                shade = 0.80 + 0.20 * fold
                spec = (fold ** 4.0) * (0.35 if is_dark else 0.55)
                hi_col = 255.0 if not is_dark else 235.0
                r = r * shade + (hi_col - r * shade) * spec
                g = g * shade + (hi_col - g * shade) * spec
                b = b * shade + (hi_col - b * shade) * spec
                idx = y * rw + x
                hf = home_fade[idx]
                h_buf[p] = int(clamp(bg[0] + (r - bg[0]) * hf, 0, 255))
                h_buf[p + 1] = int(clamp(bg[1] + (g - bg[1]) * hf, 0, 255))
                h_buf[p + 2] = int(clamp(bg[2] + (b - bg[2]) * hf, 0, 255))
                cv = chat_veil[idx]
                kp = 1.0 - cv
                c_buf[p] = int(clamp(bg[0] * cv + r * kp, 0, 255))
                c_buf[p + 1] = int(clamp(bg[1] * cv + g * kp, 0, 255))
                c_buf[p + 2] = int(clamp(bg[2] * cv + b * kp, 0, 255))
                p += 3
        home_frames.append(Image.frombytes("RGB", (rw, rh), bytes(h_buf)).resize((W, H), Image.Resampling.LANCZOS))
        chat_frames.append(Image.frombytes("RGB", (rw, rh), bytes(c_buf)).resize((W, H), Image.Resampling.LANCZOS))

    for frames, dest in [(home_frames, home_path), (chat_frames, chat_path)]:
        if len(frames) == 1:
            frames[0].save(dest, format="WEBP", quality=95, method=5)
        else:
            frames[0].save(dest, format="WEBP", save_all=True, append_images=frames[1:], duration=110, loop=0, quality=95, method=4)


def main() -> None:
    p = argparse.ArgumentParser(description="Generate a custom procedural Antigravity theme from text preferences (no input image needed).")
    p.add_argument("--style", choices=("optical", "silk"), default="optical")
    p.add_argument("--mode", choices=("dark", "light"), default="dark")
    p.add_argument("--bg", help="Optional background hex, e.g. #12161F")
    p.add_argument("--accent", help="Optional accent hex, e.g. #4FA8D8")
    p.add_argument("--static", action="store_true", help="Disable animation")
    p.add_argument("--id", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--target-plugin", type=Path, required=True)
    args = p.parse_args()

    bg, ah, asat, seeds, syntax = build_palette(args.mode, args.bg, args.accent)
    is_dark = args.mode == "dark"
    animated = not args.static
    assets = args.target_plugin / "assets"
    themes = args.target_plugin / "themes"
    assets.mkdir(parents=True, exist_ok=True)
    themes.mkdir(parents=True, exist_ok=True)

    if args.style == "optical":
        h_svg, c_svg = build_optical_svgs(bg, ah, asat, is_dark, animated)
        h_rel, c_rel = f"assets/home-{args.id}.svg", f"assets/chat-{args.id}.svg"
        (args.target_plugin / h_rel).write_text(h_svg, encoding="utf-8")
        (args.target_plugin / c_rel).write_text(c_svg, encoding="utf-8")
    else:
        h_rel, c_rel = f"assets/home-{args.id}.webp", f"assets/chat-{args.id}.webp"
        render_silk_webp(bg, ah, asat, is_dark, animated, args.target_plugin / h_rel, args.target_plugin / c_rel)

    doc = {
        "id": args.id,
        "label": args.label,
        "mode": args.mode,
        "seeds": seeds,
        "syntax": syntax,
        "wallpapers": {
            "home": {"src": h_rel, "rendering": "auto", "opacity": 1},
            "chat": {"src": c_rel, "rendering": "auto", "opacity": 1},
        },
    }
    (themes / f"{args.id}.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK generated procedural [{args.mode}/{args.style}/{'animated' if animated else 'static'}] {args.label} -> {args.target_plugin}")


if __name__ == "__main__":
    main()
