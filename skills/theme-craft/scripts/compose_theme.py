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
import colorsys
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps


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


def compose_home_frame(
    src: Image.Image,
    out_w: int,
    out_h: int,
    bg: tuple[int, int, int],
    resample,
    home_blend: float = 0.24,
    layout: str = "full-bleed-veil",
) -> Image.Image:
    canvas = Image.new("RGB", (out_w, out_h), bg)
    art_rgb = Image.new("RGB", src.size, bg)
    art_rgb.paste(src, (0, 0), src.split()[-1])

    sw, sh = art_rgb.size
    # Portrait/square pet or character art in edge-diorama mode: frame the whole subject gently in upper-center
    # instead of cropping off ears/head with wide cover-fit!
    if layout == "edge-diorama" and sh >= sw * 0.78:
        max_h = int(out_h * 0.48)
        max_w = int(out_w * 0.42)
        scale = min(max_w / float(sw), max_h / float(sh))
        tw, th = max(16, int(round(sw * scale))), max(16, int(round(sh * scale)))
        fitted = art_rgb.resize((tw, th), resample)
        fitted = Image.blend(fitted, Image.new("RGB", fitted.size, bg), clamp(home_blend * 0.65, 0.0, 0.4))
        mask = make_oval_vignette_mask(tw, th, soft_margin=0.28)
        px_x = (out_w - tw) // 2
        px_y = int(out_h * 0.05)
        canvas.paste(fitted, (px_x, px_y), mask)
        return canvas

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


def compose_chat_edge_diorama(
    src: Image.Image,
    out_w: int,
    out_h: int,
    bg: tuple[int, int, int],
    is_dark: bool,
    resample,
    peek_src: Image.Image | None = None,
) -> Image.Image:
    canvas = Image.new("RGB", (out_w, out_h), bg)
    pocket_x = int(round(out_w * 0.098))
    pocket_w = int(round(out_w * 0.112))
    max_h = int(round(out_h * 0.38))

    sw, sh = src.size
    scale = min(pocket_w / float(sw), max_h / float(sh))
    tw = max(8, int(round(sw * scale)))
    th = max(8, int(round(sh * scale)))
    resized = src.resize((tw, th), resample)

    art_rgb = Image.new("RGB", (tw, th), bg)
    art_rgb.paste(resized, (0, 0), resized.split()[-1])
    if not is_dark:
        art_rgb = Image.blend(art_rgb, Image.new("RGB", (tw, th), bg), 0.10)
    else:
        art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.92)

    mask = make_oval_vignette_mask(tw, th, soft_margin=0.26)
    py = out_h - th - int(round(out_h * 0.04))
    px = pocket_x + (pocket_w - tw) // 2
    canvas.paste(art_rgb, (px, py), mask)

    # Optional bottom-right peeking character / motif tucked safely at x=79.5%..99%, y=54%..100%
    if peek_src is not None:
        pw_max = int(round(out_w * 0.20))
        ph_max = int(round(out_h * 0.44))
        psw, psh = peek_src.size
        pscale = min(pw_max / float(psw), ph_max / float(psh))
        ptw, pth = max(12, int(round(psw * pscale))), max(12, int(round(psh * pscale)))
        p_res = peek_src.resize((ptw, pth), resample)
        p_rgb = Image.new("RGB", (ptw, pth), bg)
        p_rgb.paste(p_res, (0, 0), p_res.split()[-1])
        p_mask = make_feather_mask(ptw, pth, left=max(8, int(ptw * 0.20)), top=max(8, int(pth * 0.20)))
        canvas.paste(p_rgb, (out_w - ptw, out_h - pth), p_mask)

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
    theme_id: str, label: str, mode: str, bg: tuple[int, int, int],
    seeds: dict, syntax: dict, layout: str, rendering: str,
    veil_center: float, veil_edge: float, home_blend: float,
    motion: str, plugin_dir: Path, new_plugin: bool, plugin_name: str | None,
    peek_img: Image.Image | None = None,
) -> None:
    is_dark = mode == "dark"
    resample = Image.Resampling.NEAREST if rendering == "pixelated" else Image.Resampling.LANCZOS

    if rendering == "pixelated":
        out_w, out_h = 480, 270
        chat_w, chat_h = 480, 270
    else:
        out_w, out_h = (1280, 720) if len(home_raw) == 1 else (960, 540)
        chat_w, chat_h = (1280, 720) if len(chat_raw) == 1 else (960, 540)

    home_frames = [compose_home_frame(f, out_w, out_h, bg, resample, home_blend=home_blend, layout=layout) for f in home_raw]
    if layout == "full-bleed-veil":
        veil_mask = make_reading_well_mask(chat_w, chat_h, veil_center, veil_edge)
        chat_frames = [compose_chat_full_bleed_veil(f, chat_w, chat_h, bg, veil_mask, resample) for f in chat_raw]
    else:
        chat_frames = [compose_chat_edge_diorama(f, chat_w, chat_h, bg, is_dark, resample, peek_src=peek_img) for f in chat_raw]

    # Apply subtle living micro-motion onto static artwork when requested
    if motion != "none" and len(home_frames) == 1 and layout == "full-bleed-veil":
        home_frames = apply_living_motion(home_frames[0], motion, is_chat=False, n_frames=96, seed_offset=sum(ord(c) for c in theme_id))
        home_dur = 55
    if motion != "none" and len(chat_frames) == 1 and layout == "full-bleed-veil":
        chat_frames = apply_living_motion(chat_frames[0], motion, is_chat=True, n_frames=96, seed_offset=sum(ord(c) for c in theme_id) + 17)
        chat_dur = 55

    assets_dir = plugin_dir / "assets"
    themes_dir = plugin_dir / "themes"
    assets_dir.mkdir(parents=True, exist_ok=True)
    themes_dir.mkdir(parents=True, exist_ok=True)

    home_rel = f"assets/home-{theme_id}.webp"
    chat_rel = f"assets/chat-{theme_id}.webp"
    h_sz = save_webp(home_frames, plugin_dir / home_rel, home_dur, lossless=(rendering == "pixelated" and len(home_frames) == 1), start_q=90)
    c_sz = save_webp(chat_frames, plugin_dir / chat_rel, chat_dur, lossless=(rendering == "pixelated" and len(chat_frames) == 1), start_q=90)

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
            "description": f"Custom Antigravity native /theme plugin generated with theme-craft ({layout}, motion={motion}).",
        }
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    c_fg_bg = contrast_ratio(hex_to_rgb(seeds["foreground"]), bg)
    c_pri = contrast_ratio(hex_to_rgb(seeds["primaryForeground"]), hex_to_rgb(seeds["primary"]))
    print(f"OK synthesized [{mode}] {label} ({layout}, motion={motion})")
    print(f"   home: {home_rel} ({h_sz/1024:.1f} KiB, {len(home_frames)}f, {home_dur}ms)")
    print(f"   chat: {chat_rel} ({c_sz/1024:.1f} KiB, {len(chat_frames)}f, {chat_dur}ms)")
    print(f"   WCAG: fg/bg={c_fg_bg:.1f}:1, pri={c_pri:.1f}:1, bg={seeds['background']}, primary={seeds['primary']}")


def main() -> None:
    p = argparse.ArgumentParser(description="Synthesize an Antigravity native /theme from any local image or animated GIF/WebP.")
    p.add_argument("--input", type=Path, help="Single image/GIF used for both Home and Chat")
    p.add_argument("--home", type=Path, help="Optional separate image/GIF for Home")
    p.add_argument("--chat", type=Path, help="Optional separate image/GIF for Chat")
    p.add_argument("--peek", type=Path, help="Optional second character/motif image peeking from lower-right corner in edge-diorama mode")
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
        if is_anim_src or (sw <= 560 and sh <= 560):
            layout = "edge-diorama"
            if rendering == "auto" and sw <= 480:
                rendering = "pixelated"
        else:
            layout = "full-bleed-veil"

    motion = args.motion
    if motion == "auto":
        if is_anim_src or layout != "full-bleed-veil":
            motion = "none"
        elif mode == "dark":
            motion = "stardust"
        elif 0.48 <= acc_h <= 0.72:
            motion = "shimmer"
        else:
            motion = "mist"

    peek_img = Image.open(args.peek).convert("RGBA") if args.peek else None

    if args.both_variants and not is_anim_src and layout == "full-bleed-veil":
        m_live = motion if motion != "none" else ("stardust" if mode == "dark" else "shimmer")
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, args.id, f"{args.label} (Motion)", mode, bg, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, m_live, args.target_plugin, args.new_plugin, args.plugin_name, peek_img=peek_img)
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, f"{args.id}-static", f"{args.label} (Static)", mode, bg, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, "none", args.target_plugin, False, args.plugin_name, peek_img=peek_img)
    else:
        synthesize_one(home_raw, chat_raw, home_dur, chat_dur, args.id, args.label, mode, bg, seeds, syntax, layout, rendering, args.veil_center, args.veil_edge, args.home_blend, motion, args.target_plugin, args.new_plugin, args.plugin_name, peek_img=peek_img)


if __name__ == "__main__":
    main()
