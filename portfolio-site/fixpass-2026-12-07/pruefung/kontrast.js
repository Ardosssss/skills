// Kontrast dort messen, wo axe den Hintergrund nicht bestimmen kann (Bild, Verlauf, Schatten),
// und Kontrast des eingeblendeten Satzes «Was ich mache» an Lesepositionen.
// Messung: Aufnahme mit Text und Aufnahme mit transparenter Schrift (Schatten bleiben). Verglichen werden die
// tatsächlich dargestellten Pixel (Schrift gegen Hintergrund an derselben Stelle), damit auch Überlagerungen
// wie die Sonnenstrahlen zählen. Gewertet werden die deutlich gedeckten Schriftpixel (oberste 30 % der Abweichung).
// Aufruf aus fixpass-2026-12-07:  NODE_PATH=... node pruefung/kontrast.js [live|patch|option]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { PNG } = require('pngjs');

const E = path.resolve(__dirname, '..');
const MODE = process.argv[2] || 'live';
const FILE = { patch: 'patch/index.html', option: 'option-kontrast/index.html' }[MODE];
const TARGETS = ['.hero .hero-specialty', '#machen > .eyebrow', '.sc-cap span', '.projects-head h2 span', '.mailbtn .play'];
const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };


// Kontrast der deutlich gedeckten Schriftpixel: dargestellte Schrift gegen dargestellten Hintergrund
function rendered(withText, noText, box) {
  const W = noText.width, px = [];
  const x0 = box ? box.x : 0, y0 = box ? box.y : 0, x1 = box ? box.x + box.w : W, y1 = box ? box.y + box.h : noText.height;
  for (let y = Math.max(0, y0); y < Math.min(noText.height, y1); y++) for (let x = Math.max(0, x0); x < Math.min(W, x1); x++) {
    const i = (y * W + x) * 4;
    const d = Math.abs(withText.data[i] - noText.data[i]) + Math.abs(withText.data[i + 1] - noText.data[i + 1]) + Math.abs(withText.data[i + 2] - noText.data[i + 2]);
    if (d > 24) px.push([d, i]);
  }
  if (!px.length) return [];
  px.sort((a, b) => b[0] - a[0]);
  const core = px.slice(0, Math.max(5, Math.floor(px.length * 0.3)));
  return core.map(([, i]) => ratio([withText.data[i], withText.data[i + 1], withText.data[i + 2]], [noText.data[i], noText.data[i + 1], noText.data[i + 2]])).sort((x, y) => x - y);
}

(async () => {
  const b = await chromium.launch();
  const out = {};
  for (const [name, opt] of [['desktop', { viewport: { width: 1440, height: 900 } }], ['390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }]]) {
    const ctx = await b.newContext({ ...opt, reducedMotion: 'reduce', deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    if (FILE) { const body = fs.readFileSync(path.join(E, FILE)); await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body })); }
    await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await p.waitForTimeout(1500);
    const rows = [];
    for (const sel of TARGETS) {
      // sichtbares Exemplar wählen (bei .sc-cap ist nur ein Begriff eingeblendet)
      const idx = await p.evaluate((s) => [...document.querySelectorAll(s)].findIndex((e) => { const cs = getComputedStyle(e); return e.getClientRects().length && cs.visibility !== 'hidden' && parseFloat(cs.opacity) > 0.9; }), sel);
      if (idx < 0) { rows.push({ sel, ergebnis: 'nicht sichtbar' }); continue; }
      const el = p.locator(sel).nth(idx);
      await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(700);
      const info = await el.evaluate((e) => { const cs = getComputedStyle(e); let o = 1, x = e; while (x) { o *= parseFloat(getComputedStyle(x).opacity); x = x.parentElement; } return { color: cs.color, fs: parseFloat(cs.fontSize), fw: parseInt(cs.fontWeight, 10), o, text: e.innerText.trim().slice(0, 40) }; });
      const bx = await el.boundingBox();
      const clip = { x: Math.max(0, bx.x), y: Math.max(0, bx.y), width: Math.min(bx.width, opt.viewport.width - Math.max(0, bx.x)), height: Math.min(bx.height, opt.viewport.height - Math.max(0, bx.y)) };
      const withText = PNG.sync.read(await p.screenshot({ clip }));
      await el.evaluate((e) => { e.dataset.kOld = e.getAttribute('style') || ''; e.style.setProperty('color', 'transparent', 'important'); e.style.setProperty('-webkit-text-fill-color', 'transparent', 'important'); });
      await p.waitForTimeout(120);
      const noText = PNG.sync.read(await p.screenshot({ clip }));
      await el.evaluate((e) => e.setAttribute('style', e.dataset.kOld));
      const rs = rendered(withText, noText);
      const large = info.fs >= 24 || (info.fs >= 18.66 && info.fw >= 700);
      const need = large ? 3 : 4.5;
      const p5 = rs[Math.floor(rs.length * 0.05)], med = rs[Math.floor(rs.length / 2)];
      rows.push({ sel, text: info.text, schrift: `${info.fs}px/${info.fw}`, farbe: info.color, noetig: need, p5: +p5.toFixed(2), median: +med.toFixed(2), ok: p5 >= need });
    }
    // Satz «Was ich mache»: Anteil der sichtbaren Wörter unter 3:1, wenn die Satzmitte in der Bildmitte steht
    const st = await p.evaluate(() => { const s = document.getElementById('statement'); const r = s.getBoundingClientRect(); return { top: r.top + scrollY, h: r.height }; });
    await p.evaluate((v) => scrollTo(0, v), Math.max(0, st.top + st.h / 2 - opt.viewport.height / 2)); await p.waitForTimeout(600);
    const full = { x: 0, y: 0, width: opt.viewport.width, height: opt.viewport.height };
    const boxes = await p.evaluate(() => [...document.querySelectorAll('#statement span')].map((w) => { const r = w.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), t: w.textContent }; }).filter((r) => r.y + r.h > 0 && r.y < innerHeight));
    const shotA = PNG.sync.read(await p.screenshot({ clip: full }));
    await p.evaluate(() => { const s = document.getElementById('statement'); s.dataset.kOld = s.getAttribute('style') || ''; s.style.setProperty('color', 'transparent', 'important'); });
    await p.waitForTimeout(120);
    const shotB = PNG.sync.read(await p.screenshot({ clip: full }));
    await p.evaluate(() => { const s = document.getElementById('statement'); s.setAttribute('style', s.dataset.kOld); });
    const per = boxes.map((bx) => { const r = rendered(shotA, shotB, bx); return { t: bx.t, med: r.length ? r[Math.floor(r.length / 2)] : 0 }; });
    const low = per.filter((w) => w.med < 3);
    rows.push({ sel: '#statement span (Satzmitte = Bildmitte, dargestellt)', gesamt: boxes.length, unter_3zu1: low.length, schwaechste: per.sort((a, b) => a.med - b.med).slice(0, 4).map((w) => `${w.t} ${w.med.toFixed(2)}`), ok: low.length === 0 });
    out[name] = rows;
    await ctx.close();
  }
  await b.close();
  fs.mkdirSync(path.join(E, 'pruefung/roh'), { recursive: true });
  fs.writeFileSync(path.join(E, `pruefung/roh/kontrast-${MODE}.json`), JSON.stringify(out, null, 1));
  for (const [k, rows] of Object.entries(out)) for (const r of rows) console.log(k, JSON.stringify(r));
})();
