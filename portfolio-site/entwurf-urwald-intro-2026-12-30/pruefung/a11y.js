// Barrierefreiheit mit axe-core (WCAG 2.2 A/AA und Best Practices): Startseite live gegen Entwurf mit Intro.
// Geprüft wird am Seitenanfang (Intro), am Ende des Flugs (Projektfenster) und am Anfang des Gartens.
// Aufruf aus dem Ordner entwurf-urwald-intro-2026-12-30 (NODE_PATH mit axe-core):
//   URWALD=/pfad/zu/ardit-urwald CHROME=/pfad/zu/chrome node pruefung/a11y.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');

const E = path.resolve(__dirname, '..');
const URWALD = process.env.URWALD || path.resolve(E, '../../../ardit-urwald');
const TYP = { '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png' };
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const ANSICHTEN = { desktop: { viewport: { width: 1440, height: 900 } }, handy: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } };

async function pruefen(p) {
  await p.addScriptTag({ content: axeSource });
  return p.evaluate(async () => {
    const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] }, resultTypes: ['violations'] });
    return r.violations.map((v) => `${v.id} (${v.impact}): ${v.nodes.map((n) => n.target.join(' ')).slice(0, 4).join(', ')}${v.nodes.length > 4 ? ` … ${v.nodes.length}` : ''}`);
  });
}

(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const out = {};
  for (const [ansicht, opt] of Object.entries(ANSICHTEN)) {
    for (const seite of ['live', 'intro']) {
      const ctx = await b.newContext({ ...opt, locale: 'de-CH' });
      const p = await ctx.newPage();
      const html = fs.readFileSync(path.join(E, seite === 'live' ? 'basis-live/index.html' : 'index.html'));
      await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }));
      await p.route('https://ardit-urwald.pages.dev/**', (r) => {
        const f = path.join(URWALD, new URL(r.request().url()).pathname.replace(/^\//, ''));
        return fs.existsSync(f) ? r.fulfill({ status: 200, contentType: TYP[path.extname(f)], body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' });
      });
      await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 });
      await pause(2500);
      const stellen = seite === 'intro' ? ['anfang', 'ende', 'garten'] : ['garten'];
      for (const stelle of stellen) {
        if (stelle === 'ende') { await p.click('#uw-vor'); await pause(3000); }
        if (stelle === 'garten') {
          await p.evaluate(() => scrollTo({ top: document.getElementById('hero').getBoundingClientRect().top + scrollY, behavior: 'instant' }));
          await pause(1500);
        }
        out[`${ansicht} ${seite} ${stelle}`] = await pruefen(p);
        console.log(`${ansicht} ${seite} ${stelle}: ${out[`${ansicht} ${seite} ${stelle}`].length} Verstösse`);
        for (const v of out[`${ansicht} ${seite} ${stelle}`]) console.log('   ', v);
      }
      await ctx.close();
    }
  }
  await b.close();
  fs.writeFileSync(path.join(E, 'pruefung/roh/a11y.json'), JSON.stringify(out, null, 1));
})();
