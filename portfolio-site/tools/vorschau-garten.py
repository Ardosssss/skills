#!/usr/bin/env python3
# Baut aus portfolio-site/index.html die Vorschau «Garten»: Höhlengarten-Video im Hero,
# Blütenblätter und Sonnenstrahlen, die durchschimmern.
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
/* ================= Garten: Video im Hero, Blütenblätter, Sonnenlicht ================= */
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
rep('<div class="hat" id="hat"', SUN + '<div class="hat" id="hat"')

JS = r"""
<script>
/* Garten: Video, Blütenblätter, Sonnenlicht */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const hero = document.getElementById('hero');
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
    rT = setTimeout(sizeCanvas, 160);
  }
  addEventListener('resize', onResize);
  document.addEventListener('visibilitychange', animState);
  calm.addEventListener('change', animState);

  sizeCanvas();
  animState();
  videoState();
  frame();
})();
</script>
"""
rep('</body>', JS + '</body>')
open(OUT, 'w').write(s)
print('ok', OUT, len(s))
