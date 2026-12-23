# Design Principles, Medium Selection & Table-Safe Geometry

This document records the engineering and visual lessons learned across four iterations of building native Google Antigravity `/theme` presets.

## 1. Why Half of Early Prototypes Were Cut: Medium Selection vs. Restraint

Every successful theme vs. rejected prototype followed two clear patterns: **choice of visual medium** and **spatial restraint**.

### What Works Consistently
| Medium | Representative Presets | Why It Holds Up in Daily Work |
| :--- | :--- | :--- |
| **Lossless Pixel Dioramas & Hardware** | `01 Kyoto Pixel Rain`, `02 City Pop Highway`, `03 Nordic Hearth`, `04 Retro Phosphor CRT`, `05 Braun / TE Field` | Low-resolution `pixelated` grids (`320×180` / `480×270`) scale crisply to 4K with natural indie-game or tactile instrument character while staying tiny (17–138 KiB at 24fps). |
| **HD Zero-Block Mathematical Shaders** | `06 Liquid Silk`, `07 Iceland Aurora`, `08 Swiss Topo Contour`, `09 Bauhaus Halftone Dawn` | True analytical wave interference and elevation fields replace awkward hand-coded SVG blobs. Rendering fluid gradients at `1280×720` with static 4×4 spatial Bayer dithering and WebP `q=96–98` eliminates VP8 macroblocking. |
| **Pure Optical Darkroom / Daylight SVG** | `10 Espresso Film`, `11 Linen Daylight` | Zero figurative objects. Soft CSS-animated radial glows + `feTurbulence` fine grain run at native 60fps in ~3 KiB. |
| **Public Domain / CC0 Art + Subtle Living Motion** | `12 Hokusai Great Wave`, `13 Monet Water Lilies`, `14 Song Dynasty Ink`, `15 James Webb Nebula` | Authentic brushwork and space photography paired with a softened full-bleed veil and restrained 18fps atmospheric motion (sea spray, water shimmer, drifting mist, 6-point diffraction starlight). |

### What Was Rejected (Hard Guardrails)
- **LLM Hand-Drawn Figurative SVGs**: Asking models to draw characters, plants, clocks, lamps, boats, vinyl decks, or glass bubbles with raw SVG `<path>` / `<circle>` primitives consistently produced cheap vector clip-art. Banned permanently in `skills/theme-craft/SKILL.md`.
- **Cluttered Multi-Gauge Sidebars**: Packing 3–4 blinking gauges on both margins competed with prose and code blocks. Hardware themes now keep exactly **one** compact focal module in the lower-left pocket.
- **Low-Res Lossy Smooth Shaders**: Encoding pastel gradients at `640×360` with WebP `q=82` introduced severe `16×16` VP8 tiling blocks on HiDPI monitors, and 2-second loops felt jittery. Fixed by moving smooth fluid shaders to `1280×720`, spatial dithering, `q=98`, and 6.0–7.2s slow cycles.

## 2. Measured Desktop Safe Zones for Wide Markdown Tables

Measured directly on `2000×1359` (`1.4717:1`) Google Antigravity desktop screenshots:
- Standard composer spans `23.8%..76.2%` horizontally.
- **Wide Markdown tables expand to `20.5%..78.5%`** horizontally.
- When a `16:9` (`1.7778:1`) wallpaper fills a `1.4717:1` chat pane with `object-cover` centered, `8.6%` is cropped from each side; mapped back into `16:9` source coordinates, wide tables occupy `x = 25.6%..73.6%` (`x = 82..235px` on a `320px` canvas).

Therefore every built-in preset and every custom theme synthesized by `compose_theme.py` follows one of two strict chat grammars:

1. **Grammar A · Full-Bleed Reading-Well Veil (`full-bleed-veil`)**
   - Keeps paintings, photos, and fluid shaders **100% unbroken across 16:9**.
   - Applies a smooth horizontal `smoothstep` veil: center reading well (`22%..78%`) softly veiled ~`92.5%–93.5%` toward `seeds.background` (guaranteeing >14:1 AAA text readability), while outer margins open gently to `45%–55%`.
2. **Grammar B · Table-Safe Edge Diorama (`edge-diorama`)**
   - Keeps center `21.5%..79.5%` spotless.
   - Left outer safe pocket: `x = 9.5%..21.0%` (`31..66px` on `320px` width).
   - Right outer safe pocket (optional quiet echo): `x = 80.0%..90.0%`, `y = 48%..96%` (clear of top-right floating `Overview` cards).

## 3. Native Antigravity `/theme` Technical Boundaries

- Global plugins live in `~/.gemini/config/plugins/<dir>/` and link in chat via `[Display Name](customization://<dir>)` keyed on the install folder `<dir>`.
- `wallpapers.home` receives Antigravity's built-in vertical fade mask (`100%` at `0–12%`, `60%` at `35%`, `25%` at `55%`, `7%` at `72%`, `0%` at `85–100%`) plus the centered `"What to do next?"` frosted pill; primary focal subjects belong in the upper `65%` band.
- Supported formats: `.svg` (`<= 512 KiB`, UTF-8 XML, no scripts, native CSS `@keyframes` and `prefers-reduced-motion`) and `.webp` (static or animated) / `.png` / `.jpg` (`<= 4 MiB`). `.gif` is converted to animated `.webp` automatically by `compose_theme.py`.
- All 15 themes are verified against WCAG AA/AAA contrast (`>= 4.5:1` for body and primary buttons, `>= 3.0:1` for comments and accents).
