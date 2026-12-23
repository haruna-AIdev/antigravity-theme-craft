# Non-SVG Medium Exploration & Public Domain Asset Notes

Archived exploration notes documenting how the 15-theme lineup transitioned away from hand-drawn SVGs toward four reliable visual mediums:

1. **Public Domain / CC0 Museum Art & NASA Space Photography (`12–15`)**
   - Verified direct Wikimedia Commons / Open Access fetches for Hokusai (*The Great Wave off Kanagawa*, 1831), Monet (*Nymphéas* W 1679, 1905), Ma Yuan (*On a Mountain Path in Spring*, c. 1200), and NASA JWST (*Cosmic Cliffs in the Carina Nebula*, 2022).
   - Full source and license attributions are tracked in [sources/cc0/ATTRIBUTION.md](../sources/cc0/ATTRIBUTION.md).
   - Copyrighted commercial anime/game GIFs are strictly excluded from the public repository and supported exclusively via local user synthesis (`skills/theme-craft/scripts/compose_theme.py`).
2. **24fps Lossless Pixel Dioramas & Minimalist Hardware (`01–05`)**
   - `320×180` and `480×270` lossless 48-frame animated `.webp` using `rendering: "pixelated"` for 4K crispness at 17–138 KiB.
   - Uses vertical bottom-to-top perspective (`02 City Pop Highway`) and compact single-anchor modules (`04 CRT`, `05 Braun / TE Field`) to fit comfortably inside the `9.5%–21.0%` left safe pocket.
3. **HD Zero-Block Mathematical Shaders (`06–09`)**
   - Offline Node.js analytical shaders (`scripts/render_liquid_silk.mjs`, `scripts/render_new_shaders.mjs`) outputting smooth `1280×720` `q=98` fluid waves with 4×4 spatial Bayer dithering (`06 Liquid Silk`, `07 Iceland Aurora`) and crisp `960×540` analytical isolines/halftone dots (`08 Swiss Topo Contour`, `09 Bauhaus Halftone Dawn`).
4. **60fps Pure Optical Darkroom & Daylight SVGs (`10–11`)**
   - Zero figurative objects — only soft CSS-animated radial light halos + `feTurbulence` film/cotton grain (`~3 KiB` each).
