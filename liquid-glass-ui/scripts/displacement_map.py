#!/usr/bin/env python3
"""Liquid Glass 凸面物理折射置换贴图生成器（纯 Python 标准库，无 numpy / PIL 依赖）。

算法与 liquid-glass.js / liquid-glass-lens.js 里的超椭圆凸面 + 斯涅尔定律逐行一致，用来：
  1. 离线查看置换贴图与调参（边宽 / 最大位移）；
  2. 给固定尺寸元素预先生成一段 2 原语静态 SVG 滤镜，无需运行时脚本；
  3. 物理与编码自检：python3 displacement_map.py --selftest

物理模型（超椭圆凸面 + 斯涅尔定律，n = 1.5）：
  高度函数：y(u) = (1 - (1 - u)^4)^(1/4)，u = s / b ∈ [0, 1]（s 为像素到圆角矩形边的 SDF 距离，b 为边宽）。
  导数斜率：y'(u) = ((1 - u) / y(u))^3，在 u = 1 处 C^3 连续平顺过渡到 0（平中心零接缝）。
  斯涅尔定律：θ1 = atan(ALPHA * y'(u))，θ2 = asin(sin(θ1) / IOR)，
            归一化径向位移 d(u) = ALPHA * y(u) * tan(θ1 - θ2) / max_d。
  安全幅度：面板 depth = PANEL_K * b（0.34），透镜 depth = LENS_K * b（0.35）；
            取样位置 s + depth * d(s / b) 处处严格单调递增（1 + D'(s) > 0），零折叠、零重影。
  通道编码：R / G = 向内取样位移（128 = 不动；feDisplacementMap 按 (R/255 - 0.5) * scale 取样，scale = 2 * depth）；
            B = 128、A = 255（透明区交由宿主 border-radius + overflow 裁切，零多余原语）。
  单通 2 原语链：<feImage> + <feDisplacementMap>（x="0%" y="0%" width="100%" height="100%" color-interpolation-filters="sRGB"），
            无多通色散、无门控、无高斯模糊原语——彻底免疫 Mac Skia Graphite 接缝且 GPU 开销极低。

用法：
  python3 displacement_map.py --w 344 --h 300 --radius 20 --bezel 18 --out map.png
  python3 displacement_map.py --w 260 --h 110 --radius 22 --bezel 22 --svg --id glass-a > filter.svg
  python3 displacement_map.py --w 220 --h 84 --lens --svg --id drop > filter.svg
"""
import argparse
import base64
import math
import struct
import sys
import zlib

IOR = 1.5        # 折射率（钠钙玻璃，与 liquid-glass.js / liquid-glass-lens.js 一致，check.mjs 会核对）
ALPHA = 2.6      # 凸面穹顶曲率系数（与 JS 端一致）
U0 = 0.061       # 凸面光学峰值起点：外缘单调平滑递减到 u = 1，消除外缘陡崖挤压与锯齿（与 JS 端一致）
PANEL_K = 0.34   # 面板最大位移 = PANEL_K * 边宽（与 JS 端一致）
LENS_K = 0.35    # 透镜（斜面到中线）最大位移 = LENS_K * 边宽（与 JS 端一致）


def png_rgba8(w, h, pixels):
    """pixels: bytes，长 w*h*4。写成一张 8 位 RGBA PNG。"""
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    raw = b''.join(b'\x00' + pixels[y * w * 4:(y + 1) * w * 4] for y in range(h))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def js_round(v):
    """JavaScript 的 Math.round（.5 往上）。"""
    return int(math.floor(v + 0.5))


_LUT = None


def snell_lut():
    """128 点单调递减归一化超椭圆凸面 + 斯涅尔折射查表（与 liquid-glass.js 的 snellLut 逐项一致）。"""
    global _LUT
    if _LUT is not None:
        return _LUT
    n = 128
    a = [0.0] * n
    mx = 0.0
    for i in range(n - 1):
        u = U0 + (1.0 - U0) * (i / (n - 1))
        t = 1.0 - u
        h = (1.0 - t ** 4) ** 0.25
        slope = ALPHA * (t / h) ** 3
        th1 = math.atan(slope)
        th2 = math.asin(min(0.999999, math.sin(th1) / IOR))
        a[i] = ALPHA * h * math.tan(th1 - th2)
        if a[i] > mx:
            mx = a[i]
    for i in range(n - 1):
        a[i] /= mx
    _LUT = a
    return _LUT


def sample_lut(u):
    if u <= 0.0:
        return 1.0
    if u >= 1.0:
        return 0.0
    lut = snell_lut()
    f = u * 127.0
    i = int(f)
    return lut[i] + (lut[i + 1] - lut[i]) * (f - i)


def corner(x, y, r):
    """左上象限一点 (x, y) 到圆角矩形边的 SDF 距离与朝外法向 (s, nx, ny)。"""
    dx, dy = x - r, y - r
    if dx < 0.0 and dy < 0.0:
        l = math.hypot(dx, dy)
        return r - l, (dx / l if l > 1e-6 else 0.0), (dy / l if l > 1e-6 else 0.0)
    if x < y:
        return x, -1.0, 0.0
    return y, 0.0, -1.0


def depth_of(b, lens=False):
    return (LENS_K if lens else PANEL_K) * b


def full_map(w, h, r, b):
    """生成整张 w × h 凸面置换贴图（RGBA bytes，四象限对称，跳过平中心，圆角外侧 C¹ 外延），返回 (pixels, r, b)。"""
    lim = min(w, h) / 2.0
    r = min(max(r, 0.0), lim)
    b = min(max(b, 2.0), max(2.0, lim))
    px = bytearray(b'\x80\x80\x80\xff' * (w * h))
    hx = (w + 1) // 2
    hy = (h + 1) // 2
    for y in range(hy):
        py = y + 0.5
        y2 = h - 1 - y
        cut_x = w if py < b else (r if py < r else b)
        for x in range(hx):
            px_c = x + 0.5
            if px_c >= cut_x:
                break
            s, nx, ny = corner(px_c, py, r)
            if s >= b:
                continue
            m = 1.0 if s <= 0.0 else sample_lut(s / b)
            rx, ry = -nx * m, -ny * m
            r0 = js_round(128.0 + rx * 127.0)
            g0 = js_round(128.0 + ry * 127.0)
            r1 = js_round(128.0 - rx * 127.0)
            g1 = js_round(128.0 - ry * 127.0)
            x2 = w - 1 - x
            for xx, yy, R, G in ((x, y, r0, g0), (x2, y, r1, g0), (x, y2, r0, g1), (x2, y2, r1, g1)):
                k = (yy * w + xx) * 4
                px[k] = R
                px[k + 1] = G
    return bytes(px), r, b


def svg_filter(fid, w, h, png, depth):
    """输出可直接贴进页面的 2 原语物理折射 SVG 滤镜（与 liquid-glass.js / liquid-glass-lens.js 一致）。"""
    url = 'data:image/png;base64,' + base64.b64encode(png).decode('ascii')
    scale = 2.0 * depth
    return (
        '<svg width="0" height="0" style="position:absolute;pointer-events:none" aria-hidden="true" focusable="false">\n'
        f'  <filter id="{fid}" x="0%" y="0%" width="100%" height="100%" color-interpolation-filters="sRGB">\n'
        f'    <feImage x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="none" result="map" href="{url}"/>\n'
        f'    <feDisplacementMap in="SourceGraphic" in2="map" scale="{scale:.2f}" xChannelSelector="R" yChannelSelector="G"/>\n'
        '  </filter>\n'
        '</svg>\n'
        f'<!-- 用法（仅 Chromium 生效，Safari/Firefox 走纯 CSS 双极内菲涅尔清透玻璃；元素布局尺寸须为 {w}×{h}px）：\n'
        f'     backdrop-filter: url(#{fid}) blur(2px) saturate(195%) brightness(1.03); -->\n'
    )


def selftest_one(w, h, r, bez, lens=False):
    problems = []
    px, r, bez = full_map(w, h, r, bez)
    depth = depth_of(bez, lens)
    scale = 2.0 * depth
    at = lambda x, y: px[(y * w + x) * 4:(y * w + x) * 4 + 4]
    disp_x = lambda x, y: (at(x, y)[0] - 128.0) / 255.0 * scale
    ib = int(bez)

    # 1. 正中像素必须严格为中性 (128, 128, 128, 255)
    mid = at(w // 2, h // 2)
    if tuple(mid) != (128, 128, 128, 255):
        problems.append(f'正中应当为严格中性 (128,128,128,255)，实际 {tuple(mid)}')

    # 2. 水平中线：左侧边缘带内位移为正（指向内部），且取样位置 s + D(s) 处处严格单调不折叠
    y = h // 2
    row = [disp_x(x, y) for x in range(w // 2)]
    if not all(v >= -1e-9 for v in row[:ib]):
        problems.append('左侧边缘带位移应全部指向内部（>= 0）')
    if max(row[:ib]) < depth * 0.6:
        problems.append(f'边缘最大位移偏小：{max(row[:ib]):.2f}px（预期 >= {depth * 0.6:.2f}px）')
    n = min(ib + 2, w // 2)
    pos = [x + 0.5 + row[x] for x in range(n)]
    if any(pos[i + 1] <= pos[i] for i in range(len(pos) - 1)):
        problems.append('取样位置没有严格单调递增：置换贴图发生折叠（边上会出现重影 / 镜像）')

    # 3. 连续 LUT 单调性与导数检验：严格单调递减（无外缘挤压陡崖）且 1 + D'(s) 处处 > 0.2
    lut = snell_lut()
    if any(lut[i + 1] > lut[i] + 1e-6 for i in range(127)):
        problems.append('LUT 未单调递减：外缘存在陡崖挤压风险')
    k_ratio = depth / bez
    dmin = min(1.0 + k_ratio * (lut[i + 1] - lut[i]) * 127.0 for i in range(127))
    if dmin <= 0.2:
        problems.append(f'连续导数检验失败：min(1 + D\') = {dmin:.3f} <= 0.2（存在折叠风险）')

    # 4. 面板中心平区检验：当 r < w/2 且 bez < w/2 时，超过 max(r, bez) 的区域必须全部为严格中性 128
    if not lens:
        pad_x = int(math.ceil(max(r, bez))) + 1
        pad_y = int(math.ceil(max(r, bez))) + 1
        for yy in range(pad_y, h - pad_y):
            for xx in range(pad_x, w - pad_x):
                if tuple(at(xx, yy)) != (128, 128, 128, 255):
                    problems.append(f'面板平中心 ({xx},{yy}) 不是严格中性 128：{tuple(at(xx, yy))}')
                    break
            else:
                continue
            break

    # 5. 左右对称 & 上下对称
    for x in range(w // 2):
        a, b_px = at(x, y), at(w - 1 - x, y)
        if abs((a[0] - 128) + (b_px[0] - 128)) > 1:
            problems.append(f'左右不对称（x={x}: {a[0]} vs {b_px[0]}）')
            break
    xm = w // 2
    for yy in range(h // 2):
        a, b_px = at(xm, yy), at(xm, h - 1 - yy)
        if abs((a[1] - 128) + (b_px[1] - 128)) > 1:
            problems.append(f'上下不对称（y={yy}: {a[1]} vs {b_px[1]}）')
            break

    # 6. r > b 圆角边缘完整覆盖检验（回归测试：cut_x 不会漏掉圆角弧内侧像素）
    if r > bez:
        # 沿着 45° 圆角对角线，距圆弧内侧 bez/2 处的点应有非中性折射
        d_arc = r - (r - bez * 0.5) / math.sqrt(2.0)
        cx, cy = int(d_arc), int(d_arc)
        cpx = at(cx, cy)
        if cpx[0] == 128 and cpx[1] == 128:
            problems.append(f'圆角 r > b 弧内侧 ({cx},{cy}) 被错误跳过，位移为 128')

    png = png_rgba8(w, h, px)
    if not png.startswith(b'\x89PNG'):
        problems.append('生成的 PNG 头不正确')
    print('%s (%dx%d r=%.0f b=%.0f)：最大位移 %.2fpx，scale %.2f，min(1+D\')=%.3f'
          % ('透镜' if lens else '面板', w, h, r, bez, depth, scale, dmin))
    return problems


def selftest():
    problems = []
    problems += ['面板(r=b)：' + x for x in selftest_one(260, 110, 22, 22, lens=False)]
    problems += ['面板(r>b)：' + x for x in selftest_one(220, 84, 42, 18, lens=False)]
    problems += ['透镜：' + x for x in selftest_one(220, 84, 42, 42, lens=True)]
    if problems:
        print('失败：' + '；'.join(problems))
        return 1
    print('自检通过')
    return 0


def main():
    ap = argparse.ArgumentParser(description='Liquid Glass 超椭圆斯涅尔置换贴图生成器')
    ap.add_argument('--w', type=int, help='宽（px，等于元素的布局宽度）')
    ap.add_argument('--h', type=int, help='高（px）')
    ap.add_argument('--radius', type=float, default=None, help='圆角（px），缺省 = 高的一半（胶囊）')
    ap.add_argument('--bezel', type=float, default=None, help='玻璃边宽（px），缺省 = 短边 × 0.2，夹在 10–24')
    ap.add_argument('--depth', type=float, default=None, help='最大位移（px），缺省 = 边宽 × 0.34（透镜 × 0.35）')
    ap.add_argument('--lens', action='store_true', help='透镜：斜面一直到中线（页面上的 data-lg-refract="lens"）')
    ap.add_argument('--power', type=int, default=None, help=argparse.SUPPRESS)
    ap.add_argument('--thick', type=float, default=None, help=argparse.SUPPRESS)
    ap.add_argument('--height', type=float, default=None, help=argparse.SUPPRESS)
    ap.add_argument('--disp', type=float, default=None, help=argparse.SUPPRESS)
    ap.add_argument('--scatter', type=float, default=None, help=argparse.SUPPRESS)
    ap.add_argument('--out', help='把贴图写成 PNG')
    ap.add_argument('--svg', action='store_true', help='在标准输出打印一段可直接贴进页面的 2 原语 SVG 滤镜')
    ap.add_argument('--id', default='lg-static', help='--svg 时滤镜的 id')
    ap.add_argument('--selftest', action='store_true', help='跑自检')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.w or not a.h:
        ap.error('需要 --w 与 --h')
    r = a.h / 2.0 if a.radius is None else a.radius
    if a.lens:
        bezel = min(a.w, a.h) / 2.0
    else:
        bezel = a.bezel if a.bezel is not None else max(10, min(24, round(min(a.w, a.h) * 0.2)))
    px, r, bezel = full_map(a.w, a.h, r, bezel)
    depth = a.depth if a.depth is not None else a.thick if a.thick is not None else depth_of(bezel, a.lens)
    png = png_rgba8(a.w, a.h, px)
    if a.out:
        with open(a.out, 'wb') as f:
            f.write(png)
        print('写好了 %s：%d×%d，边宽 %.1f，最大位移 %.2fpx，feDisplacementMap scale=%.2f'
              % (a.out, a.w, a.h, bezel, depth, 2 * depth), file=sys.stderr)
    if a.svg:
        sys.stdout.write(svg_filter(a.id, a.w, a.h, png, depth))
    if not a.out and not a.svg:
        print('scale=%.2f（加 --out 写 PNG，或 --svg 打印滤镜）' % (2 * depth))
    return 0


if __name__ == '__main__':
    sys.exit(main())
