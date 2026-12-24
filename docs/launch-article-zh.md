# Google Antigravity 怎么换动态壁纸、怎么避坑做自己的主题？我做了一个发图说话就能自动生成的开源插件

> 开源仓库：[github.com/haruna-AIdev/antigravity-theme-craft](https://github.com/haruna-AIdev/antigravity-theme-craft)（MIT 协议）  
> 一句话安装：把仓库网址发给 Antigravity，说一句“帮我安装这个主题插件”即可。

![Antigravity Theme Craft：像素与工业硬件组真实动态界面轮播](./screenshots/showcase-pixel-hardware.gif)

Google Antigravity 推出官方原生 `/theme` 功能之后，终于不用靠修改软件安装包来换皮肤了。但很多人兴冲冲地用 `/theme` 让 AI 帮自己做动态壁纸，很快就会踩进同一个坑：**反复改十几轮，做出来的还是 AI 味极重的简笔画，或者放了自己的图进去把文字和表格全挡住了。**

## 先看一组我自己的真实避坑对比（小八第一版 vs 最终版）

左边是我一开始没用任何避坑流程、直接用官方 `/theme` 磨出来的小八第一版（AI 自己手画的矢量简笔画，僵硬、塑料感重）；右边是总结出避坑规则后，用真原画和动图配合留白构图做出来的最终版：

![真实避坑对比：直接用官方 /theme 的小八第一版 vs 用 Antigravity Theme Craft 做出来的最终版](./screenshots/demo-hachiware-compare-zh.png)

实机动态效果（左下角小八边弹吉他边飘落叶，右下角探头陪伴，中间聊天和表格清清楚楚）：

![小八浅蓝动态主题实机演示](./screenshots/demo-hachiware-live.gif)

*(注：小八为作者个人本地演示案例，因版权原因未打包进公开主题包；开源仓库内置的 15 套主题全部采用原创代码或公版无版权素材。)*

因为踩透了这些坑，我干脆把整套避坑经验做成了一个开箱即用的官方原生插件 **Antigravity Theme Craft**：
1. **自带 15 套现成动态主题**：深色浅色都有，装完直接点 Apply 就能换；
2. **发图或说话直接做新主题**：在聊天框里直接发一张自己的照片、画作或动图 GIF，或者只用文字描述想要的颜色和风格，不用背 `/theme` 命令、不用提插件名字，自动避开手画简笔画和挡字的坑，直接为你生成并装好一套新主题。

---

## 一、开箱即用的 15 套现成动态主题

极光与流光光学组（液态丝绸、冰岛极光、瑞士等高线、包豪斯半调）：

![极光与流光光学主题轮播演示](./screenshots/showcase-shaders-optical.gif)

世界名画与深空星云组（北斋神奈川冲浪里、莫奈睡莲、宋画山水、韦伯深空星云）：

![世界名画与深空星云主题轮播演示](./screenshots/showcase-museum-nasa.gif)

全部 15 套首页一览：

![15 套内置主题一览](./screenshots/demo-all-15.png)

---

## 二、发一张画作或风景照，自动做全屏主题（还给动静两版挑一）

除了上面小八那样的角色角落陪伴，随手发一张喜欢的油画或风景照也能直接做。比如发一张梵高的《盛开的杏花》，说一句“做成浅色主题，加一点点花瓣飘动，字要看得清楚”，它会自动吸出和谐配色、柔化中间阅读区，并同时做好「微动效版」和「静态高清版」两套让你点一下对比，挑定一版后另一版自动清理：

![梵高杏花真实自制主题演示](./screenshots/demo-craft-photo-zh.png)

---

## 三、为什么强调「纯走官方原生」？和其他工具怎么选？

GitHub 上高星的 Antigravity 美化工具不少，但底层做法差别很大：
- **修改客户端文件 / 挂调试端口注入类项目**（比如 `chuanban-antigravity-theme-patch`、`antigravity-ascii-wallpapers`、以及各类 Wallpaper Engine 桥接插件）：强项分别是全面中文汉化换字体、上百套字符画背景或放视频壁纸，但缺点很现实：**Antigravity 每次自动更新都可能把补丁顶掉或导致失效**，有的还得一直挂后台脚本，或者明确处在软件服务条款的灰区。
- **同属官方原生接口的小型主题包**（如 `antigravity-themes`、`agy-voxel-biomes`）：同样不会随更新失效，但只提供固定几套预设，没有发图/说话自动做新主题的避坑能力。
- **Antigravity Theme Craft**：**100% 走 Google 官方正规主题接口（不改软件、不开调试端口、不挂后台、以后怎么更新都不失效）**，而且把 15 套现成动态主题与随手发图避坑做新主题的能力合在了一起。

至于和 **ChatGPT / Codex 桌面端**、**Claude 桌面端** 相比：ChatGPT/Codex 强在字体设置和随状态互动的桌面宠物（但聊天背景无原生动态壁纸）；Claude 桌面端目前把官方动态背景放在本地 Code 标签页里，和普通聊天页分开；Antigravity 的长板就是整个客户端原生支持动态壁纸且插件即技能（诚实边界：官方主题目前暂不支持改字体，也没有状态联动桌宠接口）。

---

## 四、30 秒安装体验

直接把这句话发给 Antigravity（或 Claude Code / Cursor / Codex）：

```text
请帮我安装 GitHub 上这个主题插件，装完给我打开链接：https://github.com/haruna-AIdev/antigravity-theme-craft
```

或者终端一行命令（需要 Node.js 18+；如需拿自己图片合成新主题，本机装好 Python 3 和 `pip install pillow`）：

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/haruna-AIdev/antigravity-theme-craft/main/scripts/install.cjs | node - --from-github
```

装完点开插件页的 **Themes → Apply** 即可换上，想回默认随时去 **Settings → Appearance → Preset** 选回 `Default`。
