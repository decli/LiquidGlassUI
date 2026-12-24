# Liquid Glass UI

一套照 Apple **Liquid Glass（液态玻璃）** 做的网页界面：一个 CSS、一个 ES5 小脚本，不用构建、不依赖任何库、不走 CDN，页面里两行或 `npm i` 一行就能用上；
同时也是一个可以直接装进 Claude 的 **skill**——对 Claude 说「把这个后台改成液态玻璃风格」，它就照这套定稿来做。

![浅色](design/light.png)

| 深色 | 三档：完整 / 精简 / 关闭 |
|---|---|
| ![深色](design/dark.png) | ![三档](design/modes.png) |

| 玻璃导航条：按住「概览」往右拖，浮起的透镜把字和图标放大、弯折 | 折射：一小块玻璃整块是一个透镜（`data-lg-refract="lens"`）；大块面板边上弯、正中原样 |
|---|---|
| ![玻璃导航条](design/tabbar-dark@2x.png) | ![折射](design/refraction@2x.png) |

| 品牌色：给一个颜色（这里是紫），主按钮、选中项、进度条一起换；导出跑到一半，状态点在转、字在扫光 | 深色 + 亮黄：白字压不住，主按钮上自动换成深色字；「还在进行」只在跑着时动 |
|---|---|
| ![品牌色](design/accent@2x.png) | ![亮黄](design/accent-dark@2x.png) |

## 有什么

- **三层渐进液态玻璃架构（1.5.0）**：参考 [kube.io 物理折射模型](https://kube.io/blog/liquid-glass-css-svg/)、[shuding/liquid-glass](https://github.com/shuding/liquid-glass) 与 [liquidglassdesign.com 三层渐进架构](https://liquidglassdesign.com/blog/liquid-glass-web-performance-fallbacks) 全面重构视觉与渲染管线：
  1. **底层（全站通用）**：无外框（去掉发灰的外轮廓线）纯 CSS **双极斜对角内菲涅尔光**（`conic-gradient(from 315deg, ...)` + `inset` 体积内反光）+ 轻量 `blur(8–14px)` + `saturate(195%)` + 轻量指针内光晕；样式表绝不对 `backdrop-filter: url(...)` 做 `@supports` 判断，彻底规避 Safari / Firefox 假阳性变白坑，非 Chromium 浏览器无缝呈现清透内反光玻璃。
  2. **增强层（仅桌面/Android Chromium）**：按**超椭圆凸面公式** $y = \sqrt[4]{1 - (1 - x)^4}$ + **斯涅尔定律**（$n = 1.5$，`ALPHA = 2.6`，零底座厚度、处处严格不折叠）生成一次凸面置换贴图并按几何缓存，仅用 **2 个 SVG 原语**（`<feImage>` + `<feDisplacementMap>`，相比 1.4.0 的 27 原语减少 **92.6%**）经 `backdrop-filter: url(#lg-lens-N) blur(…) saturate(195%)` 为弹出层、命令面板、粘底工具条与 `data-lg-refract` 浮层提供零快照开销的真边缘物理折射；去掉了 6 通 RGB 色散伪影与悬停透镜嵌套 `backdrop-filter`。
  3. **无障碍兜底**：系统开启 `prefers-reduced-transparency: reduce` 或 `prefers-contrast: more` 时自动切高对比实底（`--lg-solid-hc`）、关闭全部滤镜与折射。
- **全量交互脚本 & 轻量折射脚本二选一**：`liquid-glass.js` 提供完整交互套件（折射、弹簧悬停透镜、液态滑块、分段开关浮起/拖动、玻璃提示、品牌色、三档与 HDR）；只需要纯三层渐进玻璃 + 物理折射 + 指针内光晕时，可直接引入更轻量的 `liquid-glass-lens.js`（零构建 ES5，体积仅为全量脚本的 1/17）。
- **按住浮起的分段开关与玻璃导航条**：像 iOS 26 的标签栏，按住任一项，滑块浮起成一块盖在字上面、用超椭圆斯涅尔透镜折射的清玻璃，飞到手指下面；能拖，拖过两端像橡皮筋，甩一下整条形变再回弹；点别的项时浮着滑过去。另有浮在内容上面的玻璃导航条（`.lg-seg--glass`，图标 + 字）。
- **流动的悬停透镜与液态滑块**：悬停透镜采用纯 CSS 双极内菲涅尔清透玻璃（零嵌套 `backdrop-filter` / SVG 滤镜开销），按弹簧物理流到项底下，经过的项微微放大、跟手，按下像果冻；选中项底下的液态滑块前沿先到、后沿后到，中途被拉长、落定回弹。
- **统一的按钮反馈**：悬停浮起 1px + 投影加深 + 跟着指针走的指尖光；按下缩一点、投影收回（落回页面上）；打开着菜单的胶囊 / 按钮一直亮着、小箭头朝上。
- **一个颜色换整套品牌色**：`LiquidGlass.setAccent('#7c3aed')`、配置里写 `accent`，或 `node liquid-glass-ui/scripts/accent.mjs '#7c3aed'` 生成一段 CSS。
  在 OKLCH 里保留色相、照默认那套蓝推出浅深两套主色（默认的蓝推出来就是样式表里那一套）；字在卡片上 ≥ 4.5:1，亮黄这类按钮上自动换深色字。
- **进度与「还在进行」**：进度条（还在走时一道光扫过、不知道要多久时一段来回走）、三个点、扫光字、在转的状态点。动只说「还没完」，完了停下、用颜色说结果；
  系统要求减少动态效果时停下、但照样看得出来。
- **iPadOS「设置」式的分组侧栏**：每组菜单项垫一块圆角底板，一眼看出一项属于哪一组；可折叠成图标轨。
- **三档开关与自动降级**：完整 / 精简 / 关闭，三档肉眼分得出来；远程桌面、虚拟机（软件渲染）、掉帧时自动先不折射；
  跟随系统的「减少动态效果」「减少透明度」「增强对比度」。一片区域写 `data-lg-solid` 就单独换成实色（不透、不折射，边上的光和投影照旧）。
- **HDR 高光**：HDR 屏上玻璃上沿一道比页面白更亮的光（16 位 PNG + cICP）。
- **浅色 / 深色 / 跟随系统**，玻璃提示、浮动提示、命令面板、弹出菜单、表格、表单一整套组件；`color-scheme` 跟着主题，滚动条、下拉列表、
  自动填充过的输入框在深色里也是深的；输入框、分段开关的槽是真的「压进去」的（上唇阴影、下唇亮线）。
- **完整的方法**：设计规范、技术原理、50 个踩坑、每轮评审的设计决策、静态检查与截图校验脚本。
  第二版（1.1.0）对照 [ZeppBridge](https://github.com/lingcang728/ZeppBridge/tree/v3) 改了折射与按住浮起（第八轮）；
  1.4.0 对照 [Solid Glass](https://github.com/deeplethe/solid-glass) 补了材质细节与品牌色（第十七轮）；
  1.5.0 融合 kube.io、shuding/liquid-glass 与 liquidglassdesign.com 重构为无外框双极菲涅尔 + 超椭圆斯涅尔单通 2 原语三层渐进架构（第十八轮）。

## 在网页项目里用

脚本引进来就自己跑，不用初始化。多种引法选一种（详见[接入指南 §1](liquid-glass-ui/references/integration.md)）：

**页面里两行（完整交互套件）**——把 `liquid-glass-ui/assets/` 下的 `liquid-glass.css`、`liquid-glass.js` 拷进项目：

```html
<head>
  <link rel="stylesheet" href="/static/liquid-glass.css">
  <script src="/static/liquid-glass.js"></script>
</head>
<body class="lg-page">
  <aside class="lg-glass lg-sidebar">…</aside>
  <button class="lg-btn lg-btn--primary">保存</button>
  <div class="lg-seg"><button aria-pressed="true">今天</button><button aria-pressed="false">本周</button></div>
</body>
```

**极简三层模式（只要无外框玻璃 + Chromium 边缘物理折射 + 指针内光晕，不要弹簧透镜/滑块）**：

```html
<link rel="stylesheet" href="/static/liquid-glass.css">
<script src="/static/liquid-glass-lens.js" defer></script>
```

**npm / 打包工具**（Vite、webpack、Next.js、Nuxt……；服务端渲染时 import 也不会报错）：

```bash
npm i github:decli/LiquidGlassUI#v1.5.0
```

```js
import 'liquid-glass-ui/liquid-glass.css';
import LiquidGlass from 'liquid-glass-ui';          // 完整交互套件
// 或只要轻量折射增强层：import 'liquid-glass-ui/lens';
LiquidGlass.init({ storageKey: 'myapp.glass' });    // 可选：改配置
```

**浏览器原生 ES 模块**：`import LiquidGlass from '/static/liquid-glass.mjs'`（`liquid-glass.js` 放在同一目录）。

然后照 `liquid-glass-ui/assets/demo/index.html` 的结构给元素套上组件类。带 TypeScript 类型；`LiquidGlass` 的接口只有
`init / mode / tier / setMode / refresh / describe / notify / palette / setAccent / accent` 几个，全都可选。

换品牌色（浅深两套主色由一个颜色推出来，详见[接入指南 §8](liquid-glass-ui/references/integration.md)）：

```bash
node liquid-glass-ui/scripts/accent.mjs '#0a7d5a' > brand.css   # 放在 liquid-glass.css 后面引入；或者页面里 LiquidGlass.setAccent('#0a7d5a')
```

看演示：

```bash
python3 -m http.server -d liquid-glass-ui/assets 8000
# 打开 http://localhost:8000/demo/
```

`git pull` 之后看新效果要**强制刷新**（Mac `⌘ Shift R`，Windows `Ctrl Shift R`）：这个简易服务器不发缓存头，
浏览器会在一段时间里接着用旧的 `liquid-glass.js` / `.css`，普通刷新看到的还是上一版。

## 作为 Claude skill 用

**下载安装包**：[Releases 页面](https://github.com/decli/LiquidGlassUI/releases/latest) 里的 `liquid-glass-ui.skill`
（直链：<https://github.com/decli/LiquidGlassUI/releases/latest/download/liquid-glass-ui.skill>）。它是一个 zip，里面就是 `liquid-glass-ui/` 文件夹。

- **Claude Code**：`unzip liquid-glass-ui.skill -d ~/.claude/skills/`（只给某一个项目用，就解到 `项目/.claude/skills/`）
- **claude.ai / Claude 桌面版**：在技能设置里上传这个 `.skill` 文件

也可以直接从仓库拷：

```bash
git clone https://github.com/decli/LiquidGlassUI.git
cp -r LiquidGlassUI/liquid-glass-ui ~/.claude/skills/              # 所有项目都能用
# 或者只给某一个项目：
cp -r LiquidGlassUI/liquid-glass-ui 你的项目/.claude/skills/
```

之后在 Claude 里说「把这个管理页改成液态玻璃风格」「做一个苹果风的侧栏」「加个毛玻璃效果」之类的话，它会自动用上这个 skill。

## 目录

```
liquid-glass-ui/                 ← skill 本体（整个文件夹拷走即可）
├── SKILL.md                     skill 入口：什么时候用、工作流程、不能破的规则
├── assets/
│   ├── liquid-glass.css         三层渐进样式：无外框双极菲涅尔玻璃 + 全部组件 + 分档与高对比无障碍兜底
│   ├── liquid-glass.js          全量交互层（ES5，通用模块）：超椭圆斯涅尔折射、透镜、液态滑块、分段开关浮起与拖动、指尖光、玻璃提示、HDR、三档
│   ├── liquid-glass-lens.js     轻量增强层（ES5，零依赖）：仅 Chromium 超椭圆斯涅尔物理折射 + 指针内光晕 + 无障碍实时切换
│   ├── liquid-glass.mjs         ES 模块入口（import LiquidGlass from …）
│   ├── liquid-glass.d.ts        TypeScript 类型
│   └── demo/index.html          完整演示页
├── references/
│   ├── design-spec.md           设计规范（定稿）
│   ├── integration.md           接入指南
│   ├── principles.md            技术原理
│   ├── pitfalls.md              踩坑清单
│   └── design-decisions.md      设计决策记录
└── scripts/
    ├── check.mjs                静态检查（只要 Node）
    ├── shoot.mjs                真浏览器截图 + 三档 / 折射 / 分段开关 / 无障碍校验（要 Playwright）
    ├── accent.mjs               一个颜色 → 浅深两套主色令牌的 CSS（换品牌色）
    ├── displacement_map.py      超椭圆斯涅尔置换贴图 / 2 原语静态 SVG 滤镜生成器
    └── hdr_png.py               HDR 高光贴片生成器
design/                          定稿截图（由 scripts/shoot.mjs 拍的）
package.json                     npm i github:decli/LiquidGlassUI 装的就是它（包里只有 assets 下那五个文件）
tools/package_skill.py           把 liquid-glass-ui/ 打成 .skill（与官方 skill-creator 同格式，可复现）
.github/workflows/skill.yml      检查 → 打包 →（推版本标签时）发布到 Releases
```

## 浏览器

| 浏览器 | 层级与效果 |
|---|---|
| 桌面 / Android Chrome、Edge 90+（及其内核） | **Tier 2 / 3**：无外框双极内菲涅尔清透玻璃 + 超椭圆斯涅尔单通 2 原语边缘物理折射 + 流动动效；HDR 屏上有 HDR 高光 |
| Safari、Firefox、iOS 浏览器（WebKit） | **Tier 1**：无外框纯 CSS 双极内菲涅尔光 + 轻量 `blur` + `saturate(195%)` + 指针内光晕 + 流动动效，不触发 `@supports(url())` 假阳性变白 |
| 系统开启「减少透明度」/「增强对比度」 | **Tier 3（无障碍兜底）**：高对比实底（`--lg-solid-hc`）+ 清晰边框，关闭全部滤镜与折射 |
| 不支持 `backdrop-filter` 的老浏览器 / IE11 | 实色兜底；IE11 脚本不执行，页面功能完好 |

## 改完怎么验

```bash
node liquid-glass-ui/scripts/check.mjs         # ES5、不改 class、令牌一致、无 @supports(url) 坑、三处超椭圆斯涅尔常数一致、版本号一致、SSR 安全、品牌色推导
node liquid-glass-ui/scripts/shoot.mjs         # 拍演示页整套截图，并验：三档分得开、全元素悬停反馈、玻璃材质一致、
                                               # 超椭圆斯涅尔折射（正中逐像素不动而外圈在弯）、分段开关与玻璃导航条拖动/甩/橡皮筋、
                                               # 真滚动条 + 2 倍屏不闪、全量与轻量 lens 脚本引入、无障碍高对比实底兜底（需要 Playwright）
python3 liquid-glass-ui/scripts/displacement_map.py --selftest   # 超椭圆斯涅尔曲线处处严格单调不折叠、对称性与平中心检验
python3 liquid-glass-ui/scripts/hdr_png.py --verify liquid-glass-ui/assets/liquid-glass.js
```

更多截图与说明见 [design/](design/README.md)。

每次推到 `main` 或提 PR，GitHub Actions 都会跑一遍上面这些检查（包括真浏览器的三档校验）并打出 `.skill`，留在那次运行的产物里。

## 发布新版本

1. 把 `liquid-glass-ui/assets/liquid-glass.js`、`liquid-glass-lens.js`、`liquid-glass.css` 文件头、脚本里的 `version: '…'` 与 `package.json` 改成新版本（比如 `1.5.0`）。
2. 提交、推到 `main`。
3. 工作流检查通过后，发现 `v1.5.0` 还没有发布过，就自动建好标签和 Release，挂上 `liquid-glass-ui.skill` 与校验和。
   已经发布过的版本不会被覆盖；检查没过就不发布。

也可以推一个 `vX.Y.Z` 标签，或在 Actions 页面手动运行「打包 .skill」并填上标签来发布。
标签和脚本里的版本号对不上时打包会失败，不会发出一个版本号错的包。

本地打包：`python3 tools/package_skill.py liquid-glass-ui dist`。

## 许可

[MIT](LICENSE)。可以自由使用、修改、再分发（包括商用），保留版权声明即可。skill 文件夹里也放了一份 `LICENSE.txt`，单独拷走时许可跟着走。

---

## English

**Liquid Glass UI** is a dependency-free web kit (one CSS file + an ES5 interaction engine, plus a lightweight `liquid-glass-lens.js` option) built on a **3-tier progressive architecture** inspired by [kube.io](https://kube.io/blog/liquid-glass-css-svg/), [shuding/liquid-glass](https://github.com/shuding/liquid-glass), and [liquidglassdesign.com](https://liquidglassdesign.com/blog/liquid-glass-web-performance-fallbacks):
1. **Tier 1 (All modern browsers)**: Borderless pure CSS bipolar diagonal inner Fresnel lighting (`conic-gradient(from 315deg)` + inset specular volume glow) + lightweight `blur(8–14px)` + `saturate(195%)` + passive pointer inner glow — never uses `@supports (backdrop-filter: url(...))`, so Safari and Firefox degrade seamlessly without whiteout.
2. **Tier 2 (Desktop/Android Chromium)**: Generates a cached convex displacement map once per geometry from the Convex Squircle formula $y = \sqrt[4]{1 - (1 - x)^4}$ and Snell's Law ($n = 1.5$, zero-pedestal strictly non-folding), applied through a **2-primitive** SVG filter (`<feImage>` + `<feDisplacementMap>`, 92.6% fewer primitives than v1.4's 27-primitive RGB chain and zero chromatic artifacts or Skia Graphite seams).
3. **Tier 3 (Accessibility fallback)**: `prefers-reduced-transparency: reduce` and `prefers-contrast: more` switch cleanly to high-contrast solid surfaces with all filters disabled.

It also includes spring-driven hover lenses (pure CSS, zero nested backdrop-filter), liquid selection sliders, tab-bar-style draggable segmented controls with lifted refracting lenses, OKLCH one-color brand accent palettes, busy/progress indicators, HDR highlights, and a Full / Lite / Off switch. Copy `liquid-glass-ui/` into `~/.claude/skills/` to use it as a Claude skill. MIT licensed.
