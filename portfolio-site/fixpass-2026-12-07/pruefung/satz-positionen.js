// Satz «Was ich mache» an mehreren Scrollpositionen: Kontrast jedes ganz sichtbaren Worts über die dargestellten Pixel
// (Sonnenlicht und Strahlen eingerechnet). pos = Lage der Satzmitte in der Bildhöhe (0,2 = oben, 0,7 = unten).
// Aufruf aus fixpass-2026-12-07:  NODE_PATH=... node pruefung/satz-positionen.js [live|option] [reduce|no-preference]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { PNG } = require('pngjs');
const E = path.resolve(__dirname, '..');
const MODE = process.argv[2] || 'live';
const MOTION = process.argv[3] || 'reduce';
const FILE = { option: 'option-kontrast/index.html' }[MODE];
const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
function rendered(withText, noText, box) {
  const W = noText.width, px = [];
  for (let y = Math.max(0, box.y); y < Math.min(noText.height, box.y + box.h); y++) for (let x = Math.max(0, box.x); x < Math.min(W, box.x + box.w); x++) {
    const i = (y * W + x) * 4;
    const d = Math.abs(withText.data[i] - noText.data[i]) + Math.abs(withText.data[i + 1] - noText.data[i + 1]) + Math.abs(withText.data[i + 2] - noText.data[i + 2]);
    if (d > 24) px.push([d, i]);
  }
  if (!px.length) return [];
  px.sort((a, b) => b[0] - a[0]);
  return px.slice(0, Math.max(5, Math.floor(px.length * 0.3))).map(([, i]) => ratio([withText.data[i], withText.data[i + 1], withText.data[i + 2]], [noText.data[i], noText.data[i + 1], noText.data[i + 2]])).sort((x, y) => x - y);
}
(async () => {
  const b = await chromium.launch();
  for (const [name, opt] of [['desktop', { viewport: { width: 1440, height: 900 } }], ['390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }]]) {
    const ctx = await b.newContext({ ...opt, reducedMotion: MOTION, deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    if (FILE) { const body = fs.readFileSync(path.join(E, FILE)); await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body })); }
    await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await p.waitForTimeout(1500);
    const st = await p.evaluate(() => { const s = document.getElementById('statement'); const r = s.getBoundingClientRect(); return { top: r.top + scrollY, h: r.height }; });
    for (const pos of [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]) {
      await p.evaluate((v) => scrollTo(0, v), Math.max(0, st.top + st.h / 2 - opt.viewport.height * pos)); await p.waitForTimeout(700);
      const full = { x: 0, y: 0, width: opt.viewport.width, height: opt.viewport.height };
      const boxes = await p.evaluate(() => [...document.querySelectorAll('#statement span')].map((w) => { const r = w.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), t: w.textContent, o: parseFloat(getComputedStyle(w).opacity) }; }).filter((r) => r.y >= 0 && r.y + r.h <= innerHeight));
      const A = PNG.sync.read(await p.screenshot({ clip: full }));
      await p.evaluate(() => { const s = document.getElementById('statement'); s.dataset.kOld = s.getAttribute('style') || ''; s.style.setProperty('color', 'transparent', 'important'); });
      await p.waitForTimeout(120);
      const B = PNG.sync.read(await p.screenshot({ clip: full }));
      await p.evaluate(() => { const s = document.getElementById('statement'); s.setAttribute('style', s.dataset.kOld); });
      const per = boxes.map((bx) => { const r = rendered(A, B, bx); return { t: bx.t, o: bx.o, med: r.length ? r[Math.floor(r.length / 2)] : 0 }; });
      const low = per.filter((w) => w.med < 3);
      const full1 = per.filter((w) => w.o > 0.99);
      const lowFull = full1.filter((w) => w.med < 3);
      const minFull = full1.slice().sort((a, c) => a.med - c.med)[0];
      console.log(MODE, MOTION, name, `pos ${pos}`, `ganz im Bild ${per.length}`, `unter 3:1 ${low.length}`, `davon voll eingeblendet ${lowFull.length}/${full1.length}`,
        'schwächstes voll eingeblendetes', minFull ? `${minFull.t} ${minFull.med.toFixed(2)}` : '-',
        '| schwächste', per.sort((a, c) => a.med - c.med).slice(0, 3).map((w) => `${w.t} ${w.med.toFixed(2)} (o ${w.o.toFixed(2)})`).join(' | '));
    }
    await ctx.close();
  }
  await b.close();
})();
