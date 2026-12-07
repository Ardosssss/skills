// Startseite live gegen Entwurf: Lage und Grösse aller Elemente vergleichen (ohne den neuen Knopf)
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const E = path.resolve(__dirname, '..');
const NEW_HOME = fs.readFileSync(path.join(E, 'neu/index.html'));
(async () => {
  const b = await chromium.launch();
  for (const [name, opt] of [['Desktop 1440', { viewport: { width: 1440, height: 900 } }], ['Handy 390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }]]) {
    const res = {};
    for (const [ver, html] of [['live', null], ['entwurf', NEW_HOME]]) {
      const ctx = await b.newContext({ ...opt, reducedMotion: 'reduce' });
      const p = await ctx.newPage();
      if (html) await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }));
      await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await p.waitForTimeout(1500);
      res[ver] = await p.evaluate(() => {
        scrollTo(0, 0); document.querySelectorAll('.view').forEach((v) => { v.scrollTop = 0; });
        const skip = document.querySelector('a[href="/projekte/qv-assistent/"]');
        return [...document.querySelectorAll('body *')].filter((e) => !(skip && skip.contains(e)))
          .map((e) => { const r = e.getBoundingClientRect(); return `${e.tagName}.${e.className && e.className.baseVal === undefined ? e.className : ''} ${Math.round(r.x)},${Math.round(r.y + scrollY)},${Math.round(r.width)}x${Math.round(r.height)}`; });
      });
      await ctx.close();
    }
    const a = res.live, c = res.entwurf; let diff = [];
    for (let i = 0; i < Math.max(a.length, c.length); i++) if (a[i] !== c[i]) diff.push(`${a[i]}  ≠  ${c[i]}`);
    console.log(`${name}: ${a.length} Elemente live, ${c.length} im Entwurf (ohne neuen Knopf); abweichend: ${diff.length}`);
    diff.slice(0, 12).forEach((d) => console.log('   ', d));
  }
  await b.close();
})();
