// Vorschau «Entwurf – nicht live»
// Die neuen Dokumente kommen aus ../neu, alle Bilder, Videos und Skripte unverändert vom Live-Server ardit.ch.
// Das rote Band «Entwurf – nicht live» wird nur in die Aufnahmen eingefügt, nicht in die Dateien.
// Aufruf: node pruefung/vorschau.js   (aus dem Ordner entwurf-seo-2026-12-07, Playwright mit Chromium nötig)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const E = path.resolve(__dirname, '..');
const OUT = path.join(E, 'vorschau');
const RAW = path.join(E, 'pruefung', 'roh');
fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(RAW, { recursive: true });

const PAGE = 'https://ardit.ch/projekte/qv-assistent/';
const HOME = 'https://ardit.ch/';
const NEW_PAGE = fs.readFileSync(path.join(E, 'neu/projekte/qv-assistent/index.html'));
const NEW_HOME = fs.readFileSync(path.join(E, 'neu/index.html'));
const BANNER = '<div id="entwurf-band" style="background:#B42318;color:#fff;font:700 13px/1.4 Arial,sans-serif;letter-spacing:.08em;text-align:center;padding:9px 12px">ENTWURF – NICHT LIVE · Vorschau vom 7.12.2026</div>';

const DESKTOP = { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 };
const PHONE = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true };

async function open(ctx, url, html, log) {
  const page = await ctx.newPage();
  if (html) await page.route(url, (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }));
  page.on('console', (m) => { if (m.type() === 'error') log.push('Konsole: ' + m.text()); });
  page.on('pageerror', (e) => log.push('Skriptfehler: ' + e.message));
  page.on('response', (r) => { if (r.status() >= 400) log.push(`HTTP ${r.status()} ${r.url()}`); });
  page.on('requestfailed', (r) => log.push(`Fehlgeschlagen ${r.url()} (${r.failure() && r.failure().errorText})`));
  await page.goto(url, { waitUntil: 'load', timeout: 90000 });
  await page.waitForTimeout(1500);
  console.error('  geladen', url, html ? '(Entwurf)' : '(live)');
  // einmal ganz durchscrollen, damit verzögert geladene Bilder und eingeblendete Elemente da sind
  const h = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y <= h; y += 700) { await page.evaluate((v) => scrollTo(0, v), y); await page.waitForTimeout(40); }
  await page.evaluate(() => scrollTo(0, 0));
  await page.waitForTimeout(600);
  await Promise.race([page.evaluate(() => Promise.all([...document.images].map((i) => i.decode().catch(() => {})))), page.waitForTimeout(8000)]);
  return page;
}

(async () => {
  const browser = await chromium.launch();
  const report = {};

  // 1) Projektseite, Desktop und 390 px, mit Entwurfsband
  for (const [name, opt] of [['desktop', DESKTOP], ['390', PHONE]]) {
    const ctx = await browser.newContext({ ...opt, locale: 'de-CH' });
    const log = [];
    const page = await open(ctx, PAGE, NEW_PAGE, log);
    await page.evaluate((b) => document.body.insertAdjacentHTML('afterbegin', b), BANNER);
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(RAW, `qv-seite-${name}.png`), fullPage: true });
    report[`projektseite-${name}`] = {
      hoehe: await page.evaluate(() => document.documentElement.scrollHeight),
      breiteUeberlauf: await page.evaluate(() => document.documentElement.scrollWidth - innerWidth),
      h1: await page.evaluate(() => [...document.querySelectorAll('h1')].map((e) => e.innerText.replace(/\s+/g, ' '))),
      bilder: await page.evaluate(() => [...document.images].map((i) => ({ src: i.currentSrc, ok: i.complete && i.naturalWidth > 0, breite: Math.round(i.getBoundingClientRect().width) }))),
      fehler: log,
    };
    await ctx.close();
  }

  // 2) Startseite vorher (live) und nachher (Entwurf), reduzierte Bewegung, ganze Seite + QV-Karte
  for (const [name, opt] of [['desktop', DESKTOP], ['390', PHONE]]) {
    for (const [ver, html] of [['vorher', null], ['nachher', NEW_HOME]]) {
      const ctx = await browser.newContext({ ...opt, locale: 'de-CH', reducedMotion: 'reduce' });
      const log = [];
      const page = await open(ctx, HOME, html, log);
      await page.screenshot({ path: path.join(RAW, `start-${ver}-${name}.png`), fullPage: true });
      const info = page.locator('#p-qv .info');
      await info.scrollIntoViewIfNeeded();
      await page.waitForTimeout(400);
      await info.screenshot({ path: path.join(RAW, `karte-${ver}-${name}.png`) });
      report[`start-${ver}-${name}`] = {
        hoehe: await page.evaluate(() => document.documentElement.scrollHeight),
        knoepfe: await page.evaluate(() => [...document.querySelectorAll('#p-qv .go-wrap a')].map((a) => { const r = a.getBoundingClientRect(); return `${a.innerText.trim()} -> ${a.getAttribute('href')} (${Math.round(r.width)}x${Math.round(r.height)} bei x=${Math.round(r.left)}, y=${Math.round(r.top)})`; })),
        video: await page.evaluate(() => { const v = document.getElementById('gVideo'); return v ? { poster: v.getAttribute('poster'), src: v.currentSrc || v.getAttribute('src') || '', preload: v.preload } : null; }),
        fehler: log,
      };
      await ctx.close();
    }
  }

  // 3) Startseite mit normaler Bewegung (Desktop): QV-Karte so, wie sie beim Scrollen steht
  for (const [ver, html] of [['vorher', null], ['nachher', NEW_HOME]]) {
    const ctx = await browser.newContext({ ...DESKTOP, locale: 'de-CH' });
    const log = [];
    const page = await open(ctx, HOME, html, log);
    const y = await page.evaluate(() => document.getElementById('p-qv').getBoundingClientRect().top + scrollY);
    await page.evaluate((v) => scrollTo(0, v + 40), y);
    await page.waitForTimeout(1500);
    await page.screenshot({ path: path.join(RAW, `karte-bewegt-${ver}-desktop.png`) });
    report[`start-bewegt-${ver}`] = {
      video: await page.evaluate(() => { const v = document.getElementById('gVideo'); return v ? { src: v.currentSrc, bereit: v.readyState, pausiert: v.paused } : null; }),
      fehler: log,
    };
    await ctx.close();
  }

  await browser.close();
  fs.writeFileSync(path.join(RAW, 'vorschau-bericht.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify(report, null, 1));
})();
