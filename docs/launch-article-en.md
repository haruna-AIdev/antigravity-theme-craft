# How to Customize Google Antigravity Themes & Animated Wallpapers — Meet Antigravity Theme Craft

> GitHub Repository: [github.com/haruna-AIdev/antigravity-theme-craft](https://github.com/haruna-AIdev/antigravity-theme-craft) (MIT License)  
> Easiest install: paste the repo URL into Antigravity and say *"Please install this theme plugin for me."*

![Antigravity Theme Craft Hero](./screenshots/hero-en.png)

Google Antigravity's native `/theme` plugin system lets you customize colors, syntax highlighting, and animated Home/Chat wallpapers without patching app files or worrying about updates breaking your setup.

In practice, though, two frustrations show up quickly:
- There aren't many polished ready-made themes yet, and hand-tuning theme JSONs takes time.
- Asking an AI to draw a theme from scratch usually yields clumsy clip-art shapes or busy backgrounds that make code and tables painful to read.

I built and open-sourced **Antigravity Theme Craft** to solve both in one plugin: **15 ready-to-use animated themes right out of the box, plus the ability to drop any picture, pet photo, or animated GIF in chat (or simply describe what you want) and have Antigravity automatically craft and install a brand-new readable theme for you.**

---

## 1. Ready-to-Use Out of the Box: 15 Animated Themes (7 Light + 8 Dark)

Install once and all 15 presets appear immediately under **Themes → Apply**.

Dark styles include Kyoto pixel rain, an 80s retro coastal highway, a cozy snowy cabin fireplace, classic green CRT radar, northern lights, Swiss contour lines, warm darkroom bokeh, and NASA's James Webb deep-space nebula:

![Dark animated themes preview](./screenshots/demo-presets-dark.gif)

Light styles include a Braun / Teenage Engineering silver hardware deck, smooth flowing liquid silk, Bauhaus halftone sunrise, warm afternoon linen daylight, plus Public Domain museum classics (Hokusai's *Great Wave*, Monet's *Water Lilies*, and Ma Yuan's Song Dynasty spring landscape) with gentle atmospheric motion:

![Light animated themes preview](./screenshots/demo-presets-light.gif)

All 15 built-in Home screens at a glance:

![All 15 built-in themes](./screenshots/demo-all-15.png)

---

## 2. The Real Superpower: Drop Any Image or GIF to Craft Your Own Theme

Presets are fun, but the best part is turning **your own favorite painting, travel photo, pet portrait, or animated GIF** into a clean Antigravity theme.

Once the plugin is installed, you don't need to memorize `/theme` or mention the plugin name. Just attach an image in any chat and describe what you want in plain language (typing or voice input both work):

### Real Example 1: Drop a Painting or Photo (Full-Screen Theme + Motion/Static Choice)

Drop an image like Van Gogh's *Almond Blossom* (not one of the 15 presets) and say *"Turn this into a soft light theme with gentle floating petals."* Theme Craft extracts a matching turquoise palette, softly clears the middle reading area so prose, code, and tables stay crisp, and outputs **both a subtle animated version and a static version** so you can click Apply on each and keep only your favorite:

![Real Craft example with Van Gogh Almond Blossom](./screenshots/demo-craft-photo-en.png)

### Real Example 2: Drop Your Pet or Favorite Character (Cozy Corner Companion)

Drop a photo of your cat, dog, or character GIF and say *"Turn my cat into a warm theme and tuck it in the corner so typing stays clear."* It frames your pet nicely on Home, tucks it softly in the lower-left corner in Chat, and picks matching warm accent colors automatically:

![Real Craft example with a blue-eyed cat photo](./screenshots/demo-craft-pet-en.png)

Want the background softer or a different accent color afterward? Just reply *"make the background slightly lighter"* and it updates in place.

---

## 3. How It Compares to Other Tools & AI Desktop Apps

- **Other Antigravity theme repos on GitHub**: `chuanban-antigravity-theme-patch` is great if your top priority is UI localization and custom fonts; `antigravity-ascii-wallpapers` focuses on retro text-art backgrounds; Wallpaper Engine bridges are great if you already run Steam Wallpaper Engine on Windows. **Antigravity Theme Craft** stays 100% inside Antigravity's official native theme protocol (cross-platform, update-safe) and combines 15 polished presets with effortless drop-any-image theme crafting.
- **ChatGPT / Codex Desktop & Claude Desktop**: ChatGPT/Codex shines on font customization and interactive status-aware desktop pets (no native animated chat wallpapers); Claude Desktop offers official animated backdrops inside its local Code tab (separate from cloud chats). Antigravity lets native animated wallpapers work across the whole desktop app, bundled right alongside a theme-crafting skill — while keeping context overhead tiny when you're doing normal work. *(Honest limitation: Antigravity's native theme format doesn't yet support custom UI/code fonts or status-reactive pets.)*

---

## 4. Install in 30 Seconds

Send this one sentence to Antigravity (or Claude Code / Cursor / Codex):

```text
Please install https://github.com/haruna-AIdev/antigravity-theme-craft for me and send me the link to open it.
```

Or run one terminal command (Node.js 18+; install `pip install pillow` if you want to craft themes from your own local photos/GIFs):

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

Open **Antigravity Theme Craft → Themes**, click **Apply** on any preset, or drop your own picture right into chat. Feedback and custom themes made with it are very welcome!
