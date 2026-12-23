# 我给 Google Antigravity 做了 15 套原生动态主题，顺手解决“AI 壁纸土气、遮挡宽表格、换图太麻烦”三个痛点

> 项目仓库：[github.com/haruna-AIdev/antigravity-theme-craft](https://github.com/haruna-AIdev/antigravity-theme-craft)（MIT 协议，v1.0.0 现已开源）  
> 一句话安装：直接把仓库网址发给 Antigravity，说一句“帮我安装这个主题插件”即可。

![Antigravity Theme Craft 15 套原生动态主题实机演示总览](../promo/00-hero-showcase.png)

Google Antigravity 在 `v2.43.0` 推出官方原生 `/theme` 插件体系之后，客户端换皮肤终于不用去改 `app.asar`、也不用担心每次自动更新就白屏失效了。它原生开放了配色、代码高亮以及首页（`home`）、对话页（`chat`）、阅读列（`chatColumn`）三层壁纸槽位，直接支持动态 WebP、带 CSS 动画的 SVG 和像素渲染模式（`rendering: "pixelated"`）。

不过上手折腾了几轮之后，我很快撞上了三个特别现实的问题。

---

## 一、为什么自己动手做这一套？踩过的三个真坑

### 1. 让大模型直接手画 SVG 壁纸，很难摆脱廉价感
一开始按官方默认套路，让 AI 用 SVG 代码手画台灯、挂钟、竹枝、黑胶唱机、小船或者玻璃光球。不管提示词怎么调，出来的效果都带着一股生硬的矢量简笔画味道，动起来反而更像十几年前的网页模板。

后来把几十个实验版本摊开复盘，规律非常明确：**好不好看几乎完全取决于媒材选型和克制度**。于是我干脆在项目里定了一条硬规矩——彻底禁用大模型手绘具象 SVG，全部 15 套主题严格收敛到 4 条经过实机检验的路线：

- **路线一：24fps 无损像素微景与工业硬件**（`320×180` / `480×270`，配合 `rendering: "pixelated"`，4K 屏下依然锐利，单文件只有 17–138 KiB）。
- **路线二：高清数学着色器流体**（早期 640×360、质量 82 的渐变一放大满屏马赛克块，2 秒循环也显得急躁；后来统一升到 `1280×720` + 4×4 空间抖动 + WebP `q=98`、6–7 秒慢速流淌，方块彻底清零）。
- **路线三：纯光学暗房与日光墙 SVG**（SVG 唯一的用途：不画任何物体，只做 60fps 柔焦光晕加细颗粒，整个文件 3 KiB 左右）。
- **路线四：公版 CC0 博物馆名画与 NASA 深空**（真正的人类笔触和太空实拍，叠加 18fps 极克制的自然微动效，比如海风浪沫、池塘水光、山间雾丝和韦伯望远镜标志性的六芒星衍射）。

### 2. 很多壁纸空屏好看，一吐出宽 Markdown 表格就全毁了
Antigravity 对话页里的 AI 回复没有不透明气泡底，代码块也近乎透明。在常见的 `1.47:1` 桌面窗口下实测，普通输入框占横向 `23.8%–76.2%`，但**只要 AI 输出一张稍微宽一点的 Markdown 对比表，表格就会撑到 `20.5%–78.5%`**。如果壁纸里的高亮小景或复杂图案伸进这个区域，文字立刻糊成一片。

为了不让壁纸干扰干活，我们在 15 套内置主题和自定义合成脚本里写死了两套构图规范：

1. **全幅留白窗（名画、摄影、流体用）**：不把好好的名画硬切碎塞在角落，而是保留 100% 完整画幅铺满屏幕，在中央 `22%–78%` 平滑覆盖约 93% 浓度的背景轻纱，让正文和表格稳稳保持 `14:1` 以上 AAA 级对比度，左右两侧则自然显露出 45%–55% 的画面层次。
2. **边缘微景（像素、硬件、动图用）**：中央 `21.5%–79.5%` 彻底留净，动态场景严守左外安全袋（`9.5%–21.0%`）和右下呼应区（避开右上角悬浮卡片）。像 City Pop 这种经典横版公路，如果硬塞进左边细条一定会压扁变形，干脆改成**自下而上开往落日的纵向海滨公路**，贴合竖长留白刚刚好。

### 3. 普通人换张自己的壁纸，不该先学一堆命令和术语
很多时候用户并不想研究什么参数，只是随手截了一张喜欢的画或存了一个 GIF，想放进 Antigravity 当背景。如果还要记 `/theme` 指令、背插件名、手动裁比例、挑什么滤镜路线，门槛太高了。

所以在 `v1.0.0` 里，我们把 15 套现成主题和 `theme-craft` 技能打包在同一个插件里，并针对中英文口语表达做了无感触发优化：**在任意对话里，哪怕不提插件名也不用 `/theme`，直接拖入一张图或 GIF，打字或语音口述一句“帮我把这张图做成壁纸，淡一点别挡字”**，技能就会自动接管、自动判断明暗与布局。对静态图，它会默认**同时生成“微动效版”和“静谧高清版”两套预设**，直接弹出插件直达链接让你点 Apply 肉眼对比，挑定一版后再自动清掉另一版。

![无感传图合成流程与宽表格安全区实测](../promo/00-workflow-hook.png)

这里顺便回答一个很多人关心的问题：**插件一直开着，会不会白白占满平时聊天的上下文？**  
实测和官方文档都很明确：几乎不占。15 套主题的 JSON 和图片只由桌面界面读取，完全不进模型上下文；插件里没有常驻规则文件，`theme-craft` 走的是按需展开机制，平时在目录里只占约 50 tokens 的一行简介，聊到壁纸或主题时才会读取正文。

---

## 二、15 套主题三组实机演示（7 浅 + 8 深）

先看一段四套代表主题的真彩动态效果（由实际 WebP 帧合成在标准对话界面中，非 GIF 256 色压缩）：

![四套代表主题动态演示](../promo/00-live-demo.webp)

### 第一组：复古像素微景与极简工业硬件（`01–05`）
涵盖京都雨夜、纵向海滨公路 City Pop、北欧雪夜壁炉、经典 P31 绿屏 CRT，以及一套受博朗（Braun）与 Teenage Engineering 启发的浅色阳极银灰硬件面板。每套卡片左边是真实对话与宽表格，右边是首页态：

![第一组实机演示](../promo/group-1-pixel-hardware.png)

### 第二组：高清流体着色器与 60fps 光学暗房（`06–11`）
包含 7.2 秒慢速液态丝绸、冰岛极光、瑞士等高线、包豪斯孔版半调日出，以及 3 KiB 左右的纯光学暗房（Espresso Film）与地中海日光亚麻墙（Linen Daylight）。3 套浅色、3 套深色，适合长时间写文档与写代码：

![第二组实机演示](../promo/group-2-shaders-optics.png)

### 第三组：公版博物馆名画与 NASA 深空（`12–15`）
葛饰北斋《神奈川冲浪里》、莫奈《睡莲》、南宋马远《山径春行图》、NASA 韦伯望远镜《船底座星云悬崖》。全部为已核验公版 CC0 / Public Domain 图源（出处全部登记在仓库 `sources/cc0/ATTRIBUTION.md`），每一幅都配了贴合题材的 18fps 细微动效，不贴生硬的假雪花：

![第三组实机演示](../promo/group-3-museum-nasa.png)

---

## 三、放在生态里怎么看：对比其他开源方案与三大桌面客户端

动工之前，我把 GitHub 上现有的 Antigravity 主题开源项目，以及 Claude Desktop、ChatGPT / Codex 桌面端的官方现状都拉了一遍实时数据（截至 2026 年 12 月 24 日）。

### 1. 和现有 Antigravity 主题开源项目的区别
- **`Anarcadia/chuanban-antigravity-theme-patch`（★1,248）**：社区非常成熟的 UI 美化方案，强项在于全面汉化、自定义字体和安静平面皮肤，走的是低侵入补丁路线。我们的定位和它完全错开——100% 官方原生 `/theme` JSON 插件，专注高审美动态壁纸与本地传图自动合成，互不冲突。
- **`erlttt0/antigravity-ascii-wallpapers`（★156）**：110 套动态 ASCII 字符壁纸，风格鲜明但纯走极客字符流，属于非官方 Mod。
- **`antigravity-wallpaper` / Wallpaper Engine 桥接类项目（★4–12）**：可以搬 Steam Wallpaper Engine 的视频和 WebGL 场景，但需要外部软件或较重的视频渲染桥接；我们纯走原生 WebP/SVG 槽位，Win / macOS / Linux 通用、装完零后台进程。
- **`yuzhiqiang1993/antigravity-themes`（★8）与 `agy-voxel-biomes`（★5）**：同属官方 `/theme` 推出后的原生主题探索，分别主打动态 SVG + 输入框桌宠与单一体素风。我们的差异点在于彻底去除手绘具象 SVG、补齐高清零方块着色器与公版名画微动效，并自带宽表格安全区校验与动静双版对比的本地传图工坊。

另外，如果你用过我之前开源的 [`antigravity-token-monitor`](https://github.com/haruna-AIdev/antigravity-token-monitor) 或 [`lark-desk-calendar`](https://github.com/haruna-AIdev/lark-desk-calendar)，会发现这个仓库延续了同样的工程习惯：优先走官方原生协议不魔改客户端、带 `AGENTS.md` 让 AI 一句话免编译安装、实测数据透明公开。

### 2. 和 Claude App、ChatGPT / Codex App 相比
三款桌面端各有长板，不吹不黑：
- **ChatGPT / Codex 桌面端**：原生支持 UI 和代码字体分离设置，还自带随思考/等待/完成状态互动的桌面宠物（支持传图孵化），非常有趣；但在聊天背景本身没有原生动态壁纸槽位，想换动态背景得靠浏览器扩展或第三方工具。
- **Claude Desktop App（`v2.1.324+`）**：本地 Code 标签页有官方 `theme-examples` 插件（38+ 动态场景）并支持对话写 TypeScript 背景 Mod，不过目前主要限在本地 Code 标签页，和普通云端 Chat 页体验还是割裂的。
- **Google Antigravity（`v2.43+`）**：原生三层壁纸覆盖整个桌面客户端，而且**主题包和创作技能可以打进同一个插件**；缺点也同样诚实——目前官方主题 JSON 暂不支持自定义 UI/代码字体，也没有状态联动桌宠接口。

`antigravity-theme-craft` 做的，就是把 Antigravity 这项全端原生动态壁纸 + 插件即技能的长板真正做扎实。

---

## 四、怎么安装使用（30 秒搞定）

**最省事的方式**：把下面这句话直接发给 Antigravity（或 Claude Code / Cursor / Codex）：

```text
请帮我安装 GitHub 上这个主题插件，装完给我打开链接：https://github.com/haruna-AIdev/antigravity-theme-craft
```

或者自己在终端跑一行零构建安装命令（需 Node.js 18+，无需 `git clone` 也不用 `npm install`）：

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

装完后点开插件页的 **Themes**，对 01–15 任意一套点 **Apply** 即可切换；想回默认外观，随时在 **Settings > Appearance > Preset** 选回 `Default`。如果要拿自己的照片或 GIF 合成新主题，电脑上装好 Python 3 和 `Pillow`（`pip install pillow`），直接在对话里发图说话就行。

仓库里已经把全部 15 套主题的源码生成脚本和宽表格截图验收脚本全部开源，欢迎提 Issue 或分享你用自己图片合成的主题效果。
