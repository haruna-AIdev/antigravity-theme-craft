"""Generate clean, minimalist, zero-jargon screenshots and full-size animated GIFs under docs/screenshots/:

  1. docs/screenshots/hero-zh.png & hero-en.png                      (1600x980)  Clean light-studio Hero
  2. docs/screenshots/demo-craft-photo-zh.png & -en.png              (1600x690)  Real Craft Case: Van Gogh Almond Blossom -> Motion/Static choice
  3. docs/screenshots/demo-hachiware-compare-zh.png & -en.png        (1600x860)  Real Before vs. After: direct /theme SVG vs. Theme Craft Hachiware Blue
  4. docs/screenshots/demo-hachiware-live.gif                        (920x480)   Real animated Hachiware Blue running in chat
  5. docs/screenshots/demo-presets-dark.gif                          (840x504)   Clean full-size animated GIF cycling 4 flagship Dark presets
  6. docs/screenshots/demo-presets-light.gif                         (840x504)   Clean full-size animated GIF cycling 4 flagship Light presets
  7. docs/screenshots/demo-all-15.png                                (1600x900)  Pure clean 5x3 gallery of all 15 built-in Home screens

Usage:
    python scripts/build_screenshots.py
"""

from __future__ import annotations

import base64
import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = ROOT / "themes"
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
CRAFT_SRC = ROOT / "qa_output" / "craft_demo_src"
CRAFT_OUT = ROOT / "qa_output" / "craft_demo_out"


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


_CACHE: dict[tuple[str, int], str] = {}


def file_uri(path: Path, frame_idx: int = 0) -> str:
    key = (str(path.resolve()), frame_idx)
    if key in _CACHE:
        return _CACHE[key]
    if path.suffix.lower() == ".svg":
        raw = path.read_bytes()
        uri = f"data:image/svg+xml;base64,{base64.b64encode(raw).decode('ascii')}"
    else:
        with Image.open(path) as im:
            nf = getattr(im, "n_frames", 1)
            if nf > 1 and frame_idx > 0:
                im.seek(frame_idx % nf)
            rgb = im.convert("RGB")
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                tp = Path(tf.name)
            try:
                rgb.save(tp, format="PNG", optimize=True)
                raw = tp.read_bytes()
            finally:
                tp.unlink(missing_ok=True)
        uri = f"data:image/png;base64,{base64.b64encode(raw).decode('ascii')}"
    _CACHE[key] = uri
    return uri


def render_html(browser: str, html_str: str, dest: Path, width: int, height: int, transparent: bool = False) -> None:
    with tempfile.TemporaryDirectory(prefix="atc_ss_") as td:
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
            raise RuntimeError(f"Render failed for {dest.name}: {res.stderr}")


BASE_CSS = '''
* { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei UI", system-ui, sans-serif; }
body { background: #F5F6F8; color: #111827; -webkit-font-smoothing: antialiased; }
code, .code-box { font-family: "Cascadia Code", "JetBrains Mono", Consolas, monospace; }

.studio {
  width: 100%; height: 100%;
  background: radial-gradient(ellipse 90% 60% at 50% 0%, #FFFFFF 0%, #F3F5F8 70%, #EDF0F5 100%);
  display: flex; flex-direction: column;
}

/* Clean Antigravity Desktop Window */
.ag-win {
  display: flex; width: 100%; height: 100%; border-radius: 16px; overflow: hidden;
  box-shadow: 0 22px 58px rgba(15, 23, 42, 0.14), 0 4px 14px rgba(15, 23, 42, 0.06);
}
.ag-sb { width: 196px; flex-shrink: 0; padding: 16px 13px; display: flex; flex-direction: column; gap: 8px; }
.ag-dots { display: flex; gap: 6px; margin-bottom: 6px; }
.ag-dots span { width: 10px; height: 10px; border-radius: 50%; }
.ag-dots span:nth-child(1) { background: #FF5F56; }
.ag-dots span:nth-child(2) { background: #FFBD2E; }
.ag-dots span:nth-child(3) { background: #27C93F; }
.ag-new { font-size: 12px; font-weight: 600; padding: 8px 10px; border-radius: 9px; text-align: center; }
.ag-grp { font-size: 10px; font-weight: 700; letter-spacing: 0.08em; margin-top: 8px; padding: 0 6px; opacity: 0.72; }
.ag-it { font-size: 12px; padding: 7px 9px; border-radius: 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ag-it.on { font-weight: 600; }

.ag-pane { position: relative; flex: 1; overflow: hidden; }
.ag-wp { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center; }
.ag-stage {
  position: absolute; left: 21%; width: 58%; bottom: 22px; z-index: 4;
  display: flex; flex-direction: column; gap: 12px;
}
.u-bubble { align-self: flex-end; font-size: 13px; padding: 9px 14px; border-radius: 12px; max-width: 84%; line-height: 1.5; }
.ai-txt { font-size: 13.5px; line-height: 1.6; }
.code-box { font-size: 12px; line-height: 1.55; padding: 11px 14px; border-radius: 10px; }
.tbl { width: 100%; border-collapse: collapse; font-size: 12px; border-radius: 10px; overflow: hidden; }
.tbl th, .tbl td { padding: 7px 11px; text-align: left; border-bottom: 1px solid rgba(148,163,184,0.18); }
.composer { margin: 2px 2% 0; padding: 12px 15px; border-radius: 13px; display: flex; flex-direction: column; gap: 12px; }
.comp-ph { font-size: 12.5px; }
.comp-foot { display: flex; justify-content: space-between; align-items: center; font-size: 12px; }
.send { width: 26px; height: 26px; border-radius: 999px; display: inline-flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; }

/* Home preview */
.home-win {
  position: relative; width: 100%; height: 100%; border-radius: 14px; overflow: hidden;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.11);
}
.home-mask {
  position: absolute; inset: 0;
  -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
  mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
}
.home-inner { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding-top: 56px; gap: 10px; z-index: 3; }
.home-pill { padding: 5px 15px; border-radius: 999px; font-size: 11.5px; font-weight: 700; backdrop-filter: blur(8px); }
.home-comp { width: 62%; padding: 8px 11px; border-radius: 10px; display: flex; flex-direction: column; gap: 9px; font-size: 10.5px; }
'''


def build_chat_html(t: dict, plugin_root: Path, lang: str, scenario: str = "general", frame_idx: int = 0) -> str:
    s = t["seeds"]
    syn = t["syntax"]
    wp = t["wallpapers"]
    is_dark = t["mode"] == "dark"
    chat_uri = file_uri(plugin_root / wp["chat"]["src"], frame_idx)
    rend = "pixelated" if wp["chat"].get("rendering") == "pixelated" else "auto"
    border = s.get("cardBorder", "rgba(128,128,128,0.25)")
    sb_border = s.get("border", "rgba(128,128,128,0.18)")
    soft_bg = "rgba(255,255,255,0.05)" if is_dark else "rgba(15,23,42,0.045)"

    if lang == "zh":
        new_lbl = "+ 新建对话"
        grp_lbl = "最近对话"
        chats = ["周末短途旅行清单", "整理下周产品需求", "重构订单查询脚本"]
        if scenario == "pet":
            u_txt = "帮我把下周要办的几件事按优先级排个顺序，顺便给我一个清爽的日程表。"
            ai_txt = "好的，我按截止时间和重要程度排好了，可以直接照着推进："
            rows = [("周二前", "确认新版首页设计稿", "高"), ("周四前", "整理用户访谈纪要", "中"), ("周五", "同步下月排期", "低")]
            cols = ("时间", "待办事项", "优先级")
            ph = "接着聊点什么，或者直接拖一张新图换主题..."
            code_html = ""
        else:
            u_txt = "帮我写一个把本地图片自动等比缩放的 Python 小函数，并整理常见格式对比。"
            ai_txt = "写好了，会自动保持原图比例防变形，常见格式的区别如下："
            code_html = (
                f'<div class="code-box" style="background:{soft_bg}; border:1px solid {border};">'
                f'<span style="color:{syn["keyword"]};">def</span> <span style="color:{syn["function"]};">fit_image</span>(img, max_size):<br/>'
                f'&nbsp;&nbsp;<span style="color:{syn["comment"]};"># 保持原始比例缩放，不拉伸变形</span><br/>'
                f'&nbsp;&nbsp;img.thumbnail(max_size)<br/>'
                f'&nbsp;&nbsp;<span style="color:{syn["keyword"]};">return</span> img'
                f'</div>'
            )
            rows = [("WebP", "体积小、支持动图", "推荐"), ("PNG", "无损清晰", "截图用"), ("JPG", "照片通用", "体积适中")]
            cols = ("格式", "特点", "建议")
            ph = "输入任何问题，或直接发图换新主题..."
    else:
        new_lbl = "+ New Chat"
        grp_lbl = "RECENT"
        chats = ["Weekend trip plan", "Draft Q2 roadmap", "Refactor upload helper"]
        if scenario == "pet":
            u_txt = "Sort my tasks for next week by priority and give me a clean schedule."
            ai_txt = "Here is a calm, prioritized plan for your week:"
            rows = [("Tue", "Finalize landing page copy", "High"), ("Thu", "Summarize user interviews", "Medium"), ("Fri", "Review next month roadmap", "Normal")]
            cols = ("When", "Task", "Priority")
            ph = "Ask anything, or drop a photo to craft a new theme..."
            code_html = ""
        else:
            u_txt = "Write a quick Python helper to resize images without stretching, plus a quick format comparison."
            ai_txt = "Done — it preserves the original aspect ratio automatically:"
            code_html = (
                f'<div class="code-box" style="background:{soft_bg}; border:1px solid {border};">'
                f'<span style="color:{syn["keyword"]};">def</span> <span style="color:{syn["function"]};">fit_image</span>(img, max_size):<br/>'
                f'&nbsp;&nbsp;<span style="color:{syn["comment"]};"># Keep original aspect ratio cleanly</span><br/>'
                f'&nbsp;&nbsp;img.thumbnail(max_size)<br/>'
                f'&nbsp;&nbsp;<span style="color:{syn["keyword"]};">return</span> img'
                f'</div>'
            )
            rows = [("WebP", "Small size, supports animation", "Recommended"), ("PNG", "Lossless crisp UI", "Screenshots"), ("JPG", "Universal photos", "Compact")]
            cols = ("Format", "Strength", "Best For")
            ph = "Ask anything, or drop an image to craft a theme..."

    rows_html = "".join(
        f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td style="color:{s["success"] if i == 0 else s["link"]}; font-weight:600;">{html.escape(c)}</td></tr>'
        for i, (a, b, c) in enumerate(rows)
    )

    return f'''
    <div class="ag-win" style="background:{s['background']}; color:{s['foreground']}; border:1px solid {border};">
      <aside class="ag-sb" style="background:{s['sidebar']}; border-right:1px solid {sb_border}; color:{s['foreground']};">
        <div class="ag-dots"><span></span><span></span><span></span></div>
        <div class="ag-new" style="background:{s['card']}; border:1px solid {border};">{new_lbl}</div>
        <div class="ag-grp" style="color:{syn['comment']};">{grp_lbl}</div>
        <div class="ag-it on" style="background:{s['card']};">{chats[0]}</div>
        <div class="ag-it" style="color:{syn['comment']};">{chats[1]}</div>
        <div class="ag-it" style="color:{syn['comment']};">{chats[2]}</div>
      </aside>
      <main class="ag-pane" style="background:{s['background']};">
        <img class="ag-wp" src="{chat_uri}" style="image-rendering:{rend};" />
        <div class="ag-stage">
          <div class="u-bubble" style="background:{s['card']}; border:1px solid {border};">{html.escape(u_txt)}</div>
          <div class="ai-txt">{html.escape(ai_txt)}</div>
          {code_html}
          <table class="tbl" style="background:{soft_bg}; border:1px solid {border};">
            <thead><tr><th>{cols[0]}</th><th>{cols[1]}</th><th>{cols[2]}</th></tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
          <div class="composer" style="background:{s['card']}; border:1px solid {border};">
            <div class="comp-ph" style="color:{syn['comment']};">{html.escape(ph)}</div>
            <div class="comp-foot">
              <span style="color:{s['link']}; font-weight:600;">Antigravity</span>
              <span class="send" style="background:{s['primary']}; color:{s['primaryForeground']};">↑</span>
            </div>
          </div>
        </div>
      </main>
    </div>'''


def build_home_html(t: dict, plugin_root: Path, frame_idx: int = 0) -> str:
    s = t["seeds"]
    syn = t["syntax"]
    wp = t["wallpapers"]
    is_dark = t["mode"] == "dark"
    home_uri = file_uri(plugin_root / wp["home"]["src"], frame_idx)
    rend = "pixelated" if wp["home"].get("rendering") == "pixelated" else "auto"
    pill_bg = "rgba(255,255,255,0.14)" if is_dark else "rgba(255,255,255,0.74)"
    border = s.get("cardBorder", "rgba(128,128,128,0.25)")
    return f'''
    <div class="home-win" style="background:{s['background']}; color:{s['foreground']}; border:1px solid {border};">
      <div class="home-mask"><img class="ag-wp" src="{home_uri}" style="image-rendering:{rend};" /></div>
      <div class="home-inner">
        <div class="home-pill" style="background:{pill_bg}; border:1px solid {border};">What to do next?</div>
        <div class="home-comp" style="background:{s['card']}; border:1px solid {border};">
          <div style="color:{syn['comment']};">Start a new conversation...</div>
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <span style="color:{s['link']}; font-weight:600;">Antigravity</span>
            <span class="send" style="width:19px; height:19px; font-size:10px; background:{s['primary']}; color:{s['primaryForeground']};">↑</span>
          </div>
        </div>
      </div>
    </div>'''


# ---------------------------------------------------------------------------
# 1. CLEAN HERO (hero-zh.png & hero-en.png) — inspired by antigravity-token-monitor + lark-desk-calendar
# ---------------------------------------------------------------------------
def build_hero(browser: str, almond_theme: dict, lang: str) -> None:
    src_thumb = file_uri(CRAFT_SRC / "van-gogh-almond-blossom.jpg")
    win_html = build_chat_html(almond_theme, CRAFT_OUT, lang, scenario="general")

    if lang == "zh":
        headline = "自带 15 套动态主题，发图或说话也能直接生成专属新主题"
        prompt_text = "帮我把这张杏花做成浅蓝色主题，加一点点花瓣飘动，别挡住文字"
        toast_text = "已生成并安装新主题：Almond Blossom（微动效版 / 静态版）"
        toast_btn = "一键应用 →"
        out_name = "hero-zh.png"
    else:
        headline = "15 Ready-to-Use Animated Themes — Plus Drop Any Image to Craft Your Own"
        prompt_text = "Turn this Almond Blossom painting into a soft light theme with gentle motion"
        toast_text = "Crafted & installed: Almond Blossom (Motion / Static)"
        toast_btn = "Apply →"
        out_name = "hero-en.png"

    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
    .studio {{ padding: 42px 66px 52px; align-items: center; gap: 28px; }}
    .top {{ text-align: center; }}
    .eyebrow {{ font-size: 13px; font-weight: 700; letter-spacing: 0.16em; color: #64748B; margin-bottom: 10px; }}
    .h1 {{ font-size: 38px; font-weight: 800; letter-spacing: -0.02em; color: #0F172A; line-height: 1.2; }}
    .stage-wrap {{ position: relative; width: 100%; flex: 1; min-height: 0; }}

    /* Crisp floating prompt + confirmation cards (exact lark-desk-calendar quickadd storytelling!) */
    .float-prompt {{
      position: absolute; top: 34px; left: 50%; transform: translateX(-42%); z-index: 10;
      background: rgba(255, 255, 255, 0.96); backdrop-filter: blur(12px);
      border: 1px solid rgba(15, 23, 42, 0.10); border-radius: 16px;
      padding: 12px 16px; display: flex; align-items: center; gap: 14px;
      box-shadow: 0 18px 42px rgba(15, 23, 42, 0.16), 0 2px 6px rgba(15, 23, 42, 0.06);
      max-width: 720px;
    }}
    .fp-thumb {{ width: 52px; height: 40px; border-radius: 8px; overflow: hidden; flex-shrink: 0; border: 1px solid rgba(15,23,42,0.12); }}
    .fp-thumb img {{ width: 100%; height: 100%; object-fit: cover; }}
    .fp-text {{ font-size: 15px; font-weight: 600; color: #0F172A; line-height: 1.35; }}
    .fp-send {{ background: #2563EB; color: #FFF; font-size: 13px; font-weight: 700; padding: 7px 14px; border-radius: 10px; white-space: nowrap; }}

    .float-toast {{
      position: absolute; top: 112px; left: 50%; transform: translateX(-34%); z-index: 10;
      background: #141821; color: #F8FAFC; border-radius: 12px;
      padding: 11px 16px; display: flex; align-items: center; gap: 12px;
      box-shadow: 0 16px 36px rgba(15, 23, 42, 0.28);
      font-size: 13.5px; font-weight: 500;
    }}
    .ft-ok {{ width: 20px; height: 20px; border-radius: 50%; background: #22C55E; color: #052E16; font-weight: 900; font-size: 12px; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }}
    .ft-btn {{ background: rgba(255,255,255,0.14); color: #FFF; padding: 5px 12px; border-radius: 8px; font-size: 12.5px; font-weight: 700; white-space: nowrap; }}
    </style></head><body>
    <div class="studio" style="width:1600px; height:980px;">
      <div class="top">
        <div class="eyebrow">ANTIGRAVITY THEME CRAFT</div>
        <div class="h1">{html.escape(headline)}</div>
      </div>
      <div class="stage-wrap">
        {win_html}
        <div class="float-prompt">
          <div class="fp-thumb"><img src="{src_thumb}" /></div>
          <div class="fp-text">{html.escape(prompt_text)}</div>
          <div class="fp-send">发送 ↵</div>
        </div>
        <div class="float-toast">
          <span class="ft-ok">✓</span>
          <span>{html.escape(toast_text)}</span>
          <span class="ft-btn">{html.escape(toast_btn)}</span>
        </div>
      </div>
    </div></body></html>'''
    if lang == "en":
        doc = doc.replace("发送 ↵", "Send ↵")

    render_html(browser, doc, OUT / out_name, 1600, 980)
    print(f"OK docs/screenshots/{out_name}")


# ---------------------------------------------------------------------------
# 2. CRAFT CASE 1: PHOTO / PAINTING -> FULL-SCREEN THEME + MOTION/STATIC CHOICE
# ---------------------------------------------------------------------------
def build_craft_photo(browser: str, almond_theme: dict, lang: str) -> None:
    src_uri = file_uri(CRAFT_SRC / "van-gogh-almond-blossom.jpg")
    win_html = build_chat_html(almond_theme, CRAFT_OUT, lang, scenario="general")

    if lang == "zh":
        step1_lbl = "1. 发一张喜欢的画或风景照"
        prompt = "“把这张杏花做成浅色主题，加一点点花瓣飘动，字要看得清楚”"
        step2_lbl = "2. 自动生成动静两版，点一下就能挑"
        opt1, opt2, btn = "Almond Blossom（微动效版）", "Almond Blossom（静态高清版）", "应用"
        note = "选好喜欢的一版后，另一版自动帮你清理"
        out_name = "demo-craft-photo-zh.png"
    else:
        step1_lbl = "1. Drop any painting or photo in chat"
        prompt = "“Turn this Almond Blossom painting into a light theme with subtle floating petals”"
        step2_lbl = "2. Pick live between Motion & Static"
        opt1, opt2, btn = "Almond Blossom (Motion)", "Almond Blossom (Static)", "Apply"
        note = "Pick your favorite and the other version cleans up automatically"
        out_name = "demo-craft-photo-en.png"

    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
    .studio {{ padding: 32px 42px; flex-direction: row; gap: 26px; align-items: stretch; }}
    .left {{ width: 400px; flex-shrink: 0; display: flex; flex-direction: column; justify-content: space-between; gap: 16px; }}
    .card {{
      background: #FFFFFF; border: 1px solid rgba(15,23,42,0.08); border-radius: 15px; padding: 15px 16px;
      box-shadow: 0 10px 26px rgba(15,23,42,0.06); display: flex; flex-direction: column; gap: 10px;
    }}
    .lbl {{ font-size: 12.5px; font-weight: 700; color: #475569; }}
    .src-img {{ width: 100%; height: 224px; border-radius: 10px; overflow: hidden; }}
    .src-img img {{ width: 100%; height: 100%; object-fit: cover; }}
    .say {{ background: #F1F5F9; color: #0F172A; font-size: 13.5px; font-weight: 600; padding: 10px 13px; border-radius: 10px; line-height: 1.48; }}
    .opt {{
      display: flex; justify-content: space-between; align-items: center;
      background: #F8FAFC; border: 1px solid rgba(15,23,42,0.08); border-radius: 10px; padding: 9px 12px;
      font-size: 13px; font-weight: 600; color: #0F172A;
    }}
    .apply {{ background: #28697C; color: #FFF; font-size: 12px; font-weight: 700; padding: 4px 13px; border-radius: 999px; }}
    .note {{ font-size: 12px; color: #64748B; }}
    .right {{ flex: 1; min-width: 0; }}
    .right .ag-sb {{ width: 152px; padding: 14px 11px; }}
    .right .ag-stage {{ bottom: 18px; gap: 10px; }}
    .right .u-bubble {{ font-size: 12px; padding: 8px 12px; }}
    .right .ai-txt {{ font-size: 12.5px; }}
    .right .code-box {{ font-size: 11px; padding: 9px 12px; }}
    .right .tbl {{ font-size: 11px; }}
    .right .tbl th, .right .tbl td {{ padding: 6px 9px; }}
    </style></head><body>
    <div class="studio" style="width:1600px; height:690px;">
      <div class="left">
        <div class="card">
          <div class="lbl">{html.escape(step1_lbl)}</div>
          <div class="src-img"><img src="{src_uri}" /></div>
          <div class="say">{html.escape(prompt)}</div>
        </div>
        <div class="card">
          <div class="lbl">{html.escape(step2_lbl)}</div>
          <div class="opt"><span>{html.escape(opt1)}</span><span class="apply">{btn}</span></div>
          <div class="opt"><span>{html.escape(opt2)}</span><span class="apply" style="background:#E2E8F0; color:#334155;">{btn}</span></div>
          <div class="note">{html.escape(note)}</div>
        </div>
      </div>
      <div class="right">{win_html}</div>
    </div></body></html>'''

    render_html(browser, doc, OUT / out_name, 1600, 690)
    print(f"OK docs/screenshots/{out_name}")


# ---------------------------------------------------------------------------
# 3. REAL BEFORE vs AFTER PITFALL COMPARISON: HACHIWARE (hachiware-sky vs hachiware-blue)
# ---------------------------------------------------------------------------
def build_hachiware_compare(browser: str, lang: str) -> None:
    plugins_root = Path.home() / ".gemini" / "config" / "plugins"
    sky_dir = plugins_root / "hachiware-sky"
    blue_dir = plugins_root / "hachiware-blue"
    if not (sky_dir.exists() and blue_dir.exists()):
        print("SKIP hachiware compare (local reference folders not found)")
        return

    sky_t = json.loads((sky_dir / "themes" / "hachiware-sky.json").read_text(encoding="utf-8"))
    blue_t = json.loads((blue_dir / "themes" / "hachiware-blue.json").read_text(encoding="utf-8"))

    sky_home = build_home_html(sky_t, sky_dir, frame_idx=0)
    sky_chat = build_chat_html(sky_t, sky_dir, lang, scenario="pet", frame_idx=0)
    blue_home = build_home_html(blue_t, blue_dir, frame_idx=16)
    blue_chat = build_chat_html(blue_t, blue_dir, lang, scenario="pet", frame_idx=16)

    if lang == "zh":
        b_tag = "踩坑原版 · 直接用官方 /theme"
        b_desc = "没用 Skill 避坑：AI 用代码硬画矢量简笔画，反复改很多轮还是 AI 味很重"
        a_tag = "最终成品 · 用 Antigravity Theme Craft 避坑流程"
        a_desc = "真实原画与动态 GIF 自然融合，角落陪伴不挡字，配色柔和、一次成型"
        home_cap, chat_cap = "首页", "对话页"
        out_name = "demo-hachiware-compare-zh.png"
    else:
        b_tag = "Before · Using Official /theme Directly"
        b_desc = "Without Theme Craft: LLM hand-drawn SVG clip-art looks stiff even after many rounds"
        a_tag = "After · Crafted with Antigravity Theme Craft"
        a_desc = "Real artwork & animated GIF blended cleanly into sky-blue, clear reading center"
        home_cap, chat_cap = "Home", "Chat"
        out_name = "demo-hachiware-compare-en.png"

    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
    .studio {{ padding: 28px 36px; flex-direction: row; gap: 26px; align-items: stretch; }}
    .col {{
      flex: 1; min-width: 0; background: #FFFFFF; border: 1px solid rgba(15,23,42,0.08);
      border-radius: 18px; padding: 18px 20px; box-shadow: 0 12px 30px rgba(15,23,42,0.06);
      display: flex; flex-direction: column; gap: 14px;
    }}
    .col.after {{ border-color: rgba(37, 99, 235, 0.24); box-shadow: 0 14px 36px rgba(37, 99, 235, 0.10); }}
    .col-hdr {{ display: flex; flex-direction: column; gap: 6px; }}
    .tag {{
      align-self: flex-start; font-size: 13px; font-weight: 800; padding: 5px 13px; border-radius: 999px;
    }}
    .tag.before {{ background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; }}
    .tag.after {{ background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }}
    .desc {{ font-size: 14px; color: #475569; font-weight: 500; }}
    .slot-wrap {{ position: relative; }}
    .slot-home {{ height: 320px; }}
    .slot-home .ag-wp {{ object-position: center top; }}
    .slot-home .home-inner {{ justify-content: flex-start; padding-top: 162px; gap: 9px; }}
    .slot-chat {{ height: 380px; }}
    .slot-cap {{
      position: absolute; top: 10px; right: 12px; z-index: 8;
      background: rgba(15,23,42,0.68); color: #FFF; font-size: 11px; font-weight: 700;
      padding: 3px 9px; border-radius: 999px;
    }}
    .slot-chat .ag-sb {{ width: 110px; padding: 10px 8px; gap: 6px; }}
    .slot-chat .ag-new {{ font-size: 9.5px; padding: 5px 6px; }}
    .slot-chat .ag-it {{ font-size: 9.5px; padding: 4.5px 6px; }}
    .slot-chat .ag-stage {{ left: 21%; width: 45%; bottom: 16px; gap: 7px; }}
    .slot-chat .u-bubble {{ font-size: 10px; padding: 6px 9px; max-width: 92%; }}
    .slot-chat .ai-txt {{ font-size: 10.5px; line-height: 1.45; }}
    .slot-chat .tbl {{ font-size: 9.5px; }}
    .slot-chat .tbl th, .slot-chat .tbl td {{ padding: 4px 6px; }}
    .slot-chat .composer {{ margin: 2px 0 0; padding: 7px 9px; gap: 7px; }}
    .slot-chat .comp-ph {{ font-size: 9.5px; }}
    .slot-chat .comp-foot {{ font-size: 9.5px; }}
    .slot-chat .send {{ width: 19px; height: 19px; font-size: 10.5px; }}
    </style></head><body>
    <div class="studio" style="width:1600px; height:860px;">
      <section class="col before">
        <div class="col-hdr">
          <span class="tag before">{html.escape(b_tag)}</span>
          <div class="desc">{html.escape(b_desc)}</div>
        </div>
        <div class="slot-wrap slot-home">{sky_home}<span class="slot-cap">{home_cap}</span></div>
        <div class="slot-wrap slot-chat">{sky_chat}<span class="slot-cap">{chat_cap}</span></div>
      </section>
      <section class="col after">
        <div class="col-hdr">
          <span class="tag after">{html.escape(a_tag)}</span>
          <div class="desc">{html.escape(a_desc)}</div>
        </div>
        <div class="slot-wrap slot-home">{blue_home}<span class="slot-cap">{home_cap}</span></div>
        <div class="slot-wrap slot-chat">{blue_chat}<span class="slot-cap">{chat_cap}</span></div>
      </section>
    </div></body></html>'''

    render_html(browser, doc, OUT / out_name, 1600, 860)
    print(f"OK docs/screenshots/{out_name}")


def build_hachiware_live_gif(browser: str) -> None:
    plugins_root = Path.home() / ".gemini" / "config" / "plugins"
    blue_dir = plugins_root / "hachiware-blue"
    if not blue_dir.exists():
        return
    t = json.loads((blue_dir / "themes" / "hachiware-blue.json").read_text(encoding="utf-8"))
    s = t["seeds"]
    syn = t["syntax"]
    W, H, SB_W = 920, 480, 144
    PANE_W = W - SB_W
    border = s.get("cardBorder", "rgba(128,128,128,0.28)")
    sb_border = s.get("border", "rgba(128,128,128,0.20)")

    overlay_html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
    * {{ box-sizing:border-box; margin:0; padding:0; font-family:"Segoe UI","PingFang SC","Microsoft YaHei UI",system-ui,sans-serif; }}
    html, body {{ width:{W}px; height:{H}px; background:transparent; overflow:hidden; }}
    .shell {{ display:flex; width:{W}px; height:{H}px; }}
    .sb {{ width:{SB_W}px; height:{H}px; background:{s['sidebar']}; border-right:1px solid {sb_border}; padding:15px 12px; display:flex; flex-direction:column; gap:8px; color:{s['foreground']}; }}
    .dots {{ display:flex; gap:6px; margin-bottom:5px; }}
    .dots span {{ width:9px; height:9px; border-radius:50%; }}
    .sb-new {{ background:{s['card']}; border:1px solid {border}; padding:7px 10px; border-radius:8px; font-size:11.5px; font-weight:600; text-align:center; }}
    .sb-grp {{ font-size:9.5px; font-weight:700; letter-spacing:0.08em; color:{syn['comment']}; margin-top:6px; }}
    .sb-it {{ font-size:11px; padding:6px 8px; border-radius:7px; color:{syn['comment']}; }}
    .sb-it.on {{ background:{s['card']}; color:{s['foreground']}; font-weight:600; }}
    .pane {{ position:relative; width:{PANE_W}px; height:{H}px; background:transparent; }}
    .cap {{
      position:absolute; top:14px; left:16px; padding:6px 14px; border-radius:999px;
      background:rgba(255,255,255,0.88); color:#152E4D; border:1px solid {border};
      font-size:12px; font-weight:700; box-shadow:0 4px 14px rgba(15,23,42,0.12);
    }}
    .stage {{ position:absolute; left:21%; width:43%; bottom:18px; display:flex; flex-direction:column; gap:9px; color:{s['foreground']}; }}
    .umsg {{ align-self:flex-end; background:{s['card']}; border:1px solid {border}; padding:7px 11px; border-radius:11px; font-size:11.5px; line-height:1.45; }}
    .prose {{ font-size:12px; line-height:1.5; }}
    table {{ width:100%; border-collapse:collapse; font-size:10.5px; background:rgba(255,255,255,0.45); border:1px solid {border}; border-radius:9px; overflow:hidden; }}
    th, td {{ padding:5.5px 8px; text-align:left; border-bottom:1px solid rgba(50,114,191,0.18); }}
    .comp {{ margin:2px 0 0; background:{s['card']}; border:1px solid {border}; border-radius:12px; padding:9px 12px; display:flex; flex-direction:column; gap:9px; }}
    .cfoot {{ display:flex; justify-content:space-between; align-items:center; font-size:11px; }}
    .send {{ width:23px; height:23px; border-radius:50%; background:{s['primary']}; color:{s['primaryForeground']}; display:inline-flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; }}
    </style></head><body>
    <div class="shell">
      <div class="sb">
        <div class="dots"><span style="background:#FF5F56;"></span><span style="background:#FFBD2E;"></span><span style="background:#27C93F;"></span></div>
        <div class="sb-new">+ New Chat</div>
        <div class="sb-grp">RECENT</div>
        <div class="sb-it on">Hachiware Blue</div>
        <div class="sb-it">Weekly Plan</div>
        <div class="sb-it">Design Notes</div>
      </div>
      <div class="pane">
        <div class="cap">Real Craft Case · Hachiware Blue (Animated GIF)</div>
        <div class="stage">
          <div class="umsg">把这张小八动图做成浅蓝色主题，留白多一点别挡字。</div>
          <div class="prose">已生成并装好，角落里弹吉他、飘落叶，中间打字和看表完全不受干扰：</div>
          <table>
            <thead><tr><th>区域</th><th>效果</th><th>状态</th></tr></thead>
            <tbody>
              <tr><td>左下角</td><td>动态小八弹吉他</td><td style="color:{s['success']}; font-weight:600;">流畅循环</td></tr>
              <tr><td>右下角</td><td>大头探头陪伴</td><td style="color:{s['link']}; font-weight:600;">不挡正文</td></tr>
            </tbody>
          </table>
          <div class="comp">
            <div style="color:{syn['comment']}; font-size:11.5px;">发一张图或动图，做一套属于你的主题...</div>
            <div class="cfoot"><span style="color:{s['link']}; font-weight:600;">Antigravity</span><span class="send">↑</span></div>
          </div>
        </div>
      </div>
    </div></body></html>'''

    frames = []
    with tempfile.TemporaryDirectory(prefix="hachi_gif_") as td:
        ov_p = Path(td) / "ov.png"
        render_html(browser, overlay_html, ov_p, W, H, transparent=True)
        overlay = Image.open(ov_p).convert("RGBA")
        with Image.open(blue_dir / "assets" / "chat.webp") as im:
            nf = getattr(im, "n_frames", 1)
            step = max(1, nf // 32)
            pal = None
            for i in range(0, nf, step):
                im.seek(i)
                wp = im.convert("RGB")
                sw, sh = wp.size
                scale = max(PANE_W / float(sw), H / float(sh))
                rw, rh = int(round(sw * scale)), int(round(sh * scale))
                res = wp.resize((rw, rh), Image.Resampling.LANCZOS)
                crop = res.crop(((rw - PANE_W) // 2, (rh - H) // 2, (rw - PANE_W) // 2 + PANE_W, (rh - H) // 2 + H))
                canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
                canvas.paste(crop, (SB_W, 0))
                canvas.alpha_composite(overlay)
                rgb = canvas.convert("RGB")
                if pal is None:
                    pal = rgb.quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
                frames.append(rgb.quantize(palette=pal, dither=Image.Dither.NONE))

    dest = OUT / "demo-hachiware-live.gif"
    frames[0].save(dest, format="GIF", save_all=True, append_images=frames[1:], duration=90, loop=0, optimize=True)
    print(f"OK docs/screenshots/demo-hachiware-live.gif ({dest.stat().st_size / (1024*1024):.2f} MiB, {len(frames)} frames)")


# ---------------------------------------------------------------------------
# 4. CLEAN FULL-SIZE ANIMATED GIFS (demo-presets-dark.gif & demo-presets-light.gif)
# ---------------------------------------------------------------------------
def build_preset_gif(browser: str, themes: dict[str, dict], out_name: str, items: list[tuple[str, str]]) -> None:
    W, H = 840, 504
    SB_W = 148
    PANE_W = W - SB_W
    n_sample = 16  # 16 smooth frames per theme @ 95ms (~1.5s each -> ~6s full loop, <4 MiB for instant GitHub load!)

    gif_frames: list[Image.Image] = []
    with tempfile.TemporaryDirectory(prefix="atc_gif_") as td:
        td_p = Path(td)
        for tid, nice_label in items:
            t = themes[tid]
            s = t["seeds"]
            syn = t["syntax"]
            is_dark = t["mode"] == "dark"
            border = s.get("cardBorder", "rgba(128,128,128,0.28)")
            sb_border = s.get("border", "rgba(128,128,128,0.20)")
            soft_bg = "rgba(255,255,255,0.06)" if is_dark else "rgba(15,23,42,0.05)"
            pill_bg = "rgba(12,16,24,0.78)" if is_dark else "rgba(255,255,255,0.88)"
            pill_fg = "#F8FAFC" if is_dark else "#0F172A"

            overlay_html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
            * {{ box-sizing:border-box; margin:0; padding:0; font-family:"Segoe UI","PingFang SC","Microsoft YaHei UI",system-ui,sans-serif; }}
            html, body {{ width:{W}px; height:{H}px; background:transparent; overflow:hidden; }}
            .shell {{ display:flex; width:{W}px; height:{H}px; }}
            .sb {{ width:{SB_W}px; height:{H}px; background:{s['sidebar']}; border-right:1px solid {sb_border}; padding:15px 12px; display:flex; flex-direction:column; gap:8px; color:{s['foreground']}; }}
            .dots {{ display:flex; gap:6px; margin-bottom:5px; }}
            .dots span {{ width:9px; height:9px; border-radius:50%; }}
            .sb-new {{ background:{s['card']}; border:1px solid {border}; padding:7px 10px; border-radius:8px; font-size:11.5px; font-weight:600; text-align:center; }}
            .sb-grp {{ font-size:9.5px; font-weight:700; letter-spacing:0.08em; color:{syn['comment']}; margin-top:6px; }}
            .sb-it {{ font-size:11px; padding:6px 8px; border-radius:7px; color:{syn['comment']}; }}
            .sb-it.on {{ background:{s['card']}; color:{s['foreground']}; font-weight:600; }}
            .pane {{ position:relative; width:{PANE_W}px; height:{H}px; background:transparent; }}
            .cap {{
              position:absolute; top:14px; left:16px; padding:6px 14px; border-radius:999px;
              background:{pill_bg}; color:{pill_fg}; border:1px solid {border};
              font-size:12.5px; font-weight:700; box-shadow:0 4px 14px rgba(0,0,0,0.18);
            }}
            .stage {{ position:absolute; left:21%; width:58%; bottom:18px; display:flex; flex-direction:column; gap:10px; color:{s['foreground']}; }}
            .umsg {{ align-self:flex-end; background:{s['card']}; border:1px solid {border}; padding:8px 12px; border-radius:11px; font-size:12px; }}
            .prose {{ font-size:12.5px; line-height:1.5; }}
            .code {{ font-family:Consolas,monospace; font-size:11.5px; line-height:1.5; padding:9px 11px; border-radius:9px; background:{soft_bg}; border:1px solid {border}; }}
            table {{ width:100%; border-collapse:collapse; font-size:11px; background:{soft_bg}; border:1px solid {border}; border-radius:9px; overflow:hidden; }}
            th, td {{ padding:6px 9px; text-align:left; border-bottom:1px solid rgba(148,163,184,0.18); }}
            .comp {{ margin:2px 2% 0; background:{s['card']}; border:1px solid {border}; border-radius:12px; padding:10px 13px; display:flex; flex-direction:column; gap:10px; }}
            .cfoot {{ display:flex; justify-content:space-between; align-items:center; font-size:11px; }}
            .send {{ width:23px; height:23px; border-radius:50%; background:{s['primary']}; color:{s['primaryForeground']}; display:inline-flex; align-items:center; justify-content:center; font-weight:800; font-size:12px; }}
            </style></head><body>
            <div class="shell">
              <div class="sb">
                <div class="dots"><span style="background:#FF5F56;"></span><span style="background:#FFBD2E;"></span><span style="background:#27C93F;"></span></div>
                <div class="sb-new">+ New Chat</div>
                <div class="sb-grp">RECENT</div>
                <div class="sb-it on">Release Notes v1.0</div>
                <div class="sb-it">Design Review</div>
                <div class="sb-it">Weekend Plan</div>
              </div>
              <div class="pane">
                <div class="cap">{html.escape(nice_label)}</div>
                <div class="stage">
                  <div class="umsg">Summarize today's changes and draft a clean release checklist.</div>
                  <div class="prose">Here is the summary along with the helper snippet ready to ship:</div>
                  <div class="code"><span style="color:{syn['keyword']};">export const</span> theme = <span style="color:{syn['string']};">"{tid}"</span>; <span style="color:{syn['comment']};">// click Apply to switch</span></div>
                  <table>
                    <thead><tr><th>Item</th><th>Status</th><th>Owner</th></tr></thead>
                    <tbody>
                      <tr><td>Homepage &amp; chat preview</td><td style="color:{s['success']}; font-weight:600;">Ready</td><td>Design</td></tr>
                      <tr><td>One-click install script</td><td style="color:{s['link']}; font-weight:600;">Verified</td><td>Eng</td></tr>
                    </tbody>
                  </table>
                  <div class="comp">
                    <div style="color:{syn['comment']}; font-size:11.5px;">Ask anything, or drop an image to craft a new theme...</div>
                    <div class="cfoot"><span style="color:{s['link']}; font-weight:600;">Antigravity</span><span class="send">↑</span></div>
                  </div>
                </div>
              </div>
            </div></body></html>'''

            ov_p = td_p / f"ov_{tid}.png"
            render_html(browser, overlay_html, ov_p, W, H, transparent=True)
            overlay = Image.open(ov_p).convert("RGBA")

            wp_path = ROOT / t["wallpapers"]["chat"]["src"]
            resample = Image.Resampling.NEAREST if t["wallpapers"]["chat"].get("rendering") == "pixelated" else Image.Resampling.LANCZOS
            with Image.open(wp_path) as im:
                nf = getattr(im, "n_frames", 1)
                step = max(1, nf // n_sample)
                scene_pal = None
                for i in range(n_sample):
                    im.seek((i * step) % nf)
                    wp_rgb = im.convert("RGB")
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
                    rgb_frame = canvas.convert("RGB")
                    if scene_pal is None:
                        scene_pal = rgb_frame.quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
                    # Reuse scene palette & light dither only on gradients to keep GIF fast & <4 MiB on GitHub!
                    dither_mode = Image.Dither.NONE if tid in ("01-kyoto-pixel-rain", "02-citypop-highway", "03-nordic-hearth", "05-braun-te-field") else Image.Dither.FLOYDSTEINBERG
                    q_frame = rgb_frame.quantize(palette=scene_pal, dither=dither_mode)
                    gif_frames.append(q_frame)

    dest = OUT / out_name
    gif_frames[0].save(
        dest,
        format="GIF",
        save_all=True,
        append_images=gif_frames[1:],
        duration=95,
        loop=0,
        optimize=True,
    )
    print(f"OK docs/screenshots/{out_name} ({dest.stat().st_size / (1024*1024):.2f} MiB, {len(gif_frames)} frames)")


# ---------------------------------------------------------------------------
# 5. PURE CLEAN 5x3 GALLERY OF ALL 15 BUILT-IN THEMES (demo-all-15.png)
# ---------------------------------------------------------------------------
def build_all_15_gallery(browser: str, themes: dict[str, dict]) -> None:
    cells = ""
    for tid in sorted(themes.keys()):
        t = themes[tid]
        cells += f'''
        <div class="g-item">
          <div class="g-view">{build_home_html(t, ROOT, frame_idx=18)}</div>
          <div class="g-lbl">{html.escape(t['label'])}</div>
        </div>'''

    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
    .studio {{ padding: 28px 34px; background: #F7F8FA; }}
    .grid {{ display: grid; grid-template-columns: repeat(5, 1fr); grid-template-rows: repeat(3, 1fr); gap: 18px; width: 100%; height: 100%; }}
    .g-item {{ display: flex; flex-direction: column; gap: 7px; min-height: 0; }}
    .g-view {{ flex: 1; min-height: 0; }}
    .g-view .home-win {{ border-radius: 11px; box-shadow: 0 6px 18px rgba(15,23,42,0.08); }}
    .g-view .home-inner {{ padding-top: 34px; gap: 6px; }}
    .g-view .home-pill {{ padding: 3px 9px; font-size: 8.5px; }}
    .g-view .home-comp {{ width: 68%; padding: 5px 7px; border-radius: 7px; gap: 5px; font-size: 7.5px; }}
    .g-view .send {{ width: 13px !important; height: 13px !important; font-size: 8px !important; }}
    .g-lbl {{ font-size: 12.5px; font-weight: 600; color: #334155; text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    </style></head><body>
    <div class="studio" style="width:1600px; height:900px;">
      <div class="grid">{cells}</div>
    </div></body></html>'''

    render_html(browser, doc, OUT / "demo-all-15.png", 1600, 900)
    print("OK docs/screenshots/demo-all-15.png")


def main() -> None:
    browser = find_browser()
    themes = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(THEMES_DIR.glob("*.json"))}
    almond = json.loads((CRAFT_OUT / "themes" / "craft-almond-blossom-static.json").read_text(encoding="utf-8"))

    build_hero(browser, almond, "zh")
    build_hero(browser, almond, "en")
    build_craft_photo(browser, almond, "zh")
    build_craft_photo(browser, almond, "en")
    build_hachiware_compare(browser, "zh")
    build_hachiware_compare(browser, "en")
    build_hachiware_live_gif(browser)
    build_all_15_gallery(browser, themes)

    build_preset_gif(
        browser, themes, "demo-presets-dark.gif",
        [
            ("01-kyoto-pixel-rain", "01 · Kyoto Pixel Rain"),
            ("02-citypop-highway", "02 · City Pop Highway"),
            ("03-nordic-hearth", "03 · Nordic Hearth"),
            ("15-james-webb-nebula", "15 · James Webb Nebula"),
        ],
    )
    build_preset_gif(
        browser, themes, "demo-presets-light.gif",
        [
            ("05-braun-te-field", "05 · Braun / TE Field"),
            ("06-liquid-silk", "06 · Liquid Silk"),
            ("12-hokusai-great-wave", "12 · Hokusai Great Wave"),
            ("13-monet-water-lilies", "13 · Monet Water Lilies"),
        ],
    )
    print("ALL CLEAN SCREENSHOTS & ANIMATED GIFS GENERATED!")


if __name__ == "__main__":
    main()
