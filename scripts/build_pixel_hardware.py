"""Build Themes 01-05 (Pixel Dioramas & Minimalist Hardware, 24fps 48-frame loops).

  01 · Kyoto Pixel Rain       [Dark,  320x180 24fps lossless WebP]
  02 · City Pop Highway       [Dark,  320x180 24fps lossless WebP, bottom-to-top highway]
  03 · Nordic Hearth          [Dark,  320x180 24fps lossless WebP, Scandinavian snow cabin]
  04 · Retro Phosphor CRT     [Dark,  320x180 24fps lossless WebP + hairline SVG chatColumn]
  05 · Braun / TE Field       [Light, 480x270 24fps lossless WebP + precision SVG chatColumn]

All Chat layouts enforce table-safe outer pockets (left x=9.5%..21.0%, right x=79.5%..90.0%)
with zero collision against 20.5%..78.5% wide Markdown tables on 1.47:1 desktop panes.
"""

from __future__ import annotations

import json
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
THEMES = ROOT / "themes"
ASSETS.mkdir(parents=True, exist_ok=True)
THEMES.mkdir(parents=True, exist_ok=True)


def save_theme(doc: dict) -> None:
    p = THEMES / f"{doc['id']}.json"
    p.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_svg(name: str, content: str) -> int:
    txt = content.strip() + "\n"
    ET.fromstring(txt.encode("utf-8"))
    dest = ASSETS / name
    dest.write_text(txt, encoding="utf-8")
    return dest.stat().st_size


def save_pixel_webp(frames: list[Image.Image], name: str, duration_ms: int = 42) -> int:
    dest = ASSETS / name
    frames[0].save(
        dest,
        format="WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        lossless=True,
    )
    return dest.stat().st_size


# ===========================================================================
# 01 · KYOTO PIXEL RAIN (Dark, 24fps 48f @ 42ms)
# ===========================================================================
def build_01_kyoto() -> None:
    W, H, N = 320, 180, 48
    bg = (13, 16, 33)  # #0D1021

    # --- HOME: Rainy Kyoto dusk pagoda & glowing machiya windows (24fps!) ---
    rng_h = random.Random(401)
    base_h = Image.new("RGB", (W, H), bg)
    dh = ImageDraw.Draw(base_h)

    # Subtle midnight twilight gradient band in top 88px
    for y in range(96):
        k = y / 95.0
        col = (int(18 - 5 * k), int(24 - 8 * k), int(52 - 19 * k))
        dh.line((0, y, W - 1, y), fill=col)

    # Crescent moon upper-left
    dh.ellipse((54, 14, 70, 30), fill=(252, 232, 164))
    dh.ellipse((59, 12, 74, 27), fill=(16, 21, 46))

    # Distant rolling Higashiyama hills
    dh.polygon([(0, 82), (48, 60), (112, 72), (178, 56), (245, 68), (320, 58), (320, 110), (0, 110)], fill=(17, 22, 46))

    # Silhouette Kyoto skyline + central Yasaka-style pagoda above greeting pill
    buildings = [
        (0, 48, 34, 96), (30, 56, 62, 98), (58, 44, 92, 98), (88, 60, 124, 102),
        (196, 56, 228, 100), (224, 46, 260, 98), (256, 54, 290, 98), (286, 42, 320, 98),
    ]
    for bx0, by0, bx1, by1 in buildings:
        dh.rectangle((bx0, by0, bx1, by1), fill=(11, 14, 30))
        dh.line((bx0, by0, bx1, by0), fill=(36, 64, 96))

    # Central 3-tier pagoda silhouette centered nicely at x=160, y=34..78
    px_c = 160
    dh.line((px_c, 24, px_c, 34), fill=(96, 212, 224))  # spire
    for tier, (tw, ty) in enumerate([(14, 35), (20, 46), (26, 58)]):
        dh.polygon([(px_c - tw, ty + 4), (px_c + tw, ty + 4), (px_c + tw - 5, ty), (px_c - tw + 5, ty)], fill=(20, 26, 54))
        dh.line((px_c - tw, ty + 4, px_c + tw, ty + 4), fill=(76, 194, 206))
        dh.rectangle((px_c - tw + 7, ty + 4, px_c + tw - 7, ty + 11), fill=(14, 18, 38))
    dh.rectangle((px_c - 18, 69, px_c + 18, 96), fill=(12, 16, 34))

    # Glowing warm amber / cyan / sakura machiya windows
    windows = []
    for bx0, by0, bx1, by1 in buildings:
        for wy in range(by0 + 6, min(by1 - 6, 88), 9):
            for wx in range(bx0 + 4, bx1 - 6, 8):
                if rng_h.random() < 0.45:
                    col = rng_h.choice([(245, 178, 86), (235, 146, 72), (82, 204, 216), (236, 114, 162)])
                    windows.append((wx, wy, col, rng_h.uniform(0, 6.28)))
                    dh.rectangle((wx, wy, wx + 3, wy + 4), fill=col)

    # Smooth fade lower half into #0D1021
    for y in range(86, 126):
        k = (y - 86) / 40.0
        for x in range(W):
            r, g, b = base_h.getpixel((x, y))
            base_h.putpixel((x, y), (int(r * (1 - k) + bg[0] * k), int(g * (1 - k) + bg[1] * k), int(b * (1 - k) + bg[2] * k)))
    dh.rectangle((0, 126, W - 1, H - 1), fill=bg)

    # Periodic rain drops (48f exact wrap: H_wrap=96, speed=2 or 4px/frame -> 48*2=96 exact!)
    h_drops = [(rng_h.randint(4, W - 5), rng_h.randint(0, 95), rng_h.choice([2, 4]), (92, 214, 224) if i % 2 == 0 else (122, 168, 234)) for i in range(62)]

    home_frames = []
    for f in range(N):
        fr = base_h.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))
        # Subtle cloud drift
        c_shift = int(round(math.sin(theta) * 4))
        dr.rectangle((18 + c_shift, 22, 48 + c_shift, 26), fill=(30, 38, 72))
        dr.rectangle((236 - c_shift, 18, 276 - c_shift, 23), fill=(30, 38, 72))
        # Subtle window shimmer
        for wx, wy, col, ph in windows[::5]:
            if math.sin(theta + ph) > 0.65:
                dr.rectangle((wx, wy, wx + 3, wy + 4), fill=tuple(min(255, int(c * 1.12)) for c in col))
        # Silky 24fps angled Kyoto rain
        for x0, y0, sp, col in h_drops:
            y = (y0 + f * sp) % 96
            x = (x0 - (f * (sp // 2)) % 96) % W
            if y < 86:
                dr.line((x, y, max(0, x - 2), min(92, y + 5)), fill=col)
        home_frames.append(fr)

    # --- CHAT: Table-safe outer pockets (x=31..64 left, x=255..288 right) at 24fps! ---
    rng = random.Random(42)
    base = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(base)

    d.polygon([(30, 0), (65, 0), (61, 13), (30, 16)], fill=(22, 26, 52))
    d.line((30, 16, 61, 13), fill=(68, 152, 178))

    d.rectangle((32, 136, 63, 179), fill=(20, 24, 46))
    d.polygon([(30, 136), (65, 136), (66, 141), (30, 141)], fill=(28, 34, 64))
    d.line((30, 141, 66, 141), fill=(76, 186, 198))
    d.rectangle((36, 145, 59, 166), fill=(214, 154, 78))
    d.rectangle((37, 146, 58, 155), fill=(232, 176, 102))
    d.line((44, 145, 44, 166), fill=(86, 54, 34))
    d.line((51, 145, 51, 166), fill=(86, 54, 34))
    d.line((36, 155, 59, 155), fill=(86, 54, 34))
    d.rectangle((45, 161, 50, 165), fill=(32, 24, 36))
    d.rectangle((46, 158, 49, 161), fill=(32, 24, 36))
    d.point((46, 157), fill=(32, 24, 36))
    d.point((49, 157), fill=(32, 24, 36))
    for nx in range(36, 58, 8):
        d.rectangle((nx, 169, nx + 5, 175), fill=(38, 62, 106))

    d.rectangle((271, 138, 275, 179), fill=(24, 28, 52))
    d.rectangle((266, 128, 280, 138), fill=(32, 36, 64))
    d.rectangle((269, 131, 277, 135), fill=(230, 166, 80))
    d.polygon([(263, 128), (283, 128), (273, 121)], fill=(26, 32, 60))
    d.line((263, 128, 283, 128), fill=(76, 186, 198))
    d.rectangle((256, 166, 266, 179), fill=(18, 22, 42))
    d.rectangle((280, 158, 292, 179), fill=(18, 22, 42))
    d.rectangle((260, 170, 262, 172), fill=(214, 102, 160))
    d.rectangle((284, 164, 287, 167), fill=(76, 186, 198))

    # Seamless 48-frame wrap on H=192: speed=4px/frame -> 48*4=192 exact!
    drops = []
    for i in range(44):
        x0 = rng.randint(33, 64) if i % 3 != 2 else rng.randint(257, 287)
        y0 = rng.randint(0, 191)
        sp = rng.choice([4, 4, 8])
        col = (84, 200, 212) if i % 2 == 0 else (118, 162, 226)
        drops.append((x0, y0, sp, col))

    chat_frames = []
    for f in range(N):
        fr = base.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))

        sway = int(round(math.sin(theta) * 2.0))
        lx, ly = 47 + sway, 22
        dr.line((47, 15, lx, ly), fill=(124, 132, 168))
        glow_r = 10 if (math.sin(theta * 2) > 0) else 9
        dr.ellipse((lx - glow_r, ly - 1, lx + glow_r, ly + 13), fill=(40, 26, 42))
        dr.rectangle((lx - 4, ly + 1, lx + 4, ly + 11), fill=(214, 68, 82))
        dr.rectangle((lx - 2, ly + 3, lx + 2, ly + 9), fill=(246, 178, 86))
        dr.line((lx - 4, ly + 5, lx + 4, ly + 5), fill=(154, 38, 54))
        dr.line((lx - 4, ly + 8, lx + 4, ly + 8), fill=(154, 38, 54))
        dr.rectangle((lx - 2, ly, lx + 2, ly + 1), fill=(24, 20, 34))
        dr.rectangle((lx - 2, ly + 11, lx + 2, ly + 12), fill=(24, 20, 34))
        dr.line((lx, ly + 13, lx + (sway // 2), ly + 16), fill=(230, 106, 166))

        tail_dx = int(round(math.sin(theta * 2) * 2.0))
        dr.line((50, 164, 52 + tail_dx, 160), fill=(32, 24, 36))

        # Gently rising warm mist wisp above eaves
        sy = 134 - int((f / float(N)) * 24)
        sx = 41 + int(round(math.sin(theta * 2) * 1.5))
        if 114 < sy < 134:
            dr.point((sx, sy), fill=(134, 158, 192))

        if math.sin(theta * 2) > -0.2:
            dr.rectangle((270, 132, 276, 134), fill=(248, 206, 128))

        for x0, y0, sp, col in drops:
            y = (y0 + f * sp) % 192
            if y < H:
                x = x0 - (y // 24) % 4
                if (31 <= x <= 64) or (255 <= x <= 288):
                    dr.line((x, y, x - 2, min(H - 1, y + 5)), fill=col)
        chat_frames.append(fr)

    hs = save_pixel_webp(home_frames, "home-01-kyoto-pixel-rain.webp", 42)
    cs = save_pixel_webp(chat_frames, "chat-01-kyoto-pixel-rain.webp", 42)

    save_theme({
        "id": "01-kyoto-pixel-rain",
        "label": "01 · Kyoto Pixel Rain",
        "mode": "dark",
        "seeds": {
            "background": "#0D1021",
            "foreground": "#ECEEF8",
            "primary": "#F5A64B",
            "primaryForeground": "#17110B",
            "codeForeground": "#76D5E0",
            "sidebar": "#10142A",
            "card": "#171D3B",
            "homeGlow": "#F5A64B30",
            "border": "#88A4DE26",
            "cardBorder": "#88A4DE38",
            "link": "#76D5E0",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#090B17",
            "cardStrong": "#1E264B",
            "borderStrong": "#88A4DE4C",
            "cardBorderStrong": "#88A4DE64",
        },
        "syntax": {
            "comment": "#8492B8",
            "punctuation": "#A8B3D1",
            "property": "#76D5E0",
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": "#F5A64B",
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#86EFAC",
            "attrName": "#93C5FD",
            "builtin": "#67E8F9",
            "operator": "#C4B5FD",
            "variable": "#ECEEF8",
            "attrValue": "#86EFAC",
            "keyword": "#F472B6",
            "function": "#76D5E0",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-01-kyoto-pixel-rain.webp", "rendering": "pixelated", "opacity": 1},
            "chat": {"src": "assets/chat-01-kyoto-pixel-rain.webp", "rendering": "pixelated", "opacity": 1},
        },
    })
    print(f"OK 01 Kyoto Pixel Rain (24fps): home={hs//1024}KiB, chat={cs//1024}KiB")


# ===========================================================================
# 02 · CITY POP HIGHWAY (Dark, 24fps 48f @ 42ms, bottom-to-top vertical road)
# ===========================================================================
def build_02_citypop() -> None:
    W, H, N = 320, 180, 48
    bg = (22, 18, 43)  # #16122B

    horizon_y = 74
    home_base = Image.new("RGB", (W, H), bg)
    px = home_base.load()
    stops = [
        (0.00, (24, 20, 56)),
        (0.28, (56, 34, 88)),
        (0.56, (132, 54, 104)),
        (0.80, (226, 98, 108)),
        (1.00, (255, 168, 118)),
    ]

    def lerp_sky(t: float) -> tuple[int, int, int]:
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0)
                return tuple(int(c0[j] * (1 - k) + c1[j] * k) for j in range(3))
        return stops[-1][1]

    for y in range(horizon_y):
        c = lerp_sky(y / float(horizon_y))
        for x in range(W):
            dith = 3 if ((x % 2 == 0) and (y % 2 == 0)) else (-2 if ((x % 2 == 1) and (y % 2 == 1)) else 0)
            px[x, y] = tuple(max(0, min(255, c[j] + dith)) for j in range(3))
    for y in range(horizon_y, H):
        if y < 118:
            k = (y - horizon_y) / float(118 - horizon_y)
            r, g, b = int(52 * (1 - k) + 22 * k), int(28 * (1 - k) + 18 * k), int(76 * (1 - k) + 43 * k)
        else:
            r, g, b = bg
        for x in range(W):
            px[x, y] = (r, g, b)

    dh = ImageDraw.Draw(home_base)
    sun_cx, sun_cy, sun_r = 160, 56, 21
    for y in range(sun_cy - sun_r, horizon_y):
        if y in (64, 68, 71):
            continue
        dy = y - sun_cy
        dx_max = int(math.sqrt(max(0, sun_r * sun_r - dy * dy)))
        k = (y - (sun_cy - sun_r)) / float(horizon_y - (sun_cy - sun_r))
        dh.line((sun_cx - dx_max, y, sun_cx + dx_max, y), fill=(255, int(236 * (1 - k) + 112 * k), int(152 * (1 - k) + 116 * k)))
    dh.polygon([(0, horizon_y), (18, 63), (44, 68), (74, horizon_y)], fill=(38, 22, 62))
    dh.polygon([(248, horizon_y), (276, 65), (304, 60), (320, horizon_y)], fill=(38, 22, 62))

    home_frames = []
    for f in range(N):
        fr = home_base.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))
        for idx, (sx, sy) in enumerate([(44, 11), (82, 16), (112, 8), (208, 12), (242, 18), (274, 9), (140, 14), (186, 9)]):
            bright = 0.65 + 0.35 * math.sin(theta + idx * 1.1)
            dr.point((sx, sy), fill=(int(255 * bright), int(238 * bright), int(220 * bright)))
        for row_i, ry in enumerate(range(horizon_y + 2, 112, 3)):
            k = (ry - horizon_y) / 38.0
            hw = int(20 * (1.0 - 0.55 * k))
            shift = int(round(math.sin(theta * 2.0 + row_i * 0.7) * (2.5 + k * 2.5)))
            col = (int(255 * (1 - 0.35 * k)), int(186 * (1 - 0.55 * k)), int(134 * (1 - 0.3 * k)))
            dr.line((sun_cx - hw + shift, ry, sun_cx + hw + shift, ry), fill=col)
        sway = int(round(math.sin(theta) * 1.6))
        for tx, lean in [(22, 9), (296, -9)]:
            for step in range(36):
                py = 86 - step
                px_t = tx + int((lean + sway * (step / 36.0)) * (step / 36.0) ** 1.4)
                dr.rectangle((px_t, py, px_t + (2 if step < 14 else 1), py), fill=(18, 12, 34))
            top_x, top_y = tx + lean + sway, 50
            for fx, fy in [(-15, -4), (-13, 5), (-7, -10), (13, -5), (15, 4), (8, -9)]:
                dr.line((top_x, top_y, top_x + fx, top_y + fy), fill=(18, 12, 34), width=2)
        home_frames.append(fr)

    # CHAT: Bottom-to-top vertical coastal highway in x=30..66
    rng = random.Random(1989)
    r_stars = [(rng.randint(258, 286), rng.randint(10, 120), i) for i in range(18)]
    chat_frames = []
    lx0, lx1, hy = 30, 66, 40

    for f in range(N):
        fr = Image.new("RGB", (W, H), bg)
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))

        for y in range(hy):
            c = lerp_sky(y / float(hy))
            for x in range(lx0, lx1):
                fade_r = 1.0 if x < 62 else max(0.0, (66 - x) / 4.0)
                fr.putpixel((x, y), tuple(int(bg[j] * (1 - fade_r) + c[j] * fade_r) for j in range(3)))
        scx, scy, sr = 49, 32, 9
        for y in range(scy - sr, hy):
            if y in (36, 38):
                continue
            dy = y - scy
            dxm = int(math.sqrt(max(0, sr * sr - dy * dy)))
            k = (y - (scy - sr)) / float(hy - (scy - sr))
            dr.line((scx - dxm, y, scx + dxm, y), fill=(255, int(232 - 105 * k), int(152 - 30 * k)))
        dr.polygon([(lx0, hy), (36, 34), (42, hy)], fill=(38, 22, 62))
        dr.polygon([(56, hy), (62, 35), (lx1 - 1, hy)], fill=(38, 22, 62))

        for y in range(hy, H):
            k = (y - hy) / float(H - hy)
            dr.line((lx0, y, 39, y), fill=(int(48 - 14 * k), int(26 - 8 * k), int(76 - 20 * k)))
        for wi in range(10):
            wy = hy + ((f * 2 + wi * 14) % (H - hy))
            wx = 32 + int(round(math.sin(theta + wi) * 1.5))
            dr.line((wx, wy, wx + 4, wy), fill=(224, 118, 136))

        dr.rectangle((42, hy, 64, H - 1), fill=(29, 23, 52))
        dr.line((40, hy, 40, H - 1), fill=(72, 48, 102))
        dr.line((41, hy, 41, H - 1), fill=(236, 118, 146))
        dr.line((64, hy, 64, H - 1), fill=(112, 82, 152))
        dr.line((65, hy, 65, H - 1), fill=(36, 28, 66))

        scroll_road = (f * 2) % 16
        for dy in range(hy - 16 + scroll_road, H, 16):
            y0, y1 = max(hy, dy), min(H - 1, dy + 8)
            if y1 > y0:
                dr.line((53, y0, 53, y1), fill=(246, 192, 122))

        scroll_props = (f * 3) % 48
        for py in range(hy - 48 + scroll_props, H + 12, 48):
            if hy + 3 <= py < H:
                dr.line((40, py, 37, py - 9), fill=(18, 12, 34), width=2)
                for fx, fy in [(-4, -2), (-4, 2), (4, -2), (3, 2), (0, -4)]:
                    dr.line((37, py - 9, 37 + fx, py - 9 + fy), fill=(18, 12, 34))
            ly = py + 24
            if hy + 3 <= ly < H:
                dr.line((64, ly, 60, ly), fill=(138, 114, 178))
                dr.rectangle((59, ly - 1, 61, ly + 1), fill=(255, 224, 154))
                dr.ellipse((55, ly - 2, 63, ly + 4), fill=(52, 40, 74))
                dr.point((60, ly), fill=(255, 246, 206))

        sway_x = int(round(math.sin(theta) * 1.2))
        cx, cy = 53 + sway_x, 140
        dr.polygon([(cx - 4, cy), (cx - 7, cy - 22), (cx - 1, cy - 22), (cx - 2, cy)], fill=(66, 52, 84))
        dr.polygon([(cx + 2, cy), (cx + 1, cy - 22), (cx + 7, cy - 22), (cx + 4, cy)], fill=(66, 52, 84))
        dr.rectangle((cx - 5, cy + 17, cx - 2, cy + 22), fill=(96, 30, 62))
        dr.rectangle((cx + 2, cy + 17, cx + 5, cy + 22), fill=(96, 30, 62))
        dr.rectangle((cx - 6, cy + 1, cx + 6, cy + 17), fill=(16, 12, 30))
        dr.rectangle((cx - 5, cy + 1, cx + 5, cy + 16), fill=(248, 104, 120))
        dr.rectangle((cx - 4, cy, cx + 4, cy + 1), fill=(255, 168, 166))
        dr.rectangle((cx - 4, cy + 4, cx + 4, cy + 7), fill=(125, 211, 252))
        dr.line((cx - 3, cy + 4, cx + 2, cy + 4), fill=(224, 242, 254))
        dr.rectangle((cx - 4, cy + 7, cx + 4, cy + 11), fill=(44, 26, 56))
        dr.rectangle((cx - 3, cy + 8, cx - 1, cy + 10), fill=(245, 210, 185))
        dr.rectangle((cx + 1, cy + 8, cx + 3, cy + 10), fill=(245, 210, 185))
        dr.rectangle((cx - 5, cy + 12, cx + 5, cy + 15), fill=(224, 78, 98))
        dr.line((cx - 5, cy + 15, cx + 5, cy + 15), fill=(255, 58, 102))
        dr.rectangle((cx - 5, cy + 15, cx - 2, cy + 16), fill=(255, 216, 146))
        dr.rectangle((cx + 2, cy + 15, cx + 5, cy + 16), fill=(255, 216, 146))
        dr.rectangle((cx - 6, cy + 11, cx - 6, cy + 15), fill=(18, 14, 34))
        dr.rectangle((cx + 6, cy + 11, cx + 6, cy + 15), fill=(18, 14, 34))

        for sx, sy, idx in r_stars:
            b = 0.55 + 0.45 * math.sin(theta + idx * 0.9)
            col = (int(255 * b), int(186 * b), int(172 * b)) if idx % 2 == 0 else (int(188 * b), int(178 * b), int(242 * b))
            dr.point((sx, sy), fill=col)

        dr.rectangle((262, 164, 286, 179), fill=(36, 22, 62))
        for ry in (167, 172):
            sh = int(round(math.cos(theta * 2 + ry) * 2))
            dr.line((268 + sh, ry, 280 + sh, ry), fill=(218, 98, 120))
        dr.polygon([(273, 164), (279, 164), (278, 140), (274, 140)], fill=(224, 212, 232))
        dr.rectangle((274, 147, 278, 150), fill=(246, 102, 118))
        dr.rectangle((274, 155, 278, 158), fill=(246, 102, 118))
        dr.rectangle((274, 136, 278, 140), fill=(252, 226, 152))
        beam_len = int(round(9 + math.sin(theta) * 9))
        if beam_len > 2:
            dr.polygon([(274, 138), (max(256, 274 - beam_len), 134), (max(256, 274 - beam_len), 142)], fill=(86, 64, 96))

        chat_frames.append(fr)

    hs = save_pixel_webp(home_frames, "home-02-citypop-highway.webp", 42)
    cs = save_pixel_webp(chat_frames, "chat-02-citypop-highway.webp", 42)

    save_theme({
        "id": "02-citypop-highway",
        "label": "02 · City Pop Highway",
        "mode": "dark",
        "seeds": {
            "background": "#16122B",
            "foreground": "#F3EDF9",
            "primary": "#F46E86",
            "primaryForeground": "#1A0D18",
            "codeForeground": "#7DD3FC",
            "sidebar": "#1A1533",
            "card": "#211B40",
            "homeGlow": "#F46E8636",
            "border": "#C4B5FD26",
            "cardBorder": "#C4B5FD38",
            "link": "#FCA5A5",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#100D21",
            "cardStrong": "#2A2250",
            "borderStrong": "#C4B5FD50",
            "cardBorderStrong": "#C4B5FD68",
        },
        "syntax": {
            "comment": "#978DBB",
            "punctuation": "#B9B0D6",
            "property": "#7DD3FC",
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": "#F46E86",
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#86EFAC",
            "attrName": "#93C5FD",
            "builtin": "#67E8F9",
            "operator": "#D8B4FE",
            "variable": "#F3EDF9",
            "attrValue": "#86EFAC",
            "keyword": "#F472B6",
            "function": "#7DD3FC",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-02-citypop-highway.webp", "rendering": "pixelated", "opacity": 1},
            "chat": {"src": "assets/chat-02-citypop-highway.webp", "rendering": "pixelated", "opacity": 1},
        },
    })
    print(f"OK 02 City Pop Highway (24fps): home={hs//1024}KiB, chat={cs//1024}KiB")


# ===========================================================================
# 03 · NORDIC HEARTH (Dark, 24fps 48f @ 42ms, Scandinavian snowy cabin!)
# ===========================================================================
def build_03_nordic_hearth() -> None:
    W, H, N = 320, 180, 48
    bg = (14, 21, 32)  # #0E1520 deep Nordic spruce night

    # --- HOME: Snowy Scandinavian spruce valley & warm A-frame cabin hearth ---
    rng_h = random.Random(303)
    base_h = Image.new("RGB", (W, H), bg)
    dh = ImageDraw.Draw(base_h)

    # Arctic winter twilight sky gradient
    for y in range(84):
        k = y / 83.0
        col = (int(15 + 14 * k), int(26 + 22 * k), int(44 + 26 * k))
        dh.line((0, y, W - 1, y), fill=col)

    # Distant snow-capped Nordic mountain ridge
    dh.polygon([(0, 74), (44, 48), (94, 62), (146, 38), (206, 58), (264, 42), (320, 60), (320, 96), (0, 96)], fill=(26, 40, 60))
    # Subtle silver moonlight snow highlights on ridges
    dh.line((44, 48, 64, 54), fill=(116, 152, 186))
    dh.line((146, 38, 174, 47), fill=(134, 170, 204))
    dh.line((264, 42, 290, 50), fill=(116, 152, 186))

    # Snow-covered foreground valley slope (y=68..104)
    dh.polygon([(0, 72), (88, 68), (168, 74), (248, 67), (320, 72), (320, 108), (0, 108)], fill=(38, 54, 74))
    dh.line((0, 72, 88, 68), fill=(154, 184, 212))
    dh.line((88, 68, 168, 74), fill=(142, 172, 202))
    dh.line((168, 74, 248, 67), fill=(154, 184, 212))
    dh.line((248, 67, 320, 72), fill=(142, 172, 202))

    # Snow-dusted pine trees flanking valley
    for tx, th in [(24, 28), (42, 22), (62, 26), (92, 18), (232, 20), (258, 28), (282, 24), (300, 30)]:
        ty = 72
        for lvl in range(3):
            lw = 6 + lvl * 3
            ly = ty - th + lvl * (th // 3)
            dh.polygon([(tx, ly), (tx - lw, ly + 10), (tx + lw, ly + 10)], fill=(14, 24, 34))
            dh.line((tx, ly, tx - lw + 2, ly + 8), fill=(176, 204, 224))  # snow on left boughs

    # Iconic cozy Nordic A-frame timber cabin centered at x=160, y=50..78
    cx_c, cy_c = 160, 76
    # Warm snow light spill outside cabin
    dh.ellipse((cx_c - 32, cy_c - 4, cx_c + 32, cy_c + 12), fill=(62, 54, 58))
    dh.polygon([(cx_c, cy_c - 26), (cx_c - 20, cy_c), (cx_c + 20, cy_c)], fill=(28, 22, 26))
    # Thick snow roof cap
    dh.line((cx_c, cy_c - 27, cx_c - 21, cy_c), fill=(214, 228, 240), width=2)
    dh.line((cx_c, cy_c - 27, cx_c + 21, cy_c), fill=(192, 212, 230), width=2)
    # Chimney
    dh.rectangle((cx_c + 8, cy_c - 24, cx_c + 12, cy_c - 12), fill=(36, 30, 34))
    # Large glowing triangular hygge cabin window!
    dh.polygon([(cx_c, cy_c - 18), (cx_c - 11, cy_c - 2), (cx_c + 11, cy_c - 2)], fill=(246, 166, 70))
    dh.line((cx_c, cy_c - 18, cx_c, cy_c - 2), fill=(44, 30, 24))
    dh.line((cx_c - 6, cy_c - 9, cx_c + 6, cy_c - 9), fill=(44, 30, 24))

    # Smooth fade into #0E1520 below y=88
    for y in range(84, 124):
        k = (y - 84) / 40.0
        for x in range(W):
            r, g, b = base_h.getpixel((x, y))
            base_h.putpixel((x, y), (int(r * (1 - k) + bg[0] * k), int(g * (1 - k) + bg[1] * k), int(b * (1 - k) + bg[2] * k)))
    dh.rectangle((0, 124, W - 1, H - 1), fill=bg)

    h_snow = [(rng_h.randint(0, W - 1), rng_h.randint(0, 95), rng_h.choice([1, 2]), rng_h.uniform(0, 6.28)) for _ in range(52)]
    home_frames = []
    for f in range(N):
        fr = base_h.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))
        # Flickering hearth glow inside cabin window
        flick = 0.85 + 0.15 * math.sin(theta * 3.0)
        dr.rectangle((cx_c - 4, cy_c - 8, cx_c + 4, cy_c - 3), fill=(255, int(218 * flick), int(112 * flick)))
        # Gentle rising woodsmoke puffs from chimney (seamless 48f cycle)
        for p in range(4):
            u = ((f / float(N)) + p * 0.25) % 1.0
            sy = int(cy_c - 26 - u * 20)
            sx = int(cx_c + 10 + u * 9 + math.sin(u * 6.28) * 2)
            col = (int(90 * (1 - u) + 22 * u), int(106 * (1 - u) + 34 * u), int(126 * (1 - u) + 52 * u))
            dr.rectangle((sx, sy, sx + 2, sy + 1), fill=col)
        # Gentle drifting Nordic snow (exact 48f vertical wrap on 96px!)
        for sx0, sy0, sp, ph in h_snow:
            y = (sy0 + f * sp) % 96
            x = int(sx0 + math.sin(theta + ph) * 3) % W
            if y < 86:
                dr.point((x, y), fill=(220, 234, 246) if sp == 2 else (146, 172, 196))
        home_frames.append(fr)

    # --- CHAT: Cozy crackling hearth cabin window (left x=31..64) + snow pine lantern (right x=256..288) ---
    rng = random.Random(304)
    base = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(base)

    # Left snowy timber eaves top
    d.polygon([(30, 0), (65, 0), (61, 10), (30, 13)], fill=(28, 36, 48))
    d.line((30, 12, 62, 9), fill=(198, 218, 236), width=2)

    # Bottom-left Nordic timber hearth & stone fireplace alcove (x=31..64, y=128..179)
    d.rectangle((31, 130, 64, 179), fill=(24, 30, 42))
    # Steep snow-capped cabin gable roof cap
    d.polygon([(30, 130), (47, 118), (65, 130)], fill=(34, 28, 30))
    d.line((30, 130, 47, 118), fill=(214, 228, 242), width=2)
    d.line((47, 118, 65, 130), fill=(184, 206, 228), width=2)
    # Stone hearth frame
    d.rectangle((35, 136, 60, 174), fill=(44, 48, 58))
    d.rectangle((37, 138, 58, 172), fill=(22, 14, 14))
    # Stacked birch firewood logs inside hearth
    d.line((40, 169, 55, 166), fill=(108, 64, 38), width=2)
    d.line((41, 165, 54, 169), fill=(86, 48, 28), width=2)
    # Warm timber mantle shelf
    d.rectangle((33, 134, 62, 136), fill=(94, 62, 42))
    # Tiny steaming ceramic mug on mantle
    d.rectangle((53, 130, 57, 134), fill=(224, 232, 240))

    # Right outer safe pocket (x=256..288): snow-laden Nordic spruce + warm trail lantern
    for lvl in range(4):
        lw = 4 + lvl * 3
        ly = 138 + lvl * 9
        d.polygon([(274, ly), (274 - lw, ly + 11), (274 + lw, ly + 11)], fill=(18, 32, 44))
        d.line((274, ly, 274 - lw + 1, ly + 9), fill=(188, 212, 232))
    d.rectangle((272, 174, 276, 179), fill=(48, 34, 26))
    # Warm Scandinavian iron lantern post at x=260
    d.line((261, 152, 261, 179), fill=(46, 54, 68))
    d.rectangle((258, 146, 264, 153), fill=(36, 42, 54))
    d.rectangle((259, 148, 263, 151), fill=(248, 186, 86))

    c_snow = [(rng.randint(32, 64) if i % 3 != 2 else rng.randint(257, 287), rng.randint(0, 191), rng.choice([2, 4]), rng.uniform(0, 6.28)) for i in range(42)]
    embers = [(rng.randint(41, 54), rng.uniform(0, 1.0), rng.uniform(0, 6.28)) for _ in range(10)]

    chat_frames = []
    for f in range(N):
        fr = base.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))

        # Crackling 24fps multi-layer fireplace flame inside hearth (x=38..57, y=144..168)
        f1 = math.sin(theta * 2.0)
        f2 = math.cos(theta * 3.0)
        # Warm hearth glow cast onto hearth stone
        g_col = (int(78 + 14 * f1), int(38 + 10 * f1), int(24 + 4 * f1))
        dr.ellipse((39, 144, 56, 168), fill=g_col)
        # Outer orange flame tongues
        dr.polygon([(41, 166), (45 + int(f1 * 2), 148 - int(f2 * 2)), (49, 158), (52 - int(f2 * 2), 146 + int(f1 * 2)), (55, 166)], fill=(238, 112, 34))
        # Inner bright amber-gold core
        dr.polygon([(43, 166), (47 + int(f2 * 1.5), 153 - int(f1 * 1.5)), (52, 166)], fill=(255, 198, 76))
        dr.polygon([(45, 166), (48, 159 - int(f2)), (50, 166)], fill=(255, 244, 178))

        # Rising glowing embers inside chimney dark space
        for ex0, ph, sw in embers:
            u = ((f / float(N)) + ph) % 1.0
            ey = int(162 - u * 22)
            ex = int(ex0 + math.sin(u * 6.28 + sw) * 2.0)
            if 139 <= ey <= 162 and 38 <= ex <= 57:
                ec = (255, 214, 102) if u < 0.55 else (204, 88, 36)
                dr.point((ex, ey), fill=ec)

        # Tiny mug steam
        st_y = 128 - int((f / float(N)) * 10)
        st_x = 55 + int(round(math.sin(theta * 2) * 1.0))
        if 119 <= st_y <= 128:
            dr.point((st_x, st_y), fill=(176, 194, 212))

        # Gentle pulse on right trail lantern
        if math.sin(theta * 2) > -0.1:
            dr.rectangle((260, 148, 262, 151), fill=(255, 228, 134))

        # Falling Nordic snowflakes strictly in left & right outer safe pockets
        for sx0, sy0, sp, ph in c_snow:
            y = (sy0 + f * sp) % 192
            if y < H:
                x = int(sx0 + math.sin(theta + ph) * 2.2)
                if (31 <= x <= 64 and y < 120) or (256 <= x <= 288):
                    dr.point((x, y), fill=(216, 232, 246) if sp == 4 else (142, 170, 198))

        chat_frames.append(fr)

    hs = save_pixel_webp(home_frames, "home-03-nordic-hearth.webp", 42)
    cs = save_pixel_webp(chat_frames, "chat-03-nordic-hearth.webp", 42)

    save_theme({
        "id": "03-nordic-hearth",
        "label": "03 · Nordic Hearth",
        "mode": "dark",
        "seeds": {
            "background": "#0E1520",
            "foreground": "#EBF2F8",
            "primary": "#F59E42",
            "primaryForeground": "#1A1006",
            "codeForeground": "#7CC8F8",
            "sidebar": "#111A27",
            "card": "#172334",
            "homeGlow": "#F59E4234",
            "border": "#94B8DC26",
            "cardBorder": "#94B8DC3A",
            "link": "#7CC8F8",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#090E16",
            "cardStrong": "#1E2D42",
            "borderStrong": "#94B8DC4E",
            "cardBorderStrong": "#94B8DC66",
        },
        "syntax": {
            "comment": "#7F98B4",
            "punctuation": "#A4B8CE",
            "property": "#7CC8F8",
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": "#F59E42",
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#86EFAC",
            "attrName": "#93C5FD",
            "builtin": "#67E8F9",
            "operator": "#CBD5E1",
            "variable": "#EBF2F8",
            "attrValue": "#86EFAC",
            "keyword": "#F59E42",
            "function": "#7CC8F8",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-03-nordic-hearth.webp", "rendering": "pixelated", "opacity": 1},
            "chat": {"src": "assets/chat-03-nordic-hearth.webp", "rendering": "pixelated", "opacity": 1},
        },
    })
    print(f"OK 03 Nordic Hearth (24fps): home={hs//1024}KiB, chat={cs//1024}KiB")


# ===========================================================================
# 04 · RETRO PHOSPHOR CRT (Dark, 24fps 48f @ 42ms + hairline SVG chatColumn)
# ===========================================================================
def build_04_crt() -> None:
    W, H, N = 320, 180, 48

    # Base scanline phosphor screen
    scan_base = Image.new("RGB", (W, H), (11, 18, 14))
    px = scan_base.load()
    for y in range(H):
        scan = -2 if (y % 2 == 1) else 1
        for x in range(W):
            dx = (x - W / 2) / (W / 2)
            dy = (y - H / 2) / (H / 2)
            vig = max(0.0, 1.0 - 0.16 * (dx * dx + dy * dy))
            px[x, y] = (
                max(0, int((11 + scan) * vig)),
                max(0, int((18 + scan) * vig)),
                max(0, int((14 + scan) * vig)),
            )

    # --- HOME: 24fps P31 green oscilloscope grid & live harmonic trace ---
    hb = scan_base.copy()
    dh = ImageDraw.Draw(hb)
    gx0, gy0, gx1, gy1 = 44, 10, 276, 86
    for gx in range(gx0, gx1 + 1, 16):
        dh.line((gx, gy0, gx, gy1), fill=(16, 34, 24))
    for gy in range(gy0, gy1 + 1, 12):
        dh.line((gx0, gy, gx1, gy), fill=(16, 34, 24))
    dh.line((gx0, 48, gx1, 48), fill=(24, 62, 42))
    # Corner scope brackets
    for ox, oy, sx, sy in [(gx0, gy0, 1, 1), (gx1, gy0, -1, 1), (gx0, gy1, 1, -1), (gx1, gy1, -1, -1)]:
        dh.line((ox, oy, ox + sx * 8, oy), fill=(56, 212, 138))
        dh.line((ox, oy, ox, oy + sy * 8), fill=(56, 212, 138))

    home_frames = []
    for f in range(N):
        fr = hb.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))
        pts = []
        for x in range(gx0 + 2, gx1 - 1, 2):
            nx = (x - gx0) / float(gx1 - gx0)
            env = math.sin(math.pi * nx) ** 0.7
            val = (
                0.55 * math.sin(nx * 4.0 * math.pi - theta)
                + 0.30 * math.sin(nx * 10.0 * math.pi + theta * 2.0)
                + 0.15 * math.cos(nx * 16.0 * math.pi - theta)
            )
            y = int(round(48 + val * 24 * env))
            pts.append((x, y))
        # Soft phosphor bloom under-stroke
        for i in range(len(pts) - 1):
            dr.line((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]), fill=(28, 106, 68), width=3)
        for i in range(len(pts) - 1):
            dr.line((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]), fill=(94, 236, 168), width=1)
        # Bright moving CRT electron beam head
        head_idx = int((f / float(N)) * len(pts)) % len(pts)
        hx, hy = pts[head_idx]
        dr.rectangle((hx - 1, hy - 1, hx + 1, hy + 1), fill=(214, 255, 232))
        home_frames.append(fr)

    # --- CHAT: Single restrained bottom-left circular P31 radar at 24fps ---
    cb = scan_base.copy()
    cx, cy, R = 49, 152, 14
    d = ImageDraw.Draw(cb)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(34, 114, 74))
    d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), outline=(22, 68, 46))
    d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), outline=(18, 52, 36))
    d.line((cx - R, cy, cx + R, cy), fill=(20, 62, 42))
    d.line((cx, cy - R, cx, cy + R), fill=(20, 62, 42))
    for ox, oy, sx, sy in [(-16, -16, 1, 1), (16, -16, -1, 1), (-16, 16, 1, -1), (16, 16, -1, -1)]:
        d.line((cx + ox, cy + oy, cx + ox + sx * 3, cy + oy), fill=(44, 156, 98))
        d.line((cx + ox, cy + oy, cx + ox, cy + oy + sy * 3), fill=(44, 156, 98))

    blips = [(cx + 6, cy - 5, 0.8), (cx - 7, cy + 4, 3.9)]
    chat_frames = []
    for f in range(N):
        fr = cb.copy()
        dr = ImageDraw.Draw(fr)
        ang = 2.0 * math.pi * (f / float(N))
        for step in range(1, 9):
            a_t = ang - step * 0.08
            fade = max(0.0, 1.0 - step / 9.0)
            col = (int(14 + 34 * fade), int(38 + 130 * fade), int(26 + 80 * fade))
            dr.line((cx, cy, cx + int(math.cos(a_t) * (R - 1)), cy + int(math.sin(a_t) * (R - 1))), fill=col)
        dr.line((cx, cy, cx + int(math.cos(ang) * (R - 1)), cy + int(math.sin(ang) * (R - 1))), fill=(110, 231, 183))
        dr.point((cx, cy), fill=(185, 250, 215))
        for bx, by, ba in blips:
            diff = (ang - ba) % (2.0 * math.pi)
            if diff < 2.2:
                k = max(0.0, 1.0 - diff / 2.2)
                dr.point((bx, by), fill=(int(48 + 145 * k), int(120 + 135 * k), int(80 + 130 * k)))
        chat_frames.append(fr)

    col_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <linearGradient id="crt-hair" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38D389" stop-opacity="0"/>
      <stop offset="15%" stop-color="#38D389" stop-opacity="0.22"/>
      <stop offset="85%" stop-color="#38D389" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#38D389" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="crt-glint" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38D389" stop-opacity="0"/>
      <stop offset="50%" stop-color="#6EE7B7" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#38D389" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .glint { animation: gl 9s linear infinite; }
    @keyframes gl { 0% { transform: translateY(-90px); opacity: 0; } 12% { opacity: 0.9; } 88% { opacity: 0.9; } 100% { transform: translateY(960px); opacity: 0; } }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
  <rect x="2" y="16" width="1" height="96%" fill="url(#crt-hair)"/>
  <g class="glint"><rect x="1.5" y="0" width="2" height="72" rx="1" fill="url(#crt-glint)"/></g>
  <svg x="100%" y="0" width="4" height="100%" overflow="visible">
    <rect x="-3" y="16" width="1" height="96%" fill="url(#crt-hair)"/>
  </svg>
  <svg x="0" y="0" width="24" height="24" viewBox="0 0 24 24">
    <path d="M 2.5 18 L 2.5 6 L 15 6" stroke="#38D389" stroke-opacity="0.56" stroke-width="1.4" fill="none"/>
  </svg>
  <svg x="100%" y="0" width="24" height="24" overflow="visible">
    <g transform="translate(-24, 0)">
      <path d="M 21.5 18 L 21.5 6 L 9 6" stroke="#38D389" stroke-opacity="0.56" stroke-width="1.4" fill="none"/>
    </g>
  </svg>
  <svg x="0" y="100%" width="24" height="24" overflow="visible">
    <g transform="translate(0, -24)">
      <path d="M 2.5 6 L 2.5 18 L 15 18" stroke="#38D389" stroke-opacity="0.56" stroke-width="1.4" fill="none"/>
    </g>
  </svg>
  <svg x="100%" y="100%" width="24" height="24" overflow="visible">
    <g transform="translate(-24, -24)">
      <path d="M 21.5 6 L 21.5 18 L 9 18" stroke="#38D389" stroke-opacity="0.56" stroke-width="1.4" fill="none"/>
    </g>
  </svg>
</svg>'''

    hs = save_pixel_webp(home_frames, "home-04-retro-phosphor-crt.webp", 42)
    cs = save_pixel_webp(chat_frames, "chat-04-retro-phosphor-crt.webp", 42)
    save_svg("chat-col-04-retro-phosphor-crt.svg", col_svg)

    save_theme({
        "id": "04-retro-phosphor-crt",
        "label": "04 · Retro Phosphor CRT",
        "mode": "dark",
        "seeds": {
            "background": "#0B120E",
            "foreground": "#E2F4E9",
            "primary": "#38D389",
            "primaryForeground": "#061A10",
            "codeForeground": "#6EE7B7",
            "sidebar": "#0E1712",
            "card": "#132119",
            "homeGlow": "#38D38930",
            "border": "#38D38928",
            "cardBorder": "#38D3893A",
            "link": "#5EEAD4",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#FB7185",
            "sidebarStrong": "#070C09",
            "cardStrong": "#192B21",
            "borderStrong": "#38D38950",
            "cardBorderStrong": "#38D38968",
        },
        "syntax": {
            "comment": "#6D977E",
            "punctuation": "#95B8A3",
            "property": "#6EE7B7",
            "deleted": "#FB7185",
            "inserted": "#4ADE80",
            "tag": "#38D389",
            "constant": "#FDE68A",
            "number": "#FDBA74",
            "string": "#A7F3D0",
            "attrName": "#5EEAD4",
            "builtin": "#34D399",
            "operator": "#95B8A3",
            "variable": "#E2F4E9",
            "attrValue": "#A7F3D0",
            "keyword": "#38D389",
            "function": "#6EE7B7",
            "className": "#FDE68A",
            "regex": "#FDA4AF",
        },
        "wallpapers": {
            "home": {"src": "assets/home-04-retro-phosphor-crt.webp", "rendering": "pixelated", "opacity": 1},
            "chat": {"src": "assets/chat-04-retro-phosphor-crt.webp", "rendering": "pixelated", "opacity": 1},
            "chatColumn": {"src": "assets/chat-col-04-retro-phosphor-crt.svg", "rendering": "auto", "opacity": 0.9},
        },
    })
    print(f"OK 04 Retro Phosphor CRT (24fps): home={hs//1024}KiB, chat={cs//1024}KiB")


# ===========================================================================
# 05 · BRAUN / TE FIELD (Light, Industrial Matte Silver + Signal Orange VU!)
# ===========================================================================
def build_05_braun_te() -> None:
    W, H, N = 480, 270, 48  # Crisp 480x270 industrial pixel grid @ 24fps (42ms)
    bg = (234, 236, 233)    # #EAECE9 anodized matte aluminum

    # --- HOME: Minimalist Dieter Rams / Teenage Engineering top instrument panel ---
    base_h = Image.new("RGB", (W, H), bg)
    px = base_h.load()
    # Subtle anodized micro-texture in top instrument deck y=0..112
    for y in range(116):
        k = max(0.0, 1.0 - max(0, y - 78) / 38.0)
        br = int(round(-4 * k))
        for x in range(W):
            grain = 1 if ((x + y * 3) % 7 == 0) else 0
            px[x, y] = (bg[0] + br + grain, bg[1] + br + grain, bg[2] + br + grain)

    dh = ImageDraw.Draw(base_h)
    # Recessed brushed aluminum hairline frame across upper console
    dh.rounded_rectangle((76, 18, 404, 96), radius=5, fill=(224, 226, 222), outline=(196, 199, 194), width=1)
    # Left Dieter Rams precision circular perforated speaker grille (8x6 dot matrix)
    for gy in range(32, 82, 7):
        for gx in range(96, 152, 7):
            dist = math.hypot(gx - 122, gy - 56)
            if dist <= 25:
                dh.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=(124, 128, 126))
    # Center recessed dark OLED field meter bezel (x=172..314, y=30..84)
    dh.rounded_rectangle((172, 30, 314, 84), radius=3, fill=(24, 27, 30), outline=(170, 174, 170), width=1)
    # Subtle calibration tick lines inside OLED
    for tick_x in range(184, 306, 12):
        dh.line((tick_x, 76, tick_x, 79), fill=(68, 74, 80))
    # Right minimalist machined rotary dial (white/grey cap + orange indicator marker)
    dh.ellipse((340, 36, 384, 80), fill=(210, 213, 209), outline=(168, 172, 168), width=1)
    dh.ellipse((344, 40, 380, 76), fill=(238, 240, 237), outline=(188, 191, 187), width=1)
    dh.line((362, 58, 372, 46), fill=(224, 79, 22), width=2)  # Signature Braun/TE orange pointer

    home_frames = []
    for f in range(N):
        fr = base_h.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))
        # 12 crisp TE-style OLED spectral / VU bars oscillating gently inside recessed display
        for b_idx in range(12):
            bx = 182 + b_idx * 10
            amp = 0.45 + 0.35 * math.sin(theta + b_idx * 0.65) + 0.18 * math.cos(theta * 2.0 - b_idx * 0.9)
            n_segs = max(1, min(9, int(round(amp * 9))))
            for s in range(n_segs):
                sy = 71 - s * 4
                # Lower 6 segments calm aluminum-white/mint, top 3 signature Braun signal orange!
                col = (232, 92, 34) if s >= 6 else ((72, 184, 134) if s >= 4 else (196, 206, 202))
                dr.rectangle((bx, sy, bx + 6, sy + 2), fill=col)
        # Tiny blinking orange SYNC LED above rotary dial
        led_on = math.sin(theta * 2.0) > 0.15
        dr.ellipse((388, 28, 392, 32), fill=(232, 82, 24) if led_on else (164, 168, 164))
        home_frames.append(fr)

    # --- CHAT: Spotless matte silver center + compact vertical Field VU module in left pocket (x=48..98, y=194..258) ---
    base_c = Image.new("RGB", (W, H), bg)
    dc = ImageDraw.Draw(base_c)
    # Recessed single compact Braun/TE Pocket Field Meter strictly in x=50..96 (10.4%..20.0%!)
    dc.rounded_rectangle((50, 194, 96, 256), radius=4, fill=(224, 226, 222), outline=(192, 195, 190), width=1)
    # Dark mini OLED window
    dc.rounded_rectangle((55, 200, 91, 232), radius=2, fill=(24, 27, 30), outline=(172, 176, 172), width=1)
    # Subtle micro machined grille below OLED (3 rows of tiny precision holes)
    for gy in (240, 245, 250):
        for gx in range(58, 76, 5):
            dc.point((gx, gy), fill=(122, 126, 124))
    # Tiny orange tactile encoder button bottom-right of module
    dc.ellipse((79, 239, 90, 250), fill=(224, 79, 22), outline=(182, 58, 14), width=1)
    dc.point((84, 244), fill=(252, 224, 208))

    chat_frames = []
    for f in range(N):
        fr = base_c.copy()
        dr = ImageDraw.Draw(fr)
        theta = 2.0 * math.pi * (f / float(N))
        # 5 crisp vertical micro VU bars inside mini OLED
        for b_idx in range(5):
            bx = 59 + b_idx * 6
            amp = 0.42 + 0.36 * math.sin(theta + b_idx * 0.9) + 0.16 * math.cos(theta * 2.0 - b_idx * 0.7)
            n_segs = max(1, min(6, int(round(amp * 6))))
            for s in range(n_segs):
                sy = 226 - s * 4
                col = (232, 92, 34) if s >= 4 else ((78, 188, 138) if s == 3 else (194, 204, 200))
                dr.rectangle((bx, sy, bx + 3, sy + 2), fill=col)
        # Tiny status LED pulse top-right of mini module
        if math.sin(theta) > 0.2:
            dr.rectangle((88, 197, 90, 198), fill=(232, 82, 24))
        chat_frames.append(fr)

    col_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <linearGradient id="te-rail" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1C1E21" stop-opacity="0"/>
      <stop offset="12%" stop-color="#1C1E21" stop-opacity="0.14"/>
      <stop offset="88%" stop-color="#1C1E21" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#1C1E21" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .tick { animation: tk 7s ease-in-out infinite; }
    @keyframes tk { 0%,100%{opacity:0.25;} 50%{opacity:0.78;} }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
  </style>
  <rect x="2" y="18" width="1" height="94%" fill="url(#te-rail)"/>
  <svg x="100%" y="0" width="4" height="100%" overflow="visible">
    <rect x="-3" y="18" width="1" height="94%" fill="url(#te-rail)"/>
  </svg>
  <svg x="0" y="0" width="18" height="18" viewBox="0 0 18 18">
    <rect class="tick" x="1" y="6" width="5" height="2" rx="1" fill="#E04F16"/>
  </svg>
  <svg x="100%" y="100%" width="18" height="18" overflow="visible">
    <g transform="translate(-18, -18)">
      <path d="M 15 4 L 15 14 L 5 14" stroke="#1C1E21" stroke-opacity="0.28" stroke-width="1.2" fill="none"/>
    </g>
  </svg>
</svg>'''

    hs = save_pixel_webp(home_frames, "home-05-braun-te-field.webp", 42)
    cs = save_pixel_webp(chat_frames, "chat-05-braun-te-field.webp", 42)
    save_svg("chat-col-05-braun-te-field.svg", col_svg)

    save_theme({
        "id": "05-braun-te-field",
        "label": "05 · Braun / TE Field",
        "mode": "light",
        "seeds": {
            "background": "#EAECE9",
            "foreground": "#1C1E21",
            "primary": "#C94310",
            "primaryForeground": "#FFFFFF",
            "codeForeground": "#1F5682",
            "sidebar": "#E0E3DF",
            "card": "#F5F6F4",
            "homeGlow": "#E04F1622",
            "border": "#1C1E211E",
            "cardBorder": "#1C1E212A",
            "link": "#1F5682",
            "success": "#1B6B4F",
            "warning": "#9A5B0E",
            "error": "#B5342E",
            "sidebarStrong": "#D5D9D4",
            "cardStrong": "#FFFFFF",
            "borderStrong": "#1C1E2140",
            "cardBorderStrong": "#1C1E2154",
        },
        "syntax": {
            "comment": "#5F6662",
            "punctuation": "#4A504D",
            "property": "#1F5682",
            "deleted": "#B5342E",
            "inserted": "#1B6B4F",
            "tag": "#C94310",
            "constant": "#4B4E8C",
            "number": "#9A5B0E",
            "string": "#1E6650",
            "attrName": "#1F5682",
            "builtin": "#195A6B",
            "operator": "#4A504D",
            "variable": "#1C1E21",
            "attrValue": "#1E6650",
            "keyword": "#C94310",
            "function": "#1F5682",
            "className": "#4B4E8C",
            "regex": "#9E3B4A",
        },
        "wallpapers": {
            "home": {"src": "assets/home-05-braun-te-field.webp", "rendering": "pixelated", "opacity": 1},
            "chat": {"src": "assets/chat-05-braun-te-field.webp", "rendering": "pixelated", "opacity": 1},
            "chatColumn": {"src": "assets/chat-col-05-braun-te-field.svg", "rendering": "auto", "opacity": 0.9},
        },
    })
    print(f"OK 05 Braun / TE Field (24fps Light): home={hs//1024}KiB, chat={cs//1024}KiB")


def main() -> None:
    build_01_kyoto()
    build_02_citypop()
    build_03_nordic_hearth()
    build_04_crt()
    build_05_braun_te()
    print("ALL PIXEL & HARDWARE THEMES (01-05) BUILT CLEANLY!")


if __name__ == "__main__":
    main()
