# Why Direct `/theme` Prompts Look Like AI Slop — And How Antigravity Theme Craft Fixes It

> GitHub Repository: [github.com/haruna-AIdev/antigravity-theme-craft](https://github.com/haruna-AIdev/antigravity-theme-craft) (MIT License)  
> Fastest install: send the repo link to Antigravity and say *"Please install this theme plugin for me."*

![Pixel & Industrial Hardware themes inside Google Antigravity](./screenshots/showcase-pixel-hardware.gif)

Google Antigravity's native `/theme` system makes themes update-safe — no app file patching, no broken skins after updates. Yet anyone who tries making an animated wallpaper directly with `/theme` quickly runs into the same two traps: **round after round of tweaks still produces stiff AI-drawn vector clip-art, or dropping your own picture makes chat text and tables impossible to read.**

## Real Before vs. After (My Own Hachiware Theme)

On the left is my first Hachiware attempt using official `/theme` directly without any guardrails — clunky LLM-drawn vector clouds and clip-art. On the right is the final version crafted with the workflow built into **Antigravity Theme Craft**:

![Real Before vs After Hachiware Comparison](./screenshots/demo-hachiware-compare-en.png)

And here is that finished custom theme running live in chat (animated Hachiware strumming guitar in the lower-left, big peek in the lower-right, spotless reading space in the middle):

![Hachiware Blue Live Animated Preview](./screenshots/demo-hachiware-live.gif)

*(Note: Hachiware is shown solely as the author's local personal example and is not bundled in the public repo. All 15 built-in presets use original code or verified Public Domain / CC0 art.)*

---

## 1. 15 Ready-to-Use Animated Themes Out of the Box

Install once and switch among 15 curated dark and light animated themes under **Themes → Apply**:

![Shaders and optical flow animated themes preview](./screenshots/showcase-shaders-optical.gif)

![Museum masterpieces and James Webb Nebula animated themes preview](./screenshots/showcase-museum-nasa.gif)

![All 15 built-in themes](./screenshots/demo-all-15.png)

---

## 2. Drop Any Painting or Photo — Pick Motion vs. Static Live

Besides character GIFs in the corner, dropping a painting or travel photo (like Van Gogh's *Almond Blossom* below) automatically extracts a matching palette, softly clears the reading area, and outputs **both a subtle animated version and a static version** side-by-side so you click Apply and keep only your favorite:

![Real Craft demo with Van Gogh Almond Blossom](./screenshots/demo-craft-photo-en.png)

---

## 3. Why Official Native Matters (Compared to Other GitHub Projects)

Most well-known Antigravity beautification mods on GitHub (`chuanban-antigravity-theme-patch`, `antigravity-ascii-wallpapers`, Wallpaper Engine bridges) work by **patching local app files or injecting CSS over a debug port**. They are great for custom fonts, full Chinese translation, ASCII art, or Steam video walls — but **Antigravity auto-updates can overwrite or break patches**, and some run background daemons or sit in a Terms-of-Service gray area.

**Antigravity Theme Craft is 100% official native Antigravity theme plugins only** — zero file patching, zero debug ports, zero background services, **never breaks when Antigravity updates**, and combines 15 ready-made animated themes with effortless custom theme crafting from your own images or plain descriptions.

---

## 4. Install in 30 Seconds

Ask Antigravity (or Claude Code / Cursor / Codex):

```text
Please install https://github.com/haruna-AIdev/antigravity-theme-craft for me and send me the link to open it.
```

Or run one terminal line (Node.js 18+; plus `pip install pillow` if you want to craft from local photos/GIFs):

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```
