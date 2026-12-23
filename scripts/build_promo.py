"""Generate studio-grade promotional showcase assets under promo/:

  1. promo/00-hero-showcase.png      (1920x1140) Flagship Hero Poster (Full Desktop UI + 4 Featured Cards + 15-Theme Strip)
  2. promo/00-workflow-hook.png      (1920x880)  Killer Hook: Zero-Mention Photo/GIF -> Motion vs Static + Wide-Table Safe Geometry
  3. promo/group-1-pixel-hardware.png(1920x1380) Group 1: Retro Pixel & Industrial Hardware (01-05, Home + Real Chat/Code/Table)
  4. promo/group-2-shaders-optics.png(1920x1420) Group 2: HD Optical Shaders & Darkroom Optics (06-11, Home + Real Chat/Code/Table)
  5. promo/group-3-museum-nasa.png   (1920x1240) Group 3: CC0 Museum Masterpieces & NASA Deep Space (12-15, Home + Real Chat/Code/Table)
  6. promo/00-live-demo.gif          (960x580)   Real Animated Live-Motion Demo cycling 4 flagship themes inside authentic Antigravity UI

Usage:
    python scripts/build_promo.py
"""

from __future__ import annotations

import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = ROOT / "themes"
PROMO = ROOT / "promo"
PROMO.mkdir(parents=True, exist_ok=True)


def find_browser() -> str:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge") or "",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise RuntimeError("No Chromium/Edge executable found.")


def load_themes() -> dict[str, dict]:
    out = {}
    for p in sorted(THEMES_DIR.glob("*.json")):
        t = json.loads(p.read_text(encoding="utf-8"))
        out[t["id"]] = t
    return out


_URI_CACHE: dict[tuple[str, int], str] = {}


def asset_uri(rel_src: str, frame_idx: int = 0) -> str:
    """Return data URI for SVG or a crisp selected frame of animated WebP (so headless Chromium screenshots an expressive mid-cycle frame)."""
    key = (rel_src, frame_idx)
    if key in _URI_CACHE:
        return _URI_CACHE[key]
    p = ROOT / rel_src
    if p.suffix.lower() == ".svg":
        raw = p.read_bytes()
        uri = f"data:image/svg+xml;base64,{base64.b64encode(raw).decode('ascii')}"
    else:
        with Image.open(p) as im:
            nf = getattr(im, "n_frames", 1)
            if nf > 1 and frame_idx > 0:
                im.seek(frame_idx % nf)
            rgb = im.convert("RGB")
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                tmp_path = Path(tf.name)
            try:
                rgb.save(tmp_path, format="PNG", optimize=True)
                raw = tmp_path.read_bytes()
            finally:
                tmp_path.unlink(missing_ok=True)
        uri = f"data:image/png;base64,{base64.b64encode(raw).decode('ascii')}"
    _URI_CACHE[key] = uri
    return uri


def render_html(browser: str, html_str: str, dest: Path, width: int, height: int, transparent: bool = False) -> None:
    with tempfile.TemporaryDirectory(prefix="atc_promo_") as td:
        hp = Path(td) / "page.html"
        hp.write_text(html_str, encoding="utf-8")
        prof = Path(td) / "prof"
        cmd = [
            browser,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--user-data-dir={prof}",
            f"--window-size={width},{height}",
            f"--screenshot={dest}",
        ]
        if transparent:
            cmd.append("--default-background-color=00000000")
        cmd.append(hp.as_uri())
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        if res.returncode != 0 or not dest.exists():
            raise RuntimeError(f"Chromium render failed for {dest.name}: {res.stderr}")


# ---------------------------------------------------------------------------
# Authentic Antigravity Desktop UI Mini-Window Builder (HTML Component)
# ---------------------------------------------------------------------------

META = {
    "01-kyoto-pixel-rain": ("24fps Pixel", "Rainy Kyoto pagoda, cat shoji window & swaying lantern"),
    "02-citypop-highway": ("24fps Pixel", "Bottom-to-top 80s coastal highway & retro sports car"),
    "03-nordic-hearth": ("24fps Pixel", "Snowy A-frame spruce cabin & crackling stone hearth"),
    "04-retro-phosphor-crt": ("24fps CRT", "P31 green oscilloscope, radar & zero-stretch brackets"),
    "05-braun-te-field": ("24fps Light", "Dieter Rams / TE matte silver deck & orange OLED VU"),
    "06-liquid-silk": ("HD 1280p q98", "7.2s slow optical satin silk flow · zero macroblocks"),
    "07-iceland-aurora": ("HD 1280p q98", "6.0s Arctic emerald-violet aurora curtains & stars"),
    "08-topo-contour": ("HD Shader", "Analytical anti-aliased Swiss alpine elevation lines"),
    "09-halftone-dawn": ("HD Shader", "Kinetic Bauhaus Risograph sunrise over cotton paper"),
    "10-espresso-film": ("60fps 3.7KB SVG", "Pure Leica 35mm darkroom warm bokeh & fine grain"),
    "11-linen-daylight": ("60fps 3.0KB SVG", "Mediterranean sunlit plaster caustics · zero objects"),
    "12-hokusai-great-wave": ("CC0 · 18fps", "Met/Wikimedia 1831 · Edo sea-spray & angled breeze"),
    "13-monet-water-lilies": ("CC0 · 18fps", "Monet 1905 Nymphéas · dappled pond water shimmer"),
    "14-song-dynasty-ink": ("PD · 18fps", "Ma Yuan c.1200 · drifting silk mist & spring petals"),
    "15-james-webb-nebula": ("NASA · 18fps", "JWST Cosmic Cliffs · 6-point diffraction starlight"),
}


def app_chat_window(t: dict, compact: bool = False, show_sidebar: bool = True, frame_idx: int = 18) -> str:
    s = t["seeds"]
    syn = t["syntax"]
    wp = t["wallpapers"]
    is_dark = t["mode"] == "dark"
    chat_uri = asset_uri(wp["chat"]["src"], frame_idx)
    rend = "pixelated" if wp["chat"].get("rendering") == "pixelated" else "auto"
    col_html = ""
    if "chatColumn" in wp:
        col_html = f'<img class="ag-col-wp" src="{asset_uri(wp["chatColumn"]["src"], 0)}" style="opacity:{wp["chatColumn"].get("opacity", 1)};" />'

    tbl_bg = "rgba(255,255,255,0.045)" if is_dark else "rgba(15,23,42,0.04)"
    code_bg = "rgba(255,255,255,0.045)" if is_dark else "rgba(15,23,42,0.045)"
    border = s.get("cardBorder", "rgba(128,128,128,0.25)")
    sb_border = s.get("border", "rgba(128,128,128,0.18)")
    cls = "ag-win compact" if compact else "ag-win full"

    sidebar_html = ""
    if show_sidebar:
        sidebar_html = f'''
        <aside class="ag-sidebar" style="background:{s['sidebar']}; border-right:1px solid {sb_border}; color:{s['foreground']};">
          <div class="ag-win-dots"><span></span><span></span><span></span></div>
          <div class="ag-sb-btn" style="background:{s['card']}; border:1px solid {border}; color:{s['foreground']};">+ New Chat</div>
          <div class="ag-sb-group" style="color:{syn['comment']};">WORKSPACE</div>
          <div class="ag-sb-item active" style="background:{s['card']}; color:{s['foreground']};">Theme Craft v1.0</div>
          <div class="ag-sb-item" style="color:{syn['comment']};">Wide-Table QA Audit</div>
          <div class="ag-sb-item" style="color:{syn['comment']};">Shader Pipeline</div>
          <div class="ag-sb-foot" style="border-top:1px solid {sb_border}; color:{syn['comment']};">
            <span class="dot" style="background:{s['primary']};"></span> {html.escape(t['label'].split('·')[-1].strip())}
          </div>
        </aside>'''

    code_block = (
        f'<div class="ag-code" style="background:{code_bg}; border:1px solid {border};">'
        f'<span style="color:{syn["keyword"]};">def</span> <span style="color:{syn["function"]};">verify_safe_zone</span>(width_ratio):<br/>'
        f'&nbsp;&nbsp;<span style="color:{syn["comment"]};"># Wide Markdown table spans 20.5%..78.5%</span><br/>'
        f'&nbsp;&nbsp;<span style="color:{syn["keyword"]};">return</span> <span style="color:{syn["string"]};">"AAA &gt; 14:1 · Zero Collision"</span>'
        f'</div>'
    )

    return f'''
    <div class="{cls}" style="background:{s['background']}; color:{s['foreground']}; border:1px solid {border};">
      {sidebar_html}
      <main class="ag-pane" style="background:{s['background']};">
        <img class="ag-wp" src="{chat_uri}" style="image-rendering:{rend};" />
        <div class="ag-col-wrap">{col_html}</div>
        <div class="ag-stage">
          <div class="ag-user-msg" style="background:{s['card']}; border:1px solid {border}; color:{s['foreground']};">
            Compare contrast &amp; layout safety for <b>{html.escape(t['label'])}</b>
          </div>
          <div class="ag-ai-prose" style="color:{s['foreground']};">
            Verified on <code style="color:{s['codeForeground']};">1.47:1</code> desktop pane. Reading well stays clear across prose, code, and wide tables:
          </div>
          {code_block}
          <table class="ag-table" style="background:{tbl_bg}; border-color:{border}; color:{s['foreground']};">
            <thead><tr><th>Surface</th><th>Safe Zone</th><th>Contrast</th><th>Status</th></tr></thead>
            <tbody>
              <tr><td>Chat Center</td><td>20.5% – 78.5%</td><td>&gt; 14:1 AAA</td><td style="color:{s['success']};">Verified</td></tr>
              <tr><td>Outer Pocket</td><td>9.5% – 21.0%</td><td>Zero Overlap</td><td style="color:{s['link']};">Native</td></tr>
            </tbody>
          </table>
          <div class="ag-composer" style="background:{s['card']}; border:1px solid {border};">
            <div class="ag-comp-ph" style="color:{syn['comment']};">Ask anything, or drop any photo / GIF to craft a theme...</div>
            <div class="ag-comp-foot">
              <span style="color:{s['link']}; font-weight:600;">Antigravity · Native /theme</span>
              <span class="ag-send" style="background:{s['primary']}; color:{s['primaryForeground']};">↑</span>
            </div>
          </div>
        </div>
      </main>
    </div>'''


def app_home_card(t: dict, frame_idx: int = 18) -> str:
    s = t["seeds"]
    syn = t["syntax"]
    wp = t["wallpapers"]
    is_dark = t["mode"] == "dark"
    home_uri = asset_uri(wp["home"]["src"], frame_idx)
    rend = "pixelated" if wp["home"].get("rendering") == "pixelated" else "auto"
    pill_bg = "rgba(255,255,255,0.12)" if is_dark else "rgba(255,255,255,0.68)"
    border = s.get("cardBorder", "rgba(128,128,128,0.25)")

    return f'''
    <div class="ag-home-card" style="background:{s['background']}; color:{s['foreground']}; border:1px solid {border};">
      <div class="ag-home-wp-wrap"><img class="ag-wp" src="{home_uri}" style="image-rendering:{rend};" /></div>
      <div class="ag-home-inner">
        <div class="ag-pill" style="background:{pill_bg}; border:1px solid {border}; color:{s['foreground']};">What to do next?</div>
        <div class="ag-home-comp" style="background:{s['card']}; border:1px solid {border};">
          <div style="color:{syn['comment']}; font-size:9px;">Start a new conversation...</div>
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span style="color:{s['link']}; font-size:8.5px; font-weight:600;">Antigravity</span>
            <span class="ag-send sm" style="background:{s['primary']}; color:{s['primaryForeground']};">↑</span>
          </div>
        </div>
      </div>
    </div>'''


COMMON_CSS = '''
* { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", "Inter", "Microsoft YaHei UI", system-ui, sans-serif; }
body { background: #07090F; color: #F8FAFC; -webkit-font-smoothing: antialiased; }
code, .ag-code { font-family: "Cascadia Code", "JetBrains Mono", Consolas, monospace; }

.board {
  width: 100%; height: 100%; padding: 34px 42px 32px;
  background:
    radial-gradient(ellipse 80% 50% at 15% 0%, rgba(56, 189, 248, 0.10), transparent 60%),
    radial-gradient(ellipse 70% 50% at 88% 4%, rgba(168, 85, 247, 0.09), transparent 58%),
    linear-gradient(180deg, #090C14 0%, #07090F 100%);
  display: flex; flex-direction: column; gap: 22px;
}

.hdr { display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; }
.eyebrow {
  display: inline-flex; align-items: center; gap: 8px;
  font-size: 12px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase;
  color: #7DD3FC; margin-bottom: 8px;
}
.eyebrow .pill-tag {
  background: rgba(56,189,248,0.14); border: 1px solid rgba(56,189,248,0.34);
  padding: 3px 10px; border-radius: 999px; color: #BAE6FD;
}
.title { font-size: 36px; font-weight: 800; letter-spacing: -0.025em; line-height: 1.12; color: #FFFFFF; }
.subtitle { font-size: 15.5px; color: #94A3B8; margin-top: 6px; line-height: 1.45; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; justify-content: flex-end; }
.chip {
  font-size: 12.5px; font-weight: 600; padding: 6px 13px; border-radius: 999px;
  background: rgba(255,255,255,0.055); border: 1px solid rgba(255,255,255,0.12); color: #E2E8F0;
  white-space: nowrap;
}
.chip.accent { background: rgba(56,189,248,0.14); border-color: rgba(56,189,248,0.34); color: #E0F2FE; }

/* Authentic Antigravity Desktop Window */
.ag-win { display: flex; width: 100%; height: 100%; border-radius: 14px; overflow: hidden; box-shadow: 0 20px 46px rgba(0,0,0,0.48); }
.ag-sidebar { width: 146px; flex-shrink: 0; padding: 12px 10px; display: flex; flex-direction: column; gap: 7px; }
.ag-win.compact .ag-sidebar { width: 92px; padding: 8px 6px; gap: 5px; }
.ag-win-dots { display: flex; gap: 5px; margin-bottom: 5px; }
.ag-win-dots span { width: 8px; height: 8px; border-radius: 50%; background: rgba(148,163,184,0.35); }
.ag-win-dots span:nth-child(1) { background: #F87171; }
.ag-win-dots span:nth-child(2) { background: #FBBF24; }
.ag-win-dots span:nth-child(3) { background: #4ADE80; }
.ag-sb-btn { font-size: 10.5px; font-weight: 600; padding: 6px 8px; border-radius: 8px; text-align: center; }
.ag-win.compact .ag-sb-btn { font-size: 8.5px; padding: 4px 5px; border-radius: 6px; }
.ag-sb-group { font-size: 8.5px; font-weight: 700; letter-spacing: 0.09em; margin-top: 4px; padding: 0 4px; }
.ag-sb-item { font-size: 10px; padding: 5px 7px; border-radius: 7px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ag-win.compact .ag-sb-item { font-size: 8px; padding: 3.5px 5px; }
.ag-sb-item.active { font-weight: 600; }
.ag-sb-foot { margin-top: auto; padding-top: 8px; font-size: 9px; display: flex; align-items: center; gap: 5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ag-sb-foot .dot { width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }

.ag-pane { position: relative; flex: 1; overflow: hidden; }
.ag-wp { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center; }
.ag-col-wrap { position: absolute; top: 0; bottom: 0; left: 21.5%; width: 57%; pointer-events: none; z-index: 2; }
.ag-col-wp { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: fill; }

/* Wide Markdown table spans exact 20.5%..78.5% real desktop footprint */
.ag-stage {
  position: absolute; left: 20.5%; width: 58%; bottom: 14px; z-index: 4;
  display: flex; flex-direction: column; gap: 8px;
}
.ag-win.compact .ag-stage { bottom: 10px; gap: 5px; }
.ag-user-msg { align-self: flex-end; font-size: 10.5px; padding: 6px 10px; border-radius: 10px; max-width: 86%; }
.ag-win.compact .ag-user-msg { font-size: 8.5px; padding: 4px 7px; border-radius: 7px; }
.ag-ai-prose { font-size: 11px; line-height: 1.45; }
.ag-win.compact .ag-ai-prose { font-size: 8.5px; line-height: 1.35; }
.ag-code { font-size: 10px; line-height: 1.45; padding: 7px 10px; border-radius: 8px; }
.ag-win.compact .ag-code { font-size: 8px; line-height: 1.35; padding: 5px 7px; border-radius: 6px; }
.ag-table { width: 100%; border-collapse: collapse; font-size: 10px; border: 1px solid; border-radius: 7px; overflow: hidden; }
.ag-win.compact .ag-table { font-size: 8px; }
.ag-table th, .ag-table td { padding: 4.5px 7px; text-align: left; border-bottom: 1px solid rgba(148,163,184,0.16); }
.ag-win.compact .ag-table th, .ag-win.compact .ag-table td { padding: 3px 5px; }
.ag-composer { margin: 2px 3% 0; padding: 8px 11px; border-radius: 10px; display: flex; flex-direction: column; gap: 10px; }
.ag-win.compact .ag-composer { padding: 6px 8px; border-radius: 8px; gap: 6px; }
.ag-comp-ph { font-size: 10px; }
.ag-win.compact .ag-comp-ph { font-size: 8px; }
.ag-comp-foot { display: flex; justify-content: space-between; align-items: center; font-size: 9.5px; }
.ag-win.compact .ag-comp-foot { font-size: 8px; }
.ag-send { width: 20px; height: 20px; border-radius: 999px; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; }
.ag-send.sm { width: 15px; height: 15px; font-size: 9px; }

/* Authentic Home Preview Card */
.ag-home-card { position: relative; width: 100%; height: 100%; border-radius: 12px; overflow: hidden; box-shadow: 0 12px 28px rgba(0,0,0,0.42); }
.ag-home-wp-wrap {
  position: absolute; inset: 0;
  -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
  mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
}
.ag-home-inner { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding-top: 38px; gap: 8px; z-index: 3; }
.ag-pill { padding: 4px 12px; border-radius: 999px; font-size: 10px; font-weight: 700; backdrop-filter: blur(8px); }
.ag-home-comp { width: 64%; padding: 6px 8px; border-radius: 8px; display: flex; flex-direction: column; gap: 7px; }

/* Theme Exhibition Card (Chat + Home pair + Caption Bar) */
.ex-card {
  background: rgba(255,255,255,0.032); border: 1px solid rgba(255,255,255,0.10);
  border-radius: 16px; padding: 12px; display: flex; flex-direction: column; gap: 10px;
}
.ex-visuals { display: grid; grid-template-columns: 1.92fr 1fr; gap: 10px; flex: 1; min-height: 0; }
.ex-meta { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 0 2px; }
.ex-name { font-size: 15px; font-weight: 700; color: #F8FAFC; }
.ex-desc { font-size: 12px; color: #94A3B8; margin-top: 2px; }
.ex-badges { display: flex; gap: 6px; flex-shrink: 0; }
.badge-mode { font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 999px; }
.badge-mode.dark { background: rgba(15,23,42,0.9); border: 1px solid rgba(148,163,184,0.3); color: #CBD5E1; }
.badge-mode.light { background: rgba(254,249,195,0.14); border: 1px solid rgba(250,204,21,0.34); color: #FDE68A; }
.badge-tech { font-size: 11px; font-weight: 600; padding: 3px 9px; border-radius: 999px; background: rgba(56,189,248,0.12); border: 1px solid rgba(56,189,248,0.28); color: #BAE6FD; }
'''


# ---------------------------------------------------------------------------
# 1. HERO SHOWCASE (promo/00-hero-showcase.png)
# ---------------------------------------------------------------------------
def build_hero(browser: str, themes: dict[str, dict]) -> None:
    flagship = themes["12-hokusai-great-wave"]
    featured_ids = ["01-kyoto-pixel-rain", "05-braun-te-field", "07-iceland-aurora", "15-james-webb-nebula"]
    strip_html = ""
    for tid in sorted(themes.keys()):
        t = themes[tid]
        uri = asset_uri(t["wallpapers"]["home"]["src"], 18)
        rend = "pixelated" if t["wallpapers"]["home"].get("rendering") == "pixelated" else "auto"
        short = tid.split("-", 1)[0]
        mode_dot = "#38BDF8" if t["mode"] == "dark" else "#FBBF24"
        strip_html += (
            f'<div class="strip-item" style="background:{t["seeds"]["background"]};">'
            f'<img src="{uri}" style="image-rendering:{rend};" />'
            f'<span class="strip-num"><i style="background:{mode_dot};"></i>{short}</span>'
            f'</div>'
        )

    feat_cards = ""
    for tid in featured_ids:
        t = themes[tid]
        tag, _ = META[tid]
        feat_cards += f'''
        <div class="hero-mini">
          <div class="hero-mini-view">{app_home_card(t, frame_idx=20)}</div>
          <div class="hero-mini-bar">
            <span>{html.escape(t['label'])}</span>
            <em>{tag}</em>
          </div>
        </div>'''

    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{COMMON_CSS}
    .hero-main {{ display: grid; grid-template-columns: 1.56fr 1fr; gap: 18px; height: 700px; }}
    .hero-left {{ display: flex; flex-direction: column; gap: 10px; }}
    .hero-left-win {{ flex: 1; min-height: 0; }}
    .hero-caption {{ display: flex; justify-content: space-between; font-size: 12.5px; color: #94A3B8; padding: 0 4px; }}
    .hero-right {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 14px; }}
    .hero-mini {{ background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.10); border-radius: 14px; padding: 9px; display: flex; flex-direction: column; gap: 7px; }}
    .hero-mini-view {{ flex: 1; min-height: 0; }}
    .hero-mini-bar {{ display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; font-weight: 700; color: #E2E8F0; padding: 0 2px; }}
    .hero-mini-bar em {{ font-style: normal; font-size: 10.5px; color: #7DD3FC; font-weight: 600; }}
    .strip-wrap {{ display: flex; flex-direction: column; gap: 8px; }}
    .strip-label {{ display: flex; justify-content: space-between; font-size: 12px; color: #94A3B8; font-weight: 600; }}
    .strip {{ display: grid; grid-template-columns: repeat(15, 1fr); gap: 8px; height: 84px; }}
    .strip-item {{ position: relative; border-radius: 8px; overflow: hidden; border: 1px solid rgba(255,255,255,0.15); }}
    .strip-item img {{ width: 100%; height: 100%; object-fit: cover; }}
    .strip-num {{ position: absolute; bottom: 4px; left: 4px; font-size: 9.5px; font-weight: 800; padding: 1px 5px; border-radius: 5px; background: rgba(7,9,15,0.78); color: #F8FAFC; display: inline-flex; align-items: center; gap: 3px; }}
    .strip-num i {{ display: inline-block; width: 5px; height: 5px; border-radius: 50%; }}
    </style></head><body>
    <div class="board" style="width:1920px; height:1140px;">
      <header class="hdr">
        <div>
          <div class="eyebrow"><span class="pill-tag">100% NATIVE /THEME PLUGIN</span> GOOGLE ANTIGRAVITY v2.43+ · v1.0.0</div>
          <div class="title">Antigravity Theme Craft · 15 Living Native Themes</div>
          <div class="subtitle">Zero AI-slop SVGs · Tested against real 20.5%–78.5% wide Markdown tables · Drop any photo or GIF in chat to craft custom themes</div>
        </div>
        <div class="chips">
          <span class="chip accent">7 Light + 8 Dark</span>
          <span class="chip">Zero Electron Patching</span>
          <span class="chip">Motion vs. Static Picker</span>
          <span class="chip">~50 Token Skill Overhead</span>
        </div>
      </header>
      <section class="hero-main">
        <div class="hero-left">
          <div class="hero-left-win">{app_chat_window(flagship, compact=False, show_sidebar=True, frame_idx=24)}</div>
          <div class="hero-caption">
            <span><b>Live Desktop Preview:</b> 12 · Hokusai Great Wave (CC0 1831 · Full-Bleed Reading-Well Veil + 18fps Edo Breeze)</span>
            <span>Body Contrast 14.1:1 AAA · Unbroken Painting · Zero Table Overlap</span>
          </div>
        </div>
        <div class="hero-right">{feat_cards}</div>
      </section>
      <section class="strip-wrap">
        <div class="strip-label">
          <span>ALL 15 CURATED PRESETS INCLUDED OUT OF THE BOX (BLUE = DARK · GOLD = LIGHT)</span>
          <span>github.com/haruna-AIdev/antigravity-theme-craft</span>
        </div>
        <div class="strip">{strip_html}</div>
      </section>
    </div></body></html>'''

    render_html(browser, doc, PROMO / "00-hero-showcase.png", 1920, 1140)
    print("OK promo/00-hero-showcase.png")


# ---------------------------------------------------------------------------
# 2. KILLER WORKFLOW & SAFE-ZONE HOOK (promo/00-workflow-hook.png)
# ---------------------------------------------------------------------------
def build_workflow_hook(browser: str, themes: dict[str, dict]) -> None:
    city = themes["02-citypop-highway"]
    hokusai = themes["12-hokusai-great-wave"]
    city_uri = asset_uri(city["wallpapers"]["chat"]["src"], 18)
    hok_uri = asset_uri(hokusai["wallpapers"]["home"]["src"], 18)

    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{COMMON_CSS}
    .hook-grid {{ display: grid; grid-template-columns: 1fr 1.12fr; gap: 24px; flex: 1; min-height: 0; }}
    .panel {{
      background: rgba(255,255,255,0.032); border: 1px solid rgba(255,255,255,0.11);
      border-radius: 18px; padding: 24px; display: flex; flex-direction: column; gap: 16px;
    }}
    .p-num {{ font-size: 11.5px; font-weight: 800; letter-spacing: 0.11em; color: #38BDF8; text-transform: uppercase; }}
    .p-title {{ font-size: 23px; font-weight: 800; color: #FFFFFF; margin-top: 3px; }}
    .p-sub {{ font-size: 13.5px; color: #94A3B8; line-height: 1.5; }}

    .flow-steps {{ display: flex; flex-direction: column; gap: 10px; flex: 1; justify-content: center; }}
    .flow-arrow {{ text-align: center; font-size: 16px; line-height: 1; color: #38BDF8; font-weight: 800; opacity: 0.85; }}
    .step-box {{
      background: rgba(15,23,42,0.78); border: 1px solid rgba(148,163,184,0.22);
      border-radius: 13px; padding: 17px 18px; display: flex; gap: 14px; align-items: center;
    }}
    .step-idx {{
      width: 32px; height: 32px; border-radius: 10px; flex-shrink: 0;
      background: rgba(56,189,248,0.16); border: 1px solid rgba(56,189,248,0.38);
      color: #7DD3FC; font-weight: 800; font-size: 14px; display: flex; align-items: center; justify-content: center;
    }}
    .step-thumb {{ width: 78px; height: 52px; border-radius: 8px; overflow: hidden; border: 1px solid rgba(255,255,255,0.18); flex-shrink: 0; }}
    .step-thumb img {{ width: 100%; height: 100%; object-fit: cover; }}
    .step-h {{ font-size: 14px; font-weight: 700; color: #F8FAFC; }}
    .step-p {{ font-size: 12.5px; color: #94A3B8; margin-top: 3px; line-height: 1.4; }}
    .quote {{ display: inline-block; margin-top: 4px; font-size: 12px; color: #E0F2FE; background: rgba(56,189,248,0.12); padding: 3px 9px; border-radius: 7px; border: 1px solid rgba(56,189,248,0.25); }}
    .dual-pills {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 6px; }}
    .v-card {{ background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.14); border-radius: 9px; padding: 8px 10px; display: flex; justify-content: space-between; align-items: center; font-size: 12px; }}
    .apply-btn {{ background: #2563EB; color: #FFF; font-size: 11px; font-weight: 700; padding: 3px 10px; border-radius: 999px; }}

    /* Annotated Real Safe-Zone Blueprint */
    .blueprint {{
      position: relative; flex: 1; border-radius: 14px; overflow: hidden;
      border: 1px solid rgba(196,181,253,0.30); background: #16122B;
    }}
    .blueprint img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; image-rendering: pixelated; }}
    .zone-left {{
      position: absolute; top: 0; bottom: 0; left: 9.4%; width: 11.4%;
      border-left: 2px dashed #38BDF8; border-right: 2px dashed #38BDF8;
      background: rgba(56,189,248,0.08);
    }}
    .zone-center {{
      position: absolute; top: 0; bottom: 0; left: 20.8%; width: 57.8%;
      border-left: 2px solid rgba(74,222,128,0.75); border-right: 2px solid rgba(74,222,128,0.75);
      background: rgba(74,222,128,0.045);
      display: flex; flex-direction: column; justify-content: flex-end; padding: 18px 18px 20px; gap: 10px;
    }}
    .zone-right {{
      position: absolute; top: 48%; bottom: 2%; left: 79.5%; width: 10.5%;
      border: 2px dashed #F472B6; background: rgba(244,114,182,0.08); border-radius: 8px;
    }}
    .zone-ov {{
      position: absolute; top: 14px; right: 16px; padding: 6px 12px; border-radius: 8px;
      background: rgba(15,23,42,0.88); border: 1px dashed rgba(251,191,36,0.65);
      color: #FDE68A; font-size: 11px; font-weight: 700;
    }}
    .z-tag {{
      position: absolute; font-size: 11px; font-weight: 800; padding: 4px 8px; border-radius: 7px;
      white-space: nowrap; box-shadow: 0 4px 14px rgba(0,0,0,0.45);
    }}
    .z-tag.left {{ top: 14px; left: 10.2%; background: #0284C7; color: #FFF; }}
    .z-tag.center {{ top: 14px; left: 37%; background: #15803D; color: #FFF; }}
    .z-tag.right {{ top: 42%; right: 11.2%; background: #BE185D; color: #FFF; }}
    .bp-table {{ width: 100%; border-collapse: collapse; font-size: 11.5px; background: rgba(255,255,255,0.05); border: 1px solid rgba(196,181,253,0.30); color: #F3EDF9; }}
    .bp-table th, .bp-table td {{ padding: 6px 9px; text-align: left; border-bottom: 1px solid rgba(196,181,253,0.16); }}
    .bp-comp {{ margin: 0 4%; padding: 10px 12px; border-radius: 10px; background: #211B40; border: 1px solid rgba(196,181,253,0.32); color: #978DBB; font-size: 11px; display: flex; justify-content: space-between; align-items: center; }}
    .bp-legend {{ display: flex; justify-content: space-between; font-size: 12px; color: #94A3B8; }}
    </style></head><body>
    <div class="board" style="width:1920px; height:880px;">
      <header class="hdr">
        <div>
          <div class="eyebrow"><span class="pill-tag">WHY IT WORKS IN REAL DAILY CODING</span> ZERO AI-SLOP · ZERO TABLE COLLISION · ZERO-MENTION SKILL</div>
          <div class="title">Drop Any Photo or GIF — Never Breaks Your Wide Markdown Tables</div>
        </div>
        <div class="chips">
          <span class="chip accent">Measured on 1.47:1 Desktop</span>
          <span class="chip">Pillow-Only Local Pipeline</span>
        </div>
      </header>
      <div class="hook-grid">
        <div class="panel">
          <div>
            <div class="p-num">WORKFLOW 01 · ZERO-MENTION SEAMLESS TRIGGER</div>
            <div class="p-title">Talk Naturally + Drop an Image → Pick Motion or Static</div>
            <div class="p-sub">No need to remember <code>/theme</code>, name the plugin, or choose layout jargon. The bundled <code>theme-craft</code> skill wakes up automatically (~50 tokens idle).</div>
          </div>
          <div class="flow-steps">
            <div class="step-box">
              <div class="step-idx">1</div>
              <div class="step-thumb"><img src="{hok_uri}" /></div>
              <div>
                <div class="step-h">Drop a photo / GIF &amp; speak casually (voice or text)</div>
                <div class="quote">“帮我用这张图换个背景，淡一点别挡字” / “Turn this GIF into a wallpaper”</div>
                <div class="step-p">Works natively in any Antigravity chat without naming <code>theme-craft</code> or <code>/theme</code>.</div>
              </div>
            </div>
            <div class="flow-arrow">↓</div>
            <div class="step-box">
              <div class="step-idx">2</div>
              <div>
                <div class="step-h">Auto-Routes Layout, WCAG Palette &amp; Living Micro-Motion</div>
                <div class="step-p">Static art → <b>Full-Bleed Reading-Well Veil</b> (&gt;14:1 contrast) + subtle motion (<code>breeze</code> / <code>shimmer</code> / <code>mist</code> / <code>stardust</code>). Animated GIF → <b>Table-Safe Left Edge Diorama</b> at strict 1:1 native ratio.</div>
              </div>
            </div>
            <div class="flow-arrow">↓</div>
            <div class="step-box">
              <div class="step-idx">3</div>
              <div style="flex:1;">
                <div class="step-h">Generates Both Variants Side-by-Side → One-Click Apply</div>
                <div class="dual-pills">
                  <div class="v-card"><span><b>My Artwork (Motion)</b> · 18fps</span><span class="apply-btn">Apply</span></div>
                  <div class="v-card"><span><b>My Artwork (Static)</b> · HD</span><span class="apply-btn">Apply</span></div>
                </div>
                <div class="step-p">Compare live on Home &amp; Chat via the clickable <code>customization://</code> link; the rejected edition is cleaned up once you pick.</div>
              </div>
            </div>
          </div>
        </div>

        <div class="panel">
          <div>
            <div class="p-num">WORKFLOW 02 · MEASURED DESKTOP GEOMETRY</div>
            <div class="p-title">Two Verified Table-Safe Chat Grammars (1.47:1 Window)</div>
            <div class="p-sub">Assistant prose &amp; code blocks have no opaque bubbles in Antigravity, and wide Markdown tables stretch to <b>20.5%–78.5%</b>. Every built-in theme and custom synthesis obeys strict optical boundaries.</div>
          </div>
          <div class="blueprint">
            <img src="{city_uri}" />
            <div class="zone-left"></div>
            <div class="zone-center">
              <div style="font-size:12px; color:#F3EDF9;">Measured on real <code>2000×1359</code> Antigravity desktop screenshots — zero visual clutter behind tables:</div>
              <table class="bp-table">
                <thead><tr><th>Grammar</th><th>Best For</th><th>Center 20.5%–78.5%</th><th>Outer Margins</th></tr></thead>
                <tbody>
                  <tr><td><b>A · Full-Bleed Veil</b></td><td>Paintings, Photos, Shaders</td><td>~93% soft veil (&gt;14:1 AAA)</td><td>45%–55% unbroken art</td></tr>
                  <tr><td><b>B · Edge Diorama</b></td><td>Pixels, Hardware, GIFs</td><td>100% spotless backdrop</td><td>Left 9.5%–21% · Right 80%–90%</td></tr>
                </tbody>
              </table>
              <div class="bp-comp">
                <span>Ask anything, @ to mention...</span>
                <span style="background:#F46E86; color:#1A0D18; padding:2px 9px; border-radius:999px; font-weight:800;">↑</span>
              </div>
            </div>
            <div class="zone-right"></div>
            <div class="zone-ov">Top-Right Overview Safe Clear</div>
            <div class="z-tag left">Left Pocket 9.5%–21.0%</div>
            <div class="z-tag center">Wide Markdown Table Zone 20.5%–78.5%</div>
            <div class="z-tag right">Right Echo 80%–90%</div>
          </div>
          <div class="bp-legend">
            <span>Shown above: <b>02 · City Pop Highway (24fps)</b> vertical highway tucked cleanly inside Left Safe Pocket</span>
            <span>All 15 presets pass headless wide-table QA + WCAG AA/AAA</span>
          </div>
        </div>
      </div>
    </div></body></html>'''

    render_html(browser, doc, PROMO / "00-workflow-hook.png", 1920, 880)
    print("OK promo/00-workflow-hook.png")


# ---------------------------------------------------------------------------
# 3. THREE CURATED THEME SHOWCASE GROUPS (Real Desktop Chat + Home per Theme)
# ---------------------------------------------------------------------------
def build_group_sheet(
    browser: str,
    themes: dict[str, dict],
    out_name: str,
    eyebrow: str,
    title: str,
    subtitle: str,
    chips: list[str],
    theme_ids: list[str],
    cols: int,
    width: int,
    height: int,
) -> None:
    cards_html = ""
    for tid in theme_ids:
        t = themes[tid]
        tech, desc = META[tid]
        mode_cls = "dark" if t["mode"] == "dark" else "light"
        mode_lbl = "DARK" if t["mode"] == "dark" else "LIGHT"
        cards_html += f'''
        <article class="ex-card">
          <div class="ex-visuals">
            <div>{app_chat_window(t, compact=True, show_sidebar=True, frame_idx=22)}</div>
            <div>{app_home_card(t, frame_idx=22)}</div>
          </div>
          <div class="ex-meta">
            <div>
              <div class="ex-name">{html.escape(t['label'])}</div>
              <div class="ex-desc">{html.escape(desc)}</div>
            </div>
            <div class="ex-badges">
              <span class="badge-mode {mode_cls}">{mode_lbl}</span>
              <span class="badge-tech">{html.escape(tech)}</span>
            </div>
          </div>
        </article>'''

    # If 5 items in 2-col grid, add a clean 6th summary spotlight tile so grid looks intentional & balanced!
    if len(theme_ids) == 5 and cols == 2:
        cards_html += '''
        <article class="ex-card summary-tile">
          <div class="st-top">GROUP 01 · PIXEL &amp; HARDWARE STANDARDS</div>
          <div class="st-h">Why Low-Res Pixel Grids Beat Hand-Drawn SVG</div>
          <ul class="st-list">
            <li><b>48-frame 24fps lossless WebP</b> with <code>rendering: "pixelated"</code> — razor-sharp at 4K, only <b>17–138 KiB</b> per file.</li>
            <li><b>Vertical composition for thin pockets:</b> City Pop drives bottom-to-top up the left margin instead of cramming sideways.</li>
            <li><b>Restrained single focal anchors:</b> CRT &amp; Braun/TE keep exactly one quiet instrument module in the lower-left pocket.</li>
            <li><b>100% Wide-Table Clear:</b> Zero overlap with <code>20.5%–78.5%</code> Markdown tables or top-right Overview overlays.</li>
          </ul>
          <div class="st-foot">Install once → All 15 themes (7 Light + 8 Dark) ready under Themes &gt; Apply</div>
        </article>'''

    chips_html = "".join(f'<span class="chip{" accent" if i == 0 else ""}">{html.escape(c)}</span>' for i, c in enumerate(chips))
    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{COMMON_CSS}
    .ex-grid {{ display: grid; grid-template-columns: repeat({cols}, 1fr); gap: 16px; flex: 1; min-height: 0; }}
    .summary-tile {{
      background: linear-gradient(145deg, rgba(56,189,248,0.10), rgba(15,23,42,0.85));
      border: 1px solid rgba(56,189,248,0.28); padding: 24px 26px; justify-content: space-between;
    }}
    .st-top {{ font-size: 11.5px; font-weight: 800; letter-spacing: 0.12em; color: #7DD3FC; }}
    .st-h {{ font-size: 22px; font-weight: 800; color: #FFFFFF; line-height: 1.25; }}
    .st-list {{ list-style: none; display: flex; flex-direction: column; gap: 11px; font-size: 13.5px; color: #CBD5E1; line-height: 1.5; }}
    .st-list li::before {{ content: "▸ "; color: #38BDF8; font-weight: 800; }}
    .st-foot {{ font-size: 12.5px; font-weight: 700; color: #BAE6FD; padding-top: 10px; border-top: 1px solid rgba(56,189,248,0.22); }}
    </style></head><body>
    <div class="board" style="width:{width}px; height:{height}px;">
      <header class="hdr">
        <div>
          <div class="eyebrow"><span class="pill-tag">{html.escape(eyebrow)}</span> ANTIGRAVITY THEME CRAFT · REAL DESKTOP UI DEMO</div>
          <div class="title">{html.escape(title)}</div>
          <div class="subtitle">{html.escape(subtitle)}</div>
        </div>
        <div class="chips">{chips_html}</div>
      </header>
      <section class="ex-grid">{cards_html}</section>
    </div></body></html>'''

    render_html(browser, doc, PROMO / out_name, width, height)
    print(f"OK promo/{out_name}")


# ---------------------------------------------------------------------------
# 4. REAL ANIMATED LIVE-MOTION DEMO GIF (promo/00-live-demo.gif)
# ---------------------------------------------------------------------------
def build_live_demo_gif(browser: str, themes: dict[str, dict]) -> None:
    """Render transparent Antigravity UI overlays & composite REAL animated WebP wallpaper frames beneath them!"""
    W, H = 920, 540
    SB_W = 148
    PANE_W = W - SB_W

    demo_ids = [
        ("02-citypop-highway", "02 · City Pop Highway · 24fps Vertical Road", 24),
        ("06-liquid-silk", "06 · Liquid Silk · HD Zero-Block Optical Shader", 24),
        ("12-hokusai-great-wave", "12 · Hokusai Great Wave · CC0 + 18fps Edo Breeze", 24),
        ("15-james-webb-nebula", "15 · James Webb Nebula · NASA + 6-Point Starlight", 24),
    ]

    all_frames: list[Image.Image] = []
    with tempfile.TemporaryDirectory(prefix="atc_gif_") as td:
        td_p = Path(td)
        for tid, caption, n_sample in demo_ids:
            t = themes[tid]
            s = t["seeds"]
            syn = t["syntax"]
            is_dark = t["mode"] == "dark"
            border = s.get("cardBorder", "rgba(128,128,128,0.28)")
            sb_border = s.get("border", "rgba(128,128,128,0.20)")
            tbl_bg = "rgba(255,255,255,0.06)" if is_dark else "rgba(15,23,42,0.05)"
            code_bg = "rgba(255,255,255,0.06)" if is_dark else "rgba(15,23,42,0.05)"
            pill_bg = "rgba(7,9,15,0.82)" if is_dark else "rgba(255,255,255,0.90)"
            pill_fg = "#F8FAFC" if is_dark else "#0F172A"

            # Render transparent UI chrome overlay (sidebar opaque, chat pane transparent so REAL animated WebP shows underneath!)
            overlay_html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
            * {{ box-sizing:border-box; margin:0; padding:0; font-family:"Segoe UI","Microsoft YaHei UI",system-ui,sans-serif; }}
            html, body {{ width:{W}px; height:{H}px; background:transparent; overflow:hidden; }}
            .shell {{ display:flex; width:{W}px; height:{H}px; }}
            .sb {{ width:{SB_W}px; height:{H}px; background:{s['sidebar']}; border-right:1px solid {sb_border}; padding:14px 11px; display:flex; flex-direction:column; gap:8px; color:{s['foreground']}; }}
            .dots {{ display:flex; gap:6px; margin-bottom:4px; }}
            .dots span {{ width:9px; height:9px; border-radius:50%; }}
            .sb-new {{ background:{s['card']}; border:1px solid {border}; padding:7px 9px; border-radius:8px; font-size:11px; font-weight:700; text-align:center; }}
            .sb-grp {{ font-size:9px; font-weight:700; letter-spacing:0.1em; color:{syn['comment']}; margin-top:4px; }}
            .sb-it {{ font-size:10.5px; padding:6px 8px; border-radius:7px; color:{syn['comment']}; }}
            .sb-it.on {{ background:{s['card']}; color:{s['foreground']}; font-weight:600; }}
            .pane {{ position:relative; width:{PANE_W}px; height:{H}px; background:transparent; }}
            .cap {{
              position:absolute; top:12px; left:14px; padding:5px 12px; border-radius:999px;
              background:{pill_bg}; color:{pill_fg}; border:1px solid {border};
              font-size:11.5px; font-weight:700; box-shadow:0 4px 14px rgba(0,0,0,0.28);
            }}
            .stage {{ position:absolute; left:20.5%; width:58%; bottom:16px; display:flex; flex-direction:column; gap:9px; color:{s['foreground']}; }}
            .umsg {{ align-self:flex-end; background:{s['card']}; border:1px solid {border}; padding:7px 11px; border-radius:10px; font-size:11px; }}
            .prose {{ font-size:11.5px; line-height:1.45; }}
            .code {{ font-family:Consolas,monospace; font-size:10.5px; line-height:1.45; padding:8px 10px; border-radius:8px; background:{code_bg}; border:1px solid {border}; }}
            table {{ width:100%; border-collapse:collapse; font-size:10.5px; background:{tbl_bg}; border:1px solid {border}; border-radius:8px; overflow:hidden; }}
            th, td {{ padding:5px 8px; text-align:left; border-bottom:1px solid rgba(148,163,184,0.18); }}
            .comp {{ margin:2px 3% 0; background:{s['card']}; border:1px solid {border}; border-radius:11px; padding:9px 12px; display:flex; flex-direction:column; gap:10px; }}
            .cfoot {{ display:flex; justify-content:space-between; align-items:center; font-size:10px; }}
            .send {{ width:21px; height:21px; border-radius:50%; background:{s['primary']}; color:{s['primaryForeground']}; display:inline-flex; align-items:center; justify-content:center; font-weight:800; font-size:11px; }}
            </style></head><body>
            <div class="shell">
              <div class="sb">
                <div class="dots"><span style="background:#F87171;"></span><span style="background:#FBBF24;"></span><span style="background:#4ADE80;"></span></div>
                <div class="sb-new">+ New Chat</div>
                <div class="sb-grp">ANTIGRAVITY</div>
                <div class="sb-it on">Live Theme Preview</div>
                <div class="sb-it">Wide-Table QA</div>
                <div class="sb-it">Drop Photo / GIF</div>
              </div>
              <div class="pane">
                <div class="cap">{html.escape(caption)}</div>
                <div class="stage">
                  <div class="umsg">Show wide Markdown table &amp; code readability on this live wallpaper</div>
                  <div class="prose">Center reading well (<code>20.5%–78.5%</code>) keeps AAA readability while animation breathes smoothly along the margins:</div>
                  <div class="code"><span style="color:{syn['keyword']};">const</span> theme = <span style="color:{syn['string']};">"{tid}"</span>; <span style="color:{syn['comment']};">// 100% Native /theme</span></div>
                  <table>
                    <thead><tr><th>Preset</th><th>Motion</th><th>Contrast</th><th>Table Safety</th></tr></thead>
                    <tbody>
                      <tr><td>{html.escape(t['label'])}</td><td>Seamless Loop</td><td>&gt; 14:1 AAA</td><td style="color:{s['success']};">Zero Collision</td></tr>
                    </tbody>
                  </table>
                  <div class="comp">
                    <div style="color:{syn['comment']}; font-size:10.5px;">Drop any image or GIF in chat — no /theme command needed...</div>
                    <div class="cfoot"><span style="color:{s['link']}; font-weight:700;">Antigravity Theme Craft v1.0</span><span class="send">↑</span></div>
                  </div>
                </div>
              </div>
            </div></body></html>'''

            ov_path = td_p / f"ov_{tid}.png"
            render_html(browser, overlay_html, ov_path, W, H, transparent=True)
            overlay = Image.open(ov_path).convert("RGBA")

            wp_path = ROOT / t["wallpapers"]["chat"]["src"]
            resample = Image.Resampling.NEAREST if t["wallpapers"]["chat"].get("rendering") == "pixelated" else Image.Resampling.LANCZOS
            with Image.open(wp_path) as im:
                nf = getattr(im, "n_frames", 1)
                step = max(1, nf // n_sample)
                for i in range(n_sample):
                    im.seek((i * step) % nf)
                    wp_rgb = im.convert("RGB")
                    # Object-fit cover onto PANE_W x H
                    sw, sh = wp_rgb.size
                    scale = max(PANE_W / float(sw), H / float(sh))
                    rw, rh = int(round(sw * scale)), int(round(sh * scale))
                    resized = wp_rgb.resize((rw, rh), resample)
                    left = (rw - PANE_W) // 2
                    top = (rh - H) // 2
                    cropped = resized.crop((left, top, left + PANE_W, top + H))

                    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
                    canvas.paste(cropped, (SB_W, 0))
                    canvas.alpha_composite(overlay)
                    all_frames.append(canvas.convert("RGB"))

    out_webp = PROMO / "00-live-demo.webp"
    all_frames[0].save(
        out_webp,
        format="WEBP",
        save_all=True,
        append_images=all_frames[1:],
        duration=75,
        loop=0,
        quality=92,
        method=4,
    )
    print(f"OK promo/00-live-demo.webp ({out_webp.stat().st_size / (1024*1024):.2f} MiB, {len(all_frames)} true-color frames)")


def main() -> None:
    browser = find_browser()
    themes = load_themes()
    assert len(themes) == 15, f"Expected 15 themes, found {len(themes)}"

    build_hero(browser, themes)
    build_workflow_hook(browser, themes)

    # Group 1: Retro Pixel & Industrial Hardware (01-05)
    build_group_sheet(
        browser, themes,
        out_name="group-1-pixel-hardware.png",
        eyebrow="GROUP 01 · 5 THEMES (4 DARK + 1 LIGHT)",
        title="Retro Pixel Dioramas & Minimalist Industrial Hardware",
        subtitle="24fps lossless pixelated WebP (17–138 KiB) · Table-safe left outer pockets (9.5%–21.0%) · Each card shows live Chat + Home",
        chips=["24fps Lossless WebP", "4K Crisp Pixelated", "Zero Table Collision"],
        theme_ids=[
            "01-kyoto-pixel-rain",
            "02-citypop-highway",
            "03-nordic-hearth",
            "04-retro-phosphor-crt",
            "05-braun-te-field",
        ],
        cols=2, width=1920, height=1200,
    )

    # Group 2: HD Optical Shaders & Darkroom Optics (06-11)
    build_group_sheet(
        browser, themes,
        out_name="group-2-shaders-optics.png",
        eyebrow="GROUP 02 · 6 THEMES (3 LIGHT + 3 DARK)",
        title="HD Zero-Block Mathematical Shaders & 60fps Pure Darkroom Optics",
        subtitle="1280×720 q=98 slow fluid shaders with spatial Bayer dithering + ultra-light 3 KiB pure-optical SVGs (zero drawn objects)",
        chips=["HD Zero Macroblocking", "5–7s Calm Flow", "60fps Pure Optical SVG"],
        theme_ids=[
            "06-liquid-silk",
            "07-iceland-aurora",
            "08-topo-contour",
            "09-halftone-dawn",
            "10-espresso-film",
            "11-linen-daylight",
        ],
        cols=2, width=1920, height=1220,
    )

    # Group 3: CC0 Museum Masterpieces & NASA Deep Space (12-15)
    build_group_sheet(
        browser, themes,
        out_name="group-3-museum-nasa.png",
        eyebrow="GROUP 03 · 4 THEMES (3 LIGHT + 1 DARK)",
        title="Public Domain Museum Masterpieces & NASA Deep Space",
        subtitle="100% verified CC0 / Public Domain sources · Full-Bleed Reading-Well Veil (>14:1 AAA readability) + 18fps poetic living micro-motion",
        chips=["100% CC0 / Public Domain", "Unbroken Full-Bleed Veil", "18fps Subtle Living Motion"],
        theme_ids=[
            "12-hokusai-great-wave",
            "13-monet-water-lilies",
            "14-song-dynasty-ink",
            "15-james-webb-nebula",
        ],
        cols=2, width=1920, height=960,
    )

    build_live_demo_gif(browser, themes)
    print("ALL 6 STUDIO PROMO ASSETS GENERATED CLEANLY!")


if __name__ == "__main__":
    main()
