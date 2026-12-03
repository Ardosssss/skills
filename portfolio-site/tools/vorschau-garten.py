#!/usr/bin/env python3
# Baut aus portfolio-site/index.html die Vorschau «Garten»: Höhlengarten-Video im Hero,
# hängende Ranken oben an jedem Abschnitt, Blütenblätter und Sonnenstrahlen, die durchschimmern.
import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'index.html')
OUT = os.path.join(HERE, '..', 'vorschau-garten.html')
s = open(SRC).read()

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

CSS = r"""
/* ================= Garten: Video im Hero, Ranken, Blütenblätter, Sonnenlicht ================= */
main{position:relative}
.hero{position:relative;isolation:isolate;min-height:100svh}
.hero>.wrap{position:relative;z-index:2}
.g-bg{position:absolute;left:0;right:0;top:0;height:calc(100% + 22vh);z-index:-1;overflow:hidden;pointer-events:none;background:#14200F}
.g-bg__m{position:absolute;inset:0;transform-origin:50% 35%;will-change:transform}
.g-bg img,.g-bg video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.g-bg video{opacity:0;transition:opacity 900ms ease}
.g-bg video.on{opacity:1}
/* unten weich in die helle Seite übergehen, an den Rändern leicht abgedunkelt */
.g-bg::after{content:"";position:absolute;inset:0;background:
  linear-gradient(180deg,rgba(244,243,239,0) 0%,rgba(244,243,239,0) 66%,rgba(244,243,239,.35) 78%,rgba(244,243,239,.8) 90%,var(--bg) 99%),
  radial-gradient(ellipse 85% 75% at 50% 42%,rgba(8,18,10,0) 45%,rgba(8,18,10,.3) 100%),
  linear-gradient(180deg,rgba(8,18,10,.22) 0%,rgba(8,18,10,0) 20%)}
.hero .sig path{stroke:#FFF8EA}
.hero .sig{filter:drop-shadow(0 2px 10px rgba(6,14,8,.55))}
.hero .cue{border-color:#FFF8EA;opacity:.8}
.hero .cue span{background:#FFF8EA}
.hero .card,.hero .portrait img{box-shadow:0 0 0 1px rgba(255,255,255,.12),0 40px 80px -30px rgba(4,10,4,.75)}

/* Ranken: hängen oben an jedem Abschnitt im Rand, über den Flächen und unter Texten und Fenstern */
.vines{position:absolute;left:0;top:0;width:100%;height:0;z-index:1;pointer-events:none}
.vn-c{position:absolute;top:0;height:0}
.vn{position:absolute;top:0;overflow:visible;transform-origin:var(--ox) 0}
.motion .vn-c.vis .vn{animation:vn-sway var(--t) cubic-bezier(.37,0,.63,1) var(--dl) infinite alternate;will-change:transform}
@keyframes vn-sway{from{transform:rotate(calc(var(--a) * -1))}to{transform:rotate(var(--a))}}
.vn .st{fill:none;stroke:#566A2A;stroke-linecap:round;stroke-dasharray:1 1;stroke-dashoffset:1;transition:stroke-dashoffset var(--g) cubic-bezier(.33,0,.2,1)}
.vn .lf{transform:scale(0);transform-box:fill-box;transform-origin:0 50%;transition:transform 640ms cubic-bezier(.34,1.5,.64,1)}
.vn-l{position:absolute;top:0;overflow:visible}
.vn-l .lf{transform:scale(0);transform-box:fill-box;transform-origin:0 50%;transition:transform 640ms cubic-bezier(.34,1.5,.64,1)}
.vn-c.in .vn-l .lf{transform:scale(1)}
.soft .vn-l .lf{transition:none}
.vn-l .rib,.vn .rib{fill:none;stroke:rgba(28,48,14,.38);stroke-width:.32}
.vn-c.in .st{stroke-dashoffset:0}
.vn-c.in .lf{transform:scale(1)}
.soft .vn .st,.soft .vn .lf{transition:none}

/* Blütenblätter und Staub laufen auf eigenen Ebenen */
.petals{position:fixed;inset:0;z-index:1;width:100%;height:100%;pointer-events:none}

/* Sonnenlicht: warme Strahlen von oben links, die leise schimmern, und Staub, der im Licht treibt */
.sun{position:fixed;inset:0;z-index:35;pointer-events:none;overflow:hidden;mix-blend-mode:screen}
.sun::before{content:"";position:absolute;left:-20vw;top:-30vh;width:80vw;height:80vh;background:radial-gradient(closest-side,rgba(255,214,140,.42),rgba(255,214,140,0));opacity:.8}
.sun i{position:absolute;top:-35vh;left:var(--x);width:var(--w);height:190vh;transform-origin:50% 0;transform:rotate(var(--a));
  background:linear-gradient(180deg,rgba(255,224,160,.62) 0%,rgba(255,224,160,.22) 42%,rgba(255,224,160,0) 78%);
  filter:blur(var(--b,26px));opacity:var(--o);will-change:transform,opacity}
.motion .sun i{animation:g-ray var(--t) cubic-bezier(.37,0,.63,1) var(--dl) infinite alternate}
.soft .sun i{animation:none}
@keyframes g-ray{
  from{opacity:calc(var(--o) * .3);transform:rotate(calc(var(--a) - 1.6deg)) translateX(-1.5vw)}
  to{opacity:var(--o);transform:rotate(calc(var(--a) + 1.6deg)) translateX(1.5vw)}}
.sun canvas{position:absolute;inset:0;width:100%;height:100%}
@media (max-width:759px){.sun i{filter:blur(18px)}}
"""

rep('</style>', CSS + '</style>')
rep('<title>', '<meta name="robots" content="noindex">\n<title>')

# Video: Quelle wählt das Skript (Hochformat-Ausschnitt fürs Handy, AV1 > HEVC > H.264)
VIDEO = """
    <div class="g-bg" aria-hidden="true"><div class="g-bg__m" id="gMove">
      <picture>
        <source media="(max-aspect-ratio:1/1)" srcset="assets/garden-poster-m.webp">
        <img src="assets/garden-poster-d.webp" width="2560" height="1920" alt="" fetchpriority="high">
      </picture>
      <video id="gVideo" muted loop playsinline preload="none"></video>
    </div></div>"""
rep('<section class="hero" id="hero">', '<section class="hero" id="hero">' + VIDEO)

RAYS = [  # x, Breite, Winkel, Deckkraft, Dauer, Versatz, Unschärfe
    ('-4vw', '9vw', '-31deg', .55, '7.3s', '-2s', '22px'),
    ('8vw', '4vw', '-29deg', .7, '5.1s', '-4s', '12px'),
    ('16vw', '14vw', '-34deg', .42, '9.4s', '-1s', '34px'),
    ('30vw', '5vw', '-36deg', .5, '6.2s', '-3s', '14px'),
    ('40vw', '11vw', '-39deg', .3, '11.2s', '-6s', '30px'),
    ('55vw', '3vw', '-41deg', .38, '4.6s', '-2.5s', '10px'),
]
SUN = '<canvas class="petals" id="gPetals" aria-hidden="true"></canvas>\n<div class="sun" aria-hidden="true">' + ''.join(
    f'<i style="--x:{x};--w:{w};--a:{a};--o:{o};--t:{t};--dl:{dl};--b:{b}"></i>' for x, w, a, o, t, dl, b in RAYS
) + '<canvas id="gMotes"></canvas></div>\n'
DEFS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
  <linearGradient id="gl1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BFDB7E"/><stop offset="1" stop-color="#4C7A28"/></linearGradient>
  <linearGradient id="gl2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#94C055"/><stop offset="1" stop-color="#355E1E"/></linearGradient>
  <linearGradient id="gl3" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#DCEDA0"/><stop offset="1" stop-color="#6F9C36"/></linearGradient>
  <linearGradient id="gl4" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6F9440"/><stop offset="1" stop-color="#2A4718"/></linearGradient>
</defs></svg>
"""
rep('<div class="hat" id="hat"', DEFS + SUN + '<div class="hat" id="hat"')

JS = r"""
<script>
/* Garten: Video, Ranken, Blütenblätter, Sonnenlicht */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const hero = document.getElementById('hero');
  const main = document.querySelector('main');
  const move = document.getElementById('gMove');
  const video = document.getElementById('gVideo');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }

  /* ---- Video: Hochformat-Ausschnitt fürs Handy, sonst das breite Bild; bestes Format, das der Browser kann ---- */
  const tall = matchMedia('(max-aspect-ratio: 1/1)').matches;
  const kind = tall ? 'm' : 'd';
  const types = [
    ['av1', 'video/mp4; codecs="av01.0.12M.08"'],
    ['hevc', 'video/mp4; codecs="hvc1"'],
    ['h264', 'video/mp4; codecs="avc1.640033"'],
  ];
  const pick = types.find(([, t]) => video.canPlayType(t) === 'probably') || types.find(([, t]) => video.canPlayType(t)) || types[2];
  video.src = `assets/garden-${kind}-${pick[0]}.mp4`;
  let heroSeen = true;
  video.addEventListener('playing', () => video.classList.add('on'), { once: true });
  function videoState() {
    if (calm.matches || !heroSeen || document.hidden) { video.pause(); return; }
    if (video.preload !== 'auto') video.preload = 'auto';
    const p = video.play(); if (p) p.catch(() => {});
  }
  new IntersectionObserver((e) => { heroSeen = e[0].isIntersecting; videoState(); }).observe(hero);
  document.addEventListener('visibilitychange', videoState);
  calm.addEventListener('change', videoState);

  /* ---- Ranken: hängen oben an jedem Abschnitt im Rand, wachsen beim Hereinscrollen herunter und pendeln leise ---- */
  const NS = 'http://www.w3.org/2000/svg';
  const layer = document.createElement('div');
  layer.className = 'vines';
  layer.setAttribute('aria-hidden', 'true');
  main.appendChild(layer);
  const anchors = [document.getElementById('machen'), ...document.querySelectorAll('.project'), document.getElementById('mehr'), document.getElementById('kontakt')].filter(Boolean);
  let clusters = [], builtW = 0;
  const io = new IntersectionObserver((list) => {
    for (const e of list) {
      e.target.classList.toggle('vis', e.isIntersecting);
      if (e.isIntersecting) e.target.classList.add('in');
    }
  }, { rootMargin: '0px 0px -8% 0px' });
  const LEAF = 'M0 0C2.6 -3.5 7.4 -3.9 12 0C7.4 3.9 2.6 3.5 0 0Z';

  function strand(R, L, small) {
    // Stiel: hängt nach unten, leicht geschwungen
    const pts = [], amp = (small ? 3 : 5) + R() * (small ? 5 : 10), ph = R() * 6.28, drift = (R() - 0.5) * (small ? 8 : 18);
    for (let t = 0; t <= L; t += 6) {
      const u = t / L;
      pts.push([amp * Math.sin(u * Math.PI * 0.8 + ph) * u + drift * u * u, t]);
    }
    const minX = Math.min(...pts.map((p) => p[0])), maxX = Math.max(...pts.map((p) => p[0]));
    const pad = small ? 20 : 30;
    const W = Math.ceil(maxX - minX + pad * 2), H = Math.ceil(L + pad);
    const ox = pad - minX;
    let d = `M${(pts[0][0] + ox).toFixed(1)} 0`;
    for (let i = 1; i < pts.length - 1; i++) {
      const mx = (pts[i][0] + pts[i + 1][0]) / 2 + ox, my = (pts[i][1] + pts[i + 1][1]) / 2;
      d += `Q${(pts[i][0] + ox).toFixed(1)} ${pts[i][1]} ${mx.toFixed(1)} ${my.toFixed(1)}`;
    }
    const grow = Math.round(700 + L * 2.4);
    let html = `<path class="st" pathLength="1" d="${d}" stroke-width="${small ? 1 : 1.3}"/>`;
    // Blätter: wechselständig, hängend, zur Spitze hin kleiner
    const base = (small ? 1.05 : 1.5) * (0.85 + R() * 0.35);
    let t = 4 + R() * 6, side = R() < 0.5 ? -1 : 1;
    const at = (t) => { const i = Math.min(pts.length - 2, Math.floor(t / 6)); const a = pts[i], b = pts[i + 1]; const f = (t - a[1]) / 6; return [a[0] + (b[0] - a[0]) * f + ox, t, Math.atan2(b[1] - a[1], b[0] - a[0])]; };
    while (t < L - 4) {
      const [x, y, a] = at(t);
      const u = t / L;
      const sc = base * (0.5 + 0.5 * Math.pow(1 - u, 0.5)) * (0.8 + R() * 0.4);
      const ang = (a * 57.3) + side * (38 + R() * 30);
      const g = R(), fill = g < 0.3 ? 'gl3' : g < 0.62 ? 'gl1' : g < 0.88 ? 'gl2' : 'gl4';
      html += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang.toFixed(0)}) scale(${sc.toFixed(2)})"><g class="lf" style="transition-delay:${Math.round(120 + u * grow * 0.9)}ms"><path d="${LEAF}" fill="url(#${fill})"/><path class="rib" d="M.8 0L10 0"/></g></g>`;
      if (R() < 0.18) { // gelegentlich ein Blatt gegenüber
        const ang2 = (a * 57.3) - side * (40 + R() * 30);
        html += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang2.toFixed(0)}) scale(${(sc * 0.8).toFixed(2)})"><g class="lf" style="transition-delay:${Math.round(160 + u * grow * 0.9)}ms"><path d="${LEAF}" fill="url(#gl1)"/></g></g>`;
      }
      side = -side;
      t += (small ? 8 : 11) + R() * (small ? 5 : 7);
    }
    // Spitze: ein kleines Blatt nach unten
    const [ex, ey, ea] = at(L - 2);
    html += `<g transform="translate(${ex.toFixed(1)} ${ey.toFixed(1)}) rotate(${(ea * 57.3).toFixed(0)}) scale(${(base * 0.55).toFixed(2)})"><g class="lf" style="transition-delay:${Math.round(150 + grow * 0.95)}ms"><path d="${LEAF}" fill="url(#gl3)"/></g></g>`;
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'vn');
    svg.setAttribute('width', W); svg.setAttribute('height', H);
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.innerHTML = html;
    return { svg, W, H, ox: pts[0][0] + ox, grow };
  }

  // Dichter Bewuchs entlang der oberen Kante, aus dem die Ranken herabhängen
  function ledge(R, Wl, small, side, r) {
    const n = small ? 26 : 54, pad = 26;
    let html = '';
    const items = [];
    for (let i = 0; i < n; i++) {
      const u = Math.pow(R(), 1.5);                    // dichter am Rand
      const dx = u * Wl;
      const y0 = r && dx < r ? r - Math.sqrt(r * r - (r - dx) * (r - dx)) : 0;
      const y = y0 - 4 + R() * (10 + 16 * (1 - u));
      const ang = 90 + (R() - 0.5) * 150;
      const sc = (small ? 1.15 : 1.7) * (0.65 + R() * 0.6) * (1 - 0.35 * u);
      const g = R(), fill = g < 0.28 ? 'gl3' : g < 0.6 ? 'gl1' : g < 0.86 ? 'gl2' : 'gl4';
      items.push({ x: side < 0 ? dx + pad : Wl - dx + pad, y: y + pad, ang, sc, fill, d: Math.round(40 + u * 520 + R() * 120) });
    }
    items.sort((a, b) => b.sc - a.sc);                 // grosse Blätter hinten
    for (const it of items) html += `<g transform="translate(${it.x.toFixed(1)} ${it.y.toFixed(1)}) rotate(${it.ang.toFixed(0)}) scale(${it.sc.toFixed(2)})"><g class="lf" style="transition-delay:${it.d}ms"><path d="${LEAF}" fill="url(#${it.fill})"/><path class="rib" d="M.8 0L10 0"/></g></g>`;
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'vn-l');
    const W = Math.ceil(Wl + pad * 2), H = Math.ceil(pad * 2 + 40 + (r || 0));
    svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.innerHTML = html;
    return { svg, W, pad };
  }

  function buildVines() {
    const w = main.clientWidth;
    builtW = w;
    layer.textContent = '';
    io.disconnect();
    clusters = [];
    const small = w < 760;
    const gutter = Math.min(64, Math.max(20, w * 0.044));
    const margin = (w - Math.min(w, 1360)) / 2;
    const reach = small ? Math.max(14, gutter * 0.8) : Math.min(220, margin + gutter * 0.85);
    const lmax = small ? 150 : Math.min(440, 180 + innerHeight * 0.28);
    const R = rng(23);
    anchors.forEach((el, k) => {
      const cs = getComputedStyle(el.firstElementChild || el);
      const padTop = Math.max(parseFloat(getComputedStyle(el).paddingTop) || 0, parseFloat(cs.paddingTop) || 0, small ? 50 : 70);
      const inner = Math.min(small ? 60 : 130, padTop * 0.75);
      const r = el.classList.contains('project') || el.id === 'mehr' || el.id === 'kontakt' ? 36 : 0;  // runde Ecken der Flächen
      for (const side of [-1, 1]) {
        const c = document.createElement('div');
        c.className = 'vn-c';
        c.style.left = '0';
        c.style.width = w + 'px';
        const n = small ? 5 : 9;
        for (let i = 0; i < n; i++) {
          const u = i / (n - 1);
          const dx = 4 + Math.pow(u, 1.45) * reach * (small ? 2.6 : 2.3);
          const L = dx <= reach * 1.05 ? lmax * (0.4 + 0.6 * R()) * (1 - 0.45 * dx / reach) : inner * (0.45 + 0.55 * R());
          if (L < 24) continue;
          const st = strand(R, L, small);
          const x = side < 0 ? dx : w - dx;
          const y0 = r && dx < r ? r - Math.sqrt(r * r - (r - dx) * (r - dx)) : 0;
          st.svg.style.left = (x - st.ox).toFixed(1) + 'px';
          st.svg.style.top = (y0 + 2 + R() * 8).toFixed(1) + 'px';
          st.svg.style.setProperty('--ox', st.ox.toFixed(1) + 'px');
          st.svg.style.setProperty('--g', st.grow + 'ms');
          st.svg.style.setProperty('--t', (4.2 + R() * 3.6).toFixed(2) + 's');
          st.svg.style.setProperty('--dl', (-R() * 6).toFixed(2) + 's');
          st.svg.style.setProperty('--a', (0.8 + R() * 1.8 * (120 / Math.max(120, L))).toFixed(2) + 'deg');
          c.appendChild(st.svg);
        }
        const Wl = reach * (small ? 2.9 : 2.5);
        const lg = ledge(R, Wl, small, side, r);
        lg.svg.style.left = (side < 0 ? -lg.pad : w - Wl - lg.pad) + 'px';
        lg.svg.style.top = (-lg.pad) + 'px';
        c.appendChild(lg.svg);
        c.style.height = Math.max(0, ...[...c.children].map((v) => +v.getAttribute('height'))) + 'px';
        layer.appendChild(c);
        clusters.push({ c, el });
        if (calm.matches) c.classList.add('in');
        io.observe(c);
      }
    });
    placeVines();
  }
  function placeVines() {
    const mt = main.getBoundingClientRect().top;
    for (const { c, el } of clusters) c.style.top = (el.getBoundingClientRect().top - mt).toFixed(1) + 'px';
  }

  /* ---- Blütenblätter (vom Baum im Video) und Staub im Licht ---- */
  const pc = document.getElementById('gPetals'), px = pc.getContext('2d');
  const cv = document.getElementById('gMotes'), cx = cv.getContext('2d');
  const sprites = ['#F7C3D2', '#F2A9C0', '#FADCE4', '#EE97B3'].map((col) => {
    const c = document.createElement('canvas'); c.width = c.height = 40;
    const g = c.getContext('2d');
    g.translate(20, 20);
    const gr = g.createRadialGradient(0, 6, 1, 0, 2, 18);
    gr.addColorStop(0, '#FFF4F7'); gr.addColorStop(0.45, col); gr.addColorStop(1, col);
    g.fillStyle = gr;
    g.beginPath();
    g.moveTo(0, 16);
    g.bezierCurveTo(12, 10, 13, -8, 5, -15);
    g.lineTo(0, -11);                 // kleine Kerbe an der Spitze, wie bei Kirschblüten
    g.lineTo(-5, -15);
    g.bezierCurveTo(-13, -8, -12, 10, 0, 16);
    g.fill();
    return c;
  });
  let motes = [], petals = [], raf = 0, cw = 0, ch = 0;
  function sizeCanvas() {
    const d = Math.min(2, devicePixelRatio || 1);
    cw = innerWidth; ch = innerHeight;
    for (const [c, x] of [[cv, cx], [pc, px]]) { c.width = cw * d; c.height = ch * d; x.setTransform(d, 0, 0, d, 0, 0); }
    const r = rng(5);
    motes = Array.from({ length: cw < 760 ? 22 : 40 }, () => ({
      x: r() * cw * 0.85, y: r() * ch, r: 0.6 + r() * 1.8, vx: 4 + r() * 8, vy: -3 - r() * 7, ph: r() * 6.28, sp: 0.6 + r() * 1.4,
    }));
    petals = Array.from({ length: cw < 760 ? 8 : 15 }, () => newPetal(r, true));
  }
  function newPetal(r, anywhere) {
    return {
      x: (0.1 + r() * 1.1) * cw, y: anywhere ? r() * ch : -20 - r() * ch * 0.3,
      s: (cw < 760 ? 0.34 : 0.42) + r() * 0.2, vx: -(8 + r() * 18), vy: 20 + r() * 22,
      rot: r() * 6.28, vr: (r() - 0.5) * 1.6, fl: r() * 6.28, vf: 1.5 + r() * 2.5, ph: r() * 6.28, sw: 14 + r() * 22,
      img: sprites[Math.floor(r() * sprites.length)], a: 0.75 + r() * 0.25,
    };
  }
  let last = 0;
  function tick(t) {
    const dt = last ? Math.min(50, t - last) / 1000 : 0.016;
    last = t;
    cx.clearRect(0, 0, cw, ch);
    for (const m of motes) {
      m.x += (m.vx + Math.sin(t / 1700 + m.ph) * 6) * dt;
      m.y += (m.vy + Math.cos(t / 2100 + m.ph) * 5) * dt;
      if (m.y < -10) { m.y = ch + 10; m.x = Math.random() * cw * 0.8; }
      if (m.x > cw + 10) m.x = -10;
      const inBeam = clamp(1.2 - (m.x / cw) * 0.9 - (m.y / ch) * 0.5, 0.15, 1);
      const a = (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t / 1000 * m.sp + m.ph))) * inBeam;
      const g = cx.createRadialGradient(m.x, m.y, 0, m.x, m.y, m.r * 3.2);
      g.addColorStop(0, `rgba(255,240,200,${(a * 0.9).toFixed(3)})`);
      g.addColorStop(1, 'rgba(255,240,200,0)');
      cx.fillStyle = g;
      cx.beginPath(); cx.arc(m.x, m.y, m.r * 3.2, 0, 6.283); cx.fill();
    }
    px.clearRect(0, 0, cw, ch);
    for (const p of petals) {
      p.y += p.vy * dt;
      p.x += (p.vx + Math.cos(t / 900 + p.ph) * p.sw) * dt;
      p.rot += p.vr * dt;
      p.fl += p.vf * dt;
      if (p.y > ch + 30 || p.x < -40) Object.assign(p, newPetal(Math.random, false));
      px.save();
      px.globalAlpha = p.a;
      px.translate(p.x, p.y);
      px.rotate(p.rot);
      px.scale(p.s * (0.25 + 0.75 * Math.abs(Math.cos(p.fl))), p.s);   // dreht sich im Fallen
      px.drawImage(p.img, -20, -20);
      px.restore();
    }
    raf = requestAnimationFrame(tick);
  }
  function animState() {
    const run = !calm.matches && !document.hidden;
    if (run && !raf) { last = 0; raf = requestAnimationFrame(tick); }
    if (!run && raf) { cancelAnimationFrame(raf); raf = 0; cx.clearRect(0, 0, cw, ch); px.clearRect(0, 0, cw, ch); }
  }

  /* ---- Scrollen: Video zieht langsamer mit und kommt leicht näher ---- */
  let queued = false;
  function frame() {
    queued = false;
    const hh = hero.offsetHeight;
    const p = clamp(scrollY / hh);
    if (!calm.matches && p < 1) move.style.transform = `translate3d(0,${(p * hh * 0.32).toFixed(1)}px,0) scale(${(1 + p * 0.1).toFixed(4)})`;
  }
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(frame); } }, { passive: true });

  let rT = 0;
  function onResize() {
    clearTimeout(rT);
    rT = setTimeout(() => {
      if (Math.abs(main.clientWidth - builtW) > 2) buildVines(); else placeVines();
      sizeCanvas();
    }, 160);
  }
  addEventListener('resize', onResize);
  new ResizeObserver(onResize).observe(main);
  document.addEventListener('visibilitychange', animState);
  calm.addEventListener('change', animState);

  sizeCanvas();
  buildVines();
  animState();
  videoState();
  frame();
})();
</script>
"""
rep('</body>', JS + '</body>')
open(OUT, 'w').write(s)
print('ok', OUT, len(s))
