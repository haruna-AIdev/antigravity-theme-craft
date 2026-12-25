# Changelog

All notable changes to **Antigravity Theme Craft** are documented in this file.

## 1.0.3 — Single-Request Release ZIP Installer & Clearer Docs

### Added
- **Prebuilt Release ZIP Packages (`scripts/pack-release.cjs`, `scripts/install.cjs`)**: One-line remote installs now fetch and extract the matching GitHub Release ZIP (`antigravity-theme-craft-lite.zip`, `antigravity-theme-craft-full.zip`, or `antigravity-theme-craft-skill-only.zip`) in pure Node.js (`node:zlib`) with zero external unzip tools, falling back automatically to raw file downloads if needed.

### Changed
- **More Accurate Positioning & Documentation (`README.md`, `README.zh-CN.md`, `AGENTS.md`)**: Clarified that native plugins are not overwritten by routine Antigravity updates (avoiding absolute "never breaks" wording), specified that Motion + Static dual-variant generation applies to full-screen static artworks, and marked static layout comparison cards as layout illustrations alongside the live recordings.

## 1.0.2 — Real Hachiware Before/After Comparison, Procedural Text-Only Generator & Native-Safety Positioning

### Added
- **Real Before vs. After Pitfall Showcase (`docs/screenshots/demo-hachiware-compare-*.png`, `demo-hachiware-live.gif`)**: Replaced the synthetic cat demo with the author's real first `/theme` attempt (`hachiware-sky` hand-drawn SVG) vs. final crafted result (`hachiware-blue` animated corner companion).
- **Text-Only Procedural Theme Generator (`skills/theme-craft/scripts/generate_procedural.py`)** and **`--peek` corner-peek support in `compose_theme.py`**: Users can now craft custom Dark/Light, Animated/Static themes either from their own images/GIFs (including optional lower-right peeking characters) OR from pure text descriptions without an input image.

### Changed
- **Clearer Positioning & Native-Protocol Value (`README.md`, `README.zh-CN.md`, `docs/launch-article-*.md`)**: Explained in plain language why 100% official native plugins matter (never breaks on Antigravity auto-updates, zero patching/debug-port injection, zero background daemons), put this repo first in the comparison table, and removed redundant parenthetical labels.

## 1.0.1 — Plain-Language Docs, Craft-First Positioning & Clean Visual Showcase

### Changed
- **Portrait & Pet Auto-Framing (`skills/theme-craft/scripts/compose_theme.py`)**:
  - Added smooth superellipse oval vignette framing for portrait/square pet and character photos so Home screens never crop ears/heads and Chat corner companions blend naturally without hard rectangular borders.
- **Documentation, SEO & Visual Overhaul (`README.md`, `README.zh-CN.md`, `docs/screenshots/`, `docs/launch-article-*.md`)**:
  - Refocused product messaging around the core Craft workflow ("drop any image or GIF in chat, or just describe what you want, to automatically craft and install a new theme") alongside the 15 ready-to-use animated presets.
  - Replaced dark poster collages with clean light-studio screenshots (`hero-zh/en.png`, real Craft cases with Van Gogh *Almond Blossom* & a blue-eyed cat portrait, a minimal 5×3 15-theme gallery, and two full-size animated GIF previews).
  - Rewrote all user-facing copy in plain, jargon-free language with natural English & Chinese search phrases, moving deep technical details into a collapsible "For Developers" section.

## 1.0.0 — Initial Public Release (15 Living Native Themes + Seamless Wallpaper Studio)

### Added
- **15 Curated Native `/theme` Presets (7 Light + 8 Dark)**, all 100% update-safe under Antigravity's official plugin protocol with zero Electron patching and zero LLM hand-drawn figurative SVGs:
  - **Retro Pixel & Minimalist Hardware (24fps lossless WebP, table-safe outer pockets)**: `01 · Kyoto Pixel Rain`, `02 · City Pop Highway` (bottom-to-top vertical coastal road), `03 · Nordic Hearth`, `04 · Retro Phosphor CRT` (plus zero-stretch hairline SVG `chatColumn`), and `05 · Braun / TE Field` (Light anodized silver + signal-orange OLED VU).
  - **HD Zero-Block Shaders & Pure Darkroom Optics**: `06 · Liquid Silk` (`1280×720` `q=98`, 7.2s calm flow), `07 · Iceland Aurora` (`1280×720` `q=98`, 6.0s polar curtains), `08 · Swiss Topo Contour` (`960×540` analytical anti-aliased alpine isolines), `09 · Bauhaus Halftone Dawn` (`960×540` kinetic Risograph sunrise dots), `10 · Espresso Film` (60fps 3.7 KiB Leica bokeh SVG), and `11 · Linen Daylight` (60fps 3.0 KiB Mediterranean sunlit plaster SVG).
  - **Public Domain / CC0 Museum Masterpieces & NASA Deep Space (Full-Bleed Reading-Well Veil + 18fps subtle living motion)**: `12 · Hokusai Great Wave` (Edo ocean breeze & sea spray), `13 · Monet Water Lilies` (Giverny pond shimmer), `14 · Song Dynasty Ink` (Ma Yuan *On a Mountain Path in Spring* with drifting mountain mist & petals), and `15 · James Webb Nebula` (NASA JWST *Cosmic Cliffs* with 6-point optical diffraction starlight).
- **Zero-Mention Seamless Local Photo & GIF Synthesizer (`skills/theme-craft/`)**:
  - Proactive bilingual trigger descriptions so users can casually speak or type with any attached photo/GIF without mentioning `theme-craft`, `plugin`, or `/theme`.
  - Pillow-only `compose_theme.py` with `--layout auto`, `--motion auto`, WCAG AA/AAA contrast enforcement, and `--both-variants` to generate **Living Motion vs. Serene Static HD** editions side-by-side for user selection.
- **Zero-Build Cross-Platform Installer (`scripts/install.cjs`) & Public AI Guide (`AGENTS.md`)**:
  - One-line install for Windows PowerShell and macOS/Linux without `git` or `npm install`, plus automatic validation of all 15 themes, 33 wallpaper assets, and skill files.
  - Full reproducible generation scripts (`scripts/build_pixel_hardware.py`, `scripts/build_shaders_optical.py`, `scripts/build_museum_nasa.py`) and headless wide-table visual QA (`scripts/qa_render.py`).
