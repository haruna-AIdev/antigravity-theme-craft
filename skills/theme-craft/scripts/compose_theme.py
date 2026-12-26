"""One-click local image/GIF/WebP -> Antigravity native /theme synthesizer (v6).

Lives inside skills/theme-craft/scripts/ so installing the plugin OR standalone
skill gives the complete Pillow-only theme pipeline with:
  - Smart auto-routing (--layout auto, --mode auto, --motion auto)
  - Two verified Chat layout grammars:
      1. full-bleed-veil (全幅留白窗): Unbroken 16:9 artwork with smooth
         reading-well veil (center ~93% calm for AAA wide-table readability,
         outer margins ~50% gallery view).
      2. edge-diorama (边缘微景): Spotless reading & wide-table zone (21.5%..79.5%)
         with 1:1 native aspect ratio vignette tucked in left pocket (9.5%..21.0%).
  - Poetic living micro-motion presets for static paintings/photos:
      none | breeze | shimmer | mist | stardust | auto
  - Side-by-side comparison mode (--both-variants): generates both the
      gentle animated edition and serene static HD edition for user selection.
"""

from __future__ import annotations

import argparse
from collections import deque
import colorsys
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps


# ---------------------------------------------------------------------------
# Color & WCAG AA/AAA Mathematics
# ---------------------------------------------------------------------------

def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rel_lum(rgb: tuple[int, int, int]) -> float:
    vals = []
    for c in rgb:
        s = c / 255.0
        vals.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1, l2 = rel_lum(c1), rel_lum(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def mix_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(round(a[i] * (1.0 - t) + b[i] * t)) for i in range(3))


def hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, clamp(l), clamp(s))
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def tune_contrast(h: float, s: float, target_bg: tuple[int, int, int], is_dark: bool, min_ratio: float) -> tuple[int, int, int]:
    lo, hi = (0.50, 0.90) if is_dark else (0.12, 0.48)
    best = hsl_to_rgb(h, s, hi if is_dark else lo)
    for step in range(40):
        t = step / 39.0
        l = (lo + (hi - lo) * t) if is_dark else (hi - (hi - lo) * t)
        cand = hsl_to_rgb(h, s, l)
        if contrast_ratio(cand, target_bg) >= min_ratio:
            return cand
        best = cand
    return best


def analyze_artwork_palette(im: Image.Image, mode_arg: str, bg_override: str | None, accent_override: str | None = None):
    small = im.convert("RGB").resize((96, 54), Image.Resampling.BILINEAR)
    pixels = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())

    lums = sorted(rel_lum(p) for p in pixels)
    med_lum = lums[len(lums) // 2]
    is_dark = (med_lum < 0.28) if mode_arg == "auto" else (mode_arg == "dark")

    w, h_px = small.size
    edge_px = [small.getpixel((x, 0)) for x in range(w)] + [small.getpixel((x, h_px - 1)) for x in range(w)]
    avg_edge = tuple(int(sum(p[i] for p in edge_px) / len(edge_px)) for i in range(3))
    eh, el, es = colorsys.rgb_to_hls(avg_edge[0] / 255.0, avg_edge[1] / 255.0, avg_edge[2] / 255.0)

    if bg_override:
        bg = hex_to_rgb(bg_override)
    else:
        bg = hsl_to_rgb(eh, min(es * 0.45, 0.24), 0.065) if is_dark else hsl_to_rgb(eh, min(es * 0.45, 0.22), 0.935)

    bins = [0.0] * 36
    sat_sum = [0.0] * 36
    for r, g, b in pixels:
        ph, pl, ps = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
        if 0.14 < pl < 0.86 and ps > 0.16:
            idx = int(ph * 36) % 36
            weight = ps * (1.0 - abs(pl - 0.5) * 1.4)
            bins[idx] += weight
            sat_sum[idx] += ps * weight

    if accent_override:
        ar, ag, ab = hex_to_rgb(accent_override)
        acc_h, _, acc_s = colorsys.rgb_to_hls(ar / 255.0, ag / 255.0, ab / 255.0)
        acc_s = clamp(acc_s, 0.40, 0.80)
    else:
        best_bin = max(range(36), key=lambda i: bins[i])
        if bins[best_bin] > 0.01:
            acc_h = (best_bin + 0.5) / 36.0
            acc_s = clamp(sat_sum[best_bin] / bins[best_bin], 0.42, 0.78)
        else:
            acc_h, acc_s = (0.58, 0.55)

    if is_dark:
        fg = mix_rgb((242, 244, 248), hsl_to_rgb(acc_h, 0.18, 0.92), 0.25)
        sidebar = mix_rgb(bg, (255, 255, 255), 0.03)
        card = mix_rgb(bg, (255, 255, 255), 0.055)
        sidebar_strong = mix_rgb(bg, (0, 0, 0), 0.28)
        card_strong = mix_rgb(bg, (255, 255, 255), 0.095)
        primary = tune_contrast(acc_h, acc_s, bg, True, 5.2)
        dark_ink, light_ink = (12, 14, 18), (250, 250, 252)
        pri_fg = dark_ink if contrast_ratio(dark_ink, primary) >= contrast_ratio(light_ink, primary) else light_ink
        code_fg = tune_contrast((acc_h + 0.08) % 1.0, min(acc_s, 0.72), bg, True, 6.2)
        link = tune_contrast((acc_h - 0.05) % 1.0, min(acc_s, 0.76), bg, True, 5.8)
        comment = tune_contrast(eh, 0.16, bg, True, 4.2)
        border_base = rgb_to_hex(hsl_to_rgb(acc_h, 0.35, 0.76))
        seeds = {
            "background": rgb_to_hex(bg),
            "foreground": rgb_to_hex(fg),
            "primary": rgb_to_hex(primary),
            "primaryForeground": rgb_to_hex(pri_fg),
            "codeForeground": rgb_to_hex(code_fg),
            "sidebar": rgb_to_hex(sidebar),
            "card": rgb_to_hex(card),
            "homeGlow": f"{rgb_to_hex(primary)}34",
            "border": f"{border_base}24",
            "cardBorder": f"{border_base}34",
            "link": rgb_to_hex(link),
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": rgb_to_hex(sidebar_strong),
            "cardStrong": rgb_to_hex(card_strong),
            "borderStrong": f"{border_base}4C",
            "cardBorderStrong": f"{border_base}60",
        }
        syntax = {
            "comment": rgb_to_hex(comment),
            "punctuation": rgb_to_hex(mix_rgb(comment, fg, 0.42)),
            "property": rgb_to_hex(code_fg),
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": rgb_to_hex(primary),
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#86EFAC",
            "attrName": "#93C5FD",
            "builtin": "#67E8F9",
            "operator": "#C4B5FD",
            "variable": rgb_to_hex(fg),
            "attrValue": "#86EFAC",
            "keyword": rgb_to_hex(link),
            "function": rgb_to_hex(code_fg),
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        }
    else:
        fg = mix_rgb((20, 26, 34), hsl_to_rgb(acc_h, 0.22, 0.14), 0.35)
        sidebar = mix_rgb(bg, (0, 0, 0), 0.045)
        card = mix_rgb(bg, (255, 255, 255), 0.62)
        sidebar_strong = mix_rgb(bg, (0, 0, 0), 0.095)
        card_strong = "#FFFFFF"
        primary = tune_contrast(acc_h, acc_s, bg, False, 5.4)
        dark_ink, light_ink = (16, 20, 26), (252, 252, 250)
        pri_fg = light_ink if contrast_ratio(light_ink, primary) >= contrast_ratio(dark_ink, primary) else dark_ink
        code_fg = tune_contrast((acc_h + 0.06) % 1.0, min(acc_s, 0.65), bg, False, 5.8)
        link = tune_contrast((acc_h - 0.04) % 1.0, min(acc_s, 0.68), bg, False, 5.6)
        comment = tune_contrast(eh, 0.16, bg, False, 4.1)
        border_base = rgb_to_hex(hsl_to_rgb(acc_h, 0.32, 0.24))
        seeds = {
            "background": rgb_to_hex(bg),
            "foreground": rgb_to_hex(fg),
            "primary": rgb_to_hex(primary),
            "primaryForeground": rgb_to_hex(pri_fg),
            "codeForeground": rgb_to_hex(code_fg),
            "sidebar": rgb_to_hex(sidebar),
            "card": rgb_to_hex(card),
            "homeGlow": f"{rgb_to_hex(primary)}28",
            "border": f"{border_base}1E",
            "cardBorder": f"{border_base}28",
            "link": rgb_to_hex(link),
            "success": "#1B6B4F",
            "warning": "#9A5B0E",
            "error": "#B5342E",
            "sidebarStrong": rgb_to_hex(sidebar_strong),
            "cardStrong": card_strong,
            "borderStrong": f"{border_base}42",
            "cardBorderStrong": f"{border_base}56",
        }
        syntax = {
            "comment": rgb_to_hex(comment),
            "punctuation": rgb_to_hex(mix_rgb(comment, fg, 0.35)),
            "property": rgb_to_hex(code_fg),
            "deleted": "#B5342E",
            "inserted": "#1B6B4F",
            "tag": "#9E3E2E",
            "constant": "#4B4E8C",
            "number": "#9A5B0E",
            "string": "#1E6650",
            "attrName": rgb_to_hex(link),
            "builtin": "#195A6B",
            "operator": rgb_to_hex(mix_rgb(comment, fg, 0.35)),
            "variable": rgb_to_hex(fg),
            "attrValue": "#1E6650",
            "keyword": rgb_to_hex(primary),
            "function": rgb_to_hex(code_fg),
            "className": "#4B4E8C",
            "regex": "#9E3B4A",
        }

    assert contrast_ratio(hex_to_rgb(seeds["foreground"]), bg) >= 4.5
    assert contrast_ratio(hex_to_rgb(seeds["foreground"]), hex_to_rgb(seeds["card"])) >= 4.5
    assert contrast_ratio(hex_to_rgb(seeds["primaryForeground"]), hex_to_rgb(seeds["primary"])) >= 4.5
    return ("dark" if is_dark else "light"), bg, acc_h, seeds, syntax


# ---------------------------------------------------------------------------
# Smooth Masks & Compositing Engines (Grammar A & Grammar B)
# ---------------------------------------------------------------------------

def smoothstep(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_feather_mask(w: int, h: int, left=0, right=0, top=0, bottom=0) -> Image.Image:
    m = Image.new("L", (w, h), 255)
    px = m.load()
    for y in range(h):
        fy = 1.0
        if top > 0 and y < top:
            fy = min(fy, smoothstep(y / float(top)))
        if bottom > 0 and y >= h - bottom:
            fy = min(fy, smoothstep((h - 1 - y) / float(bottom)))
        for x in range(w):
            fx = 1.0
            if left > 0 and x < left:
                fx = min(fx, smoothstep(x / float(left)))
            if right > 0 and x >= w - right:
                fx = min(fx, smoothstep((w - 1 - x) / float(right)))
            px[x, y] = int(round(255 * fx * fy))
    return m


def make_reading_well_mask(w: int, h: int, veil_center: float, veil_edge: float) -> Image.Image:
    m = Image.new("L", (w, h), int(round(veil_center * 255)))
    px = m.load()
    hx = [0.0] * w
    for x in range(w):
        nx = x / float(w - 1)
        if nx <= 0.14:
            k = 0.0
        elif nx < 0.26:
            k = smoothstep((nx - 0.14) / 0.12)
        elif nx <= 0.74:
            k = 1.0
        elif nx < 0.86:
            k = 1.0 - smoothstep((nx - 0.74) / 0.12)
        else:
            k = 0.0
        hx[x] = veil_edge + (veil_center - veil_edge) * k

    for y in range(h):
        ny = y / float(h - 1)
        bottom_boost = 0.05 * smoothstep((ny - 0.82) / 0.18) if ny > 0.82 else 0.0
        for x in range(w):
            px[x, y] = int(round(clamp(hx[x] + bottom_boost, 0.0, 0.96) * 255))
    return m


def load_frames(path: Path, max_frames: int) -> tuple[list[Image.Image], int]:
    im = Image.open(path)
    nf = getattr(im, "n_frames", 1)
    if nf <= 1:
        return [im.convert("RGBA")], 100
    dur = int(im.info.get("duration") or 50)
    if nf > max_frames:
        idxs = [int(i * nf / max_frames) % nf for i in range(max_frames)]
        dur = max(35, int(round(dur * (nf / float(max_frames)))))
    else:
        idxs = list(range(nf))
    frames = []
    for idx in idxs:
        im.seek(idx)
        frames.append(im.convert("RGBA"))
    return frames, dur


def make_oval_vignette_mask(w: int, h: int, soft_margin: float = 0.24) -> Image.Image:
    """Smooth elliptical vignette so portrait pet/character photos blend softly instead of hard rectangles."""
    m = Image.new("L", (w, h), 0)
    px = m.load()
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    rx, ry = max(1.0, w / 2.0), max(1.0, h / 2.0)
    inner = 1.0 - clamp(soft_margin, 0.08, 0.45)
    for y in range(h):
        ny = (y - cy) / ry
        for x in range(w):
            nx = (x - cx) / rx
            # Superellipse (n=2.6) gives a gentle organic rounded-oval cushion
            d = (abs(nx) ** 2.6 + abs(ny) ** 2.6) ** (1.0 / 2.6)
            if d <= inner:
                a = 1.0
            elif d >= 1.0:
                a = 0.0
            else:
                a = 1.0 - smoothstep((d - inner) / (1.0 - inner))
            px[x, y] = int(round(255 * a))
    return m


# ---------------------------------------------------------------------------
# Procedural Sunlit Pastel Cloud Sky & Hand-Drawn Storybook Motifs (Zero IP)
# ---------------------------------------------------------------------------

def _pastel_sky_palette(bg: tuple[int, int, int], is_dark: bool):
    bh, bl, bs = colorsys.rgb_to_hls(bg[0] / 255.0, bg[1] / 255.0, bg[2] / 255.0)
    if not is_dark:
        sky_tint = hsl_to_rgb(bh, clamp(bs * 1.18 + 0.06, 0.22, 0.82), clamp(bl - 0.055, 0.78, 0.90))
        cloud_white = mix_rgb((255, 255, 255), bg, 0.10)
        home_glow = mix_rgb((255, 255, 255), bg, 0.30)
        lighter_chat = mix_rgb((255, 255, 255), bg, 0.44)
    else:
        sky_tint = hsl_to_rgb(bh, clamp(bs * 1.25 + 0.08, 0.24, 0.65), clamp(bl + 0.075, 0.10, 0.22))
        cloud_white = hsl_to_rgb(bh, clamp(bs * 0.60, 0.10, 0.35), clamp(bl + 0.18, 0.20, 0.34))
        home_glow = hsl_to_rgb(bh, clamp(bs * 0.75, 0.12, 0.40), clamp(bl + 0.11, 0.14, 0.26))
        lighter_chat = hsl_to_rgb(bh, clamp(bs * 0.60, 0.08, 0.32), clamp(bl + 0.06, 0.10, 0.20))
    return sky_tint, cloud_white, home_glow, lighter_chat


def _build_procedural_cloud_map(w: int, sh: int, seed: int = 42) -> Image.Image:
    """Pure-Pillow sunlit anime cumulus cloud luminance map (zero external files)."""
    gw, gh = 160, max(48, int(round(160 * sh / float(w))))
    grid = Image.new("L", (gw, gh), 0)
    px = grid.load()

    # Deterministic multi-octave harmonic fBM biased toward soft sunlit upper cumulus bands
    ph = [(seed * 1.37 + k * 2.13) % 6.28318 for k in range(6)]
    for y in range(gh):
        ny = y / float(max(1, gh - 1))
        # Stronger cloud puffs along upper/mid horizon (y=0.06..0.64), softer wispy ceiling above
        band = math.exp(-((ny - 0.38) ** 2) / 0.14) * 0.65 + (1.0 - ny) * 0.35
        for x in range(gw):
            nx = x / float(max(1, gw - 1))
            # Mirror-symmetric calm balance with subtle organic asymmetry
            u = nx * 6.28318
            v = ny * 6.28318
            n1 = 0.50 + 0.50 * math.cos(u * 1.35 + 0.4 * math.sin(v * 0.9 + ph[0]) + ph[1])
            n2 = 0.50 + 0.50 * math.sin(u * 2.75 - v * 1.45 + ph[2])
            n3 = 0.50 + 0.50 * math.cos(u * 4.80 + v * 2.60 + ph[3])
            n4 = 0.50 + 0.50 * math.sin(u * 7.60 - v * 4.20 + ph[4])
            # Fluffy sunlit horizon banks flanking left & right and billowing softly under center
            puff_l = math.exp(-(((nx - 0.18) / 0.26) ** 2 + ((ny - 0.36) / 0.32) ** 2))
            puff_r = math.exp(-(((nx - 0.82) / 0.26) ** 2 + ((ny - 0.34) / 0.30) ** 2))
            puff_c = math.exp(-(((nx - 0.50) / 0.22) ** 2 + ((ny - 0.52) / 0.22) ** 2))
            fbm = 0.42 * n1 + 0.28 * n2 + 0.18 * n3 + 0.12 * n4
            val = clamp(band * (0.48 * fbm + 0.52) + 0.32 * max(puff_l, puff_r) + 0.24 * puff_c - 0.28, 0.0, 1.0)
            val = smoothstep(val)
            px[x, y] = int(round(val * 255))

    cloud_map = grid.resize((w, sh), Image.Resampling.BICUBIC)
    cloud_map = cloud_map.filter(ImageFilter.GaussianBlur(radius=max(6, int(w * 0.011))))
    return cloud_map


def build_pastel_cloud_sky(
    w: int,
    h: int,
    bg: tuple[int, int, int],
    is_dark: bool,
    fade_start: float = 0.28,
    fade_end: float = 0.52,
    seed: int = 42,
) -> Image.Image:
    sky_tint, cloud_white, _, _ = _pastel_sky_palette(bg, is_dark)
    sh = int(round(h * 0.64))
    cloud_map = _build_procedural_cloud_map(w, sh, seed=seed)
    clear_sky = Image.new("RGB", (w, sh), sky_tint)
    clouds = Image.new("RGB", (w, sh), cloud_white)
    sky_panel = Image.composite(clouds, clear_sky, cloud_map)

    base = Image.new("RGB", (w, h), bg)
    vmask = Image.new("L", (w, sh), 255)
    vpx = vmask.load()
    y0 = int(h * fade_start)
    y1 = min(sh, int(h * fade_end))
    for y in range(sh):
        if y <= y0:
            a = 255
        elif y >= y1:
            a = 0
        else:
            t = 1.0 - (y - y0) / float(max(1, y1 - y0))
            a = int(round(255 * smoothstep(t)))
        for x in range(w):
            vpx[x, y] = a
    base.paste(sky_panel, (0, 0), vmask)
    return base


def build_chat_corner_cloud_mask(w: int, h: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    px = m.load()
    max_y = int(h * 0.44)
    max_x = int(w * 0.36)
    for y in range(max_y):
        ay = smoothstep(1.0 - max(0.0, (y - h * 0.16) / max(1.0, h * 0.28)))
        for x in range(max_x):
            ax = smoothstep(1.0 - max(0.0, (x - w * 0.15) / max(1.0, w * 0.21)))
            px[x, y] = int(round(220 * ax * ay))
    return m


def _cubic_bezier_pts(p0, p1, p2, p3, steps: int = 24):
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def _draw_storybook_leaf() -> Image.Image:
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    outline = (92, 102, 72, 245)
    fill_base = (188, 214, 134, 255)
    fill_light = (224, 240, 178, 220)

    # Plump storybook leaf contour (tip top-right -> rounded base bottom-left)
    upper = _cubic_bezier_pts((62, 194), (56, 108), (112, 54), (206, 52), 28)
    lower = _cubic_bezier_pts((206, 52), (202, 148), (146, 202), (62, 194), 28)
    poly = upper + lower[1:]
    d.polygon(poly, fill=fill_base)
    # Soft sunlit upper-half highlight inside the leaf
    hl = _cubic_bezier_pts((74, 180), (74, 118), (120, 74), (192, 66), 20) + _cubic_bezier_pts((192, 66), (144, 128), (108, 158), (74, 180), 20)
    d.polygon(hl, fill=fill_light)
    # Smooth thick storybook outline
    for i in range(len(poly) - 1):
        d.line([poly[i], poly[i + 1]], fill=outline, width=10, joint="curve")
    # Stem & delicate central vein + 2 side veins
    stem = _cubic_bezier_pts((38, 218), (52, 204), (58, 198), (64, 192), 10)
    d.line(stem, fill=outline, width=9, joint="curve")
    vein = _cubic_bezier_pts((64, 192), (108, 148), (150, 108), (192, 68), 20)
    d.line(vein, fill=outline, width=6, joint="curve")
    d.line([(106, 150), (96, 110)], fill=outline, width=5)
    d.line([(106, 150), (146, 160)], fill=outline, width=5)
    d.line([(142, 114), (134, 82)], fill=outline, width=5)
    d.line([(142, 114), (174, 122)], fill=outline, width=5)
    return im


def _draw_storybook_petal(fill_rgb=(255, 214, 232), outline_rgb=(176, 98, 128)) -> Image.Image:
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    outline = (*outline_rgb, 245)
    fill = (*fill_rgb, 255)
    inner = (*mix_rgb(fill_rgb, (255, 255, 255), 0.55), 210)
    # Cute notched sakura petal silhouette
    left_side = _cubic_bezier_pts((128, 214), (54, 174), (48, 92), (96, 52), 24)
    notch_l = _cubic_bezier_pts((96, 52), (112, 46), (120, 62), (128, 76), 12)
    notch_r = _cubic_bezier_pts((128, 76), (136, 62), (144, 46), (160, 52), 12)
    right_side = _cubic_bezier_pts((160, 52), (208, 92), (202, 174), (128, 214), 24)
    poly = left_side + notch_l[1:] + notch_r[1:] + right_side[1:]
    d.polygon(poly, fill=fill)
    d.ellipse((90, 96, 166, 176), fill=inner)
    for i in range(len(poly) - 1):
        d.line([poly[i], poly[i + 1]], fill=outline, width=9, joint="curve")
    d.line([(128, 206), (128, 146)], fill=(*outline_rgb, 140), width=5)
    return im


def _draw_storybook_star(fill_rgb=(255, 242, 178), outline_rgb=(184, 138, 66)) -> Image.Image:
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    outline = (*outline_rgb, 245)
    fill = (*fill_rgb, 255)
    # Four-point curved storybook twinkle star
    c1 = _cubic_bezier_pts((128, 30), (136, 108), (148, 120), (226, 128), 20)
    c2 = _cubic_bezier_pts((226, 128), (148, 136), (136, 148), (128, 226), 20)
    c3 = _cubic_bezier_pts((128, 226), (120, 148), (108, 136), (30, 128), 20)
    c4 = _cubic_bezier_pts((30, 128), (108, 120), (120, 108), (128, 30), 20)
    poly = c1 + c2[1:] + c3[1:] + c4[1:]
    d.polygon(poly, fill=fill)
    for i in range(len(poly) - 1):
        d.line([poly[i], poly[i + 1]], fill=outline, width=9, joint="curve")
    return im


def _draw_storybook_note(fill_rgb=(248, 206, 102), outline_rgb=(146, 98, 34), double: bool = False) -> Image.Image:
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    outline = (*outline_rgb, 248)
    fill = (*fill_rgb, 255)
    if not double:
        # Single playful eighth note
        d.line([(134, 184), (134, 54)], fill=outline, width=16)
        flag = _cubic_bezier_pts((134, 54), (186, 66), (206, 102), (176, 134), 20)
        d.line(flag, fill=outline, width=16, joint="curve")
        d.line([(134, 58), (134, 180)], fill=fill, width=6)
        d.ellipse((68, 152, 142, 208), fill=fill, outline=outline, width=10)
    else:
        # Cheerful beamed double eighth note
        beam = [(96, 68), (196, 48), (196, 78), (96, 98)]
        d.polygon(beam, fill=fill, outline=outline)
        d.line([(96, 68), (196, 48)], fill=outline, width=10)
        d.line([(96, 98), (196, 78)], fill=outline, width=10)
        d.line([(98, 72), (98, 188)], fill=outline, width=13)
        d.line([(194, 52), (194, 168)], fill=outline, width=13)
        d.ellipse((42, 160, 106, 208), fill=fill, outline=outline, width=9)
        d.ellipse((138, 140, 202, 188), fill=fill, outline=outline, width=9)
    return im


def _draw_storybook_peach() -> Image.Image:
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    outline = (138, 104, 136, 245)
    body_fill = (255, 242, 244, 255)
    blush = (255, 190, 208, 225)
    leaf_fill = (182, 218, 166, 255)
    # Tiny pastel leaf tucked at bottom-right of peach
    leaf = _cubic_bezier_pts((166, 188), (204, 174), (222, 196), (204, 220), 16) + _cubic_bezier_pts((204, 220), (180, 218), (168, 204), (166, 188), 16)
    d.polygon(leaf, fill=leaf_fill)
    for i in range(len(leaf) - 1):
        d.line([leaf[i], leaf[i + 1]], fill=outline, width=8, joint="curve")
    # Plump peach silhouette with cute pointed crown at top
    l_half = _cubic_bezier_pts((128, 44), (60, 74), (44, 154), (82, 198), 24)
    btm = _cubic_bezier_pts((82, 198), (104, 218), (152, 218), (174, 198), 18)
    r_half = _cubic_bezier_pts((174, 198), (212, 154), (196, 74), (128, 44), 24)
    poly = l_half + btm[1:] + r_half[1:]
    d.polygon(poly, fill=body_fill)
    # Soft rosy top blush inside peach
    d.ellipse((78, 66, 178, 158), fill=blush)
    d.ellipse((94, 118, 164, 198), fill=(255, 244, 246, 230))
    for i in range(len(poly) - 1):
        d.line([poly[i], poly[i + 1]], fill=outline, width=9, joint="curve")
    # Classic subtle peach crease curve
    crease = _cubic_bezier_pts((128, 48), (112, 92), (110, 146), (124, 198), 18)
    d.line(crease, fill=(*outline[:3], 175), width=6, joint="curve")
    return im


def _trim_rgba_sprite(im: Image.Image, pad: int = 8) -> Image.Image:
    bbox = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not bbox:
        return im
    cropped = im.crop(bbox)
    out = Image.new("RGBA", (cropped.width + 2 * pad, cropped.height + 2 * pad), (0, 0, 0, 0))
    out.paste(cropped, (pad, pad), cropped)
    return out


def render_motif_sprites(motif_style: str, acc_h: float, bg: tuple[int, int, int]) -> list[Image.Image]:
    """Return 3 RGBA sprites [left_primary, right_secondary, tiny_accent] for floating pastel animation."""
    if motif_style == "leaves":
        leaf = _trim_rgba_sprite(_draw_storybook_leaf())
        return [leaf, leaf, leaf]
    if motif_style == "petals":
        petal = _trim_rgba_sprite(_draw_storybook_petal((255, 212, 230), (176, 94, 126)))
        star = _trim_rgba_sprite(_draw_storybook_star((255, 244, 188), (190, 146, 78)))
        return [petal, star, petal]
    if motif_style == "notes":
        bh, _, _ = colorsys.rgb_to_hls(bg[0] / 255.0, bg[1] / 255.0, bg[2] / 255.0)
        # Mint/green palettes get cheerful trio pastel notes; cream/warm palettes get golden note + sparkle star
        if 0.30 <= bh <= 0.52:
            n1 = _trim_rgba_sprite(_draw_storybook_note((148, 196, 246), (62, 108, 168), double=True))
            n2 = _trim_rgba_sprite(_draw_storybook_note((246, 164, 194), (168, 72, 110), double=False))
            n3 = _trim_rgba_sprite(_draw_storybook_note((248, 214, 120), (156, 112, 34), double=False))
            return [n1, n2, n3]
        n1 = _trim_rgba_sprite(_draw_storybook_note((248, 206, 102), (146, 96, 30), double=False))
        star = _trim_rgba_sprite(_draw_storybook_star((255, 242, 176), (174, 124, 44)))
        return [n1, star, star]
    if motif_style == "peach":
        peach = _trim_rgba_sprite(_draw_storybook_peach())
        star = _trim_rgba_sprite(_draw_storybook_star((228, 232, 255), (118, 106, 186)))
        return [peach, star, star]
    # sparkles (universal accent-harmonized default)
    fill1 = hsl_to_rgb(acc_h, 0.55, 0.86)
    out1 = hsl_to_rgb(acc_h, 0.45, 0.44)
    fill2 = hsl_to_rgb((acc_h + 0.12) % 1.0, 0.50, 0.88)
    out2 = hsl_to_rgb((acc_h + 0.12) % 1.0, 0.42, 0.46)
    s1 = _trim_rgba_sprite(_draw_storybook_star(fill1, out1))
    s2 = _trim_rgba_sprite(_draw_storybook_petal(fill2, out2))
    return [s1, s2, s1]


def paste_motif(canvas_rgba: Image.Image, sprite: Image.Image, size_px: int, cx: float, cy: float, angle_deg: float, opacity: float = 0.90) -> None:
    sw = max(8, int(round(size_px)))
    sh = max(8, int(round(size_px * sprite.height / float(sprite.width))))
    sp = sprite.resize((sw, sh), Image.Resampling.LANCZOS)
    sp = sp.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    if opacity < 1.0:
        r, g, b, a = sp.split()
        a = a.point(lambda v: int(round(v * opacity)))
        sp = Image.merge("RGBA", (r, g, b, a))
    x0 = int(round(cx - sp.width / 2.0))
    y0 = int(round(cy - sp.height / 2.0))
    # Clip safely if partially near edges
    dx, dy = max(0, x0), max(0, y0)
    sx, sy = max(0, -x0), max(0, -y0)
    if dx < canvas_rgba.width and dy < canvas_rgba.height:
        canvas_rgba.alpha_composite(sp, dest=(dx, dy), source=(sx, sy))


def pad_and_ellipse_mask(src: Image.Image, pad_ratio: float = 0.08):
    """Add gentle border-color padding around stickers/GIFs so ears/edges never clip under soft oval feathering."""
    rgba = src.convert("RGBA")
    w, h = rgba.size
    pad = max(6, int(round(min(w, h) * pad_ratio)))
    # Check if already transparent around borders
    a_chan = rgba.getchannel("A")
    corners_alpha = [a_chan.getpixel((2, 2)), a_chan.getpixel((w - 3, 2)), a_chan.getpixel((2, h - 3)), a_chan.getpixel((w - 3, h - 3))]
    if min(corners_alpha) < 40:
        padded = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        padded.paste(rgba, (pad, pad), rgba)
        return padded, True
    rgb = rgba.convert("RGB")
    edge_samples = [rgb.getpixel((2, 2)), rgb.getpixel((w - 3, 2)), rgb.getpixel((2, h - 3)), rgb.getpixel((w - 3, h - 3))]
    fill = tuple(int(sum(c[i] for c in edge_samples) / 4) for i in range(3))
    padded = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (*fill, 255))
    padded.paste(rgba, (pad, pad))
    return padded, False


def harmonize_peek_rgba(peek_src: Image.Image) -> Image.Image:
    """Melt uniform outer background of a peeking portrait cleanly into alpha while protecting white faces inside outlines."""
    rgba = peek_src.convert("RGBA")
    w, h = rgba.size
    a_chan = rgba.getchannel("A")
    # Already has real transparency -> keep native alpha cleanly
    if a_chan.getpixel((2, 2)) < 40 and a_chan.getpixel((w - 3, 2)) < 40:
        return rgba

    # Sample top-left & top-center border color to detect uniform studio/white/pastel backing
    rgb = rgba.convert("RGB")
    rpx = rgb.load()
    samples = [rpx[2, 2], rpx[w // 4, 2], rpx[w // 2, 2], rpx[w - 3, 2], rpx[2, h // 4]]
    ref = tuple(int(sum(s[i] for s in samples) / len(samples)) for i in range(3))
    # Only run border-connected flood removal if top border looks genuinely uniform (not a busy photo)
    max_var = max(math.hypot(s[0] - ref[0], s[1] - ref[1], s[2] - ref[2]) for s in samples)
    if max_var > 44:
        return rgba

    tol = 40.0
    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def try_push(x: int, y: int):
        idx = y * w + x
        if visited[idx]:
            return
        c = rpx[x, y]
        if math.hypot(c[0] - ref[0], c[1] - ref[1], c[2] - ref[2]) <= tol:
            visited[idx] = 1
            bg_mask[idx] = 1
            q.append((x, y))

    for x in range(w):
        try_push(x, 0)
    for y in range(h):
        try_push(0, y)
        try_push(w - 1, y)

    while q:
        cx, cy = q.popleft()
        if cx > 0:
            try_push(cx - 1, cy)
        if cx + 1 < w:
            try_push(cx + 1, cy)
        if cy > 0:
            try_push(cx, cy - 1)
        if cy + 1 < h:
            try_push(cx, cy + 1)

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            if bg_mask[row + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=1.4))
    out = rgba.copy()
    out.putalpha(alpha)
    return out


def trim_peek_subject(rgba: Image.Image) -> tuple[Image.Image, bool]:
    """Crop empty transparent margins around a harmonized peeking portrait so full-canvas AI outputs scale cleanly."""
    a_chan = rgba.getchannel("A")
    has_cutout = a_chan.getpixel((2, 2)) < 40
    if not has_cutout:
        return rgba, False
    bbox = a_chan.point(lambda v: 255 if v > 20 else 0).getbbox()
    if not bbox:
        return rgba, False
    x0, y0, x1, y1 = bbox
    # Keep tiny breathing pad on top & left, flush to bottom & right if subject hugs those edges
    pad_l = min(x0, 6)
    pad_t = min(y0, 6)
    pad_r = min(rgba.width - x1, 6)
    pad_b = min(rgba.height - y1, 2)
    return rgba.crop((x0 - pad_l, y0 - pad_t, x1 + pad_r, y1 + pad_b)), True


def make_auto_peek_from_input(src: Image.Image) -> Image.Image:
    """Fallback bottom-right peeking crop when user only supplies 1 character image without a separate --peek."""
    rgba = src.convert("RGBA")
    w, h = rgba.size
    if w > h * 1.22:
        # Landscape group shot: preserve full width so no character gets sliced off
        cropped = rgba.crop((int(w * 0.02), int(h * 0.04), int(w * 0.98), h))
    else:
        # Portrait/square solo character: focus gently on upper-center head/face area
        side = int(min(w, h) * 0.84)
        x0 = max(0, (w - side) // 2)
        y0 = max(0, int(h * 0.03))
        cropped = rgba.crop((x0, y0, min(w, x0 + side), min(h, y0 + side)))
    return harmonize_peek_rgba(cropped)


def make_gaussian_ellipse_mask(w: int, h: int, inset_x: float = 0.085, inset_y: float = 0.095, blur_px: int | None = None) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ix = int(round(w * inset_x))
    iy = int(round(h * inset_y))
    ImageDraw.Draw(m).ellipse((ix, iy, max(ix + 2, w - ix), max(iy + 2, h - iy)), fill=255)
    r = blur_px if blur_px is not None else max(12, int(round(min(w, h) * 0.085)))
    return m.filter(ImageFilter.GaussianBlur(radius=r))


def compose_home_frame(
    src: Image.Image,
    out_w: int,
    out_h: int,
    bg: tuple[int, int, int],
    resample,
    home_blend: float = 0.24,
    layout: str = "full-bleed-veil",
    sky_base: Image.Image | None = None,
    is_dark: bool = False,
    y_bob_px: float = 0.0,
) -> Image.Image:
    canvas = sky_base.copy() if sky_base is not None else Image.new("RGB", (out_w, out_h), bg)

    # Portrait/square sticker, pet, or character art in edge-diorama or sky-clouds mode:
    # Frame the whole subject cleanly in upper-center above Antigravity's greeting pill!
    if layout == "edge-diorama" or sky_base is not None:
        padded, is_trans = pad_and_ellipse_mask(src, pad_ratio=0.075)
        sw, sh = padded.size
        max_h = int(out_h * (0.34 if sky_base is not None else 0.44))
        max_w = int(out_w * (0.34 if sky_base is not None else 0.40))
        scale = min(max_w / float(sw), max_h / float(sh))
        tw, th = max(16, int(round(sw * scale))), max(16, int(round(sh * scale)))
        fitted_rgba = padded.resize((tw, th), resample)
        px_x = (out_w - tw) // 2
        px_y = max(int(out_h * 0.032), int(round(out_h * 0.215 - th / 2.0 + y_bob_px)))

        # Luminous soft sky bloom behind the upper-center subject (clean L-mask -> ZERO gray halo!)
        if sky_base is not None:
            _, _, home_glow, _ = _pastel_sky_palette(bg, is_dark)
            bloom = Image.new("L", (out_w, out_h), 0)
            bx = int(out_w * 0.04)
            by = int(out_h * 0.03)
            ImageDraw.Draw(bloom).ellipse((px_x - bx, px_y - by, px_x + tw + bx, px_y + th + by), fill=150)
            bloom = bloom.filter(ImageFilter.GaussianBlur(radius=max(24, int(out_w * 0.038))))
            canvas = Image.composite(Image.new("RGB", (out_w, out_h), home_glow), canvas, bloom)

        if is_trans:
            canvas_rgba = canvas.convert("RGBA")
            canvas_rgba.alpha_composite(fitted_rgba, (px_x, px_y))
            return canvas_rgba.convert("RGB")

        art_rgb = Image.new("RGB", (tw, th), bg)
        art_rgb.paste(fitted_rgba, (0, 0), fitted_rgba.split()[-1])
        if sky_base is None:
            art_rgb = Image.blend(art_rgb, Image.new("RGB", (tw, th), bg), clamp(home_blend * 0.55, 0.0, 0.35))
        mask = make_gaussian_ellipse_mask(tw, th, inset_x=0.085, inset_y=0.095)
        canvas.paste(art_rgb, (px_x, px_y), mask)
        return canvas

    art_rgb = Image.new("RGB", src.size, bg)
    art_rgb.paste(src, (0, 0), src.split()[-1])
    band_h = int(out_h * 0.68)
    fitted = ImageOps.fit(art_rgb, (out_w, band_h), method=resample, centering=(0.5, 0.35))
    fitted = Image.blend(fitted, Image.new("RGB", fitted.size, bg), clamp(home_blend, 0.0, 0.65))
    mask = make_feather_mask(out_w, band_h, bottom=int(band_h * 0.38))
    canvas.paste(fitted, (0, 0), mask)
    return canvas


def compose_chat_full_bleed_veil(
    src: Image.Image, out_w: int, out_h: int, bg: tuple[int, int, int],
    veil_mask: Image.Image, resample,
) -> Image.Image:
    art_rgb = Image.new("RGB", src.size, bg)
    art_rgb.paste(src, (0, 0), src.split()[-1])
    fitted = ImageOps.fit(art_rgb, (out_w, out_h), method=resample, centering=(0.5, 0.48))
    veil_layer = Image.new("RGB", (out_w, out_h), bg)
    return Image.composite(veil_layer, fitted, veil_mask)


def build_chat_edge_diorama_base(
    out_w: int,
    out_h: int,
    bg: tuple[int, int, int],
    is_dark: bool,
    resample,
    sky_clouds: bool = False,
    peek_src: Image.Image | None = None,
    seed: int = 42,
) -> Image.Image:
    """Precompute static Chat backdrop (spotless center reading well + optional corner clouds + bottom-right peek)."""
    canvas = Image.new("RGB", (out_w, out_h), bg)

    # 1. Whisper-soft upper-left cloud wash when sky_clouds is enabled
    if sky_clouds:
        sky_patch = build_pastel_cloud_sky(out_w, out_h, bg, is_dark, fade_start=0.16, fade_end=0.42, seed=seed)
        tl_mask = build_chat_corner_cloud_mask(out_w, out_h)
        canvas = Image.composite(sky_patch, canvas, tl_mask)

    # 2. Optional bottom-right peeking portrait tucked safely clear of wide tables and visible on BOTH 1.42 and 16:9!
    if peek_src is not None:
        peek_clean, has_cutout_alpha = trim_peek_subject(harmonize_peek_rgba(peek_src))
        pw_max = int(round(out_w * (0.35 if has_cutout_alpha else 0.28)))
        ph_max = int(round(out_h * (0.52 if has_cutout_alpha else 0.42)))
        psw, psh = peek_clean.size
        pscale = min(pw_max / float(psw), ph_max / float(psh))
        ptw, pth = max(16, int(round(psw * pscale))), max(16, int(round(psh * pscale)))
        p_res = peek_clean.resize((ptw, pth), resample)

        r_c, g_c, b_c, a_c = p_res.split()
        p_rgb = Image.merge("RGB", (r_c, g_c, b_c))
        if not is_dark:
            p_rgb = Image.blend(p_rgb, Image.new("RGB", (ptw, pth), bg), 0.06 if has_cutout_alpha else 0.14)
        else:
            p_rgb = ImageEnhance.Brightness(p_rgb).enhance(0.92)

        if has_cutout_alpha:
            p_mask = a_c
            px_right = min(out_w, int(round(out_w * 0.995)))
            px_x = max(int(round(out_w * 0.62)), px_right - ptw)
            px_y = out_h - pth
        else:
            p_mask = make_feather_mask(
                ptw, pth,
                left=max(16, int(ptw * 0.26)),
                right=max(12, int(ptw * 0.18)),
                top=max(16, int(pth * 0.28)),
                bottom=max(8, int(pth * 0.08)),
            )
            px_right = int(round(out_w * 0.92))
            px_x = max(int(round(out_w * 0.64)), px_right - ptw)
            px_y = out_h - pth - int(round(out_h * 0.02))
        canvas.paste(p_rgb, (px_x, px_y), p_mask)

    return canvas


def compose_chat_edge_diorama(
    src: Image.Image,
    out_w: int,
    out_h: int,
    bg: tuple[int, int, int],
    is_dark: bool,
    resample,
    peek_src: Image.Image | None = None,
    base_canvas: Image.Image | None = None,
    sky_clouds: bool = False,
) -> Image.Image:
    canvas = base_canvas.copy() if base_canvas is not None else build_chat_edge_diorama_base(
        out_w, out_h, bg, is_dark, resample, sky_clouds=sky_clouds, peek_src=peek_src
    )
    padded, is_trans = pad_and_ellipse_mask(src, pad_ratio=0.075)
    sw, sh = padded.size

    # Bottom-left table-safe companion pocket: centered at x=17.8% (100% visible on 1.42 & 16:9, clear of wide tables!)
    max_w = int(round(out_w * 0.145))
    max_h = int(round(out_h * 0.24))
    scale = min(max_w / float(sw), max_h / float(sh))
    tw = max(12, int(round(sw * scale)))
    th = max(12, int(round(sh * scale)))
    resized = padded.resize((tw, th), resample)

    gx = int(round(out_w * 0.178)) - tw // 2
    gy = int(round(out_h * 0.935)) - th

    # Soft slightly lighter pastel cushion behind bottom-left companion (L-mask -> ZERO gray halo!)
    _, _, _, lighter_chat = _pastel_sky_palette(bg, is_dark)
    if sky_clouds:
        glow_m = Image.new("L", (out_w, out_h), 0)
        bx = int(out_w * 0.028)
        by = int(out_h * 0.032)
        ImageDraw.Draw(glow_m).ellipse((gx - bx, gy - by, gx + tw + bx, gy + th + by), fill=185)
        glow_m = glow_m.filter(ImageFilter.GaussianBlur(radius=max(18, int(out_w * 0.032))))
        canvas = Image.composite(Image.new("RGB", (out_w, out_h), lighter_chat), canvas, glow_m)

    if is_trans:
        c_rgba = canvas.convert("RGBA")
        c_rgba.alpha_composite(resized, (gx, gy))
        return c_rgba.convert("RGB")

    art_rgb = Image.new("RGB", (tw, th), bg)
    art_rgb.paste(resized, (0, 0), resized.split()[-1])
    if not is_dark:
        art_rgb = Image.blend(art_rgb, Image.new("RGB", (tw, th), lighter_chat if sky_clouds else bg), 0.14)
    else:
        art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.92)

    mask = make_gaussian_ellipse_mask(tw, th, inset_x=0.085, inset_y=0.10, blur_px=max(10, int(round(min(tw, th) * 0.095))))
    mask = mask.point(lambda v: int(round(v * (0.80 if sky_clouds else 0.90))))
    canvas.paste(art_rgb, (gx, gy), mask)
    return canvas


# ---------------------------------------------------------------------------
# Poetic Living Micro-Motion Engine for Static Artworks (18fps 5.3s Loops)
# Presets: breeze | shimmer | mist | stardust
# ---------------------------------------------------------------------------

def _soft_dot(diameter: int, rgb: tuple[int, int, int], peak_alpha: float) -> Image.Image:
    im = Image.new("RGBA", (diameter, diameter), (0, 0, 0, 0))
    px = im.load()
    c = (diameter - 1) / 2.0
    rm = diameter / 2.0
    for y in range(diameter):
        dy = (y - c) / rm
        for x in range(diameter):
            dx = (x - c) / rm
            d2 = dx * dx + dy * dy
            if d2 < 1.0:
                w = math.exp(-3.0 * d2) * (1.0 - d2)
                a = int(round(255 * peak_alpha * w))
                if a > 0:
                    px[x, y] = (rgb[0], rgb[1], rgb[2], a)
    return im


def _soft_ellipse(w: int, h: int, rgb: tuple[int, int, int], peak_alpha: float) -> Image.Image:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    rx, ry = max(1.0, w / 2.0), max(1.0, h / 2.0)
    for y in range(h):
        dy = (y - cy) / ry
        for x in range(w):
            dx = (x - cx) / rx
            d2 = dx * dx + dy * dy
            if d2 < 1.0:
                w_val = math.exp(-2.6 * d2) * (1.0 - d2)
                a = int(round(255 * peak_alpha * w_val))
                if a > 0:
                    px[x, y] = (rgb[0], rgb[1], rgb[2], a)
    return im


def _angled_streak(length: int, rgb: tuple[int, int, int], peak_alpha: float, deg: float = 26.0) -> Image.Image:
    ang = math.radians(deg)
    ca, sa = math.cos(ang), math.sin(ang)
    w = int(math.ceil(length * abs(ca))) + 6
    h = int(math.ceil(length * abs(sa))) + 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx, cy = w / 2.0, h / 2.0
    half = length / 2.0
    for y in range(h):
        for x in range(w):
            rx, ry = x - cx, y - cy
            u = rx * ca + ry * sa
            v = -rx * sa + ry * ca
            if abs(u) <= half and abs(v) <= 1.6:
                along = math.cos((u / half) * (math.pi / 2.0)) ** 1.2
                across = math.exp(-2.2 * v * v)
                a = int(round(255 * peak_alpha * along * across))
                if a > 0:
                    px[x, y] = (rgb[0], rgb[1], rgb[2], a)
    return im


def _jwst_star_cross(size: int, rgb: tuple[int, int, int], peak_alpha: float) -> Image.Image:
    """Delicate 6-point JWST optical diffraction star flare."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    c = (size - 1) / 2.0
    r_max = size / 2.0
    axes = [(1.0, 0.0), (0.5, 0.8660254), (-0.5, 0.8660254)]
    for y in range(size):
        dy = y - c
        for x in range(size):
            dx = x - c
            rad = math.hypot(dx, dy)
            if rad >= r_max:
                continue
            core = math.exp(-(rad * rad) / max(1.5, (r_max * 0.18) ** 2))
            spike = 0.0
            for ax, ay in axes:
                along = abs(dx * ax + dy * ay)
                perp = abs(-dx * ay + dy * ax)
                if perp < 1.8:
                    s_val = math.exp(-2.8 * perp * perp) * math.exp(-2.4 * (along / r_max))
                    if s_val > spike:
                        spike = s_val
            val = min(1.0, core * 0.95 + spike * 0.72) * (1.0 - (rad / r_max) ** 2)
            a = int(round(255 * peak_alpha * val))
            if a > 0:
                px[x, y] = (rgb[0], rgb[1], rgb[2], a)
    return im


def _find_bright_anchors(img: Image.Image, x0: int, x1: int, y0: int, y1: int, count: int, seed: int, mode: str) -> list[tuple[int, int]]:
    px = img.load()
    cands = []
    for y in range(max(6, y0), min(img.height - 6, y1), 8):
        for x in range(max(6, x0), min(img.width - 6, x1), 8):
            r, g, b = px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if mode == "star":
                # Local bright star peak on dark sky
                if lum > 135:
                    nr, ng, nb = px[x + 4, y + 4]
                    if lum - (0.299 * nr + 0.587 * ng + 0.114 * nb) > 25:
                        cands.append((x, y))
            elif mode == "foam":
                if r > 210 and g > 205 and b > 188:
                    nr, ng, nb = px[x, min(img.height - 1, y + 8)]
                    if nb > nr + 10 and nr < 175:
                        cands.append((x, y))
            else:
                # General luminous highlight (lily pads, sunlit water)
                if 155 < lum < 238:
                    cands.append((x, y))
    rng = random.Random(seed)
    rng.shuffle(cands)
    picked = []
    for cx, cy in cands:
        if all((cx - px0) ** 2 + (cy - py0) ** 2 > 38 * 38 for px0, py0 in picked):
            picked.append((cx, cy))
            if len(picked) >= count:
                break
    return picked


def apply_living_motion(
    base_rgb: Image.Image,
    motion: str,
    is_chat: bool,
    n_frames: int = 96,
    seed_offset: int = 0,
) -> list[Image.Image]:
    """Generate 96-frame (5.3s @ ~18fps) seamless gentle micro-motion preserving calm reading center."""
    W, H = base_rgb.size
    rng = random.Random((1900 if not is_chat else 2900) + seed_offset)

    dot_cache: dict = {}
    ell_cache: dict = {}
    str_cache: dict = {}
    star_cache: dict = {}

    def get_dot(d, col, q):
        k = (d, col, q)
        if k not in dot_cache:
            dot_cache[k] = _soft_dot(d, col, q / 20.0)
        return dot_cache[k]

    def get_ell(ew, eh, col, q):
        k = (ew, eh, col, q)
        if k not in ell_cache:
            ell_cache[k] = _soft_ellipse(ew, eh, col, q / 20.0)
        return ell_cache[k]

    def get_streak(ln, col, q, deg=26.0):
        k = (ln, col, q, deg)
        if k not in str_cache:
            str_cache[k] = _angled_streak(ln, col, q / 20.0, deg)
        return str_cache[k]

    def get_star(sz, col, q):
        k = (sz, col, q)
        if k not in star_cache:
            star_cache[k] = _jwst_star_cross(sz, col, q / 20.0)
        return star_cache[k]

    def chat_damp(nx: float, ny: float) -> float:
        if is_chat:
            if 0.215 < nx < 0.785 and ny > 0.15:
                return 0.10
            if 0.185 < nx <= 0.215 or 0.785 <= nx < 0.815:
                return 0.50
            return 1.0
        return max(0.0, 1.0 - (ny - 0.54) / 0.16) if ny > 0.54 else 1.0

    def sample_pos(bias_left: float = 0.48, top_limit: float = 0.48):
        if is_chat:
            z = rng.random()
            if z < bias_left:
                return rng.uniform(W * 0.01, W * 0.20), rng.uniform(H * 0.04, H * 0.88)
            if z < 0.90:
                return rng.uniform(W * 0.78, W * 0.97), rng.uniform(H * 0.04, H * 0.88)
            return rng.uniform(W * 0.22, W * 0.76), rng.uniform(H * 0.02, H * 0.14)
        return rng.uniform(W * 0.03, W * 0.94), rng.uniform(H * 0.02, H * top_limit)

    frames = []

    if motion == "breeze":
        # Sea-spray flecks + angled Edo breeze mist threads + foam-crest glints
        sprays = [(*sample_pos(0.65, 0.44), rng.uniform(75, 145), rng.uniform(20, 58), rng.uniform(4, 10), rng.uniform(0, 1), rng.choice([5, 6, 7, 8]), rng.uniform(0.70, 0.95)) for _ in range(44)]
        streaks = []
        s_cols = [(54, 92, 118), (72, 108, 128), (92, 120, 134)]
        for _ in range(46):
            x0, y0 = sample_pos(0.46, 0.46)
            dist = rng.uniform(130, 210)
            streaks.append((x0, y0, dist * math.cos(math.radians(26)), dist * math.sin(math.radians(26)), rng.uniform(0, 1), rng.choice([16, 20, 24, 28]), rng.choice(s_cols), rng.uniform(0.28, 0.48)))
        anchors = (
            _find_bright_anchors(base_rgb, int(W * 0.02), int(W * 0.21), int(H * 0.10), int(H * 0.90), 12, 71, "foam")
            + _find_bright_anchors(base_rgb, int(W * 0.79), int(W * 0.98), int(H * 0.35), int(H * 0.92), 6, 72, "foam")
        ) if is_chat else _find_bright_anchors(base_rgb, int(W * 0.05), int(W * 0.60), int(H * 0.04), int(H * 0.50), 16, 73, "foam")
        a_specs = [(ax, ay, rng.uniform(0, 6.28), rng.choice([10, 12, 14])) for ax, ay in anchors]

        for f in range(n_frames):
            tn = f / float(n_frames)
            th = 2.0 * math.pi * tn
            fr = base_rgb.copy()
            for ax, ay, ph, diam in a_specs:
                q = int(round(((0.5 + 0.5 * math.sin(th + ph)) ** 2.4) * 0.62 * 20))
                if q >= 1:
                    sp = get_dot(diam, (255, 254, 250), q)
                    fr.paste(sp, (ax - diam // 2, ay - diam // 2), sp)
            for x0, y0, dx, dy, sway, ph, diam, pa in sprays:
                u = (tn + ph) % 1.0
                px = x0 + dx * u
                py = y0 + dy * u + math.sin(6.28 * u + ph * 6.28) * sway
                env = (math.sin(math.pi * u) ** 1.15) * chat_damp(px / W, py / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= px < W - diam and 0 <= py < H - diam:
                    sp = get_dot(diam, (255, 255, 252), q)
                    fr.paste(sp, (int(px), int(py)), sp)
            for x0, y0, dx, dy, ph, ln, col, pa in streaks:
                u = (tn + ph) % 1.0
                px, py = x0 + dx * u, y0 + dy * u
                env = (math.sin(math.pi * u) ** 1.1) * chat_damp(px / W, py / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= px < W - 36 and 0 <= py < H - 24:
                    sp = get_streak(ln, col, q, 26.0)
                    fr.paste(sp, (int(px), int(py)), sp)
            frames.append(fr)

    elif motion == "shimmer":
        # Impressionist dappled pond water-light glints + sunlit floating golden/rose pollen motes
        glints = []
        g_cols = [(255, 252, 232), (242, 248, 255), (255, 236, 242)]
        for _ in range(38):
            x0, y0 = sample_pos(0.48, 0.50)
            glints.append((x0, y0, rng.uniform(0, 6.28), rng.choice([18, 24, 30]), rng.choice([5, 6, 7]), rng.choice(g_cols), rng.uniform(0.38, 0.68)))
        motes = []
        m_cols = [(255, 246, 206), (255, 224, 236), (218, 242, 252)]
        for _ in range(44):
            x0, y0 = sample_pos(0.48, 0.48)
            motes.append((x0, y0, rng.uniform(45, 95), rng.uniform(-16, 22), rng.uniform(5, 12), rng.uniform(0, 1), rng.choice([5, 6, 7, 8]), rng.choice(m_cols), rng.uniform(0.55, 0.85)))

        for f in range(n_frames):
            tn = f / float(n_frames)
            th = 2.0 * math.pi * tn
            fr = base_rgb.copy()
            for x0, y0, ph, ew, eh, col, pa in glints:
                wave = (0.5 + 0.5 * math.sin(th + ph)) ** 2.2
                sx = x0 + math.sin(th * 2.0 + ph) * 5.0
                env = wave * chat_damp(sx / W, y0 / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= sx < W - ew and 0 <= y0 < H - eh:
                    sp = get_ell(ew, eh, col, q)
                    fr.paste(sp, (int(sx), int(y0)), sp)
            for x0, y0, dx, dy, sway, ph, diam, col, pa in motes:
                u = (tn + ph) % 1.0
                px = x0 + dx * u
                py = y0 + dy * u + math.sin(6.28 * u + ph * 6.28) * sway
                env = (math.sin(math.pi * u) ** 1.15) * chat_damp(px / W, py / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= px < W - diam and 0 <= py < H - diam:
                    sp = get_dot(diam, col, q)
                    fr.paste(sp, (int(px), int(py)), sp)
            frames.append(fr)

    elif motion == "mist":
        # Song Dynasty silk: drifting warm mountain mist ribbons + delicate falling spring petals & willow motes
        ribbons = []
        for _ in range(18):
            x0, y0 = sample_pos(0.50, 0.48)
            ribbons.append((x0, y0, rng.uniform(60, 120), rng.uniform(0, 1), rng.choice([54, 72, 90]), rng.choice([14, 18, 22]), rng.uniform(0.22, 0.40)))
        petals = []
        p_cols = [(118, 86, 48), (154, 114, 62), (255, 248, 232), (186, 134, 76)]
        for _ in range(48):
            x0, y0 = sample_pos(0.58, 0.48)
            petals.append((x0, y0, rng.uniform(55, 115), rng.uniform(35, 85), rng.uniform(6, 14), rng.uniform(0, 1), rng.choice([5, 6, 7]), rng.choice(p_cols), rng.uniform(0.36, 0.62)))

        for f in range(n_frames):
            tn = f / float(n_frames)
            fr = base_rgb.copy()
            for x0, y0, dx, ph, rw, rh, pa in ribbons:
                u = (tn + ph) % 1.0
                px = x0 + dx * u
                env = (math.sin(math.pi * u) ** 1.2) * chat_damp((px + rw * 0.5) / W, y0 / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= px < W - rw and 0 <= y0 < H - rh:
                    sp = get_ell(rw, rh, (248, 243, 230), q)
                    fr.paste(sp, (int(px), int(y0)), sp)
            for x0, y0, dx, dy, sway, ph, diam, col, pa in petals:
                u = (tn + ph) % 1.0
                px = x0 + dx * u + math.sin(6.28 * u + ph * 6.28) * sway
                py = y0 + dy * u
                env = (math.sin(math.pi * u) ** 1.1) * chat_damp(px / W, py / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= px < W - diam and 0 <= py < H - diam:
                    sp = get_dot(diam, col, q)
                    fr.paste(sp, (int(px), int(py)), sp)
            frames.append(fr)

    elif motion == "stardust":
        # NASA JWST: authentic 6-point diffraction starlight flares + slow drifting cosmic stardust
        anchors = (
            _find_bright_anchors(base_rgb, int(W * 0.02), int(W * 0.21), int(H * 0.06), int(H * 0.90), 12, 91, "star")
            + _find_bright_anchors(base_rgb, int(W * 0.79), int(W * 0.98), int(H * 0.06), int(H * 0.90), 12, 92, "star")
        ) if is_chat else _find_bright_anchors(base_rgb, int(W * 0.04), int(W * 0.96), int(H * 0.04), int(H * 0.50), 22, 93, "star")
        s_cols = [(255, 255, 255), (196, 232, 255), (255, 232, 186)]
        # Guarantee enough luminous stars even on softer frames
        while len(anchors) < 14:
            px0, py0 = sample_pos(0.5, 0.44)
            anchors.append((int(px0), int(py0)))
        star_specs = [(ax, ay, rng.uniform(0, 6.28), rng.choice([19, 25, 31]), rng.choice(s_cols), rng.uniform(0.55, 0.92)) for ax, ay in anchors[:24]]
        dust = [(*sample_pos(0.50, 0.48), rng.uniform(-28, 36), rng.uniform(-24, 18), rng.uniform(0, 1), rng.choice([4, 5, 6]), rng.choice([(255, 226, 174), (174, 218, 255), (255, 255, 255)]), rng.uniform(0.45, 0.80)) for _ in range(42)]

        for f in range(n_frames):
            tn = f / float(n_frames)
            th = 2.0 * math.pi * tn
            fr = base_rgb.copy()
            for ax, ay, ph, sz, col, pa in star_specs:
                tw = 0.22 + 0.78 * ((0.5 + 0.5 * math.sin(th + ph)) ** 2.2)
                env = tw * chat_damp(ax / W, ay / H)
                q = int(round(pa * env * 20))
                if q >= 1:
                    sp = get_star(sz, col, q)
                    x1, y1 = ax - sz // 2, ay - sz // 2
                    if 0 <= x1 < W - sz and 0 <= y1 < H - sz:
                        fr.paste(sp, (x1, y1), sp)
            for x0, y0, dx, dy, ph, diam, col, pa in dust:
                u = (tn + ph) % 1.0
                px, py = x0 + dx * u, y0 + dy * u
                env = (math.sin(math.pi * u) ** 1.2) * chat_damp(px / W, py / H)
                q = int(round(pa * env * 20))
                if q >= 1 and 0 <= px < W - diam and 0 <= py < H - diam:
                    sp = get_dot(diam, col, q)
                    fr.paste(sp, (int(px), int(py)), sp)
            frames.append(fr)
    else:
        frames = [base_rgb]

    return frames


def save_webp(frames: list[Image.Image], dest: Path, duration_ms: int, lossless: bool = False, start_q: int = 90) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if len(frames) == 1:
        frames[0].save(dest, format="WEBP", quality=start_q, method=5, lossless=lossless)
    else:
        q = start_q
        while q >= 72:
            frames[0].save(
                dest, format="WEBP", save_all=True, append_images=frames[1:],
                duration=duration_ms, loop=0, quality=q, method=4, lossless=lossless,
            )
            if dest.stat().st_size <= 3_500_000:
                break
            q -= 4
    return dest.stat().st_size


def synthesize_one(
    home_raw: list[Image.Image], chat_raw: list[Image.Image],
    home_dur: int, chat_dur: int,
    theme_id: str, label: str, mode: str, bg: tuple[int, int, int], acc_h: float,
    seeds: dict, syntax: dict, layout: str, rendering: str,
    veil_center: float, veil_edge: float, home_blend: float,
    motion: str, plugin_dir: Path, new_plugin: bool, plugin_name: str | None,
    peek_img: Image.Image | None = None,
    sky_clouds: bool = False,
    motifs: str = "none",
) -> None:
    is_dark = mode == "dark"
    resample = Image.Resampling.NEAREST if rendering == "pixelated" else Image.Resampling.LANCZOS
    seed_val = sum(ord(c) for c in theme_id)

    if rendering == "pixelated":
        out_w, out_h = 480, 270
        chat_w, chat_h = 480, 270
    elif sky_clouds or motifs != "none":
        # Crisp HD 1280x720 for storybook pastel cloud + motif themes (static OR animated GIFs!)
        out_w, out_h = 1280, 720
        chat_w, chat_h = 1280, 720
    else:
        out_w, out_h = (1280, 720) if len(home_raw) == 1 else (960, 540)
        chat_w, chat_h = (1280, 720) if len(chat_raw) == 1 else (960, 540)

    # Expand short GIF loops or static inputs when floating motifs are requested so motion is calm & seamless (~4s)
    home_seq = list(home_raw)
    chat_seq = list(chat_raw)
    if motifs != "none":
        if len(home_seq) == 1:
            home_seq = [home_seq[0]] * 48
            home_dur = 85
        elif len(home_seq) < 24:
            rep = max(2, int(math.ceil(36 / float(len(home_seq)))))
            home_seq = (home_seq * rep)[:60]
        if len(chat_seq) == 1:
            chat_seq = [chat_seq[0]] * 48
            chat_dur = 85
        elif len(chat_seq) < 24:
            rep = max(2, int(math.ceil(36 / float(len(chat_seq)))))
            chat_seq = (chat_seq * rep)[:60]

    home_sky_base = build_pastel_cloud_sky(out_w, out_h, bg, is_dark, seed=seed_val) if sky_clouds else None
    is_static_home = len(home_raw) == 1

    home_frames = []
    n_h = len(home_seq)
    for i, fr in enumerate(home_seq):
        y_bob = math.sin(2.0 * math.pi * i / float(n_h)) * 2.5 if (is_static_home and motifs != "none") else 0.0
        home_frames.append(
            compose_home_frame(
                fr, out_w, out_h, bg, resample,
                home_blend=home_blend, layout=layout, sky_base=home_sky_base, is_dark=is_dark, y_bob_px=y_bob,
            )
        )

    if layout == "full-bleed-veil":
        veil_mask = make_reading_well_mask(chat_w, chat_h, veil_center, veil_edge)
        chat_frames = [compose_chat_full_bleed_veil(f, chat_w, chat_h, bg, veil_mask, resample) for f in chat_seq]
    else:
        chat_base = build_chat_edge_diorama_base(
            chat_w, chat_h, bg, is_dark, resample, sky_clouds=sky_clouds, peek_src=peek_img, seed=seed_val
        )
        chat_frames = [
            compose_chat_edge_diorama(
                f, chat_w, chat_h, bg, is_dark, resample, peek_src=None, base_canvas=chat_base, sky_clouds=sky_clouds
            )
            for f in chat_seq
        ]

    # Overlay hand-drawn floating pastel motifs (leaves / petals / notes / peach / sparkles)
    if motifs != "none":
        m_left, m_right, m_tiny = render_motif_sprites(motifs, acc_h, bg)
        nh = len(home_frames)
        for i in range(nh):
            theta = 2.0 * math.pi * (i / float(nh))
            c_rgba = home_frames[i].convert("RGBA")
            paste_motif(c_rgba, m_left, int(out_w * 0.036), out_w * 0.235 + math.sin(theta) * (out_w * 0.009), out_h * 0.215 + math.cos(theta) * (out_h * 0.011), -10 + math.sin(theta) * 11, 0.92)
            paste_motif(c_rgba, m_right, int(out_w * 0.030), out_w * 0.765 + math.cos(theta) * (out_w * 0.008), out_h * 0.245 + math.sin(theta) * (out_h * 0.010), 10 + math.cos(theta) * 10, 0.88)
            paste_motif(c_rgba, m_tiny, int(out_w * 0.021), out_w * 0.325 + math.sin(theta + 1.4) * (out_w * 0.006), out_h * 0.125 + math.cos(theta + 1.4) * (out_h * 0.008), -14 + math.sin(theta) * 9, 0.76)
            home_frames[i] = c_rgba.convert("RGB")

        nc = len(chat_frames)
        for i in range(nc):
            theta = 2.0 * math.pi * (i / float(nc))
            c_rgba = chat_frames[i].convert("RGBA")
            # Kept strictly in top-left safe pocket (x <= 20%) so center wide tables stay 100% spotless!
            paste_motif(c_rgba, m_left, int(chat_w * 0.032), chat_w * 0.165 + math.sin(theta) * (chat_w * 0.007), chat_h * 0.175 + math.cos(theta) * (chat_h * 0.010), -10 + math.sin(theta) * 10, 0.86)
            paste_motif(c_rgba, m_right, int(chat_w * 0.024), chat_w * 0.195 + math.cos(theta) * (chat_w * 0.005), chat_h * 0.320 + math.sin(theta) * (chat_h * 0.009), 12 + math.cos(theta) * 9, 0.78)
            chat_frames[i] = c_rgba.convert("RGB")

    # Apply subtle living micro-motion onto static artwork when requested in full-bleed-veil mode
    if motion != "none" and len(home_frames) == 1 and layout == "full-bleed-veil":
        home_frames = apply_living_motion(home_frames[0], motion, is_chat=False, n_frames=96, seed_offset=seed_val)
        home_dur = 55
    if motion != "none" and len(chat_frames) == 1 and layout == "full-bleed-veil":
        chat_frames = apply_living_motion(chat_frames[0], motion, is_chat=True, n_frames=96, seed_offset=seed_val + 17)
        chat_dur = 55

    assets_dir = plugin_dir / "assets"
    themes_dir = plugin_dir / "themes"
    assets_dir.mkdir(parents=True, exist_ok=True)
    themes_dir.mkdir(parents=True, exist_ok=True)

    home_rel = f"assets/home-{theme_id}.webp"
    chat_rel = f"assets/chat-{theme_id}.webp"
    h_sz = save_webp(home_frames, plugin_dir / home_rel, home_dur, lossless=(rendering == "pixelated" and len(home_frames) == 1), start_q=88)
    c_sz = save_webp(chat_frames, plugin_dir / chat_rel, chat_dur, lossless=(rendering == "pixelated" and len(chat_frames) == 1), start_q=88)

    theme_doc = {
        "id": theme_id,
        "label": label,
        "mode": mode,
        "seeds": seeds,
        "syntax": syntax,
        "wallpapers": {
            "home": {"src": home_rel, "rendering": rendering, "opacity": 1},
            "chat": {"src": chat_rel, "rendering": rendering, "opacity": 1},
        },
    }
    (themes_dir / f"{theme_id}.json").write_text(json.dumps(theme_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    manifest_path = plugin_dir / "plugin.json"
    if new_plugin and not manifest_path.exists():
        pname = plugin_name or plugin_dir.name
        manifest = {
            "name": pname,
            "displayName": label,
            "version": "1.0.0",
            "description": f"Custom Antigravity native /theme plugin generated with theme-craft ({layout}, motion={motion}, motifs={motifs}).",
        }
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    c_fg_bg = contrast_ratio(hex_to_rgb(seeds["foreground"]), bg)
    c_pri = contrast_ratio(hex_to_rgb(seeds["primaryForeground"]), hex_to_rgb(seeds["primary"]))
    print(f"OK synthesized [{mode}] {label} ({layout}, sky_clouds={sky_clouds}, motifs={motifs}, motion={motion})")
    print(f"   home: {home_rel} ({h_sz/1024:.1f} KiB, {len(home_frames)}f, {home_dur}ms)")
    print(f"   chat: {chat_rel} ({c_sz/1024:.1f} KiB, {len(chat_frames)}f, {chat_dur}ms)")
    print(f"   WCAG: fg/bg={c_fg_bg:.1f}:1, pri={c_pri:.1f}:1, bg={seeds['background']}, primary={seeds['primary']}")


def main() -> None:
    p = argparse.ArgumentParser(description="Synthesize an Antigravity native /theme from any local image or animated GIF/WebP.")
    p.add_argument("--input", type=Path, help="Single image/GIF used for both Home and Chat")
    p.add_argument("--home", type=Path, help="Optional separate image/GIF for Home")
    p.add_argument("--chat", type=Path, help="Optional separate image/GIF for Chat")
    p.add_argument("--peek", type=Path, help="Optional second character/motif image peeking from lower-right corner in edge-diorama mode")
    p.add_argument("--peek-from-input", action="store_true", help="Automatically craft a soft bottom-right peeking crop from --input when no --peek file is supplied")
    p.add_argument("--sky-clouds", action="store_true", help="Render a procedural sunlit pastel cloud sky (Home top band + Chat upper-left wash) with luminous framing")
    p.add_argument("--motifs", choices=("none", "leaves", "petals", "notes", "peach", "sparkles"), default="none", help="Add animated hand-drawn storybook floating motifs (works on both static images and GIFs)")
    p.add_argument("--id", required=True, help="Theme id (lowercase kebab-case)")
    p.add_argument("--label", required=True, help="Display label shown in Antigravity Settings > Appearance")
    p.add_argument("--mode", choices=("auto", "light", "dark"), default="auto")
    p.add_argument("--layout", choices=("auto", "full-bleed-veil", "edge-diorama"), default="auto")
    p.add_argument("--rendering", choices=("auto", "pixelated"), default="auto")
    p.add_argument("--motion", choices=("auto", "none", "breeze", "shimmer", "mist", "stardust"), default="auto")
    p.add_argument("--both-variants", action="store_true", help="Output both animated and serene static variants side-by-side for user selection")
    p.add_argument("--bg", help="Optional hex background override")
    p.add_argument("--accent", help="Optional hex accent override")
    p.add_argument("--veil-center", type=float, default=0.935, help="Center reading-well veil opacity (0..1)")
    p.add_argument("--veil-edge", type=float, default=0.50, help="Outer margin veil opacity (0..1; lower = more vivid)")
    p.add_argument("--home-blend", type=float, default=0.24, help="Soft ambient integration on Home (0..0.6)")
    p.add_argument("--max-frames", type=int, default=48, help="Max frames for animated GIF/WebP inputs")
    p.add_argument("--fps", type=int, default=0, help="Optional FPS override for GIF/WebP inputs")
    p.add_argument("--target-plugin", type=Path, required=True, help="Destination plugin folder")
    p.add_argument("--new-plugin", action="store_true", help="Create plugin.json if target plugin does not exist yet")
    p.add_argument("--plugin-name", help="Plugin name when creating --new-plugin")
    args = p.parse_args()

    home_src = args.home or args.input
    chat_src = args.chat or args.input
    if not home_src or not chat_src:
        p.error("Provide --input or both --home and --chat.")

    home_raw, home_dur = load_frames(home_src, args.max_frames)
    chat_raw, chat_dur = load_frames(chat_src, args.max_frames)
    if args.fps > 0:
        home_dur = chat_dur = max(25, int(round(1000 / args.fps)))

    mode, bg, acc_h, seeds, syntax = analyze_artwork_palette(home_raw[0], args.mode, args.bg, args.accent)

    # Smart auto-routing for layout, rendering, and living micro-motion
    sw, sh = home_raw[0].size
    is_anim_src = len(home_raw) > 1 or len(chat_raw) > 1
    layout = args.layout
    rendering = args.rendering
    if layout == "auto":
        if args.sky_clouds or args.motifs != "none" or args.peek is not None or args.peek_from_input or is_anim_src or (sw <= 560 and sh <= 560):
            layout = "edge-diorama"
            # Only auto-enable nearest-neighbor pixel mode for genuine tiny pixel sprites (<=128px),
            # never for normal 200-560px stickers, screenshots, or anime GIFs!
            if rendering == "auto" and sw <= 128 and sh <= 128:
                rendering = "pixelated"
        else:
            layout = "full-bleed-veil"

    motion = args.motion
    if motion == "auto":
        if is_anim_src or layout != "full-bleed-veil" or args.motifs != "none":
            motion = "none"
        elif mode == "dark":
            motion = "stardust"
        elif 0.48 <= acc_h <= 0.72:
            motion = "shimmer"
        else:
            motion = "mist"

    peek_img = Image.open(args.peek).convert("RGBA") if args.peek else None
    if peek_img is None and args.peek_from_input:
        peek_img = make_auto_peek_from_input(home_raw[0])

    if args.both_variants and not is_anim_src and layout == "full-bleed-veil":
        m_live = motion if motion != "none" else ("stardust" if mode == "dark" else "shimmer")
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, args.id, f"{args.label} (Motion)", mode, bg, acc_h, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, m_live, args.target_plugin, args.new_plugin, args.plugin_name, peek_img=peek_img, sky_clouds=args.sky_clouds, motifs=args.motifs)
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, f"{args.id}-static", f"{args.label} (Static)", mode, bg, acc_h, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, "none", args.target_plugin, False, args.plugin_name, peek_img=peek_img, sky_clouds=args.sky_clouds, motifs="none")
    elif args.both_variants and not is_anim_src and layout == "edge-diorama" and args.motifs != "none":
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, args.id, f"{args.label} (Motion)", mode, bg, acc_h, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, "none", args.target_plugin, args.new_plugin, args.plugin_name, peek_img=peek_img, sky_clouds=args.sky_clouds, motifs=args.motifs)
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, f"{args.id}-static", f"{args.label} (Static)", mode, bg, acc_h, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, "none", args.target_plugin, False, args.plugin_name, peek_img=peek_img, sky_clouds=args.sky_clouds, motifs="none")
    else:
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, args.id, args.label, mode, bg, acc_h, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, motion, args.target_plugin, args.new_plugin, args.plugin_name, peek_img=peek_img, sky_clouds=args.sky_clouds, motifs=args.motifs)


if __name__ == "__main__":
    main()
