# Google Antigravity 怎么换壁纸、怎么做自己的主题？我开源了一个发图说话就能自动做主题的插件

> 开源仓库：[github.com/haruna-AIdev/antigravity-theme-craft](https://github.com/haruna-AIdev/antigravity-theme-craft)（MIT 协议）  
> 最快安装方式：把仓库链接发给 Antigravity，说一句“帮我安装这个主题插件”。

![Antigravity Theme Craft：自带 15 套动态主题，更支持发图或说话直接生成新主题](./screenshots/hero-zh.png)

Google Antigravity 推出官方原生 `/theme` 功能后，终于可以放心给客户端换皮肤和动态壁纸，不用再改客户端文件，也不用担心一更新就失效。

不过实际用下来，很多人会卡在两个地方：
- 网上现成的好看主题还不多，自己去写配置和调配色又太麻烦；
- 直接让 AI 现画一个主题，它往往会用代码画出一堆廉价的简笔画图形，或者把花哨的图直接铺在文字后面，聊两句、出一张表格就完全看不清字。

所以我做了 **Antigravity Theme Craft** 并开源出来。它只干两件事：**第一，装完直接送 15 套现成动态主题，点一下就能换；第二，也是我觉得更有用的——你在聊天框里直接发一张自己的照片、插画、宠物图或者 GIF，随口说一句话，它就能自动帮你生成并装好一套专属新主题。**

---

## 一、先看看开箱自带的 15 套动态主题

装好插件，不需要任何额外配置，7 套浅色 + 8 套深色共 15 套主题会直接出现在 Antigravity 的主题列表里。

深色系里有京都像素雨夜、80 年代复古海滨公路、北欧雪夜柴火壁炉、经典绿屏示波器、冰岛极光、瑞士等高线、暗房暖光散景，以及 NASA 韦伯望远镜的深空星云：

![深色动态主题实机演示](./screenshots/demo-presets-dark.gif)

浅色系里有博朗/TE 风格的银灰硬件面板、缓慢流动的液态丝绸、包豪斯日出圆点、暖白墙午后日光，还有葛饰北斋《神奈川冲浪里》、莫奈《睡莲》、南宋马远《山径春行图》三幅经典公版名画，都配了很克制的细微动效：

![浅色动态主题实机演示](./screenshots/demo-presets-light.gif)

全部 15 套首页一览：

![15 套内置主题一览](./screenshots/demo-all-15.png)

---

## 二、最核心的玩法：发一张图或说句话，直接做一套属于你的新主题

很多人其实不想只用别人挑好的预设，而是想把**自己收藏的画、旅游拍的风景、自家猫狗，或者喜欢的二次元动图**变成 Antigravity 的背景。

以前做这件事要背命令、改 JSON、自己裁图、反复调透明度。装上 Antigravity Theme Craft 之后，**在普通对话框里不用提插件名字，也不用输入 `/theme`**，直接传图并像平时一样说话（打字或者语音输入都可以）：

### 案例 1：随手发一张喜欢的画或风景照

比如发一张梵高的《盛开的杏花》（这张不在内置 15 套里），跟它说一句：“把这张杏花做成浅色主题，加一点点花瓣飘动，字要看得清楚。”

插件会自动从画里提取和谐的天青色作为按钮和代码配色，把中间打字和看表格的区域柔化留白，同时保留画作完整的构图。它还会默认给你出**微动效版**和**静态版**两套，点开链接试一试，挑定喜欢的那一版后，另一版自动清掉：

![真实案例：发一张梵高杏花图自动生成全屏主题](./screenshots/demo-craft-photo-zh.png)

### 案例 2：随手发一张自家猫咪或萌宠照片

如果是宠物或者人物角色图，直接铺满背景会很挡字。发图说一句：“帮我把我家猫做成暖色主题，放角落里陪我写东西，别挡住打字。”

它会自动把猫咪温柔放在首页上方和对话页左下角，中间打字区干干净净，还顺手从猫咪的蓝眼睛里吸了点缀色配给按钮和链接：

![真实案例：发一张猫咪照片自动生成角落陪伴主题](./screenshots/demo-craft-pet-zh.png)

做完觉得太亮、太淡、或者想换个主色调，也不用重来，直接接着说一句“背景再调淡一点”就能原地改好。

---

## 三、常见问题与同类项目对比

### 1. 插件一直开着，会拖慢聊天或者占很多上下文吗？
几乎不会。15 套主题的图片和配置文件都只由软件界面加载，不进对话上下文；内置的做主题技能也只在平时占一行很短的目录说明，只有当你真的聊到换壁纸或做主题时才会被调用。

### 2. 和 GitHub 上其他 Antigravity 美化项目有什么区别？
社区已经有几款挺好用的项目，但大家解决的问题不太一样：
- **`chuanban-antigravity-theme-patch`**：主打界面全面汉化、换自定义字体和简洁纯色皮肤，适合最看重汉化和字体的人。
- **`antigravity-ascii-wallpapers`**：主打上百套会动的字符画壁纸，适合偏爱极客命令行风格的人。
- **Wallpaper Engine 联动类插件**：适合电脑上已经买了 Wallpaper Engine、想放视频壁纸的 Windows 用户。
- **`antigravity-theme-craft`（本项目）**：**纯用官方原生主题功能（软件升级不失效、Win/macOS/Linux 通用）**，既开箱给你 15 套不同风格的动态主题，又把“随手发图或说话自动做新主题”做进了日常对话里。

### 3. 和 Claude 桌面端、ChatGPT / Codex 桌面端比怎么样？
三款工具各有亮点：ChatGPT / Codex 桌面端支持换字体，还能在屏幕上养随状态互动的桌面宠物，但聊天窗口本身没有原生动态壁纸；Claude 桌面端在本地 Code 标签页有官方动态背景，不过和普通聊天页体验是分开的；Antigravity 的优势在于整个软件原生支持动态壁纸，还能把主题包和自动做主题的能力放进同一个插件（诚实说，Antigravity 官方主题目前也还不支持改软件字体，没有状态联动桌宠）。

---

## 四、30 秒上手安装

把下面这句话直接发给 Antigravity（或 Claude Code / Cursor / Codex），它会自动帮你装好：

```text
请帮我安装 GitHub 上这个主题插件，装完给我打开链接：https://github.com/haruna-AIdev/antigravity-theme-craft
```

或者在终端跑一行安装命令（需要 Node.js 18+；如果后面要用自己的本地图片生成新主题，还需要装一下 Python 的 `pillow`：`pip install pillow`）：

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

装好后在 Antigravity 插件页点击任意主题的 **Apply** 即可切换；随时想换回默认样式，去 **Settings → Appearance → Preset** 选回 `Default`。欢迎在 GitHub 提建议，也欢迎晒出你用自己的图片做出来的主题。
