/**
 * Liquid Glass UI —— 类型声明。
 * 页面里只要给元素套上 liquid-glass.css 的组件类（或写 data-lg-* 属性），脚本自己跑；这里的接口都是可选的。
 */

/** 用户选的档：auto = 没选过（自动降级） */
export type LiquidGlassMode = 'auto' | 'full' | 'lite' | 'off';
/** 实际的材质档：l0 实色 / l1 模糊 / l2 模糊 + 折射 / l3 再加 HDR 高光 */
export type LiquidGlassTier = 'l0' | 'l1' | 'l2' | 'l3';

/** 透镜预设：鼠标经过时流到 items 底下的那颗清玻璃 */
export interface LensPreset {
  sel: string;
  items: string;
  /** 透镜比项大一圈（px） */
  pad?: number;
  /** 被盖住的项放大多少（0.025 = 2.5%） */
  mag?: number;
  /** 透镜圆角（px），不写照项自己的 */
  rad?: number;
  /** 表格一类整行：垫底的亮板，不放大、不折射 */
  under?: boolean;
}
/** 滑块预设：选中项底下的液态滑块；kind 为 seg 的还能按住拖 */
export interface SliderPreset {
  sel: string;
  items: string;
  kind: 'seg' | 'nav' | 'cursor';
}
/** 折射预设：超椭圆凸面 + 斯涅尔定律（n = 1.5）物理边缘折射 */
export interface RefractPreset {
  sel: string;
  /** 边宽（px） */
  bezel?: number;
  /** 最外缘位移（px），缺省 0.34 × bezel（lens 时 0.35 × bezel，处处严格不折叠） */
  depth?: number;
  /** @deprecated 1.5 改为单通 2 原语无色散物理折射，保留字段仅作配置兼容 */
  disp?: number;
  /** true：透镜——边宽到中线（配合 bezel = 短边 / 2），整块连续地弯；缺省是玻璃板（边上弯、正中平） */
  lens?: boolean;
  /** @deprecated 1.5 统一使用超椭圆凸面公式 y = (1 - (1 - x)^4)^(1/4)，保留字段仅作配置兼容 */
  power?: 2 | 3;
}
/** HDR 高光预设 */
export interface HdrPreset {
  sel: string;
  /** 'top' | 'bottom' | 'top bottom' */
  spots: string;
}

/** 配置：window.LiquidGlassConfig（加载前写）或 LiquidGlass.init()（加载后调）同一套 */
export interface LiquidGlassOptions {
  /** 档位存在 localStorage 的键，缺省 'lg.glass' */
  storageKey?: string;
  /** 提示文案的语言，缺省看 <html lang> */
  lang?: string;
  /** 逐条覆盖提示文案 */
  messages?: Record<string, string>;
  /** 换档时的提示：false 不弹；给函数则交给页面自己的提示组件 */
  notify?: boolean | ((text: string) => void);
  /** 页面自己用哪些选择器标「选中」（aria-* 与 .is-cursor / .is-active 之外的），如 '.on, .active' */
  on?: string;
  /** false：不认组件类，只认 data 属性 */
  presets?: boolean;
  lens?: LensPreset[];
  slider?: SliderPreset[];
  refract?: RefractPreset[];
  hdr?: HdrPreset[];
  /** 哪些 title 换成玻璃提示（整串替换） */
  tips?: string;
  /** 哪些元素写指尖光的 --mx / --my（整串替换） */
  glow?: string;
  /** 品牌色（'#7c3aed' / 'rgb(124, 58, 237)'）：浅深两套主色令牌由它推出来，同 setAccent()；null 回到样式表里的蓝 */
  accent?: string | null;
  /** 内容安全策略的 nonce：setAccent 插的 <style> 带上它 */
  nonce?: string;
}

/** 一套主题里的主色令牌：--lg-accent、--lg-accent-hover、--lg-on-accent、--lg-ring、--lg-accent-glass、--lg-pro-top、--lg-pro-bot、--lg-pro-glow（浅色还有 --lg-sec-glow） */
export type AccentTokens = Record<string, string>;
/** palette() 的结果 */
export interface AccentPalette {
  /** 规整过的输入色（#rrggbb） */
  color: string;
  light: AccentTokens;
  dark: AccentTokens;
  /** 能直接贴在 liquid-glass.css 后面的一段 CSS（浅色、显式深色、跟随系统的深色三块） */
  css: string;
}

export interface LiquidGlassApi {
  readonly version: string;
  /** true：真的在跑；false：服务端渲染、太老的浏览器拿到的替身（方法都在，什么都不做） */
  readonly supported: boolean;
  /** 换配置（只覆盖给了的项）；已经跑起来了就按新配置整套重来一遍。返回自己，可以链式调用 */
  init(options?: LiquidGlassOptions): LiquidGlassApi;
  mode(): LiquidGlassMode;
  tier(): LiquidGlassTier;
  /** 换档（'auto' 回到自动）；announce 为 true 时弹一句提示 */
  setMode(mode: LiquidGlassMode, announce?: boolean): void;
  /** 页面结构大改、又没有 DOM 变化时手动对一遍（平时 MutationObserver 会自己发现） */
  refresh(): void;
  /** 这一档的说明文字 */
  describe(): string;
  /** 弹一句玻璃浮动提示 */
  notify(text: string): void;
  /** 一个颜色 → 浅深两套主色令牌和一段 CSS；纯函数，服务端渲染时也能用。认不出的颜色返回 null */
  palette(color: string): AccentPalette | null;
  /** 换品牌色；null / '' 回到样式表里的那一套。认不出的颜色什么都不改，返回 null */
  setAccent(color: string | null): AccentPalette | null;
  /** 现在的品牌色（#rrggbb），没换过是 '' */
  accent(): string;
}

declare const LiquidGlass: LiquidGlassApi;
export default LiquidGlass;

declare global {
  interface Window {
    LiquidGlass: LiquidGlassApi;
    LiquidGlassConfig?: LiquidGlassOptions;
  }
  interface DocumentEventMap {
    'lg:modechange': CustomEvent<{ mode: LiquidGlassMode; tier: LiquidGlassTier }>;
    'lg:accentchange': CustomEvent<{ color: string | null }>;
  }
}
