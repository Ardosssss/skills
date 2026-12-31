// Prüft die Startseite ohne Garten-Hero: Urwald-Intro, Hut-Abflug im letzten Filmbild, Flug durch die Seite.
// https://ardit.ch/ kommt aus index.html (Entwurf) mit der Sicherheitsregel aus basis-live/htaccess-neu.txt;
// der Urwald kommt echt von https://ardit-urwald.pages.dev/, alles andere vom Live-Server.
// Aufruf aus dem Ordner entwurf-hut-2026-12-31:
//   CHROME=/pfad/zu/chrome node pruefung/hut-test.js [bilder-ordner]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const E = path.resolve(__dirname, '..');
const HTML = fs.readFileSync(path.join(E, 'index.html'));
const CSP = fs.readFileSync(path.join(E, 'basis-live/htaccess-neu.txt'), 'utf8').match(/Content-Security-Policy "([^"]+)"/)[1];
const BILDER = process.argv[2] || '';
const QUELLE = 'https://ardit-urwald.pages.dev/';
const ANSICHTEN = { desktop: { viewport: { width: 1440, height: 900 } }, handy: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } };
const HUT = { x: 957, y: 402, b: 69 };   // wie in index.html
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
let fehler = 0, anzahl = 0;
function melde(ok, name, wert) {
  anzahl++; if (!ok) fehler++;
  console.log(`${ok ? 'ok    ' : 'FEHLER'} ${name}${wert !== undefined ? `: ${typeof wert === 'string' ? wert : JSON.stringify(wert)}` : ''}`);
}

async function seite(browser, ansicht, { quelle = 'ok', motion = 'no-preference', js = true } = {}) {
  const ctx = await browser.newContext({ ...ANSICHTEN[ansicht], deviceScaleFactor: 1, reducedMotion: motion, javaScriptEnabled: js, locale: 'de-CH' });
  const p = await ctx.newPage();
  const log = { konsole: [], fehler: [], status: [] };
  p.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message/.test(m.text())) log.konsole.push(`${m.type()}: ${m.text().slice(0, 160)}`); });   // Treiberhinweise der Software-Grafik im Testbrowser zählen nicht
  p.on('pageerror', (e) => log.fehler.push(String(e)));
  p.on('response', (r) => { if (r.status() >= 400) log.status.push(`${r.status()} ${r.url()}`); });
  await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', headers: { 'content-security-policy': CSP }, body: HTML }));
  if (quelle === 'weg') await p.route(`${QUELLE}**`, (r) => r.abort('internetdisconnected'));
  else if (process.env.URWALD_LOKAL) {   // intro.js und intro.css aus einem lokalen Klon von ardit-urwald (zum Prüfen vor dem Hochladen)
    for (const f of ['intro.js', 'intro.css']) await p.route(`${QUELLE}${f}`, (r) => r.fulfill({ status: 200, contentType: f.endsWith('.js') ? 'text/javascript' : 'text/css', body: fs.readFileSync(path.join(process.env.URWALD_LOKAL, f)) }));
  }
  await p.goto('https://ardit.ch/', { waitUntil: 'domcontentloaded', timeout: 90000 });
  return { ctx, p, log };
}

// Stand lesen: Intro, Hut (Mitte, Breite, Deckkraft), erwarteter Startpunkt aus FILMINFO und Bühne
const lage = (p) => p.evaluate((HUT) => {
  const r = document.documentElement, m = window.URWALD && window.URWALD.mess, F = window.FILMINFO;
  const hat = document.getElementById('hat'), hit = document.getElementById('hatHit'), u = document.getElementById('urwald');
  const hb = hat.getBoundingClientRect(), cs = getComputedStyle(hat);
  let soll = null;
  if (m && m.geladen && F && r.classList.contains('uw-an')) {
    const D = Object.assign({}, F.gemeinsam, F[m.geladen[2]]), b = document.getElementById('uw-buehne').getBoundingClientRect();
    const s = Math.max(b.width / D.breite, b.height / 1080), fx = HUT.x - (1920 - D.breite) / 2;
    soll = { x: b.left + b.width / 2 + (fx - D.breite / 2) * s, y: b.top + b.height / 2 + (HUT.y - 540) * s, w: HUT.b * s,
      ab: u.getBoundingClientRect().top + scrollY + D.weg[D.weg.length - 1][0] * b.height, hoehe: b.height };
  }
  return {
    an: r.classList.contains('uw-an'), gIntro: r.classList.contains('g-intro'), bilder: m ? m.bilder : 0, pos: m ? m.pos : null,
    scrollY: Math.round(scrollY), introEnde: u ? Math.round(u.getBoundingClientRect().bottom + scrollY) : 0,
    hut: { x: hb.left + hb.width / 2, y: hb.top + hb.height / 2, w: hb.width, opacity: +cs.opacity, display: cs.display, tint: hat.style.getPropertyValue('--tint') },
    klick: getComputedStyle(hit).visibility, soll,
    sonne: +getComputedStyle(document.querySelector('.sun')).opacity,
    hero: !!document.getElementById('hero'), h1: (document.querySelector('h1') || {}).textContent,
  };
}, HUT);
const springe = (p, y) => p.evaluate((v) => scrollTo({ top: v, behavior: 'instant' }), Math.round(y));
async function amEnde(p, ms = 40000) {   // warten, bis die Kamera am letzten Filmbild steht (die feine Stufe lädt zuerst)
  const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await p.evaluate(() => window.URWALD.mess.pos >= 2398.5)) return true; await new Promise((r) => setTimeout(r, 250)); } return false;
}
async function bild(p, name) { if (BILDER) await p.screenshot({ path: path.join(BILDER, `${name}.jpg`), type: 'jpeg', quality: 80 }); }

(async () => {
  const browser = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  console.log('Browser', await browser.version());
  if (BILDER) fs.mkdirSync(BILDER, { recursive: true });

  for (const ansicht of ['desktop', 'handy']) {
    console.log(`\n== ${ansicht}`);
    const { ctx, p, log } = await seite(browser, ansicht);
    let l = await lage(p); const t0 = Date.now();
    while (l.bilder <= 0 && Date.now() - t0 < 30000) { await pause(100); l = await lage(p); }
    melde(!l.hero && /Ardit Selimi/.test(l.h1 || ''), 'Garten-Hero weg, H1 «Ardit Selimi …» bleibt (unsichtbar)', l.h1);
    melde(l.an && l.bilder > 0, 'Intro läuft, erstes Filmbild gezeichnet');
    // mitten im Flug: Hut unsichtbar, keine Klickfläche, Sonne und Blüten ruhen
    await springe(p, 6 * l.soll.hoehe); await pause(1500); l = await lage(p);
    melde(l.hut.opacity === 0 && l.klick === 'hidden' && l.gIntro && l.sonne === 0, 'im Flug: Hut unsichtbar, keine Klickfläche, Sonne/Blüten aus', { opacity: l.hut.opacity, klick: l.klick, sonne: l.sonne });
    // letztes Filmbild erreicht: Hut deckungsgleich auf dem Kopf (noch unsichtbar)
    await springe(p, l.soll.ab); await amEnde(p); await pause(1500); l = await lage(p);
    const d = Math.hypot(l.hut.x - l.soll.x, l.hut.y - l.soll.y);
    melde(d < 2 && Math.abs(l.hut.w - l.soll.w) < 2 && l.hut.opacity === 0, 'letztes Filmbild: Hut sitzt auf Ardits Kopf (noch vom Film gezeigt)', { abweichung: +d.toFixed(2), breite: +l.hut.w.toFixed(1), filmbild: Math.round(l.pos) });
    if (BILDER) {   // zur Sichtkontrolle: Hut auf dem Kopf kurz sichtbar machen
      await p.evaluate(() => { document.getElementById('hat').style.opacity = 1; });
      await bild(p, `${ansicht}-0-auf-dem-kopf`);
      await p.evaluate(() => { document.getElementById('hat').style.opacity = 0; });
    }
    // Abheben
    let vorher = l.hut;
    for (const [i, f] of [[1, 0.12], [2, 0.3], [3, 0.5], [4, 0.75]].map(([i, f]) => [i, f])) {
      await springe(p, l.soll.ab + f * l.soll.hoehe); await pause(700);
      const n = await lage(p);
      melde(n.hut.opacity === 1 && Math.hypot(n.hut.x - vorher.x, n.hut.y - vorher.y) > 3, `Hut hebt ab (+${f} Bildschirmhöhen)`, { x: Math.round(n.hut.x), y: Math.round(n.hut.y), breite: Math.round(n.hut.w) });
      vorher = n.hut;
      await bild(p, `${ansicht}-${i}-abheben`);
    }
    // nach dem Intro: Sonne und Blüten wieder da, Hut fliegt mit, Klickfläche da
    await springe(p, l.introEnde + 200); await pause(1500); l = await lage(p);
    melde(!l.gIntro && l.sonne === 1 && l.hut.opacity === 1 && l.klick === 'visible', 'nach dem Intro: Sonne/Blüten da, Hut fliegt mit, Klickfläche da', { sonne: l.sonne, klick: l.klick });
    await bild(p, `${ansicht}-5-garten`);
    // Farbton je Abschnitt
    const farben = new Set();
    for (const id of ['projekte', 'p-hkba', 'p-qv', 'kontakt']) {
      const y = await p.evaluate((i) => { const e = document.getElementById(i); return e ? e.getBoundingClientRect().top + scrollY : null; }, id);
      if (y === null) continue;
      await springe(p, y + 100); await pause(700);
      farben.add((await lage(p)).hut.tint);
    }
    melde(farben.size >= 3, 'Hut wechselt den Farbton je Abschnitt', [...farben]);
    // «Nach oben» (Klick auf den Hut): zurück zum Abflugpunkt, der Hut setzt sich wieder auf den Kopf
    await p.evaluate(() => document.getElementById('hatHit').click());
    await pause(3000); l = await lage(p);
    melde(Math.abs(l.scrollY - l.soll.ab) < 3 && l.hut.opacity === 0, '«Nach oben» führt zum letzten Filmbild, Hut zurück auf dem Kopf', `${l.scrollY} / ${Math.round(l.soll.ab)} px`);
    // Knöpfe im Intro
    await springe(p, 0); await pause(800);
    await p.click('#uw-vor'); await amEnde(p); await pause(1500); l = await lage(p);
    melde(l.hut.opacity === 1, '«Zu den Projekten»: am Ende des Flugs ist der Hut schon abgehoben');
    await p.click('#uw-weiter'); await pause(1800); l = await lage(p);
    const fokus = await p.evaluate(() => document.activeElement.tagName);
    melde(Math.abs(l.scrollY - l.introEnde) < 3 && fokus === 'MAIN', '«Weiter» führt zum Anfang der Seite, Fokus auf dem Inhalt', `${l.scrollY} / ${l.introEnde}`);
    // Sprunglink
    await springe(p, 0); await pause(400);
    await p.focus('.skip'); await p.keyboard.press('Enter'); await pause(4500);
    const proj = await p.evaluate(() => Math.round(document.getElementById('projekte').getBoundingClientRect().top));
    melde(Math.abs(proj - 24) < 30, 'Sprunglink «Zu den Projekten»', `${proj} px`);
    melde(!log.fehler.length && !log.konsole.length && !log.status.length, 'keine Skriptfehler, Konsolenmeldungen oder fehlenden Dateien', [...log.fehler, ...log.konsole, ...log.status].slice(0, 3).join(' | ') || '0');
    await ctx.close();
  }

  // ohne Intro (Quelle nicht erreichbar): Seite beginnt mit «Was ich mache», der Hut fliegt von oben herein
  {
    console.log('\n== ohne Intro');
    const { ctx, p, log } = await seite(browser, 'desktop', { quelle: 'weg' });
    await pause(2000);
    let l = await lage(p);
    const oben = await p.evaluate(() => Math.round(document.getElementById('machen').getBoundingClientRect().top + scrollY));
    melde(!l.an && oben < 60 && l.hut.opacity === 0, 'Seite beginnt mit «Was ich mache», Hut noch nicht da', { oben });
    await springe(p, 0.7 * 900); await pause(900); l = await lage(p);
    melde(l.hut.opacity === 1 && l.hut.y > 0 && !l.gIntro && l.sonne === 1, 'Hut fliegt beim Scrollen von oben herein, Sonne/Blüten da', { y: Math.round(l.hut.y) });
    melde(!log.fehler.length, 'keine Skriptfehler', log.fehler.join(' | ') || '0');
    await ctx.close();
  }
  // reduzierte Bewegung: Intro läuft, kein Hut (wie bisher)
  {
    console.log('\n== reduzierte Bewegung');
    const { ctx, p, log } = await seite(browser, 'desktop', { motion: 'reduce' });
    let l = await lage(p); const t0 = Date.now();
    while (l.bilder <= 0 && Date.now() - t0 < 30000) { await pause(100); l = await lage(p); }
    await springe(p, l.introEnde + 200); await pause(1200); l = await lage(p);
    melde(l.bilder > 0 && l.hut.display === 'none', 'Intro läuft, Hut ausgeblendet wie bisher');
    melde(!log.fehler.length && !log.konsole.length, 'keine Skriptfehler oder Konsolenmeldungen', [...log.fehler, ...log.konsole].join(' | ') || '0');
    await ctx.close();
  }
  // ohne JavaScript
  {
    console.log('\n== ohne JavaScript');
    const { ctx, p } = await seite(browser, 'desktop', { js: false });
    await pause(1000);
    const r = await p.evaluate(() => ({ machen: Math.round(document.getElementById('machen').getBoundingClientRect().top), intro: getComputedStyle(document.getElementById('urwald')).display }));
    melde(r.intro === 'none' && r.machen < 60, 'Intro weg, Seite beginnt mit «Was ich mache»', r);
    await ctx.close();
  }
  await browser.close();
  console.log(`\n${fehler ? `${fehler} FEHLER` : 'Alles grün'} (${anzahl} Prüfungen)`);
  process.exitCode = fehler ? 1 : 0;
})();
