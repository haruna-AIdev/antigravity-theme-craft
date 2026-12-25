# AI Agent Installation & Authoring Guide (`antigravity-theme-craft`)

When a user asks you to install **Antigravity Theme Craft** (`https://github.com/haruna-AIdev/antigravity-theme-craft`), follow these steps so all 15 curated themes and the `theme-craft` skill work immediately without building from source.

## Rules

- **Do not** run `npm install` or rebuild assets just to install — all 15 themes (`themes/*.json`), 33 validated wallpaper assets (`assets/*`), and the `theme-craft` skill (`skills/theme-craft/`) are already prebuilt in this repository.
- **Do not** add OS startup entries, background daemons, MCP servers, hooks, or modify Antigravity application binaries.
- **Do not** install both the full plugin (`~/.gemini/config/plugins/antigravity-theme-craft`) and a duplicate standalone skill (`~/.gemini/config/skills/theme-craft`) on the same machine.

## Step 1: Run the Zero-Build Installer

Choose the method matching how you accessed the repository:

### A. From a remote URL (no `git clone` needed; requires Node.js 18+)

Choose the package size that fits the user (all modes automatically download and extract the matching Release `.zip` package in pure Node.js with raw-file fallback, skipping README GIFs/videos, and **never delete existing custom user themes**):

- **Lite Starter Pack (~650 KB, ~3s — 7 crisp Dark & Light animated themes + full crafting skill)**:
  - Windows (PowerShell): `irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github --lite`
  - macOS / Linux: `curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github --lite`
- **Full 15-Theme Pack (~41 MB — all 15 presets + full crafting skill)**:
  - Windows (PowerShell): `irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github`
  - macOS / Linux: `curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github`
- **Skill Only (~45 KB, ~1s — photo/GIF theme synthesizer with zero built-in presets)**:
  - Windows (PowerShell): `irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github --skill-only`
  - macOS / Linux: `curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github --skill-only`

### B. Already inside a local clone

```bash
node scripts/install.cjs          # Full 15 themes + skill (safe upgrade: preserves custom themes)
node scripts/install.cjs --lite   # Lite 7 themes (~650 KB) + skill
# Or using Python 3 + Pillow:
python scripts/deploy_local.py
```

## Step 2: Verify Deployment

Confirm the target directory `~/.gemini/config/plugins/antigravity-theme-craft` contains:
- `plugin.json` (`"name": "antigravity-theme-craft"`)
- All 15 theme JSON files under `themes/` (`01-kyoto-pixel-rain.json` through `15-james-webb-nebula.json`)
- `skills/theme-craft/SKILL.md` and `skills/theme-craft/scripts/compose_theme.py`

If another folder under `~/.gemini/config/plugins/` declares the same `"name": "antigravity-theme-craft"`, inform the user so they can avoid duplicate plugin name collisions.

## Step 3: Guide the User to Apply

1. Send the clickable plugin link `[Antigravity Theme Craft](customization://antigravity-theme-craft)` (keyed on the actual install directory name) and tell the user to click **Apply** on any of the 15 presets under **Themes** (and open **New chat** to preview Home wallpapers).
2. Let them know they can switch back to `Default` anytime under **Settings > Appearance > Preset**.
3. Mention that whenever they want to turn their own photo, artwork, or GIF into a custom theme later, they can simply drop/attach the image in chat and ask in plain language (Python 3 + `Pillow` is used for local image synthesis: `pip install pillow`).

## Repository Architecture (For Contributors)

- `scripts/build_pixel_hardware.py` — rebuilds `01–05` (24fps lossless pixel & industrial hardware WebP).
- `scripts/build_shaders_optical.py` + `scripts/render_liquid_silk.mjs` + `scripts/render_new_shaders.mjs` — rebuilds `06–11` (HD zero-block shaders & 60fps pure optical SVGs).
- `scripts/build_museum_nasa.py` — rebuilds `12–15` from verified Public Domain / CC0 sources in `sources/cc0/` (see `sources/cc0/ATTRIBUTION.md`) via `skills/theme-craft/scripts/compose_theme.py`.
- `scripts/qa_render.py` — renders Home + wide Markdown table (`20.5%..78.5%`) visual QA sheets via headless Chromium/Edge.
