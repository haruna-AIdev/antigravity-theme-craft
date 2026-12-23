# Selling Points, Open-Source Comparison & Desktop App Landscape

*Last verified: 2026-12-24 via live GitHub API queries (`gh search repos` / `gh repo view`) and public documentation.*

## 1. Core Selling Points of Antigravity Theme Craft (15 Themes + Seamless Skill)

1. **Zero AI-Slop Aesthetics Across 15 Diverse Presets (7 Light + 8 Dark)**
   Rather than letting LLMs draw crude figurative SVGs (clocks, lamps, boats, fake bubbles), all 15 presets rely strictly on four verified visual mediums: crisp 24fps lossless pixel dioramas & Braun/TE/CRT hardware (`01–05`), HD zero-macroblock slow optical shaders (`06–09`), 60fps ~3 KiB pure optical darkroom/daylight SVGs (`10–11`), and verified Public Domain / CC0 museum art & NASA JWST imagery with subtle 18fps living motion (`12–15`).
2. **Engineered Around Real Work: Wide Markdown Table Safety (`20.5%–78.5%`)**
   In Google Antigravity, assistant prose sits directly over the chat wallpaper with no opaque bubble, and fenced code blocks sit on a ~4% tint. Wide Markdown tables stretch from `20.5%` to `78.5%` on `1.47:1` desktop windows. Every preset and custom synthesis enforces either a **Full-Bleed Reading-Well Veil** (`>14:1` AAA contrast without chopping paintings) or a **Table-Safe Edge Diorama** (`9.5%–21.0%` left outer pocket, zero overlap).
3. **100% Official Native `/theme` Protocol — Update-Safe & Near-Zero Context Overhead**
   Zero Electron `app.asar` patching, zero Steam Wallpaper Engine requirement, zero CSS injection that breaks on client auto-updates. Theme JSONs and WebP/SVG wallpapers never enter LLM context; the bundled `theme-craft` skill has no `always_on` rules and uses Antigravity's progressive disclosure (~50 tokens index line until a wallpaper/theme request occurs).
4. **Zero-Mention Seamless Local Photo & GIF Studio + Motion-vs-Static Picking**
   Users do not need to memorize `/theme`, name the plugin, or choose layout jargon. Simply drop or attach any local photo, illustration, or animated GIF in chat and ask naturally (via typing or voice dictation). `theme-craft` auto-routes layout, palette (WCAG AA/AAA verified), and micro-motion, can generate **both a Living Motion edition and a Serene Static HD edition** side-by-side to compare live, and links directly to the plugin's Apply page.
5. **Clean Rights, Zero-Build Install & Fully Reproducible Pipeline**
   Every fine-art and space source is documented Public Domain / CC0 (`sources/cc0/ATTRIBUTION.md`). End users install in one line via `scripts/install.cjs` (or by pasting the repo URL to their AI assistant via `AGENTS.md`), while contributors can inspect and regenerate every pixel, shader, and SVG from the included Python and Node scripts.

---

## 2. Comparison With Existing Open-Source Antigravity Theme Projects

Live GitHub snapshot queried on **2026-12-24**:

| Repository | Created | Stars | Technical Route & Focus | How `antigravity-theme-craft` Differs |
| :--- | :---: | :---: | :--- | :--- |
| [`Anarcadia/chuanban-antigravity-theme-patch`](https://github.com/Anarcadia/chuanban-antigravity-theme-patch) | 2026-10-18 | 1,248 | Low-intrusion UI beautification, Chinese localization, custom fonts, quiet flat skins (injection/patch route) | Complements rather than duplicates: `antigravity-theme-craft` uses 100% official native `/theme` JSON plugins (zero injection/patching), focused on living dynamic wallpapers + local photo/GIF synthesis. |
| [`erlttt0/antigravity-ascii-wallpapers`](https://github.com/erlttt0/antigravity-ascii-wallpapers) | 2026-10-29 | 156 | Unofficial mod shipping 110 live animated ASCII-art wallpapers (29 light, 81 dark) | Distinct visual territory: ASCII terminal aesthetic vs. our 4-medium visual collection (pixel dioramas, Braun/TE hardware, HD optical shaders, CC0 museum art & NASA). |
| [`liutianba-X/antigravity-wallpaper`](https://github.com/liutianba-X/antigravity-wallpaper) / [`nimosocute/antigravity-wallpaper-engine-theme`](https://github.com/nimosocute/antigravity-wallpaper-engine-theme) / [`mugonk/antigravity-wallpaper-engine`](https://github.com/mugonk/antigravity-wallpaper-engine) | 2026-11-19 – 11-26 | 12 / 12 / 4 | Steam Wallpaper Engine / WebGL / MP4 video & Liquid Glass bridges | No Steam Wallpaper Engine, no video transcoding daemons, no heavy GPU background webviews — works cross-platform natively on Win/macOS/Linux via standard WebP/SVG slots. |
| [`AreSet01/antigravity-theme`](https://github.com/AreSet01/antigravity-theme) | 2026-09-12 | 9 | Client theme pack (Pixel, Persona 5, Matcha, Doodle) | Strict Public Domain / CC0 rights hygiene for public distribution (no copyrighted game IP bundled); user-owned artwork handled locally via `compose_theme.py`. |
| [`yuzhiqiang1993/antigravity-themes`](https://github.com/yuzhiqiang1993/antigravity-themes) | 2026-12-20 | 8 | Native Light & Dark themes, animated SVG wallpapers, composer pets | Avoids hand-drawn figurative SVGs; adds HD zero-block shaders, CC0 museum art with wide-table safe reading veils, and zero-mention local photo/GIF Motion-vs-Static synthesis. |
| [`neiljrld/agy-voxel-biomes`](https://github.com/neiljrld/agy-voxel-biomes) | 2026-12-20 | 5 | Single-aesthetic voxel/Minecraft-inspired theme | 15 globally diverse themes across 4 distinct mediums (7 Light + 8 Dark) plus built-in local wallpaper synthesizer. |

### Continuity With Prior Sibling Projects (`haruna-AIdev`)
`antigravity-theme-craft` follows the same engineering baseline established in [`antigravity-token-monitor`](https://github.com/haruna-AIdev/antigravity-token-monitor) and [`lark-desk-calendar`](https://github.com/haruna-AIdev/lark-desk-calendar):
- **Official native integration first** (zero fragile app binary patching, zero unwanted OS startup items).
- **Zero-build one-line & AI-assistant installation** (`scripts/install.cjs` + `AGENTS.md` so non-developers can paste the GitHub URL to an AI assistant and finish in seconds).
- **Real desktop visual verification & honest technical limits** (published contrast numbers, file sizes, and exact capability boundaries).

---

## 3. Desktop AI Client Comparison: Antigravity vs. Claude App vs. ChatGPT / Codex App

Comparing desktop clients on the same dimension (official app customization as of **December 2026**, based on public docs, release notes, and local Antigravity testing):

| Dimension | Google Antigravity App (`v2.43+`) | Claude Desktop App (Code tab `v2.1.324+`) | ChatGPT Desktop App & Codex Desktop App |
| :--- | :--- | :--- | :--- |
| **Native Theme Scope** | Full-client native `/theme` plugin protocol: palette, Prism syntax highlighting, plus 3 dedicated wallpaper layers (`home`, `chat`, `chatColumn`) | Local **Code tab** supports official plugin `theme-examples@claude-plugins-official` and `/custom-theme`; standard cloud Chat tabs have separate, minimal appearance controls | Native **Settings > Appearance** supports Light/Dark/System, custom accent/contrast controls, shareable themes (`codex-theme-v1`), and separate UI + code font settings |
| **Dynamic Wallpapers** | Native animated `.webp`, CSS-animated `.svg` (`prefers-reduced-motion`), and `rendering: "pixelated"` across Home and Chat; zero patching, update-safe | 38+ official animated backdrop mods (*Honu Lagoon*, *Halftone Sunrises*, *Starfield*, *Digital Rain*) rendered behind frosted-glass panels inside Code sessions | No native animated wallpaper slot inside the chat canvas; custom image/video backdrops rely on browser extensions (e.g., StylerGPT) or external desktop tools (e.g., CC Theme) |
| **AI-Assisted Authoring** | Theme presets and authoring skills bundle cleanly into a single plugin (`~/.gemini/config/plugins/<dir>/`); `theme-craft` adds zero-mention local photo/GIF synthesis | Prompt-driven TypeScript mod authoring right inside local Code sessions ("make a mod with Tokyo Night + starry sky") | Interactive prompt/image-generated **status-reactive Desktop Pets** that blink, think, wait, and celebrate task completion |
| **Honest Native Gaps** | Theme JSON does not yet support custom UI/code fonts, and has no native status-reactive desktop pet API | Animated themes currently split between local Code tab and standard Chat sessions | No built-in animated chat wallpaper layer without third-party tools |

**Takeaway:** Each desktop client has a distinct strength — Codex/ChatGPT leads on native typography controls and status-reactive desktop pets; Claude Desktop leads on interactive TypeScript backdrop mods inside Code sessions; **Google Antigravity's unique edge is whole-client native multi-layer wallpapers bundled with zero-overhead authoring skills**. `antigravity-theme-craft` turns that native edge into an out-of-the-box 15-theme gallery plus a drop-any-image wallpaper studio.
