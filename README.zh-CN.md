<div align="center">

# Antigravity Theme Craft

**给 Google Antigravity 装上 15 套零 AI 塑料感的原生动态主题（7 浅 + 8 深），附带无感呼出的本地图片/GIF 壁纸工坊。**

100% 官方原生 `/theme` 协议 | 不改客户端不失效 | 宽 Markdown 表格零碰撞 | 聊天框随手传图自动生成 | 平时仅占 ~50 Tokens

[English](./README.md) | **简体中文**

[为什么需要它](#为什么需要它) | [三组实机演示](#三组实机演示15-套主题全览) | [一键安装](#一键安装) | [随手传图无感做主题](#随手传图无感做主题) | [竞品与客户端对比](#对比同类开源项目与桌面客户端) | [开源发布长文](./docs/launch-article-zh.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB.svg)](./LICENSE)
[![Platform: Win / macOS / Linux](https://img.shields.io/badge/Platform-Win%20%7C%20macOS%20%7C%20Linux-0F172A.svg)](#一键安装)
[![零构建安装](https://img.shields.io/badge/安装方式-免%20npm%20install-16A34A.svg)](#一键安装)
[![Antigravity 原生主题](https://img.shields.io/badge/Antigravity-原生%20%2Ftheme-4F46E5.svg)](#对比同类开源项目与桌面客户端)

<p align="center">
  <img src="./promo/00-hero-showcase.png" alt="Antigravity Theme Craft 15 套原生动态主题实机演示总览" width="100%" />
  <br />
  <sub>真实 Google Antigravity 界面比例演示：左图为 <code>12 · 北斋神奈川冲浪里</code>（浅色 14.1:1 AAA 可读性），右侧为 4 套代表首页与全部 15 套内置主题缩略图。</sub>
</p>

<p align="center">
  <img src="./promo/00-live-demo.webp" alt="City Pop 纵向公路、液态丝绸、北斋海风与韦伯星云的真彩动态实机演示" width="92%" />
  <br />
  <sub><b>动态实效演示</b>（真 24 位彩色动态 WebP）：<code>02 · City Pop 公路</code>（24fps）→ <code>06 · 液态丝绸</code>（高清零马赛克）→ <code>12 · 北斋大浪</code>（18fps 海风浪沫）→ <code>15 · 韦伯星云</code>（六芒星闪烁）。</sub>
</p>

</div>

---

## 为什么需要它

Google Antigravity（`v2.43.0+`）推出了官方原生 `/theme` 插件协议，支持自定义配色、代码高亮以及首页与对话页壁纸，更新客户端不会失效。不过直接拿它做日常可用的主题，很容易遇到三个实际问题：

- **让大模型直接手画 SVG 壁纸，往往廉价感很重**
  直接让 AI 用 SVG 代码拼人物、植物、挂钟、台灯或彩色泡泡，不管怎么调动画，都很像粗糙的矢量简笔画。本项目彻底禁用手绘具象 SVG，全部 15 套主题严格走 4 条实测耐看的路线：24fps 复古像素微景与博朗/TE 硬件、1280×720 高清零马赛克慢速流体着色器、60fps 约 3 KiB 纯光学暗房/日光 SVG（零物体），以及公版 CC0 博物馆名画与 NASA 深空。
- **好看的壁纸一遇到宽 Markdown 表格就撞字挡屏**
  在 Antigravity 对话页里，AI 正文直接叠在壁纸上没有不透明气泡底，代码块也近乎透明。在常见的 `1.47:1` 桌面窗口下，宽 Markdown 表格会占到屏幕横向的 `20.5%–78.5%`。本套方案总结出两套实测构图规范：**全幅留白窗**（名画与流体完整铺满不切碎，中央叠约 93% 背景轻纱保 `>14:1` 高对比度，两侧柔和显影）和**边缘微景**（像素与硬件小景严守 `9.5%–21.0%` 左外安全袋，完全避开宽表格与右上角悬浮卡片）。
- **想用自己的照片或动图换壁纸，不该折腾命令和参数**
  日常换壁纸没必要背 `/theme` 命令、记插件名或研究构图术语。装上本插件后，在任意对话里直接发图或拖入 GIF，顺口说一句“帮我把这张图做成背景，淡一点别挡字”（打字或语音输入都行），内置的 `theme-craft` 技能会自动接管，判断明暗与布局，给静态图**同时产出“微动效版”和“静谧高清版”两套预设让你肉眼挑一版**，点一下就能应用。

<p align="center">
  <img src="./promo/00-workflow-hook.png" alt="随手传图自动生成动静双版流程与 20.5%-78.5% 宽表格安全区示意" width="100%" />
</p>

---

## 三组实机演示（15 套主题全览）

装完一个插件即可直接切换全部 15 套主题（7 套浅色 + 8 套深色），全部通过 WCAG AA/AAA 对比度核验（正文对比度 `14.1:1`–`17.2:1`），单个壁纸均在官方体积上限内（WebP `<= 4 MiB`、SVG `<= 512 KiB`）。

### 第一组 · 复古像素微景与极简工业硬件（`01–05`）

采用 `rendering: "pixelated"` 24fps 无损动态 WebP（单文件仅 `17–138 KiB`，4K 屏幕依然锐利），对话页小景全部收在宽表格外侧安全袋。每张卡片左侧展示真实对话页（含侧边栏、语法高亮代码与宽表格），右侧展示首页效果。

![第一组：复古像素微景与极简工业硬件实机演示](./promo/group-1-pixel-hardware.png)

| 编号 | 主题名称 | 明暗 | 核心亮点 |
| :- | :--- | :-: | :--- |
| `01` | **01 · Kyoto Pixel Rain** | 深色 | 首页雨夜京都八坂塔；对话页左下暖光猫窗与摇曳红灯笼，右下细雨路灯 |
| `02` | **02 · City Pop Highway** | 深色 | 首页 80 年代落日海波；对话页左侧顺着竖条做成自下而上的海滨复古跑车公路 |
| `03` | **03 · Nordic Hearth** | 深色 | 首页北欧林间三角雪屋冒烟；对话页左下跳动柴火炉火与火星，右下雪松提灯 |
| `04` | **04 · Retro Phosphor CRT** | 深色 | 首页经典 P31 绿屏示波器；对话页左下克制单圆雷达配零变形极细角标框 |
| `05` | **05 · Braun / TE Field** | 浅色 | 博朗与 Teenage Engineering 阳极银灰面板，带橙色 OLED 电平条与左下迷你表头 |

### 第二组 · 高清零马赛克数学着色器与 60fps 光学暗房（`06–11`）

丝绸与极光采用 `1280×720` 分辨率 + 4×4 空间抖动 + WebP `q=98` 编码与 6–7 秒慢速循环，彻底消除低质压缩的方块感与闪烁感；暗房与日光主题为约 3 KiB 纯光学 SVG，原生 60fps 流畅运行且零具象图形。

![第二组：高清流体着色器与纯光学暗房实机演示](./promo/group-2-shaders-optics.png)

| 编号 | 主题名称 | 明暗 | 核心亮点 |
| :- | :--- | :-: | :--- |
| `06` | **06 · Liquid Silk** | 浅色 | `1280×720` `q=98` 光学液态丝绸，7.2 秒平滑单向流淌，零像素块 |
| `07` | **07 · Iceland Aurora** | 深色 | `1280×720` `q=98` 冰岛极光幕帘（青绿到紫罗兰渐变）与微闪星空，6 秒舒展 |
| `08` | **08 · Swiss Topo Contour** | 深色 | 瑞士山地等高线解析渲染，金色主等高线与青灰次线缓慢呼吸漂移 |
| `09` | **09 · Bauhaus Halftone Dawn** | 浅色 | 包豪斯孔版印刷半调日出圆点波纹，搭配暖棉纸底色 |
| `10` | **10 · Espresso Film** | 深色 | 60fps `3.7 KiB` 徕卡暗房暖光散景与 35mm 胶片细颗粒（零手绘物体） |
| `11` | **11 · Linen Daylight** | 浅色 | 60fps `3.0 KiB` 地中海日光白墙斜影与棉麻肌理（零手绘物体） |

### 第三组 · 博物馆公版名画与 NASA 深空星云（`12–15`）

全部图源来自核验过的公版 CC0 馆藏与 NASA（详见 [版权来源清单](./sources/cc0/ATTRIBUTION.md)），均通过仓库自带的 `compose_theme.py` 生成，保留完整画幅并叠加 18fps 克制自然微动效。

![第三组：博物馆公版名画与 NASA 深空星云实机演示](./promo/group-3-museum-nasa.png)

| 编号 | 主题名称 | 明暗 | 核心亮点 |
| :- | :--- | :-: | :--- |
| `12` | **12 · Hokusai Great Wave** | 浅色 | 葛饰北斋《神奈川冲浪里》（1831 公版）+ 26° 江户海风雾丝与浪尖亮沫 |
| `13` | **13 · Monet Water Lilies** | 浅色 | 莫奈《睡莲》（W 1679，1905 公版）+ 吉维尼池塘粼粼水光与漂浮花粉微尘 |
| `14` | **14 · Song Dynasty Ink** | 浅色 | 南宋马远《山径春行图》（公版）+ 绢面飘雾与随风轻落的细碎春瓣 |
| `15` | **15 · James Webb Nebula** | 深色 | NASA 韦伯望远镜船底座星云悬崖（2022 公版）+ 六芒星光学衍射微闪与星尘 |

---

## 一键安装

**前置要求**：Google Antigravity 桌面端（`v2.43.0+`）+ **Node.js 18+**（用于一行命令安装）；如需后续用本地图片/GIF 合成自定义主题，本机需有 **Python 3 + `Pillow`**。

### 方法一：直接让 AI 帮你装（最省事）

把下面这句话直接发给 Antigravity（或 Claude Code / Cursor / Codex）：

```text
请帮我安装 GitHub 上这个主题插件，装完给我打开链接：https://github.com/haruna-AIdev/antigravity-theme-craft
```

仓库里已经带好了给 AI 看的 [`AGENTS.md`](./AGENTS.md) 与打包完毕的 15 套主题和技能文件，不用 `npm install` 也不用编译。

### 方法二：一行终端命令直接装（免 git clone，免编译）

**Windows（PowerShell）：**
```powershell
irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

**macOS / Linux（终端）：**
```bash
curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

<details>
<summary>手动克隆安装 / 仅装轻量 Skill / 卸载与恢复默认</summary>

```bash
# 本地克隆后安装（免 npm install）
git clone https://github.com/haruna-AIdev/antigravity-theme-craft.git
cd antigravity-theme-craft
node scripts/install.cjs

# 如果不需要 15 套内置主题，只想装本地图片/GIF 合成技能：
node scripts/install.cjs --skill-only
```

想卸载时在 Antigravity 插件管理页关闭，或删除 `~/.gemini/config/plugins/antigravity-theme-craft` 目录即可。随时可在 **Settings > Appearance > Preset** 一键切回 `Default`。

</details>

### 如何切换主题

1. 在 Antigravity 打开 **Customizations / Plugins → Antigravity Theme Craft**（或直接点击助手回复的 `[Antigravity Theme Craft](customization://antigravity-theme-craft)` 链接）。
2. 在 **Themes** 列表里对任意一套点击 **Apply** 即可生效（点 **New chat** 可查看首页动态壁纸）。

---

## 随手传图无感做主题

插件装好后，在普通对话里**不用提插件名，也不用记 `/theme`**。无论是打字还是语音口述，直接附上你的本地图片（`.jpg` / `.png` / `.webp`）或动图（`.gif`）说一句大白话就行：

- “帮我用这张图换个背景，稍微淡一点别影响看表格。”
- “把这个动图做成聊天界面的角落动态壁纸。”
- “把刚才那套北斋背景再调柔和一点。”

后台会自动完成三件事：
1. 自动识别本地已安装的插件目录，提取画面主色并做 WCAG AA/AAA 对比度校验。
2. 对静态图默认同时生成**微动效版**与**静谧高清版**两套预设，弹出插件直达链接让你点 Apply 实机挑一版，选定后自动清理另一版。
3. 对动态 GIF 自动保留原生动效并按比例放进防宽表格安全区。

<details>
<summary>不经 AI、本地脚本直接合成（仅依赖 Pillow）</summary>

```powershell
pip install pillow

python skills/theme-craft/scripts/compose_theme.py `
  --input path\to\artwork.jpg `
  --id my-gallery --label "My Gallery" `
  --mode auto --layout auto --motion auto --both-variants `
  --target-plugin "$env:USERPROFILE\.gemini\config\plugins\antigravity-theme-craft"
```

</details>

---

## 对比同类开源项目与桌面客户端

### 1. 三款桌面 AI 客户端主题能力对比（2026 年 12 月）

| 对比维度 | Google Antigravity（`v2.43+`）+ 本项目 | Claude Desktop（Code 标签页 `v2.1.324+`） | ChatGPT 桌面端 & Codex 桌面端 |
| :--- | :--- | :--- | :--- |
| **原生壁纸覆盖** | 全客户端原生三层壁纸槽位（`home` / `chat` / `chatColumn`），原生支持动态 WebP、CSS SVG 与 `pixelated` | 官方插件 `theme-examples` 提供 38+ 动态背景，但目前主要局限在本地 **Code 标签页** | 原生支持明暗、对比度、自定义主题与独立 UI/代码字体；聊天背景暂无原生动态壁纸槽位 |
| **AI 定制与陪伴** | 15 套主题与无感传图合成 Skill 打包在同一插件内，平时仅占 ~50 tokens | 支持在本地 Code 会话中用自然语言写 TypeScript 动态背景 Mod | 原生支持随思考/等待/完成状态互动的**桌面宠物**（可传图或提示词孵化） |
| **诚实边界** | 官方主题 JSON 暂不支持自定义 UI/代码字体，也暂无原生状态联动桌宠 API | 本地 Code 页与普通云端 Chat 页视觉体验割裂 | 动态壁纸需依赖第三方浏览器插件或外部注入工具 |

### 2. GitHub 同类 Antigravity 主题开源项目对比（2026-12-24 实查）

社区已有不少优秀方案，定位各有侧重：

| 开源项目 | Star | 技术路线与侧重 | 最适合谁 |
| :--- | :---: | :--- | :--- |
| [`Anarcadia/chuanban-antigravity-theme-patch`](https://github.com/Anarcadia/chuanban-antigravity-theme-patch) | 1,248 | 低侵入 UI 补丁：全面汉化、自定义字体与安静平面皮肤 | 最看重界面汉化与自定义字体打磨的用户 |
| [`erlttt0/antigravity-ascii-wallpapers`](https://github.com/erlttt0/antigravity-ascii-wallpapers) | 156 | 非官方 Mod，内置 110 套动态 ASCII 字符壁纸 | 偏爱极客终端 ASCII 字符风的用户 |
| [`liutianba-X/antigravity-wallpaper`](https://github.com/liutianba-X/antigravity-wallpaper) / [`nimosocute/antigravity-wallpaper-engine-theme`](https://github.com/nimosocute/antigravity-wallpaper-engine-theme) | 12 / 12 | 桥接 Steam Wallpaper Engine / 4K 视频与液态玻璃效果 | 电脑已买 Steam Wallpaper Engine、想放视频壁纸的 Windows 用户 |
| [`yuzhiqiang1993/antigravity-themes`](https://github.com/yuzhiqiang1993/antigravity-themes) | 8 | 原生亮暗主题、动态 SVG 壁纸与输入框桌宠 | 想要原生主题并带输入框小宠物的用户 |
| **Antigravity Theme Craft（本项目）** | — | **100% 官方原生 `/theme` 插件**：4 种媒材 15 套零塑料感主题 + 宽表格防碰撞 + 随手传图无感合成 | 追求更新不失效、高审美耐看动态主题，且想随手拿自己图片/GIF 做壁纸的用户 |

更多对比细节见 [竞品与卖点分析](./docs/02-competitor-landscape.md) 以及中英双语发布长文（[中文长文](./docs/launch-article-zh.md) | [English Article](./docs/launch-article-en.md)）。

---

## 透明说明：上下文开销与源码复现

- **开着插件会一直占对话上下文吗？** 几乎不会。15 套主题的 JSON 与壁纸只由桌面端界面加载，完全不进模型上下文；插件不含常驻 `rules/AGENTS.md`，`theme-craft` 依赖按需展开机制，平时在系统目录里只占一行约 50 tokens 的简短描述，触发壁纸或主题需求时才读取正文。
- **零侵入系统**：不修改客户端二进制文件，不加开机自启项，不启后台常驻服务，安装后运行零联网。
- **全套可复现**：仓库完整开源了像素、着色器、光学 SVG、公版名画合成与无头浏览器宽表格质检脚本（`scripts/`），详见 [CHANGELOG.md](./CHANGELOG.md) 与 [ATTRIBUTION.md](./sources/cc0/ATTRIBUTION.md)。

## 同作者其他开源项目

- [`antigravity-token-monitor`](https://github.com/haruna-AIdev/antigravity-token-monitor) — Google Antigravity 纯本地只读 Token 监控侧边栏（上下文水位、每轮增长、`/compact` 节省与 CoT 排查）。
- [`lark-desk-calendar`](https://github.com/haruna-AIdev/lark-desk-calendar) — 贴在 Windows 壁纸上的飞书/Lark 轻量桌面日历。

## 免责声明

本项目为独立开源社区插件，并非 Google 官方产品，与官方无任何隶属或合作关系。

## License

[MIT](./LICENSE)
