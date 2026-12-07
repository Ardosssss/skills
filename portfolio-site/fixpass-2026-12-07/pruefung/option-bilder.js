// Vorher/Nachher-Ausschnitte für Option B (Kontrast): live gegen option-kontrast/index.html
// Aufruf aus fixpass-2026-12-07:  node pruefung/option-bilder.js && python3 -I pruefung/option-bilder.py
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const E = path.resolve(__dirname, '..');
const OPTION = fs.readFileSync(path.join(E, 'option-kontrast/index.html'));
const SPOTS = [
  // [Name, Ansicht, Selektor, Rand oben, Höhe, Vorbereitung]
  ['satz-desktop', { viewport: { width: 1440, height: 900 } }, '#statement', 'mitte'],
  ['was-ich-mache-390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }, '#machen > .eyebrow', 'oben'],
  ['bildunterschrift-390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }, '.sc-cap', 'element'],
  ['kontaktknopf-desktop', { viewport: { width: 1440, height: 900 } }, '.mailbtn', 'element'],
];
(async () => {
  const b = await chromium.launch();
  fs.mkdirSync(path.join(E, 'pruefung/roh'), { recursive: true });
  for (const [name, opt, sel, how] of SPOTS) {
    for (const ver of ['vorher', 'nachher']) {
      const ctx = await b.newContext({ ...opt, deviceScaleFactor: 2, reducedMotion: 'reduce' });
      const p = await ctx.newPage();
      if (ver === 'nachher') await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: OPTION }));
      await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await p.waitForTimeout(1500);
      const el = p.locator(sel).first();
      const box0 = await el.evaluate((e) => { const r = e.getBoundingClientRect(); return { top: r.top + scrollY, h: r.height }; });
      const vh = opt.viewport.height, vw = opt.viewport.width;
      if (how === 'mitte') await p.evaluate((v) => scrollTo(0, v), box0.top + box0.h / 2 - vh / 2);
      else if (how === 'oben') await p.evaluate((v) => scrollTo(0, v), box0.top - 140);
      else await el.scrollIntoViewIfNeeded();
      await p.waitForTimeout(900);
      const bx = await el.boundingBox();
      const pad = 24;
      const clip = how === 'mitte' ? { x: 0, y: 0, width: vw, height: vh }
        : how === 'oben' ? { x: 0, y: Math.max(0, bx.y - 120), width: vw, height: 300 }
        : { x: Math.max(0, bx.x - pad), y: Math.max(0, bx.y - pad), width: Math.min(vw - Math.max(0, bx.x - pad), bx.width + 2 * pad), height: bx.height + 2 * pad };
      await p.screenshot({ path: path.join(E, `pruefung/roh/option-${name}-${ver}.png`), clip });
      await ctx.close();
      console.log('aufgenommen', name, ver);
    }
  }
  await b.close();
})();
