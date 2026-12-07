// Schnellansicht der Projektseite (ohne Band), nur zur Kontrolle
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const E = path.resolve(__dirname, '..'); const html = fs.readFileSync(path.join(E, 'neu/projekte/qv-assistent/index.html'));
(async () => { const b = await chromium.launch();
  for (const [n, o] of [['d', { viewport: { width: 1440, height: 900 } }], ['m', { viewport: { width: 390, height: 844 }, isMobile: true, deviceScaleFactor: 2 }]]) {
    const c = await b.newContext(o); const p = await c.newPage();
    await p.route('https://ardit.ch/projekte/qv-assistent/', (r) => r.fulfill({ contentType: 'text/html; charset=utf-8', body: html }));
    await p.goto('https://ardit.ch/projekte/qv-assistent/', { waitUntil: 'load' }); await p.waitForTimeout(800);
    console.log(n, await p.evaluate(() => [...document.querySelectorAll('h1 .sub, h2, h3')].map((e) => `${e.tagName} ${Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight))} Zeilen: ${e.innerText.replace(/\s+/g, ' ')}`).join('\n  ')));
    await p.screenshot({ path: process.argv[2] + `/schnell-${n}.png`, fullPage: false }); await c.close(); }
  await b.close(); })();
