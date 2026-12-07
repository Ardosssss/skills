// Variante gegen live vergleichen: Lage aller Elemente, Links, JSON-LD, Konsole, Video, Bewegungsmodus
// Aufruf aus fixpass-2026-12-07:  node pruefung/vergleich.js <Ordner oder index.html der Variante>
// Liegen im Ordner weitere Dateien (z. B. style.css), werden sie unter https://ardit.ch/<Datei> ausgeliefert.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const arg = process.argv[2];
const dir = fs.statSync(arg).isDirectory() ? arg : path.dirname(arg);
const indexFile = fs.statSync(arg).isDirectory() ? path.join(arg, 'index.html') : arg;
const extra = fs.statSync(arg).isDirectory() ? fs.readdirSync(dir).filter((f) => f !== 'index.html') : [];
const TYPES = { '.css': 'text/css', '.js': 'text/javascript' };
const VIEWS = [['Desktop 1440', { viewport: { width: 1440, height: 900 } }], ['Handy 390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }]];

async function load(b, opt, motion, variant) {
  const ctx = await b.newContext({ ...opt, reducedMotion: motion });
  const p = await ctx.newPage();
  const log = [];
  if (variant) {
    await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: fs.readFileSync(indexFile) }));
    for (const f of extra) await p.route(`https://ardit.ch/${f}`, (r) => r.fulfill({ status: 200, contentType: TYPES[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(path.join(dir, f)) }));
  }
  p.on('console', (m) => { if (m.type() === 'error') log.push('Konsole: ' + m.text()); });
  p.on('pageerror', (e) => log.push('Skriptfehler: ' + e.message));
  p.on('requestfailed', (r) => { if (!/garden-.*\.mp4/.test(r.url())) log.push('fehlgeschlagen: ' + r.url()); });
  p.on('response', (r) => { if (r.status() >= 400) log.push(`HTTP ${r.status()} ${r.url()}`); });
  await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 });
  await p.waitForTimeout(1800);
  return { ctx, p, log };
}

(async () => {
  const b = await chromium.launch();
  let problems = 0;
  for (const [name, opt] of VIEWS) {
    const res = {};
    for (const [ver, variant] of [['live', false], ['variante', true]]) {
      // 1) reduzierte Bewegung: Lage aller Elemente, Links, JSON-LD, Klassen am html
      const r1 = await load(b, opt, 'reduce', variant);
      const boxes = await r1.p.evaluate(() => {
        scrollTo(0, 0); document.querySelectorAll('.view').forEach((v) => { v.scrollTop = 0; });
        return [...document.querySelectorAll('body *')].map((e) => { const r = e.getBoundingClientRect(); return `${e.tagName}.${typeof e.className === 'string' ? e.className : ''} ${Math.round(r.x)},${Math.round(r.y + scrollY)},${Math.round(r.width)}x${Math.round(r.height)}`; });
      });
      const links = await r1.p.evaluate(() => [...document.querySelectorAll('a[href]')].map((a) => a.href));
      const ld = await r1.p.evaluate(() => [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => s.textContent).join('\n'));
      const clsReduce = await r1.p.evaluate(() => document.documentElement.className);
      const log1 = r1.log; await r1.ctx.close();
      // 2) normale Bewegung: Video, Klassen, Satz in Wörtern, Blütenblätter-Leinwand
      const r2 = await load(b, opt, 'no-preference', variant);
      await r2.p.evaluate(() => scrollTo(0, 200)); await r2.p.waitForTimeout(1200);
      const motion = await r2.p.evaluate(() => { const v = document.getElementById('gVideo'); const c = document.getElementById('gPetals'); return { video: v ? v.currentSrc : null, klassen: document.documentElement.className, woerter: document.querySelectorAll('#statement span').length, petals: c ? `${c.width}x${c.height}` : null }; });
      const log2 = r2.log; await r2.ctx.close();
      res[ver] = { boxes, links, ld, clsReduce, motion, log: [...log1, ...log2] };
    }
    const a = res.live, v = res.variante;
    const diff = []; for (let i = 0; i < Math.max(a.boxes.length, v.boxes.length); i++) if (a.boxes[i] !== v.boxes[i]) diff.push(`${a.boxes[i]}  ≠  ${v.boxes[i]}`);
    const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);
    const checks = [
      [`Elemente gleich gross und gleich platziert (${a.boxes.length} Elemente)`, diff.length === 0, diff.slice(0, 5).join(' | ')],
      [`Links gleich (${a.links.length})`, same(a.links, v.links), ''],
      ['JSON-LD gleich', a.ld === v.ld, ''],
      [`Reduzierte Bewegung: html-Klassen «${v.clsReduce}»`, a.clsReduce === v.clsReduce, `live «${a.clsReduce}»`],
      [`Normale Bewegung: Video ${v.motion.video}`, a.motion.video === v.motion.video, `live ${a.motion.video}`],
      [`Normale Bewegung: html-Klassen «${v.motion.klassen}», Satz in ${v.motion.woerter} Wörtern, Blüten-Leinwand ${v.motion.petals}`, same({ ...a.motion, video: 0 }, { ...v.motion, video: 0 }), JSON.stringify(a.motion)],
      ['Keine Fehler in Konsole und Netzwerk', v.log.length === 0, v.log.slice(0, 4).join(' | ')],
    ];
    console.log(`== ${name}`);
    for (const [label, ok, info] of checks) { if (!ok) problems++; console.log(`  ${ok ? 'ok    ' : 'PRÜFEN'} ${label}${ok || !info ? '' : ' -> ' + info}`); }
    if (a.log.length) console.log(`  (live selbst: ${a.log.slice(0, 3).join(' | ')})`);
  }
  await b.close();
  console.log(problems ? `${problems} Punkte prüfen` : 'Alles gleich wie live');
  process.exit(problems ? 1 : 0);
})();
