#!/usr/bin/env python3
# Baut aus portfolio-site/index.html die Vorschau «Garten»: Höhlengarten-Video im Hero,
# Ranken, die aus dem Bild über die ganze Seite herabfallen, Blütenblätter und Sonnenstrahlen, die durchschimmern.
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

/* Ranken: setzen im Bild an, wo im Video Ranken hängen, und laufen ohne Unterbruch am Rand der ganzen Seite hinunter.
   Über den Flächen der Abschnitte, unter Texten und Fenstern. */
.vines{position:absolute;left:0;top:0;width:100%;height:0;z-index:1;pointer-events:none;overflow:clip}
.vines svg.vc{position:absolute;left:0;overflow:visible}
.vines .st{fill:none;stroke-linecap:round;stroke-linejoin:round}
.vines .lf{transform:scale(0);transform-box:fill-box;transform-origin:0 50%;transition:transform 700ms cubic-bezier(.34,1.45,.64,1)}
.vines .lf.on{transform:scale(1)}
.vines .td{position:absolute;top:0;overflow:visible;transform-origin:var(--ox) 0}
.motion .vines .td.vis{animation:vn-sway var(--t) cubic-bezier(.37,0,.63,1) var(--dl) infinite alternate;will-change:transform}
@keyframes vn-sway{from{transform:rotate(calc(var(--a) * -1))}to{transform:rotate(var(--a))}}
.soft .vines .lf{transition:none}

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
  <linearGradient id="la1" x1="0" y1="1" x2=".6" y2="0"><stop offset="0" stop-color="#9DBE3C"/><stop offset="1" stop-color="#DCE77A"/></linearGradient>
  <linearGradient id="lb1" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#7FA531"/><stop offset="1" stop-color="#557F24"/></linearGradient>
  <linearGradient id="la2" x1="0" y1="1" x2=".6" y2="0"><stop offset="0" stop-color="#5E8F2C"/><stop offset="1" stop-color="#A6C64C"/></linearGradient>
  <linearGradient id="lb2" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#4E7D26"/><stop offset="1" stop-color="#2F5A1D"/></linearGradient>
  <linearGradient id="la3" x1="0" y1="1" x2=".6" y2="0"><stop offset="0" stop-color="#355A1E"/><stop offset="1" stop-color="#6E9238"/></linearGradient>
  <linearGradient id="lb3" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#2C4D1A"/><stop offset="1" stop-color="#1D3613"/></linearGradient>
  <symbol id="lv1" viewBox="0 -8 20 16" overflow="visible"><path d="M0 0C1.6 -3.6 7.6 -7.6 12.6 -5.8C16.2 -4.4 18.6 -1.9 20 0Z" fill="url(#la1)"/><path d="M0 0C2 3.8 7.8 7 12.8 5.3C16.4 4 18.6 1.7 20 0Z" fill="url(#lb1)"/><path d="M.6 0Q10 -.7 19.2 0" fill="none" stroke="rgba(240,248,196,.6)" stroke-width=".55"/></symbol>
  <symbol id="lv2" viewBox="0 -8 20 16" overflow="visible"><path d="M0 0C1.6 -3.6 7.6 -7.6 12.6 -5.8C16.2 -4.4 18.6 -1.9 20 0Z" fill="url(#la2)"/><path d="M0 0C2 3.8 7.8 7 12.8 5.3C16.4 4 18.6 1.7 20 0Z" fill="url(#lb2)"/><path d="M.6 0Q10 -.7 19.2 0" fill="none" stroke="rgba(214,232,160,.42)" stroke-width=".5"/></symbol>
  <symbol id="lv3" viewBox="0 -8 20 16" overflow="visible"><path d="M0 0C1.6 -3.6 7.6 -7.6 12.6 -5.8C16.2 -4.4 18.6 -1.9 20 0Z" fill="url(#la3)"/><path d="M0 0C2 3.8 7.8 7 12.8 5.3C16.4 4 18.6 1.7 20 0Z" fill="url(#lb3)"/><path d="M.6 0Q10 -.7 19.2 0" fill="none" stroke="rgba(170,200,120,.3)" stroke-width=".45"/></symbol>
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

  /* ---- Ranken: setzen im Bild an (wo im Video Ranken hängen) und fallen durchgehend am Rand der ganzen Seite hinunter ---- */
  const NS = 'http://www.w3.org/2000/svg';
  const layer = document.createElement('div');
  layer.className = 'vines';
  layer.setAttribute('aria-hidden', 'true');
  main.appendChild(layer);
  const gbg = hero.querySelector('.g-bg');
  let vSegs = [], vLeaves = [], vTds = [], sLo = 0, lLo = 0, tLo = 0, vFront = 0, builtW = 0, builtH = 0, intro = 0;
  const tdIO = new IntersectionObserver((list) => { for (const e of list) e.target.classList.toggle('vis', e.isIntersecting); });

  const leaf = (x, y, ang, sc, v, cls = 'lf') =>
    `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${ang.toFixed(0)}) scale(${sc.toFixed(2)})"><g class="${cls}"><use href="#lv${v}" width="20" height="16" y="-8"/></g></g>`;
  const smooth = (pts, ox = 0, oy = 0) => {
    let d = `M${(pts[0][0] + ox).toFixed(1)} ${(pts[0][1] + oy).toFixed(1)}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const mx = (pts[i][0] + pts[i + 1][0]) / 2 + ox, my = (pts[i][1] + pts[i + 1][1]) / 2 + oy;
      d += `Q${(pts[i][0] + ox).toFixed(1)} ${(pts[i][1] + oy).toFixed(1)} ${mx.toFixed(1)} ${my.toFixed(1)}`;
    }
    const e = pts[pts.length - 1];
    return d + `L${(e[0] + ox).toFixed(1)} ${(e[1] + oy).toFixed(1)}`;
  };
  // Farbton nach Licht: oben und links heller, im Schatten dunkler
  const tone = (R, x, w, lit) => { const r = R() + lit * 0.35 - (x / w) * 0.15; return r > 0.72 ? 1 : r > 0.32 ? 2 : 3; };

  // Kurze Seitenranke, die vom Hauptstrang herabhängt und leise pendelt
  function tendril(R, L, small) {
    const pts = [], amp = 3 + R() * (small ? 4 : 8), ph = R() * 6.28, drift = (R() - 0.5) * (small ? 8 : 16);
    for (let t = 0; t <= L; t += 6) { const u = t / L; pts.push([amp * Math.sin(u * 2.4 + ph) * u + drift * u * u, t]); }
    const minX = Math.min(...pts.map((p) => p[0])), maxX = Math.max(...pts.map((p) => p[0]));
    const pad = small ? 18 : 26, W = Math.ceil(maxX - minX + pad * 2), H = Math.ceil(L + pad), ox = pad - minX;
    let html = `<path class="st" d="${smooth(pts, ox)}" stroke="#4F5E25" stroke-width="${small ? 1 : 1.3}"/>`;
    let t = 6 + R() * 6, side = R() < 0.5 ? -1 : 1;
    while (t < L - 3) {
      const p = pts[Math.min(pts.length - 1, Math.round(t / 6))];
      const sc = (small ? 0.62 : 0.85) * (0.55 + 0.45 * Math.sqrt(1 - t / L)) * (0.8 + R() * 0.4);
      html += leaf(p[0] + ox, t, 90 + side * (35 + R() * 35), sc, tone(R, 0, 1, 0.2), 'lf on');
      side = -side; t += (small ? 7 : 9) + R() * 6;
    }
    const e = pts[pts.length - 1];
    html += leaf(e[0] + ox, L, 90, small ? 0.4 : 0.55, 1, 'lf on');
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'td');
    svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.innerHTML = html;
    return { svg, ox: pts[0][0] + ox };
  }

  function buildVines(first) {
    const w = main.clientWidth, H = main.offsetHeight;
    builtW = w; builtH = H;
    layer.style.height = H + 'px';
    layer.textContent = '';
    tdIO.disconnect();
    vSegs = []; vLeaves = []; vTds = []; sLo = lLo = tLo = 0;
    const small = w < 760;
    const R = rng(31);
    const gutter = Math.min(64, Math.max(20, w * 0.044));
    const margin = (w - Math.min(w, 1360)) / 2;
    const band = small ? Math.max(12, gutter * 0.75) : Math.min(210, margin + gutter * 0.9);
    const heroH = hero.offsetHeight;
    const tight = small || band < 130;   // wenig Rand: Blätter hängen nach unten statt in den Text

    // Wo liegt das Bild? (object-fit: cover auf 2560 x 1920 bzw. 1080 x 1920)
    const bw = gbg.offsetWidth, bh = gbg.offsetHeight;
    const iw = tall ? 1080 : 2560, ih = 1920, isc = Math.max(bw / iw, bh / ih);
    const ix = (fx) => (bw - iw * isc) / 2 + fx * iw * isc, iy = (fy) => (bh - ih * isc) / 2 + fy * ih * isc;
    // Karten im Hero nicht überdecken
    const fl = [...hero.querySelectorAll('.float')].map((e) => e.getBoundingClientRect());
    const mt = main.getBoundingClientRect().top;
    const cardL = Math.min(...fl.map((r) => r.left)), cardR = Math.max(...fl.map((r) => r.right)), cardB = Math.max(...fl.map((r) => r.bottom)) - mt;

    // Ansatzpunkte: auf dem Desktop an den Ranken der Höhlenwände, am Handy unten in den Ecken des Bildes
    const starts = tall || small
      ? [[-1, 0.035, 0], [-1, 0.012, 1], [1, 0.965, 0], [1, 0.988, 1]].map(([side, fx, k]) => [side, w * fx, Math.max(cardB - 40, heroH * 0.7) + k * 50])
      : [[-1, 0.145, 0.40], [-1, 0.06, 0.52], [-1, 0.105, 0.63], [1, 0.915, 0.42], [1, 0.965, 0.5], [1, 0.885, 0.61]].map(([side, fx, fy]) => {
          let x = ix(fx);
          x = side < 0 ? Math.min(x, cardL - 24) : Math.max(x, cardR + 24);
          return [side, Math.max(4, Math.min(w - 4, x)), Math.min(iy(fy), heroH * 0.8)];
        });

    const CH = 1600;   // in Bänder teilen, damit der Browser nur kleine Flächen neu zeichnet
    const chunks = [];
    const chunk = (y) => { const k = Math.max(0, Math.floor(y / CH)); return (chunks[k] ||= { k, html: [] }); };
    const fadeIn = (y, y0) => clamp((y - y0) / 260);   // aus dem Bild heraus einblenden

    starts.forEach(([side, sx, sy], vi) => {
      const edge = (d) => (side < 0 ? d : w - d);
      const target = small ? 4 + (vi % 2) * 4 + R() * 2 : band * (0.22 + 0.6 * ((vi % 3) / 2) * (0.7 + R() * 0.3));
      const la = 340 + R() * 420, lb = 150 + R() * 90, pa = R() * 6.28, pb = R() * 6.28;
      const aa = small ? 3 : band * 0.28, ab = small ? 1.5 : band * 0.12;
      const settle = Math.max(heroH - sy, 0) + 380 + R() * 200;
      const pts = [];
      for (let y = sy; y <= H + 10; y += 8) {
        const u = clamp((y - sy) / settle); const e = u * u * (3 - 2 * u);
        const wob = (aa * Math.sin((y - sy) / la * 6.28 + pa) + ab * Math.sin((y - sy) / lb * 6.28 + pb)) * Math.min(1, (y - sy) / 220);
        const d = Math.max(3, Math.min(small ? 11 : band * 1.15, target + wob));
        const xs = (side < 0 ? sx : w - sx) * (1 - e) + d * e;   // vom Ansatz im Bild zum Rand
        pts.push([edge(xs), y]);
      }
      // Stiel in Stücken, damit er mit dem Scrollen wachsen kann
      for (let i = 0; i < pts.length - 1; i += 10) {
        const part = pts.slice(i, Math.min(pts.length, i + 11));
        const y0 = part[0][1];
        const op = fadeIn(y0, sy);
        const c = chunk(y0);
        const id = vSegs.length;
        c.html.push(`<path class="st" data-s="${id}" pathLength="1" d="${smooth(part, 0, -c.k * CH)}" stroke="#4A5823" stroke-width="${small ? 1.3 : 1.8}" style="stroke-dasharray:1 1;stroke-dashoffset:1;opacity:${op.toFixed(2)}"/>`);
        vSegs.push({ id, y0, span: part[part.length - 1][1] - y0, f: 0 });
      }
      // Blätter: wechselständig, hängend; gelegentlich ein kleiner Büschel
      let t = sy + 6, alt = 1;
      while (t < H - 10) {
        const i = Math.min(pts.length - 2, Math.round((t - sy) / 8));
        const [x, y] = pts[i], [x2, y2] = pts[i + 1];
        const a = Math.atan2(y2 - y, x2 - x) * 57.3;
        const op = fadeIn(y, sy);
        const lit = clamp(1 - y / (heroH * 2.2));
        const n = R() < 0.14 ? 3 : R() < 0.3 ? 2 : 1;
        for (let k = 0; k < n; k++) {
          const sc = (small ? 0.6 : 1.0) * (0.75 + R() * 0.55) * (k ? 0.8 : 1);
          const inward = alt === side && tight;
          const ang = a + alt * (inward ? 12 + R() * 16 : 32 + R() * 40) + (k && !inward ? (R() - 0.5) * 60 : 0);
          const c = chunk(y);
          const id = vLeaves.length;
          c.html.push(`<g transform="translate(${x.toFixed(1)} ${(y - c.k * CH).toFixed(1)}) rotate(${ang.toFixed(0)}) scale(${sc.toFixed(2)})"${op < 1 ? ` opacity="${op.toFixed(2)}"` : ''}><g class="lf" data-l="${id}"><use href="#lv${tone(R, side < 0 ? x : w - x, w, lit)}" width="20" height="16" y="-8"/></g></g>`);
          vLeaves.push({ id, y });
          alt = -alt;
        }
        t += (small ? 11 : 13) + R() * (small ? 8 : 11);
      }
      // Seitenranken hängen ab und zu herab
      let nt = sy + Math.max(160, heroH - sy) + R() * 200;
      while (nt < H - 120) {
        const i = Math.min(pts.length - 1, Math.round((nt - sy) / 8));
        const [x, y] = pts[i];
        const td = tendril(R, (small ? 36 : 60) + R() * (small ? 60 : 130), small);
        td.svg.style.left = (x - td.ox).toFixed(1) + 'px';
        td.svg.style.top = y.toFixed(1) + 'px';
        td.svg.style.setProperty('--ox', td.ox.toFixed(1) + 'px');
        td.svg.style.setProperty('--t', (4 + R() * 3.5).toFixed(2) + 's');
        td.svg.style.setProperty('--dl', (-R() * 6).toFixed(2) + 's');
        td.svg.style.setProperty('--a', (1.4 + R() * 2.2).toFixed(2) + 'deg');
        td.svg.style.opacity = '0';
        td.svg.style.transition = 'opacity 900ms ease';
        vTds.push({ el: td.svg, y });
        nt += (small ? 360 : 300) + R() * 320;
      }
    });

    const frag = document.createDocumentFragment();
    for (const c of chunks) {
      if (!c) continue;
      const svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('class', 'vc');
      const ch = Math.min(CH, H - c.k * CH + 40);
      svg.setAttribute('width', w); svg.setAttribute('height', ch);
      svg.setAttribute('viewBox', `0 0 ${w} ${ch}`);
      svg.style.top = c.k * CH + 'px';
      svg.innerHTML = c.html.join('');
      frag.appendChild(svg);
    }
    for (const t of vTds) { frag.appendChild(t.el); tdIO.observe(t.el); }
    layer.appendChild(frag);
    // Elemente einsammeln, nach Höhe sortiert
    const sEl = layer.querySelectorAll('.st[data-s]'), lEl = layer.querySelectorAll('.lf[data-l]');
    for (const el of sEl) vSegs[+el.dataset.s].el = el;
    for (const el of lEl) vLeaves[+el.dataset.l].el = el;
    vSegs.sort((a, b) => a.y0 - b.y0); vLeaves.sort((a, b) => a.y - b.y); vTds.sort((a, b) => a.y - b.y);
    vFront = 0;
    if (calm.matches) growVines(H + 100); else if (!first) growVines(null);
  }

  // Die Ranken fallen mit dem Scrollen weiter herunter; was gewachsen ist, bleibt
  function growVines(force) {
    const target = force != null ? force : scrollY + innerHeight * 0.92;
    const f = Math.max(vFront, intro ? Math.min(target, intro) : target);
    if (f <= vFront && force == null) return;
    vFront = f;
    while (sLo < vSegs.length && vSegs[sLo].f === 1) sLo++;
    for (let j = sLo; j < vSegs.length && vSegs[j].y0 < vFront; j++) {
      const sg = vSegs[j];
      if (sg.f === 1) continue;
      const v = clamp((vFront - sg.y0) / Math.max(1, sg.span));
      if (v !== sg.f) { sg.f = v; sg.el.style.strokeDashoffset = 1 - v; }
    }
    while (lLo < vLeaves.length && vLeaves[lLo].y < vFront - 6) vLeaves[lLo++].el.classList.add('on');
    while (tLo < vTds.length && vTds[tLo].y < vFront - 10) vTds[tLo++].el.style.opacity = '1';
  }
  function placeVines() { if (Math.abs(main.offsetHeight - builtH) > 40) buildVines(); }

  // Beim Laden fallen die Ranken aus dem Bild bis zum unteren Rand des Fensters
  function introFall() {
    if (calm.matches) return;
    const startY = Math.min(...vSegs.map((s) => s.y0));
    const end = scrollY + innerHeight * 0.92, t0 = performance.now(), dur = 2200;
    intro = startY;
    (function step(now) {
      const u = clamp((now - t0) / dur), e = 1 - Math.pow(1 - u, 3);
      intro = startY + (end - startY) * e;
      growVines(null);
      if (u < 1) requestAnimationFrame(step); else { intro = 0; growVines(null); }
    })(t0);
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
    growVines(null);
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
  buildVines(true);
  introFall();
  animState();
  videoState();
  frame();
})();
</script>
"""
rep('</body>', JS + '</body>')
open(OUT, 'w').write(s)
print('ok', OUT, len(s))
