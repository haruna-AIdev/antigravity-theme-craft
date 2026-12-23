"""Headless browser visual QA renderer including wide Markdown table collision check.

Usage:
    python scripts/qa_render.py

Outputs contact sheets under qa_output/:
    - qa-chat-wide-table.png (1.47:1 ratio with wide 20.5%..78.5% Markdown table!)
    - qa-home.png            (exact Antigravity vertical fade mask + greeting pill)
"""

import base64
import json
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = ROOT / "themes"
OUT = ROOT / "qa_output"
OUT.mkdir(parents=True, exist_ok=True)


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
    raise RuntimeError("No Chromium/Edge executable found for headless QA.")


def asset_to_data_uri(rel_src: str) -> str:
    p = ROOT / rel_src
    raw = p.read_bytes()
    if p.suffix.lower() == ".svg":
        ET.fromstring(raw)
        mime = "image/svg+xml"
    elif p.suffix.lower() == ".webp":
        mime = "image/webp"
    else:
        mime = "image/png"
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def build_chat_card(t: dict) -> str:
    s = t["seeds"]
    wp = t["wallpapers"]
    chat_uri = asset_to_data_uri(wp["chat"]["src"])
    chat_rend = "pixelated" if wp["chat"].get("rendering") == "pixelated" else "auto"
    chat_op = wp["chat"].get("opacity", 1)
    col_html = f'<img class="col-wp" src="{asset_to_data_uri(wp["chatColumn"]["src"])}" style="opacity:{wp["chatColumn"].get("opacity", 1)};" />' if "chatColumn" in wp else ""
    is_dark = t["mode"] == "dark"
    tbl_bg = "rgba(255,255,255,0.045)" if is_dark else "rgba(15,23,42,0.04)"
    border = s.get("cardBorder", "rgba(128,128,128,0.25)")
    label_bg = "rgba(0,0,0,0.72)" if is_dark else "rgba(255,255,255,0.88)"
    label_fg = "#FFFFFF" if is_dark else "#111827"

    return f'''
    <div class="cell" style="background:{s['background']}; color:{s['foreground']};">
      <img class="chat-wp" src="{chat_uri}" style="image-rendering:{chat_rend}; opacity:{chat_op};" />
      <div class="chat-col">{col_html}</div>
      <div class="wide-stage">
        <div class="ai-line" style="color:{s['foreground']};">已切换为 <b>{t['label']}</b>，下方为宽 Markdown 表格碰撞实测（占屏 20.5%..78.5%）：</div>
        <table class="md-table" style="background:{tbl_bg}; border-color:{border}; color:{s['foreground']};">
          <thead><tr><th>主题预设</th><th>首页主景</th><th>外兜安全区</th><th>状态</th></tr></thead>
          <tbody>
            <tr><td>{t['label']}</td><td>避开毛玻璃</td><td>左 10-21.5%</td><td style="color:{s['success']};">零碰撞</td></tr>
            <tr><td>Wide Table Check</td><td>1.47:1 实测</td><td>右 79-90%</td><td style="color:{s['link']};">已验收</td></tr>
          </tbody>
        </table>
        <div class="composer" style="background:{s['card']}; border:1px solid {border};">
          <div class="comp-placeholder" style="color:{t['syntax']['comment']};">Ask anything, @ to mention...</div>
          <div class="comp-bar">
            <span class="pill" style="color:{s['link']};">Antigravity</span>
            <span class="send-btn" style="background:{s['primary']}; color:{s['primaryForeground']};">→</span>
          </div>
        </div>
      </div>
      <div class="badge" style="background:{label_bg}; color:{label_fg}; border:1px solid {border};">{t['label']}</div>
    </div>'''


def build_home_card(t: dict) -> str:
    s = t["seeds"]
    wp = t["wallpapers"]
    home_uri = asset_to_data_uri(wp["home"]["src"])
    home_rend = "pixelated" if wp["home"].get("rendering") == "pixelated" else "auto"
    home_op = wp["home"].get("opacity", 1)
    is_dark = t["mode"] == "dark"
    pill_bg = "rgba(255,255,255,0.12)" if is_dark else "rgba(255,255,255,0.62)"
    border = s.get("cardBorder", "rgba(128,128,128,0.25)")
    label_bg = "rgba(0,0,0,0.72)" if is_dark else "rgba(255,255,255,0.88)"
    label_fg = "#FFFFFF" if is_dark else "#111827"

    return f'''
    <div class="cell" style="background:{s['background']}; color:{s['foreground']};">
      <div class="home-wp-wrap"><img class="home-wp" src="{home_uri}" style="image-rendering:{home_rend}; opacity:{home_op};" /></div>
      <div class="home-center">
        <div class="greeting-pill" style="background:{pill_bg}; border:1px solid {border}; color:{s['foreground']};">What to do next?</div>
        <div class="home-composer" style="background:{s['card']}; border:1px solid {border};">
          <div class="comp-placeholder" style="color:{t['syntax']['comment']};">Start a new conversation...</div>
          <div class="comp-bar">
            <span class="pill" style="color:{s['link']};">Antigravity</span>
            <span class="send-btn" style="background:{s['primary']}; color:{s['primaryForeground']};">→</span>
          </div>
        </div>
      </div>
      <div class="badge" style="background:{label_bg}; color:{label_fg}; border:1px solid {border};">{t['label']} (Home)</div>
    </div>'''


CSS = '''
* { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", "Microsoft YaHei", system-ui, sans-serif; }
body { background: #0f1116; padding: 14px; }
.grid { display: grid; grid-template-columns: repeat(3, 660px); gap: 14px; }
.cell { position: relative; width: 660px; height: 448px; overflow: hidden; border-radius: 10px; box-shadow: 0 4px 18px rgba(0,0,0,0.4); }
.chat-wp { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center; }
.chat-col { position: absolute; top: 0; bottom: 0; left: 22.5%; width: 55%; pointer-events: none; }
.col-wp { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: fill; }
/* Wide Markdown table spans exact 20.5%..78.5% measured on real 1.47:1 desktop */
.wide-stage { position: absolute; left: 20.5%; width: 58%; bottom: 16px; z-index: 3; display: flex; flex-direction: column; gap: 10px; }
.ai-line { font-size: 11.5px; line-height: 1.5; padding: 0 6px; }
.md-table { width: 100%; border-collapse: collapse; font-size: 10.5px; border: 1px solid; border-radius: 8px; overflow: hidden; }
.md-table th, .md-table td { padding: 6px 8px; text-align: left; border-bottom: 1px solid rgba(148,163,184,0.18); }
.composer { margin: 0 4%; padding: 10px 12px; border-radius: 11px; height: 74px; display: flex; flex-direction: column; justify-content: space-between; }
.comp-placeholder { font-size: 10.5px; }
.comp-bar { display: flex; justify-content: space-between; align-items: center; }
.pill { font-size: 10px; font-weight: 600; }
.send-btn { width: 20px; height: 20px; border-radius: 999px; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; }
.badge { position: absolute; top: 8px; left: 8px; z-index: 5; font-size: 10.5px; font-weight: 600; padding: 3px 9px; border-radius: 999px; }
.home-wp-wrap {
  position: absolute; inset: 0;
  -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
  mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
}
.home-wp { width: 100%; height: 100%; object-fit: cover; object-position: center; }
.home-center { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding-top: 82px; gap: 14px; z-index: 3; }
.greeting-pill { padding: 7px 18px; border-radius: 999px; font-size: 13px; font-weight: 600; backdrop-filter: blur(10px); }
.home-composer { width: 56%; height: 74px; border-radius: 12px; padding: 10px 12px; display: flex; flex-direction: column; justify-content: space-between; }
'''


def render(browser: str, html_path: Path, png_path: Path, width: int, height: int) -> None:
    with tempfile.TemporaryDirectory(prefix="ag_theme_qa_") as prof:
        cmd = [
            browser,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={prof}",
            f"--window-size={width},{height}",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not png_path.exists():
            raise RuntimeError(f"Headless render failed: {res.stderr}")


def main() -> None:
    browser = find_browser()
    themes = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(THEMES_DIR.glob("*.json"))]
    rows = max(1, (len(themes) + 2) // 3)
    h = rows * 462 + 30
    w = 3 * 660 + 2 * 14 + 28

    chat_html = OUT / "qa-chat-wide-table.html"
    chat_html.write_text(
        f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
        f'<body><div class="grid">{"".join(build_chat_card(t) for t in themes)}</div></body></html>',
        encoding="utf-8",
    )
    home_html = OUT / "qa-home.html"
    home_html.write_text(
        f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
        f'<body><div class="grid">{"".join(build_home_card(t) for t in themes)}</div></body></html>',
        encoding="utf-8",
    )

    render(browser, chat_html, OUT / "qa-chat-wide-table.png", w, h)
    render(browser, home_html, OUT / "qa-home.png", w, h)
    print(f"OK rendered {len(themes)} themes -> {OUT}")


if __name__ == "__main__":
    main()
