/*! Liquid Glass UI v1.5.0 (lens) | MIT | Lightweight Tier-2 Chromium Squircle+Snell refraction + pointer inner glow */
(function (f) {
  if (typeof module === 'object' && module.exports) { module.exports = f(); } else { f(); }
})(function () {
  'use strict';
  var W = typeof window !== 'undefined' ? window : 0, D = typeof document !== 'undefined' ? document : 0;
  if (!W || !D || !D.documentElement || !D.documentElement.closest) {
    return { version: '1.5.0', supported: false, tier: function () { return 'l0'; }, refresh: function () {} };
  }
  if (W.LiquidGlass && W.LiquidGlass.supported) { return W.LiquidGlass; }

  var M = Math, NS = 'http://www.w3.org/2000/svg';
  var IOR = 1.5, ALPHA = 2.6, U0 = 0.061, PANEL_K = 0.34, LENS_K = 0.35, MAX_D = 1.5089;
  var MQ = '(prefers-reduced-transparency: reduce), (prefers-contrast: more)';
  var C = {}, cN = 0, cv, df, sq = 0, T = 'l1', mv = 0, rt = 0;
  var mq = W.matchMedia ? W.matchMedia(MQ) : 0;

  function E(t, a, p) {
    var e = D.createElementNS(NS, t), k;
    for (k in a) { e.setAttribute(k, a[k]); }
    return p.appendChild(e);
  }

  function blocked(el) {
    if (el.closest('[data-lg-solid]')) { return 1; }
    for (var n = el; n && n !== D.body && n !== D.documentElement; n = n.parentElement) {
      var s = W.getComputedStyle(n);
      if ((s.filter + s.clipPath + s.backdropFilter + s.maskImage).replace(/none/g, '') || s.mixBlendMode !== 'normal') { return 1; }
    }
    return 0;
  }

  function lensId(w, h, r, b, dep) {
    var dpr = w * h <= 24000 ? M.min(2, M.max(1, M.round(W.devicePixelRatio || 1))) : 1;
    var k = w + 'x' + h + '|' + r.toFixed(1) + '|' + b.toFixed(1) + '|' + dep.toFixed(1) + '@' + dpr;
    if (C[k]) { return C[k]; }
    if (cN >= 48) { C = {}; cN = 0; }
    var sc = w * h > 40000 ? 0.5 : dpr, X = M.max(2, M.round(w * sc)), Y = M.max(2, M.round(h * sc));
    cv = cv || D.createElement('canvas');
    cv.width = X; cv.height = Y;
    var g = cv.getContext('2d');
    g.fillStyle = '#808080'; g.fillRect(0, 0, X, Y);
    var im = g.getImageData(0, 0, X, Y), d = im.data, sx = w / X, sy = h / Y;
    var hx = M.ceil(X / 2), hy = M.ceil(Y / 2), x, y, px, py, dx, dy, l, s, nx, ny, u, t, hv, q, m, i, p;
    for (y = 0; y < hy; y++) {
      py = (y + 0.5) * sy;
      var cut = py < b ? w : (py < r ? r : b);
      for (x = 0; x < hx; x++) {
        px = (x + 0.5) * sx;
        if (px >= cut) { break; }
        dx = px - r; dy = py - r;
        if (dx < 0 && dy < 0) { l = M.sqrt(dx * dx + dy * dy); s = r - l; nx = l > 1e-6 ? dx / l : 0; ny = l > 1e-6 ? dy / l : 0; }
        else if (px < py) { s = px; nx = -1; ny = 0; }
        else { s = py; nx = 0; ny = -1; }
        if (s >= b) { continue; }
        if (s <= 0) {
          m = 127;
        } else {
          u = U0 + (1 - U0) * (s / b); t = 1 - u;
          hv = M.pow(1 - t * t * t * t, 0.25);
          q = M.atan(ALPHA * t * t * t / (hv * hv * hv));
          m = M.min(1, ALPHA * hv * M.tan(q - M.asin(M.sin(q) / IOR)) / MAX_D) * 127;
        }
        for (i = 0; i < 4; i++) {
          p = ((i & 2 ? Y - 1 - y : y) * X + (i & 1 ? X - 1 - x : x)) * 4;
          d[p] = 128 + (i & 1 ? nx : -nx) * m;
          d[p + 1] = 128 + (i & 2 ? ny : -ny) * m;
        }
      }
    }
    g.putImageData(im, 0, 0);
    if (!df || !df.parentNode) {
      df = E('svg', { 'class': 'lg-defs', width: '0', height: '0', 'aria-hidden': 'true', style: 'position:absolute;pointer-events:none' }, D.body);
    }
    var id = 'lg-lens-' + (++sq);
    var f = E('filter', { id: id, x: '0%', y: '0%', width: '100%', height: '100%', 'color-interpolation-filters': 'sRGB' }, df);
    E('feImage', { href: cv.toDataURL(), width: String(w), height: String(h), preserveAspectRatio: 'none', result: 'm' }, f);
    E('feDisplacementMap', { 'in': 'SourceGraphic', in2: 'm', scale: (2 * dep).toFixed(2), xChannelSelector: 'R', yChannelSelector: 'G' }, f);
    cN++;
    return (C[k] = id);
  }

  var ro = W.ResizeObserver ? new W.ResizeObserver(function () { clearTimeout(rt); rt = setTimeout(scan, 60); }) : 0;

  function scan() {
    if (!D.body) { return; }
    var S = W.CSS && W.CSS.supports, ok = !!(S && (S('backdrop-filter', 'blur(1px)') || S('-webkit-backdrop-filter', 'blur(1px)')));
    var ua = (W.navigator && W.navigator.userAgent) || '', m = /Chrom(?:e|ium)\/(\d+)/.exec(ua);
    var cr = !/iP(hone|od|ad)|CriOS/.test(ua) && !!(m && +m[1] >= 90);
    T = !ok || (mq && mq.matches) ? 'l0' : cr ? 'l2' : 'l1';
    D.documentElement.setAttribute('data-lg-tier', T);
    var ls = D.querySelectorAll('.lg-menu, .lg-panel, .lg-toolbar--sticky, .lg-seg--glass, [data-lg-refract]'), i = 0, el;
    for (; i < ls.length; i++) {
      el = ls[i];
      if (ro && !el.__lgO) { el.__lgO = 1; ro.observe(el); }
      if (T !== 'l2' || blocked(el)) { el.removeAttribute('data-lg-refract-on'); continue; }
      var w = el.offsetWidth, h = el.offsetHeight;
      if (w < 8 || h < 8) { continue; }
      var lim = M.min(w, h) / 2, raw = el.getAttribute('data-lg-refract') || '', v = raw.trim().split(/[\s,]+/), L = /^lens$/i.test(v[0]);
      var b = M.min(lim, M.max(2, L ? lim : (+v[0] || M.min(24, M.max(10, M.round(lim * 0.4))))));
      var dep = (+v[2] || +v[1]) || b * (L ? LENS_K : PANEL_K);
      var r = M.min(lim, M.max(0, parseFloat(W.getComputedStyle(el).borderTopLeftRadius) || 0));
      el.style.setProperty('--lg-ref', 'url(#' + lensId(w, h, r, b, dep) + ')');
      el.setAttribute('data-lg-refract-on', '');
    }
  }

  D.addEventListener('mousemove', function (ev) {
    if (!mv) {
      W.requestAnimationFrame(function () {
        var e = mv; mv = 0;
        if (!e || !e.target || e.target.nodeType !== 1 || T === 'l0') { return; }
        var b = e.target.closest('.lg-btn, .lg-chip, .lg-glass, [data-lg-glow]'), r = b && !b.disabled && b.getBoundingClientRect();
        if (r && r.width) {
          b.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 100 | 0) + '%');
          b.style.setProperty('--my', ((e.clientY - r.top) / r.height * 100 | 0) + '%');
        }
      });
    }
    mv = ev;
  }, { passive: true });

  function boot() { scan(); if (mq && mq.addEventListener) { mq.addEventListener('change', scan); } }
  W.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(scan, 80); });

  var api = W.LiquidGlassLens = { version: '1.5.0', supported: true, tier: function () { return T; }, refresh: scan };
  if (D.body) { boot(); } else { D.addEventListener('DOMContentLoaded', boot); }
  return api;
});
