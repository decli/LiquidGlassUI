---
name: liquid-glass-ui
license: MIT
description: >-
  把网页界面做成 Apple Liquid Glass（液态玻璃）风格的完整套件与方法：可直接拷用、零依赖的 CSS + ES5 脚本
  （背景模糊 + 照 iOS 26 的边缘折射——边上放大、带一点色散，正中原样、会流动的透镜悬停、液态滑块、
  分段开关按住浮起成一块会折射的透镜并能拖 / 橡皮筋 / 甩、指尖光、玻璃提示、HDR 高光、完整/精简/关闭三档与自动降级、
  一个颜色推出整套品牌色、进度条与加载状态），
  外加定稿的设计规范、技术原理、踩坑清单、多轮评审的设计决策，以及静态检查与真浏览器截图校验脚本。
  只要用户提到 Liquid Glass、液态玻璃、毛玻璃、玻璃拟态、glassmorphism、frosted glass、backdrop-filter、
  iOS 26 / macOS 26 风格、苹果风侧栏，或者想给后台、控制台、管理工具、仪表盘、登录页「换一套更有质感 / 更像苹果的外观」，
  就用这个 skill——即使用户没有明说「液态玻璃」。Use it for any request to build or restyle a web UI with
  Apple-style Liquid Glass, glassmorphism, refraction, frosted panels, fluid hover effects or an iPadOS-style grouped sidebar.
---

# Liquid Glass UI

一套照 Apple Liquid Glass 做的三层渐进网页材质与组件：
- **底层（全浏览器）**：无外框纯 CSS 双极斜对角内菲涅尔光 + 轻量 `blur(8–14px)` + `saturate(195%)` + 指针内光晕；绝不对 `backdrop-filter: url()` 做 `@supports`，Safari / Firefox 无缝降级为清透内反光玻璃。
- **增强层（仅桌面/Android Chromium）**：按超椭圆凸面 $y = \sqrt[4]{1-(1-x)^4}$ + 斯涅尔定律（$n = 1.5$）生成一次凸面置换贴图，以单通 2 原语滤镜（`<feImage>` + `<feDisplacementMap>`）为压在内容上的浮层做真边缘物理折射，零彩边伪影、零快照开销。
- **无障碍兜底**：`prefers-reduced-transparency: reduce` 与 `prefers-contrast: more` 自动切高对比实底并关闭滤镜。

控制层（侧栏、页头胶囊、弹出层、工具条、提示）是清透液态玻璃，内容层（卡片、表格）是不透光的「实心厚玻璃」；悬停是纯 CSS 双极菲涅尔流动透镜（零嵌套 `backdrop-filter` 开销），选中是液态滑块，分段开关与玻璃导航条（`.lg-seg--glass`）支持按住浮起成超椭圆斯涅尔透镜拖动。不需要构建、不依赖任何库、不走 CDN。

这里的每个数值和做法都经过了多轮真机评审——先用现成的，别从零重写。

## 套件里有什么

| 路径 | 是什么 | 什么时候用 |
|---|---|---|
| `assets/liquid-glass.css` | 三层渐进样式：令牌（浅 / 深 / 跟随系统）+ 无外框双极菲涅尔玻璃材质 + 全部组件 + 分档与高对比无障碍兜底 | 拷进项目 |
| `assets/liquid-glass.js` | 全量 ES5 交互层（通用模块，SSR 安全）：分档、超椭圆斯涅尔 2 原语折射、悬停透镜、液态滑块、分段开关浮起与拖动、指尖光、玻璃提示、HDR | 拷进项目（全功能） |
| `assets/liquid-glass-lens.js` | 轻量 ES5 增强层（SSR 安全，体积仅全量脚本 1/17）：仅 Chromium 超椭圆斯涅尔物理折射 + 指针内光晕 + 无障碍实时切换 | 只要三层渐进玻璃 + 折射、不要弹簧动效时 |
| `assets/liquid-glass.mjs`、`assets/liquid-glass.d.ts` | ES 模块入口、TypeScript 类型 | 项目用 ES 模块 / TypeScript 时一起拷 |
| `assets/demo/index.html` | 完整的演示页（侧栏、页头、表单、分段、表格、弹出菜单、命令面板、登录页、折射演示） | **写标记前先打开看、照抄结构** |
| `scripts/check.mjs` | 静态检查：ES5、不改 class、令牌一致、无 `@supports(url)` 坑、三处折射常数一致、品牌色推导（只要 Node） | 改过 CSS / JS 之后 |
| `scripts/shoot.mjs` | 真浏览器截图 + 三档 / 折射 / 分段开关 / 无障碍 / 轻量脚本校验（要 Playwright） | 交付前；给用户看效果 |
| `scripts/accent.mjs` | 一个颜色 → 浅深两套主色令牌的 CSS（同 `LiquidGlass.setAccent`；`--report` 列对比度） | 用户要换品牌色时 |
| `scripts/displacement_map.py` | 离线生成超椭圆斯涅尔置换贴图 / 固定尺寸元素的 2 原语静态 SVG 滤镜；`--selftest`（处处不折叠、平中心、对称） | 调折射参数、做不带脚本的静态折射 |
| `scripts/hdr_png.py` | 生成 HDR 高光贴片（16 位 PNG + cICP） | 换高光形状、核对内嵌的那张 |
| `references/design-spec.md` | 定稿的设计规范：令牌、每个组件的尺寸、动效参数、三档定义 | 做任何视觉决定时 |
| `references/integration.md` | 接入指南：组件类、data 属性、配置、接口、框架、CSP、检查清单 | 接进项目时 |
| `references/principles.md` | 技术原理：三层架构、双极内菲涅尔玻璃、超椭圆斯涅尔 2 原语折射、HDR、弹簧、分档、背景根 | 改算法或解释原理时 |
| `references/pitfalls.md` | 50 个「不报错、只是静静地坏掉」的坑，按症状查 | 出现诡异现象时先查 |
| `references/design-decisions.md` | 每轮评审指出了什么、为什么这样改（含 1.5.0 第十八轮重构记录） | 用户想改风格、或你想「改回」某个做法之前 |

## 工作流程

### 1. 先看懂现有页面，定三件事

- **哪些是控制层、哪些是内容层。** 浮在内容上面、里面是按钮和少量文字的（导航、页头、工具条、弹出层、提示）做成玻璃；
  卡片、表格、表单分组做成实心厚玻璃（`.lg-card`）。玻璃叠玻璃会糊，字读不清。
- **页面底用纯色**，不要为了「让玻璃显出来」铺点阵、字纹、大图——评审里被嫌丑过两次。折射只给背后真有内容的 L1 浮层（弹出层、命令面板、底部保存条、压在图片/滚动内容上的元素）。
- **运行环境**：离线内网？老浏览器？远程桌面？只要纯三层玻璃 + 物理折射还是全量弹簧动效？套件已经处理（全本地文件、ES5、三层渐进 + 三档 + 自动降级），但要在交付说明里写清楚用户能怎么切。

### 2. 接入

1. 引入，按项目的形态选一种（`references/integration.md` §1）：
   - **普通页面 / 服务端模板（全量交互）**：把 `assets/liquid-glass.css`、`assets/liquid-glass.js` 拷进项目静态目录（保留文件头注释），
     `<head>` 里一个 `<link>`、一个 `<script>`——脚本放 `<head>` 时自己会在页面画出来之前写好档位，不用再加内联脚本。
   - **极简三层模式（只要玻璃 + 物理折射 + 指针光）**：引入 `assets/liquid-glass.css` + `assets/liquid-glass-lens.js`。
   - **有打包工具的前端工程**（Vite、webpack、Next.js、Nuxt）：`npm i github:decli/LiquidGlassUI#v1.5.0`（用户能访问这个仓库时），
     入口里 `import 'liquid-glass-ui/liquid-glass.css'` + `import LiquidGlass from 'liquid-glass-ui'`（或轻量版 `import 'liquid-glass-ui/lens'`）；访问不了就把 assets 下文件拷进项目，
     照样 import 相对路径。要改配置在 import 之后调 `LiquidGlass.init({ … })`。服务端渲染时 import 不会报错，不用 `typeof window` 判断。
2. 不要在组件里初始化、也不要在路由切换后调什么：脚本用 `MutationObserver` 自己发现变化。`init()` 整页一份，只在启动时调。
3. 按 `assets/demo/index.html` 的结构给页面元素套组件类。凡是玻璃都带 `.lg-glass`，再加具体组件类
   （`.lg-sidebar`、`.lg-chip`、`.lg-menu`、`.lg-panel`、`.lg-toolbar`、`.lg-dialog`……）。完整列表见 integration.md §2。
4. 自己的结构用 data 属性接：`data-lg-lens`（透镜）、`data-lg-slider`（液态滑块）、`data-lg-refract`（折射）、
   `data-lg-hdr`、`data-lg-tip`、`data-lg-glow`、`data-lg-mode-set`（三档开关）、`data-lg-solid`（局部换实色）。见 integration.md §3。
5. 选中、收起这些状态由页面用 `aria-selected` / `aria-pressed` / `aria-checked` / `aria-current` / `hidden` 表达
   （打开菜单的胶囊 / 按钮写 `aria-haspopup` + `aria-expanded`，开着时它会一直亮着）；
   脚本只看不改，透镜和滑块自己跟过去，不需要通知它。页面原来用自己的类标选中（`.on`、`.active`）时，
   在切换处顺手补上 `aria-*`（推荐），或者在 `LiquidGlassConfig.on` 里写上那个类。
   侧栏用 `<a>` 链接、表格没有 `<thead>`、一行筛选条件、窄屏这些情况见 integration.md §2 与 §7。
6. 放一个三档开关（完整 / 精简 / 关闭），通常在侧栏底部或设置页。
7. 品牌色不是蓝色时，**不要手改令牌**：`node scripts/accent.mjs '#品牌色' > brand.css` 生成一段 CSS 放在 `liquid-glass.css` 后面
   （或者配置里写 `accent: '#品牌色'` / 运行时 `LiquidGlass.setAccent()`）。浅深两套主色由它推出来，字和按钮上的字都压得住（principles.md §11）。
8. 有「正在处理」的地方用 `.lg-progress`（`aria-busy`、`aria-valuenow`）、`.lg-dots`、`.lg-shimmer`、`.lg-dot--busy`——
   只在真的在进行时挂上，完了撤掉、换成结果的颜色；不要在页面上常驻一个转圈的东西（会折射的玻璃底下每帧都要重算）。

### 3. 验证（交付前都要跑）

```bash
node scripts/check.mjs [你的.css 你的.js 你的页面.html]   # 不给参数就查套件自己
node scripts/shoot.mjs --url http://localhost:8080/ [--key 你的档位存储键] [--hover '悬停哪一项']
# 浅 / 深 × 三档 6 张全屏 + 三档校验；不给 --url 就拍演示页的整套截图，
# 并逐个悬停演示页里每一个能点的元素、核对玻璃材质一致性、超椭圆斯涅尔折射、分段开关与玻璃导航条、
# 真滚动条 2 倍屏、全量与轻量 lens 脚本引入、无障碍高对比实底兜底
```

然后按 integration.md §11 的清单真机过一遍（设备像素比 1 和 2、快速划过菜单、跨很远换选中、打开弹出层、系统无障碍设置）。
**三档必须肉眼分得出来**；截图前把档位设成 `full`（无头浏览器是软件渲染，自动档会先不折射——不是坏了）。
把截图给用户看，而不是只说「做好了」。

## 不能破的规则（以及为什么）

1. **滤镜不挂在带外投影的元素上。** 玻璃 = 无外框宿主（位置、圆角、外投影，背景透明）+ `::before`（清透底色 + 双极内菲涅尔体积柔光 + `backdrop-filter`）+ `::after`（1.25px 双极斜对角菲涅尔高光环）。
   Chromium 按「含外投影的溢出范围」算滤镜坐标，外投影留在宿主、内菲涅尔与滤镜放在 `::before` 互不干扰。
2. **玻璃的祖先不加 `opacity` / `filter` / `mask` / `clip-path`，弹出动画只动 `transform`、不淡入。**
   否则那个祖先成了「背景根」，玻璃采不到页面，淡入那几百毫秒会跳亮。遮罩只调暗、不模糊。
3. **玻璃宿主 `background: transparent`。** `<button>` 的默认浅灰底会垫在玻璃下面，同一种玻璃一深一浅。
4. **玻璃脚本只写 `data-*`、内联样式和自己插入的元素，不增删页面元素的 class；只用 ES5。**
   页面脚本常按 `className` 全等判断；老浏览器上一处 ES6 语法就是整个文件不执行。`check.mjs` 两条都拦。
5. **绝对不写 `@supports (backdrop-filter: url(...))`，也不信 `CSS.supports` 对 `backdrop-filter: url()` 的回答**，按浏览器品牌排除 iOS 后判断桌面/Android Chromium；Safari / Firefox 走纯 CSS 双极内菲涅尔清透玻璃，零假阳性变白坑。
6. **三档按看得见、摸得着的东西分**（精简 = 实色 + 动画直接到位；关闭 = 连透镜、滑块、高光环一起撤），点了当场弹一句提示；
   开关的显示条件用 `data-lg-js`，别用会被「关闭」撤掉的 `data-lg-lens`。
7. **宽的项放大 ≤ 1.5%，表格行 0。** 放大以中心为原点，宽项放大一点左边的字就跳。
8. **一个功能一个入口；说明（灰）与报错（红）分开；同一类控件同一套悬停动作**（浮起 1px + 投影加深 + 指尖光，白按钮的光带主色）。
9. **`:active` 写在 `:hover` 后面；`data-theme` 写在 `<html>` 上。**
10. **降级不能坏功能**：没有脚本、IE11、减少动态效果、减少透明度（`prefers-reduced-transparency`）、增强对比度（`prefers-contrast`），每种都要能用。
11. **会折射的元素只平移、不缩放；滤镜链只保留 2 原语（`<feImage>` + `<feDisplacementMap>`），位移曲线处处严格单调不折叠，不给悬停透镜叠嵌套 `backdrop-filter` 或多通 RGB 色散。** 改折射参数后跑 `displacement_map.py --selftest`、`check.mjs` 与 `shoot.mjs`。

违反其中一条时，先读 `references/pitfalls.md` 里对应的那一条再动手。

## 常见需求怎么做

- **「给我的后台 / 管理页换成液态玻璃」**：按上面的工作流程；侧栏用分组底板（design-spec.md §4.2），这是评审后定稿的样子。
- **「只要轻量的液态玻璃 + 物理折射，不要弹簧透镜/滑块」**：直接引 `liquid-glass.css` + `liquid-glass-lens.js`（或 `import 'liquid-glass-ui/lens'`）。
- **「只要毛玻璃，不要那么多动效」**：照常接入，把缺省档设成精简（`<head>` 脚本里没存值时写 `lite`），或者只用 CSS、不加载脚本。
- **「背景是图片 / 视频，想看到折射」**：给侧栏、页头胶囊加 `data-lg-refract`（背后有内容时折射才有意义）；注意 pitfalls.md #16 的性能。
- **「在 React / Vue / Next.js 里用」**：入口里 import 样式和脚本各一次即可（服务端渲染安全），状态用 `aria-*` 表达；见 integration.md §1 B 与 §9。
- **「封装成库给别的项目用」**：已经是了——仓库根的 `package.json` 让 `npm i github:decli/LiquidGlassUI` 直接可用，
  包里包含 `liquid-glass.css / .js / -lens.js / .mjs / .d.ts` 五个文件；不要再包一层类或组件，接口就是全局的 `LiquidGlass`（integration.md §6）。
- **「换成别的品牌色」**：`node scripts/accent.mjs '#品牌色' --report`，把输出的 CSS 放在 `liquid-glass.css` 后面引入，把对比度那两行告诉用户
  （亮黄、亮绿这类按钮上会换成深色字、字的颜色会压暗——这是对比度要求，不是 bug）。要让最终用户自己挑颜色：`LiquidGlass.setAccent(颜色)`。
- **「暗色为主」**：`<html data-theme="dark">`；`color-scheme` 已经跟着主题，滚动条、下拉列表不用另管。
- **「加载中 / 进度条 / 任务在跑」**：`.lg-progress` 等（design-spec.md §5.6）。动只说「还没完」，完了停下、用绿 / 红说结果。
- **「这块玻璃背后是图，但里面字很多，读着累」**：给那块（或它的容器）写 `data-lg-solid`——不透、不折射，边上的光和投影照旧。
- **「要 iOS 26 那样的底部导航条」**：`<nav class="lg-glass lg-seg lg-seg--glass">`，项是 `<button aria-pressed>` 里一个图标 + 一个 `<span>`，
  粘在能滚的内容底部（integration.md §7.3）；无头截图里矮条看着没模糊是无头浏览器的问题（pitfalls.md #34），要在实机上看。
- **「要 iOS 26 标签栏那种按住浮起、能拖的选项」**：直接用 `.lg-seg`（或 `data-lg-slider` + `data-lg-kind="seg"`），已经带了；
  页面的点击处理要能处理 `element.click()`（拖完松手脚本替用户点一下落到的那一项），见 integration.md §7.3。
- **「要一块像透镜的玻璃」**（可拖的水滴、旋钮、放大镜这类一小块独立的玻璃）：`data-lg-refract="lens"`——整块连续地弯，
  不会像「外面一圈在弯、里面一块平」两个椭圆；面板、菜单这种大块的玻璃照旧用默认（pitfalls.md #43）。
- **「要一个静态的、不跑脚本的折射」**：`python3 scripts/displacement_map.py --w 宽 --h 高 --svg`（透镜加 `--lens`）生成一段滤镜贴进页面（仅 Chromium，元素尺寸必须固定）。
- **「Mac 上透镜里有一圈接缝」**：别往滤镜链里加按位移加权的门控、模糊层、乳白——Mac 上 Chrome 的 Skia Graphite 会把它画成硬边（pitfalls.md #45）；
  调参要在真实页面上做开关让用户现场切换，不要做对照格让用户看图回报。
- **「为什么是这个样子 / 能不能改回 X」**：先看 `references/design-decisions.md`，把当时的理由告诉用户，再一起决定。

## 交付时告诉用户

- 改了哪些文件、页面上多了哪些类和属性；
- 浏览器差异：Chrome / Edge 有折射，Safari / Firefox 只模糊，IE11 实色；HDR 屏上多一道高光；
- 三档开关在哪、各是什么样；远程桌面上建议用「精简」；
- 附上 `shoot.mjs` 拍的截图（浅 / 深 × 三档）。
