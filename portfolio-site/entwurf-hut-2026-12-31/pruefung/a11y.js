// Barrierefreiheit mit axe-core (WCAG 2.2 A/AA, Best Practices): Live-Stand gegen Entwurf ohne Hero,
// je am Anfang (Intro), am Ende des Flugs und am Anfang der Seite. Urwald echt von Cloudflare Pages.
// Aufruf aus dem Ordner entwurf-hut-2026-12-31 (axe-core im NODE_PATH): CHROME=/pfad/zu/chrome node pruefung/a11y.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const E = path.resolve(__dirname, '..');
const CSP = fs.readFileSync(path.join(E, 'basis-live/htaccess-neu.txt'), 'utf8').match(/Content-Security-Policy "([^"]+)"/)[1];
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const out = {};
  for (const [ansicht, opt] of [['desktop', { viewport: { width: 1440, height: 900 } }], ['handy', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }]]) {
    for (const seite of ['live', 'entwurf']) {
      const ctx = await b.newContext({ ...opt, locale: 'de-CH' });
      const p = await ctx.newPage();
      const html = fs.readFileSync(path.join(E, seite === 'live' ? 'basis-live/index.html' : 'index.html'));
      await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', headers: { 'content-security-policy': CSP }, body: html }));
      await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await pause(2500);
      await p.addScriptTag({ content: axeSource });
      for (const stelle of ['anfang', 'ende', 'seite']) {
        if (stelle === 'ende') { await p.click('#uw-vor'); await pause(3000); }
        if (stelle === 'seite') { await p.click('#uw-weiter'); await pause(2500); }
        const v = await p.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] }, resultTypes: ['violations'] })).violations.map((x) => `${x.id} (${x.impact}): ${x.nodes.length} Stellen, z. B. ${x.nodes[0].target.join(' ')}`));
        out[`${ansicht} ${seite} ${stelle}`] = v;
        console.log(`${ansicht} ${seite} ${stelle}: ${v.length} Verstösse${v.length ? '\n    ' + v.join('\n    ') : ''}`);
      }
      await ctx.close();
    }
  }
  await b.close();
  fs.writeFileSync(path.join(E, 'pruefung/roh/a11y.json'), JSON.stringify(out, null, 1));
})();
