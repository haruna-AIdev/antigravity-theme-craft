# Positioning, Open-Source Comparison & Desktop App Landscape

*Last verified: 2026-12-24 via live GitHub API queries (`gh search repos` / `gh repo view` / repository inspection) and local Antigravity testing.*

## 1. Core Value of Antigravity Theme Craft

1. **Pitfall-Free Theme Crafting From Your Own Images, GIFs, or Plain Descriptions**
   Using official `/theme` directly often falls into two traps: LLMs default to stiff hand-drawn vector clip-art, or raw user wallpapers collide with chat prose, code blocks, and tables. `theme-craft` packages deterministic local synthesis (`compose_theme.py` for any photo/illustration/GIF with full-bleed soft reading center or corner-companion layout + Motion vs. Static live comparison, plus `generate_procedural.py` for text-only optical/silk themes) so users get clean, readable themes without endless trial and error.
2. **15 Ready-to-Use Animated Themes Across Dark & Light Styles**
   All 15 built-in presets avoid LLM-drawn clip-art by sticking to verified visual mediums: crisp 24fps pixel dioramas & Braun/TE/CRT hardware (`01–05`), smooth HD optical shaders (`06–09`), 60fps pure optical bokeh/daylight SVGs (`10–11`), and verified Public Domain / CC0 fine art & NASA JWST imagery with gentle 18fps motion (`12–15`).
3. **100% Official Native `/theme` Protocol — Update-Safe & Low Context Cost**
   Zero app file patching, zero debug-port injection, zero background daemons, and zero risk of breaking when Antigravity auto-updates. All 15 theme JSONs and assets load directly in the client UI (never entering model context), and the bundled `theme-craft` skill installs no `always_on` rules.
4. **Clean Rights & Zero-Build Install**
   Public Domain / CC0 art sources are documented in [`sources/cc0/ATTRIBUTION.md`](../sources/cc0/ATTRIBUTION.md). End users install in one line via `scripts/install.cjs` or by pasting the repo URL to an AI coding assistant (`AGENTS.md`).

---

## 2. Comparison With Open-Source Antigravity Theme Projects on GitHub

Live GitHub snapshot verified on **2026-12-24**:

| Repository | Created | Stars | Technical Route & Update Stability | Focus & Differentiation |
| :--- | :---: | :---: | :--- | :--- |
| **[`haruna-AIdev/antigravity-theme-craft`](https://github.com/haruna-AIdev/antigravity-theme-craft) (this repo)** | 2026-12-24 | — | **100% official native `/theme` plugin (never breaks on updates, zero patching)** | **15 ready-to-use animated themes + drop any image/GIF or ask in chat to craft new themes pitfall-free** |
| [`Anarcadia/chuanban-antigravity-theme-patch`](https://github.com/Anarcadia/chuanban-antigravity-theme-patch) | 2026-10-18 | 1,248 | Local `127.0.0.1` CDP debug-port CSS/localization injection patch (requires version maintenance; README notes ToS gray area) | Full Chinese UI localization, custom typography, flat minimal skins |
| [`erlttt0/antigravity-ascii-wallpapers`](https://github.com/erlttt0/antigravity-ascii-wallpapers) | 2026-10-29 | 156 | Patches local Antigravity application files (overwritten on client auto-updates; requires re-patching) | 110 animated ASCII text-art wallpapers |
| [`liutianba-X/antigravity-wallpaper`](https://github.com/liutianba-X/antigravity-wallpaper) / [`nimosocute/antigravity-wallpaper-engine-theme`](https://github.com/nimosocute/antigravity-wallpaper-engine-theme) / [`mugonk/antigravity-wallpaper-engine`](https://github.com/mugonk/antigravity-wallpaper-engine) | 2026-11-19 – 11-26 | 12 / 12 / 4 | Debug-port live injection / background `daemon` + `engine` sidecar | Bridges Steam Wallpaper Engine videos and 3D scenes into Antigravity |
| [`AreSet01/antigravity-theme`](https://github.com/AreSet01/antigravity-theme) | 2026-09-12 | 9 | Includes `patch/` client modification scripts | Client theme pack (Pixel, Persona 5, Matcha, Doodle) |
| [`yuzhiqiang1993/antigravity-themes`](https://github.com/yuzhiqiang1993/antigravity-themes) | 2026-12-20 | 8 | Official native `/theme` plugin (update-safe) | Fixed curated native presets with animated SVG wallpapers & composer pets; no image/GIF crafting workflow |
| [`neiljrld/agy-voxel-biomes`](https://github.com/neiljrld/agy-voxel-biomes) | 2026-12-20 | 5 | Official native `/theme` plugin (update-safe) | Fixed voxel/Minecraft-inspired preset; no custom image/GIF crafting workflow |

---

## 3. Desktop AI Client Comparison (December 2026)

| Dimension | Google Antigravity App (`v2.43+`) | Claude Desktop App (Code tab `v2.1.324+`) | ChatGPT / Codex Desktop App |
| :--- | :--- | :--- | :--- |
| **Native Theme Scope** | Full-client native `/theme` plugin: palette, syntax highlighting, and 3 wallpaper layers (`home`, `chat`, `chatColumn`) | Local **Code tab** supports official backdrop mods & `/custom-theme`; standard cloud Chat tabs are separate | Native **Settings > Appearance** with accent/contrast controls, shareable themes, and UI + code font settings |
| **Dynamic Wallpapers** | Native animated `.webp`, CSS-animated `.svg`, and `rendering: "pixelated"` across Home and Chat; update-safe | 38+ official animated backdrop mods inside local Code sessions | No native animated chat wallpaper slot without third-party tools |
| **AI-Assisted Authoring** | Theme presets and crafting skills bundle into one native plugin (`~/.gemini/config/plugins/<dir>/`) | Prompt-driven TypeScript backdrop mod authoring inside Code sessions | Prompt/image-generated status-reactive Desktop Pets |
| **Honest Native Gaps** | Theme JSON does not support custom UI/code fonts, live HTML/JS wallpapers, or status-reactive desktop pets | Animated themes split between local Code tab and cloud Chat | No built-in animated chat wallpaper layer |
