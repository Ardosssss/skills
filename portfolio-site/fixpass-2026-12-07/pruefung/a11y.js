// Barrierefreiheit mit axe-core (WCAG 2.2 A/AA und Best Practices) auf Startseite und QV-Seite
// Aufruf aus dem Ordner fixpass-2026-12-07:
//   NODE_PATH=<Ordner mit node_modules von axe-core> node pruefung/a11y.js [live|patch|option]
//   live = Dateien vom Server; patch bzw. option = Startseite aus patch/ bzw. option-kontrast/, alles andere vom Server
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');

const E = path.resolve(__dirname, '..');
const MODE = process.argv[2] || 'live';
const PAGES = [['start', 'https://ardit.ch/'], ['qv', 'https://ardit.ch/projekte/qv-assistent/']];
const VIEWS = [
  ['desktop', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }],
  ['390', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }],
];
const MOTION = ['reduce', 'no-preference'];

(async () => {
  const browser = await chromium.launch();
  const out = {};
  for (const [pname, url] of PAGES) {
    for (const [vname, vopt] of VIEWS) {
      for (const motion of MOTION) {
        const ctx = await browser.newContext({ ...vopt, locale: 'de-CH', reducedMotion: motion });
        const page = await ctx.newPage();
        const FILE = { patch: 'patch/index.html', option: 'option-kontrast/index.html' }[MODE];
        if (FILE && pname === 'start') {
          const body = fs.readFileSync(path.join(E, FILE));
          await page.route(url, (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body }));
        }
        await page.goto(url, { waitUntil: 'load', timeout: 90000 });
        await page.waitForTimeout(1200);
        const h = await page.evaluate(() => document.documentElement.scrollHeight);
        for (let y = 0; y <= h; y += 700) { await page.evaluate((v) => scrollTo(0, v), y); await page.waitForTimeout(60); }
        await page.evaluate(() => scrollTo(0, 0));
        await page.waitForTimeout(800);
        await page.addScriptTag({ content: axeSource });
        const res = await page.evaluate(async () => {
          const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] }, resultTypes: ['violations', 'incomplete'] });
          const pick = (list) => list.map((v) => ({ id: v.id, impact: v.impact, hilfe: v.help, knoten: v.nodes.map((n) => n.target.join(' ')).slice(0, 8), anzahl: v.nodes.length }));
          return { verstoesse: pick(r.violations), unklar: pick(r.incomplete) };
        });
        out[`${pname}-${vname}-${motion}`] = res;
        console.error(`${pname} ${vname} ${motion}: ${res.verstoesse.length} Verstösse, ${res.unklar.length} unklar`);
        await ctx.close();
      }
    }
  }
  await browser.close();
  fs.mkdirSync(path.join(E, 'pruefung/roh'), { recursive: true });
  fs.writeFileSync(path.join(E, `pruefung/roh/a11y-${MODE}.json`), JSON.stringify(out, null, 1));
  console.log(JSON.stringify(out, null, 1));
})();
