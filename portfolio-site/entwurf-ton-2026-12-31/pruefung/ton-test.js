// Prüft den Ton im Urwald-Intro: Knopf «Ton an», Ton folgt dem Flug, leise Schleife beim Anhalten,
// Ruheschleife am Ende, still ausserhalb des Bildes. Mit Prüfton (Tonhöhe = 300 Hz + 20 Hz je Sekunde Filmzeit)
// lässt sich an der Tonhöhe ablesen, welche Filmstelle zu hören ist.
// - https://ardit.ch/ = Startseite ohne Hero (../entwurf-hut-2026-12-31/index.html) mit der Live-Sicherheitsregel
// - intro.js und intro.css aus dem lokalen Zweig «ton» von ardit-urwald (URWALD), film/ton.js aus TON_DATEI,
//   alles andere echt von https://ardit-urwald.pages.dev/
// Aufruf aus dem Ordner entwurf-ton-2026-12-31:
//   URWALD=/pfad/zu/ardit-urwald TON_DATEI=/pfad/zu/ton.js CHROME=/pfad/zu/chrome node pruefung/ton-test.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const E = path.resolve(__dirname, '..');
const URWALD = process.env.URWALD || path.resolve(E, '../../../ardit-urwald');
const TON_DATEI = process.env.TON_DATEI || path.join(URWALD, 'film/ton.js');
const PRUEFTON = process.env.PRUEFTON !== '0';   // 0 = echter Ton: nur Pegel prüfen, nicht die Tonhöhe
const HTML = fs.readFileSync(path.join(E, '../entwurf-hut-2026-12-31/index.html'));
const CSP = fs.readFileSync(path.join(E, '../entwurf-hut-2026-12-31/basis-live/htaccess-neu.txt'), 'utf8').match(/Content-Security-Policy "([^"]+)"/)[1];
const LOKAL = { 'intro.js': path.join(URWALD, 'intro.js'), 'intro.css': path.join(URWALD, 'intro.css'), 'film/ton.js': TON_DATEI };
const TYP = { '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
let fehler = 0, anzahl = 0;
function melde(ok, name, wert) {
  anzahl++; if (!ok) fehler++;
  console.log(`${ok ? 'ok    ' : 'FEHLER'} ${name}${wert !== undefined ? `: ${typeof wert === 'string' ? wert : JSON.stringify(wert)}` : ''}`);
}

async function seite(browser, opt, motion = 'no-preference') {
  const ctx = await browser.newContext({ ...opt, deviceScaleFactor: 1, reducedMotion: motion, locale: 'de-CH' });
  const p = await ctx.newPage();
  const log = [];
  p.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message/.test(m.text())) log.push(`${m.type()}: ${m.text().slice(0, 160)}`); });   // Treiberhinweise der Software-Grafik im Testbrowser zählen nicht
  p.on('pageerror', (e) => log.push(String(e)));
  await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', headers: { 'content-security-policy': CSP }, body: HTML }));
  for (const [rel, datei] of Object.entries(LOKAL)) await p.route(`https://ardit-urwald.pages.dev/${rel}`, (r) => r.fulfill({ status: 200, contentType: TYP[path.extname(datei)], body: fs.readFileSync(datei) }));
  await p.goto('https://ardit.ch/', { waitUntil: 'domcontentloaded', timeout: 90000 });
  let m; const t0 = Date.now();
  do { await pause(150); m = await p.evaluate(() => window.URWALD && window.URWALD.mess ? window.URWALD.mess.bilder : 0); } while (m <= 0 && Date.now() - t0 < 30000);
  return { ctx, p, log };
}
// Ton messen: Pegel und Tonhöhe am Ausgang, dazu Kamera- und Stimmen-Zustand
const messen = (p) => p.evaluate(() => {
  const T = window.URWALD.ton, an = window.__an;
  const r = { gain: +T.master.gain.value.toFixed(3), zustand: T.ctx.state, kamera: +T.zeit().toFixed(2), stimme: T.stimme, takt: T.ctx.currentTime };
  if (an) {
    const d = new Float32Array(an.frequencyBinCount); an.getFloatFrequencyData(d);
    const hz = T.ctx.sampleRate / an.fftSize; let best = -Infinity, bi = 0;
    for (let i = Math.floor(250 / hz); i < Math.ceil(1300 / hz); i++) if (d[i] > best) { best = d[i]; bi = i; }
    r.db = +best.toFixed(1); r.hz = +(bi * hz).toFixed(1); r.tonzeit = +((bi * hz - 300) / 20).toFixed(2);
    const td = new Float32Array(an.fftSize); an.getFloatTimeDomainData(td); let q = 0; for (const x of td) q += x * x;
    r.rms = +(10 * Math.log10(q / td.length + 1e-12)).toFixed(1);   // Effektivpegel in dBFS
  }
  return r;
});
async function amEnde(p, ms = 40000) {   // warten, bis die Kamera nach «Zu den Projekten» am letzten Filmbild steht
  const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await p.evaluate(() => window.URWALD.mess.pos >= 2398.5)) return true; await pause(250); } return false;
}
async function tonAn(p) {
  await p.click('#uw-ton');
  const t0 = Date.now(); let txt;
  do { await pause(150); txt = await p.textContent('#uw-ton'); } while (txt !== 'Ton aus' && Date.now() - t0 < 30000);
  await p.evaluate(() => { const T = window.URWALD.ton, a = T.ctx.createAnalyser(); a.fftSize = 16384; a.smoothingTimeConstant = 0; T.master.connect(a); window.__an = a; });
  return txt;
}

(async () => {
  const browser = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  console.log('Browser', await browser.version(), '· Ton:', path.basename(path.dirname(TON_DATEI)) + '/' + path.basename(TON_DATEI), PRUEFTON ? '(Prüfton)' : '(echt)');

  // ---------- Desktop ----------
  {
    console.log('\n== Desktop');
    const { ctx, p, log } = await seite(browser, { viewport: { width: 1440, height: 900 } });
    const k = await p.evaluate(() => { const b = document.getElementById('uw-ton'), r = b.getBoundingClientRect(); return { text: b.textContent, links: Math.round(r.left), oben: Math.round(r.top) }; });
    melde(k.text === 'Ton an' && k.links < 60 && k.oben < 60, 'Knopf «Ton an» oben links, Ton zuerst aus', k);
    melde(await p.evaluate(() => !window.URWALD.ton), 'vor dem Klick kein Ton und nichts geladen');
    const txt = await tonAn(p);
    melde(txt === 'Ton aus', 'nach dem Klick: Ton geladen, Knopf zeigt «Ton aus»');
    // Flug in etwa Echtzeit (rund 60 Filmbilder je Sekunde): Ton soll der Kamera folgen
    await p.mouse.move(700, 450);
    const proben = [];
    const starts = new Set();
    for (let i = 0; i < 90; i++) {
      await p.mouse.wheel(0, 14); await pause(50);
      if (i > 20 && i % 6 === 0) { const m = await messen(p); proben.push(m); if (m.stimme) starts.add(m.stimme.start.toFixed(2)); }
    }
    const flug = proben.filter((m) => m.stimme && m.stimme.art === 'flug');
    const abw = flug.map((m) => Math.abs(m.tonzeit - m.kamera));
    const maxAbw = Math.max(...abw);
    melde(flug.length >= proben.length - 1 && (!PRUEFTON || maxAbw < 0.7), 'Flug: Ton der Stelle, an der die Kamera ist', { proben: proben.length, flug: flug.length, groessteAbweichungSek: PRUEFTON ? +maxAbw.toFixed(2) : 'n/a', neustarts: starts.size });
    melde(flug.every((m) => m.gain > 0.8), 'Flug: volle Lautstärke', flug.map((m) => m.gain).slice(0, 5));
    // Anhalten: leise Schleife um die Stelle
    await pause(1800);
    let m = await messen(p);
    const imFenster = m.stimme && m.kamera >= m.stimme.von - 0.01 && m.kamera <= m.stimme.bis + 0.01;
    melde(m.stimme && m.stimme.art === 'schleife' && imFenster && Math.abs(m.gain - 0.4) < 0.06, 'Anhalten: leise Schleife um diese Stelle', { gain: m.gain, kamera: m.kamera, fenster: m.stimme && [+m.stimme.von.toFixed(2), +m.stimme.bis.toFixed(2)] });
    const schleife = [];
    for (let i = 0; i < 12; i++) { await pause(400); schleife.push(await messen(p)); }
    const draussen = schleife.filter((x) => x.tonzeit < x.stimme.von - 0.4 || x.tonzeit > x.stimme.bis + 0.4);
    melde(!PRUEFTON || draussen.length === 0, 'Schleife: nur Ton aus dem Fenster um die Stelle, 5 s lang', PRUEFTON ? schleife.map((x) => x.tonzeit) : undefined);
    melde(schleife.every((x) => x.rms > -55), 'Schleife: durchgehend hörbar, keine Lücke (Effektivpegel dBFS)', schleife.map((x) => x.rms));
    // Ende: Ruheschleife bei Ardit
    await p.click('#uw-vor'); melde(await amEnde(p), '«Zu den Projekten»: Kamera am letzten Bild'); await pause(2500);
    m = await messen(p);
    const dauer = await p.evaluate(() => window.URWALD.ton.dauer), endeBis = Math.min(dauer - 1, 45.6);   // letzte Sekunden des Tons, ohne dessen Ausblenden
    melde(m.stimme && m.stimme.art === 'schleife' && Math.abs(m.stimme.bis - endeBis) < 0.05 && Math.abs(m.stimme.von - (endeBis - 4)) < 0.05, 'Ende bei Ardit: Schleife aus den letzten Sekunden des Tons', { fenster: m.stimme && [+m.stimme.von.toFixed(2), +m.stimme.bis.toFixed(2)], tonDauer: +dauer.toFixed(2) });
    // Seite verlassen: still; zurück: wieder hörbar
    await p.click('#uw-weiter'); await pause(2000);
    m = await messen(p);
    melde(m.gain < 0.05, 'nach dem Intro: still', m.gain);
    await p.evaluate(() => scrollTo({ top: 5 * innerHeight, behavior: 'instant' })); await pause(2000);
    m = await messen(p);
    melde(m.gain > 0.3, 'zurück im Urwald: wieder hörbar', m.gain);
    // Ausschalten und wieder einschalten
    await p.click('#uw-ton'); await pause(1200);
    m = await messen(p);
    melde(m.gain < 0.02 && m.zustand === 'suspended' && (await p.textContent('#uw-ton')) === 'Ton an', 'Ton aus: still, Audio angehalten', { gain: m.gain, zustand: m.zustand });
    await p.click('#uw-ton'); await pause(1500);
    m = await messen(p);
    melde(m.zustand === 'running' && m.gain > 0.3, 'Ton wieder an', { gain: m.gain, zustand: m.zustand });
    melde(!log.length, 'keine Fehler oder Meldungen (auch keine der Sicherheitsregel)', log.slice(0, 3).join(' | ') || '0');
    await ctx.close();
  }
  // ---------- Handy ----------
  {
    console.log('\n== Handy');
    const { ctx, p, log } = await seite(browser, { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    const r = await p.evaluate(() => { const a = document.getElementById('uw-ton').getBoundingClientRect(), b = document.getElementById('uw-vor').getBoundingClientRect(); return { ton: [Math.round(a.left), Math.round(a.right)], vor: [Math.round(b.left), Math.round(b.right)], ueberlapp: a.right > b.left && a.left < b.right && a.bottom > b.top && a.top < b.bottom }; });
    melde(!r.ueberlapp, 'Handy: «Ton an» und «Zu den Projekten» überlappen nicht', r);
    await p.tap('#uw-ton');
    const t0 = Date.now(); let txt; do { await pause(150); txt = await p.textContent('#uw-ton'); } while (txt !== 'Ton aus' && Date.now() - t0 < 30000);
    await pause(800);
    const m = await p.evaluate(() => ({ zustand: window.URWALD.ton.ctx.state, gain: window.URWALD.ton.master.gain.value }));
    melde(txt === 'Ton aus' && m.zustand === 'running' && m.gain > 0.3, 'Handy: Antippen schaltet den Ton ein', m);
    melde(!log.length, 'keine Fehler', log.slice(0, 3).join(' | ') || '0');
    await ctx.close();
  }
  // ---------- Reduzierte Bewegung: am Ende keine Ruheschleife, Ton-Schleife um die Stelle ----------
  {
    console.log('\n== Reduzierte Bewegung');
    const { ctx, p, log } = await seite(browser, { viewport: { width: 1440, height: 900 } }, 'reduce');
    await tonAn(p);
    await p.click('#uw-vor'); await amEnde(p); await pause(2500);
    const m = await messen(p);
    melde(m.stimme && m.stimme.art === 'schleife' && m.stimme.bis <= 40.01 && m.stimme.von >= 35.9, 'Ende ohne Ruheschleife: leise Schleife vor dem letzten Bild', m.stimme && [+m.stimme.von.toFixed(2), +m.stimme.bis.toFixed(2)]);
    melde(!log.length, 'keine Fehler', log.slice(0, 3).join(' | ') || '0');
    await ctx.close();
  }
  await browser.close();
  console.log(`\n${fehler ? `${fehler} FEHLER` : 'Alles grün'} (${anzahl} Prüfungen)`);
  process.exitCode = fehler ? 1 : 0;
})();
