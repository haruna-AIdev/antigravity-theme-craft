---
name: theme-craft
description: >-
  Use proactively whenever the user wants to change Antigravity's theme,
  wallpaper, background image or GIF, UI skin, or colors, tweak wallpaper
  opacity or animation, or attaches/drops/mentions any photo, painting, or GIF
  to turn into a theme—even via casual voice dictation or plain text without
  naming "theme-craft", "plugin", or "/theme" (e.g. 换壁纸, 换背景, 换皮肤,
  换主题, 把这张图做成背景, 动图当壁纸, 调淡背景, change wallpaper, make a
  theme from this image/GIF). Auto-routes layouts, offers Motion vs. Static
  variants to pick from, prevents AI-slop SVGs and wide-table collisions, and
  guides the user directly to Apply via a clickable customization:// link.
---

# Theme Craft — Zero-Friction Antigravity Theme & Wallpaper Studio (v1.0)

This skill works automatically alongside Google Antigravity's native `/theme` system (`v2.43.0+`), whether bundled inside the `antigravity-theme-craft` 15-theme plugin or installed standalone under `~/.gemini/config/skills/theme-craft/`.

> Follow Antigravity's built-in `theme` and `plugin` skills for strict JSON schema rules and plugin lifecycle; use this skill for **zero-mention seamless invocation, automatic medium/layout routing, Motion-vs-Static side-by-side creation, zero AI-slop guardrails, and wide-table visual QA**.

---

## 0. Seamless Zero-Mention Invocation Flow (无感自动接管)

Users should **never** have to remember `/theme`, type `theme-craft`, or specify technical layout names. Even if the user speaks casually (including voice dictation with minor ASR typos) and attaches or points to an image/GIF, take over cleanly in one turn:

### Step A — Detect Active Plugin Directory `<dir>` & Isolate User Creations Safely
Before writing or linking:
1. **For browsing or applying the bundled 15 presets**, scan `~/.gemini/config/plugins/` (`%USERPROFILE%\.gemini\config\plugins\` on Windows) for the folder whose `plugin.json` has `"name": "antigravity-theme-craft"` and use its real folder basename as `<dir>` (linking `[Antigravity Theme Craft](customization://<dir>)`).
2. **For newly crafted user themes (photos, GIFs, anime characters, or custom prompts)**, default to saving them in a **dedicated user plugin folder** `~/.gemini/config/plugins/my-custom-themes` (`--new-plugin --plugin-name my-custom-themes`, linking `[My Custom Themes](customization://my-custom-themes)`), OR a dedicated theme folder if the user names one!
   - Why: keeping user creations in `my-custom-themes` cleanly isolates personal themes from upstream `antigravity-theme-craft` updates, while still letting all personal themes live together in one tidy plugin. (Only write directly into `antigravity-theme-craft` if the user explicitly asks to keep everything in the same plugin; note that the installer also preserves custom files non-destructively.)
   - Always link plugins using `customization://<actual-dir-name>` (never `plugin://` and never guess `<dir>` without checking!).

### Step B — Route Automatically by User Intent (Zero Technical Jargon Questions)

1. **Intent 1 · Pick or browse a ready-made theme** (e.g., "换个好看的暗色主题", "给我推荐一个浅色护眼壁纸", "show me the themes"):
   - Suggest 2–3 best-matching presets from the 15 bundled themes (7 Light: `05 Braun / TE Field`, `06 Liquid Silk`, `09 Bauhaus Halftone Dawn`, `11 Linen Daylight`, `12 Hokusai Great Wave`, `13 Monet Water Lilies`, `14 Song Dynasty Ink`; 8 Dark: `01 Kyoto Pixel Rain`, `02 City Pop Highway`, `03 Nordic Hearth`, `04 Retro Phosphor CRT`, `07 Iceland Aurora`, `08 Swiss Topo Contour`, `10 Espresso Film`, `15 James Webb Nebula`).
   - Immediately return `[Antigravity Theme Craft](customization://<dir>)` so the user clicks **Themes -> Apply** in one click.

2. **Intent 2 · Drop / attach / reference a local image or GIF** (e.g., user attaches a photo/illustration/GIF and casually says "用这张图帮我换个背景", "make this GIF my wallpaper", or speaks via voice dictation):
   - Locate the image file path (from the attached file, workspace, or path provided). Check that Python 3 + `Pillow` is installed (`python -c "import PIL"`); if `Pillow` is missing, inform the user and install or run `python -m pip install pillow` once approved.
   - **Never ask the user to choose technical modes (`full-bleed-veil` vs `edge-diorama` or `breeze` vs `shimmer`).** Judge the best route automatically and target `~/.gemini/config/plugins/my-custom-themes` (`--new-plugin --plugin-name my-custom-themes`):
     - **Static painting / photo / landscape / artwork** -> run `scripts/compose_theme.py` with `--mode auto --layout auto --motion auto --both-variants` so Antigravity generates **BOTH a gentle Living Motion edition (`<id>`) and a Serene Static HD edition (`<id>-static`)** side-by-side inside `my-custom-themes`.
     - **Cute character / anime sticker / pet / mascot in pastel storybook cloud style** (e.g., user asks for "晴空云朵 / 柔云背景 / 飘落树叶 / 花瓣 / 音符 / 水蜜桃 / 星星 / 右下角探头", or drops a cute sticker/screenshot/GIF) -> run `scripts/compose_theme.py` with `--layout edge-diorama --sky-clouds --motifs leaves|petals|notes|peach|sparkles` plus any requested `--bg` and `--accent` hex colors:
       - Works seamlessly on **both static screenshots and animated GIFs** at crisp HD `1280×720` (static inputs automatically get a smooth 48-frame floating-motif animation!).
       - **Bottom-right peeking portrait**: if the user attached a 2nd peeking image, pass `--peek <img2>`. If the user only attached 1 image and asked for a bottom-right peeking face ("右下角探头"), first use `image-generator` (when available) to draw a clean pastel-outlined peeking close-up of the same character rising from the bottom-right corner on the exact theme `--bg` color and pass it to `--peek`; if image generation is unavailable, pass `--peek-from-input` as a zero-fail fallback.
     - **Animated GIF / WebP / small pixel sprite** -> preserve native animation cleanly with `--mode auto --layout auto --fps 24` (small sprites/characters automatically tuck into the table-safe left outer pocket `edge-diorama`; widescreen ambient loops use `full-bleed-veil`; only tiny `<=128px` pixel sprites auto-enable `pixelated`).
   - Immediately send `[My Custom Themes](customization://my-custom-themes)` inviting the user to open **Themes**, click **Apply** on both variants to compare live on Home + Chat, and tell you which one to keep.
   - Once the user picks their favorite, remove the rejected `.json` and its `.webp` assets from `my-custom-themes` so the preset list stays clean.

3. **Intent 3 · Pure text request (no image attached)**:
   - **3A · Cute character / mascot / pet / animated GIF storybook theme by text** (e.g., user asks for a character, animal, or mascot theme with pastel clouds / floating motifs / bottom-right peek without uploading a file, or says "帮我自己搜一张动图做主题"):
     1. **Auto-fetch a clean GIF or sticker locally** (do NOT refuse and do NOT hand-draw an SVG character): use your built-in browser/web search tools (e.g., `browser` subagent) to find and download **1 clean, cute animated GIF/WebP or sticker image** with a simple/light background into a temporary scratch folder (avoid cluttered watermarks or tiny low-res thumbnails). If browsing/downloading is unavailable or blocked, gracefully fall back to generating an original cute character with `image-generator` (if available) or asking the user to drop a single screenshot in chat.
     2. **Optional bottom-right peeking portrait (`--peek`)**: if the user asks for a bottom-right peeking face ("右下角探头 / 大头探头"), generate a clean pastel-outlined peeking close-up of the same character rising from the bottom-right corner on a **solid flat background matching `--bg`** via `image-generator` (when available). **Mandatory visual check**: always inspect the generated peek image with `read_file` before compositing to confirm clean, on-model likeness; if it looks distorted or off-model, regenerate once or fall back cleanly to `--peek-from-input`.
     3. **Synthesize with `compose_theme.py`**: run `--mode light` (or requested mode) `--layout edge-diorama --sky-clouds --motifs <leaves|petals|notes|peach|sparkles>` plus harmonized pastel `--bg` and `--accent` colors targeting `~/.gemini/config/plugins/my-custom-themes` (`--new-plugin --plugin-name my-custom-themes`). Quick pastel storybook harmonies (WCAG AAA verified) when the user describes a mood without hex codes:
        - Sky Blue + Leaves: `--bg "#D5E5FC" --accent "#2672CE" --motifs leaves`
        - Sakura Pink + Petals: `--bg "#FCE3EC" --accent "#C73E6F" --motifs petals`
        - Butter Cream + Notes: `--bg "#FBF0CB" --accent "#A86407" --motifs notes`
        - Soft Lavender + Peach/Stars: `--bg "#E7E1FC" --accent "#634BC4" --motifs peach`
        - Mint Meadow + Trio Notes: `--bg "#DCF2E6" --accent "#1E7F5C" --motifs notes`
     4. **Visual QA before handoff**: inspect the rendered `home-*.webp` and `chat-*.webp` via `read_file` to verify clean feathering, zero hard boxes, and spotless center readability, then send `[My Custom Themes](customization://my-custom-themes)`.
   - **3B · Abstract optical glow, liquid silk, or ambient color theme by text** (e.g., "帮我做一个暗绿极光风/暖粉光学丝绸/极简护眼暖光主题", "make a calm dark blue animated theme"):
     - Run bundled `scripts/generate_procedural.py`:
       ```powershell
       python "<skill_dir>/scripts/generate_procedural.py" `
         --style optical|silk --mode dark|light --bg "#RRGGBB" --accent "#RRGGBB" `
         --id "<custom-id>" --label "<Display Name>" `
         --target-plugin "$HOME/.gemini/config/plugins/my-custom-themes" --new-plugin --plugin-name my-custom-themes
       ```
       *(Add `--static` if the user wants a static version without animation.)*
     - For **brand-new pixel scenes** from text alone, write a compact Pillow script rendering `320×180` lossless 48-frame 24fps WebP (`rendering: "pixelated"`) with focal art strictly in the left (`x=31..64px`) and lower-right (`x=256..288px, y=86..179px`) outer safe pockets — never hand-draw figurative SVGs!

4. **Intent 4 · Tweak an existing preset or custom wallpaper** (e.g., "北斋背景再淡一点", "换个偏青色的主色", "只要静态版"):
   - Adjust `--veil-center`, `--veil-edge`, `--home-blend`, `--motion`, `--bg`, or `--accent`, re-run `compose_theme.py` or `generate_procedural.py` targeting `my-custom-themes` (or the existing custom plugin folder where that theme lives), and link `[My Custom Themes](customization://my-custom-themes)`.

---

## 1. Non-Negotiable Aesthetic Rule: Zero LLM Hand-Drawn Figurative SVGs

Never draw figurative objects (characters, plants, clocks, lamps, boats, vinyl players, or fake glass bubbles) with raw SVG `<path>` / `<circle>` primitives. Only use 4 verified high-taste mediums:

| Medium | Best For | Technical Standard |
| :--- | :--- | :--- |
| **Route A · Real Art / CC0 Masterpieces / User Photos & GIFs** | Ukiyo-e, Impressionism, Ink Wash, Deep Space, user artwork/GIFs | `1280×720` `.webp` (`<= 4 MiB`), serene HD or ~18fps subtle living motion (`breeze`, `shimmer`, `mist`, `stardust`) |
| **Route B · Crisp Pixel Dioramas & Minimalist Hardware** | Pixel rain, vertical highway, snow cabin hearth, CRT, Braun/TE silver | `rendering: "pixelated"`, lossless **24fps (48f @ 42ms)** animated `.webp` |
| **Route C · HD Zero-Block Mathematical Shaders** | Optical liquid silk, aurora curtains, topographic contours, Risograph halftone | `1280×720` + 4×4 spatial Bayer dithering + WebP `q=95–98` (or crisp `960×540` for vector lines/dots), calm **5–7s** loops, zero VP8 macroblocking |
| **Route D · Pure Optical Darkroom / Daylight SVG (Only SVG Use)** | Leica 35mm darkroom bokeh, sunlit Mediterranean plaster | Lightweight `.svg` (3–6 KiB), 60fps CSS soft glow + `feTurbulence` grain, **zero drawn objects** |

---

## 2. Two Verified Table-Safe Chat Layout Grammars

On real desktop panes (`1.42–1.47` aspect ratio), wide Markdown tables span **`20.5%..78.5%`** of screen width, and assistant text has no opaque bubble behind it. Choose automatically between:

1. **Grammar A · Full-Bleed Reading-Well Veil (`full-bleed-veil`)** — for paintings, photos, landscapes, space, fluid shaders:
   - Keep the artwork **100% unbroken across 16:9**.
   - Veil the center reading & wide-table zone (`x = 22%..78%`) smoothly to `~92.5%–93.5%` background tint (guaranteeing `>10:1` AAA contrast), while opening outer left/right margins softly to `45%–55%` gallery visibility.
2. **Grammar B · Table-Safe Edge Diorama (`edge-diorama`)** — for animated GIFs, pixel scenes, characters, hardware meters:
   - Keep center `21.5%..79.5%` spotless.
   - Anchor animated scenes strictly inside the **left outer safe pocket (`x = 9.5%..21.0%`)**, with optional quiet echo in **right outer pocket (`x = 80.0%..90.0%`, `y = 48%..96%`, clear of top-right Overview)**. Preserve strict 1:1 native aspect ratio and smooth `L`-channel `smoothstep` feathering.

---

## 3. One-Click Synthesizer CLI (`scripts/compose_theme.py`)

```powershell
# Static image -> Auto-route + BOTH Living Motion and Serene Static HD variants to compare
python "<skill_dir>/scripts/compose_theme.py" `
  --input "path/to/photo.jpg" `
  --id "custom-artwork" --label "Custom Artwork" `
  --mode auto --layout auto --motion auto --both-variants `
  --target-plugin "$HOME/.gemini/config/plugins/<dir>"

# Cute character / sticker / screenshot -> Pastel sunlit cloud sky + floating motifs + bottom-right peek (HD 1280x720 animated WebP)
python "<skill_dir>/scripts/compose_theme.py" `
  --input "path/to/character.png" --peek "path/to/peek.png" `
  --id "pastel-sky-character" --label "Pastel Sky Character" `
  --mode light --layout edge-diorama --sky-clouds --motifs leaves `
  --bg "#D5E5FC" --accent "#2672CE" `
  --target-plugin "$HOME/.gemini/config/plugins/my-custom-themes" --new-plugin --plugin-name my-custom-themes

# Animated GIF -> Auto-route table-safe loop (preserves native animation at 24fps)
python "<skill_dir>/scripts/compose_theme.py" `
  --input "path/to/loop.gif" `
  --id "custom-loop" --label "Custom Loop" `
  --mode auto --layout auto --fps 24 `
  --target-plugin "$HOME/.gemini/config/plugins/<dir>"
```

Key tuning flags:
- `--sky-clouds` — renders a procedural sunlit pastel cloud sky (Home top band + whisper-soft Chat upper-left corner wash) with luminous halo framing.
- `--motifs none|leaves|petals|notes|peach|sparkles` — adds smooth animated hand-drawn storybook motifs flanking the Home character and tucked safely in Chat's top-left sky corner (animates smoothly even on static screenshots!).
- `--peek <path>` / `--peek-from-input` — adds a table-safe bottom-right peeking portrait with automatic outer-background harmonization (protects white faces inside character outlines!).
- `--veil-center 0.935 --veil-edge 0.50` — higher values soften the background further.
- `--home-blend 0.24` — adjusts how softly the Home image melts into the page background.
- `--motion auto|none|breeze|shimmer|mist|stardust` — overrides the living micro-motion style for `full-bleed-veil`.
- `--bg "#RRGGBB"` / `--accent "#RRGGBB"` — locks base or accent color with automatic WCAG AA/AAA contrast enforcement.

---

## 4. Quality & Delivery Checklist

1. Validate every generated JSON (`<= 64 KiB`), SVG (`<= 512 KiB` with `prefers-reduced-motion`), and WebP (`<= 4 MiB`), plus WCAG contrast (`>= 4.5:1` for body and primary controls).
2. Always finish by giving the user `[Antigravity Theme Craft](customization://<dir>)` (using the real install directory name), guiding them to click **Themes -> Apply** and preview Home (**New chat**) + Chat, and reminding them they can switch back to `Default` anytime under **Settings > Appearance > Preset**.
