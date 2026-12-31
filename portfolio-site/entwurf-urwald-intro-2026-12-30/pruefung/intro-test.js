// Prüft die Startseite mit Urwald-Intro im Browser.
// - https://ardit.ch/ kommt aus index.html (Entwurf) bzw. basis-live/index.html (Vergleich ohne Intro),
//   alle übrigen Dateien der Seite vom Live-Server.
// - https://ardit-urwald.pages.dev/ wird aus einem lokalen Klon des Repos ardit-urwald bedient (Ordner in URWALD).
// Aufruf aus dem Ordner entwurf-urwald-intro-2026-12-30:
//   URWALD=/pfad/zu/ardit-urwald CHROME=/pfad/zu/chrome node pruefung/intro-test.js [bilder-ordner]
// CHROME: ein Chrome mit H.264 (z. B. Chrome for Testing); ohne CHROME läuft das mitgelieferte Chromium,
// das den Film nicht abspielen kann (dann werden nur Ablauf und Garten geprüft).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const E = path.resolve(__dirname, '..');
const URWALD = process.env.URWALD || path.resolve(E, '../../../ardit-urwald');
const BILDER = process.argv[2] || '';
const QUELLE = 'https://ardit-urwald.pages.dev/';
const ECHT = !!process.env.QUELLE_ECHT;
const CSP = process.env.CSP || '';   // Content-Security-Policy wie auf dem Server (Kopfzeile aus der .htaccess), leer = keine   // 1 = Urwald-Dateien wirklich von Cloudflare Pages holen (nur die Ausfall-Tests fangen ab)
const ENTWURF = fs.readFileSync(path.join(E, 'index.html'));
const BASIS = fs.readFileSync(path.join(E, 'basis-live/index.html'));
const TYP = { '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.webp': 'image/webp', '.png': 'image/png', '.html': 'text/html; charset=utf-8' };
const ANSICHTEN = {
  desktop: { viewport: { width: 1440, height: 900 } },
  handy: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true },
};
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const ergebnisse = [];
let fehler = 0;
function melde(ok, name, wert) {
  if (!ok) fehler++;
  const z = `${ok ? 'ok    ' : 'FEHLER'} ${name}${wert !== undefined ? `: ${typeof wert === 'string' ? wert : JSON.stringify(wert)}` : ''}`;
  ergebnisse.push(z); console.log(z);
}

async function seite(browser, ansicht, { html = ENTWURF, quelle = 'ok', motion = 'no-preference', js = true } = {}) {
  const ctx = await browser.newContext({ ...ANSICHTEN[ansicht], deviceScaleFactor: 1, reducedMotion: motion, javaScriptEnabled: js, locale: 'de-CH' });
  const p = await ctx.newPage();
  const log = { konsole: [], seitenfehler: [], urwaldBytes: 0, urwaldAnfragen: [] };
  p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log.konsole.push(`${m.type()}: ${m.text()}`); });
  p.on('pageerror', (e) => log.seitenfehler.push(String(e)));
  await p.route('https://ardit.ch/', (r) => r.fulfill({ status: 200, contentType: TYP['.html'], headers: CSP ? { 'content-security-policy': CSP } : {}, body: html }));
  if (ECHT && quelle === 'ok') p.on('requestfinished', async (rq) => {
    if (!rq.url().startsWith(QUELLE)) return;
    log.urwaldAnfragen.push(rq.url());
    try { log.urwaldBytes += (await rq.sizes()).responseBodySize; } catch {}
  });
  else await p.route(`${QUELLE}**`, async (r) => {
    const rel = new URL(r.request().url()).pathname.replace(/^\//, '');
    if (quelle === 'weg') return r.abort('internetdisconnected');
    if (quelle === 'ohne-info' && rel === 'film/info.js') return r.fulfill({ status: 404, body: 'nicht da' });
    const datei = path.join(URWALD, rel);
    if (!rel || rel.includes('..') || !fs.existsSync(datei)) return r.fulfill({ status: 404, body: 'nicht da' });
    const body = fs.readFileSync(datei);
    log.urwaldBytes += body.length; log.urwaldAnfragen.push(rel);
    return r.fulfill({ status: 200, contentType: TYP[path.extname(datei)] || 'application/octet-stream', body });
  });
  await p.goto('https://ardit.ch/', { waitUntil: 'domcontentloaded', timeout: 90000 });
  return { ctx, p, log };
}

// Stand des Intros lesen
const lage = (p) => p.evaluate(() => {
  const u = document.getElementById('urwald'), h = document.getElementById('hero'), m = window.URWALD && window.URWALD.mess;
  const b = document.getElementById('uw-buehne'), nav = performance.getEntriesByType('navigation')[0];
  return {
    an: document.documentElement.classList.contains('uw-an'), gIntro: document.documentElement.classList.contains('g-intro'),
    jetzt: Math.round(performance.now()), loadEnde: nav ? Math.round(nav.loadEventEnd) : 0,
    introHoehe: u ? u.offsetHeight : 0, buehne: b ? b.offsetHeight : 0, gartenOben: Math.round(h.getBoundingClientRect().top + scrollY), scrollY: Math.round(scrollY),
    bilder: m ? m.bilder : -1, takte: m ? m.takte : -1, art: m ? m.art : '', pos: m ? m.pos : null, geladen: m ? m.geladen : null,
    bereit: !!(b && b.classList.contains('uw-bereit')), farbe: document.querySelector('meta[name="theme-color"]').content,
    vor: !!document.getElementById('uw-vor') && !document.getElementById('uw-vor').hidden, weiter: !!document.getElementById('uw-weiter') && !document.getElementById('uw-weiter').hidden,
    fenster: [...document.querySelectorAll('#uw-projekte li')].filter((li) => li.style.visibility === 'visible').length,
    video: (() => { const v = document.getElementById('gVideo'); return { src: v.currentSrc ? v.currentSrc.split('/').pop() : '', laeuft: !v.paused, preload: v.preload }; })(),
  };
});
// Zielbild wie in intro.js aus FILMINFO berechnen
const zielbild = (p) => p.evaluate(() => {
  const u = document.getElementById('urwald'), b = document.getElementById('uw-buehne');
  const art = window.URWALD.mess.geladen[2], D = { ...FILMINFO.gemeinsam, ...FILMINFO[art] }, W = D.weg;
  const v = (scrollY - (u.getBoundingClientRect().top + scrollY)) / b.offsetHeight;
  let i = 1; while (i < W.length - 1 && v > W[i][0]) i++;
  const [a, fa] = W[i - 1], [c, fc] = W[i];
  return Math.min(Math.max(fa + (fc - fa) * (v - a) / (c - a), 0), D.film - 1);
});
async function warteBild(p, ms = 20000) {   // bis die Kamera am Ziel ist und das Bild gezeichnet wurde
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const [z, l] = [await zielbild(p), await lage(p)];
    if (l.pos !== null && Math.abs(l.pos - z) < 0.6 && l.bilder > 0) { await pause(350); return { ok: true, z, ms: Date.now() - t0 }; }
    await pause(150);
  }
  return { ok: false, z: await zielbild(p), ms };
}
const springeZu = (p, y) => p.evaluate((v) => scrollTo({ top: v, behavior: 'instant' }), y);
async function bild(p, name) { if (BILDER) await p.screenshot({ path: path.join(BILDER, `${name}.jpg`), type: 'jpeg', quality: 78 }); }
// Filmbild-Abgleich: PNG-Aufnahme plus Rechtecke, die nicht zum Film gehören (Fenster, Knöpfe, Hinweis);
// pruefung/filmbild-check.py vergleicht danach mit dem echten Bild aus dem Film
const filmbilder = [];
async function filmbild(p, name) {
  if (!BILDER) return;
  const info = await p.evaluate(() => {
    const m = window.URWALD.mess, maske = [];
    for (const el of document.querySelectorAll('#uw-projekte li, .uw-kopf button, #uw-hinweis')) {
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      if (cs.visibility !== 'hidden' && +cs.opacity > 0.02 && r.width && r.height) maske.push([r.left - 24, r.top - 24, r.right + 24, r.bottom + 40]);
    }
    return { bild: Math.round(m.pos), art: m.geladen[2], maske };
  });
  const datei = path.join(BILDER, `${name}.png`);
  await p.screenshot({ path: datei });
  filmbilder.push({ datei, ...info });
}

// gleich bis auf Rundung: gleiche Form, Zahlen höchstens 0,05 auseinander (der Hut folgt dem schwebenden Porträt)
function gleichWert(a, b) {
  if (a === b) return true;
  const z = /-?\d+(\.\d+)?(e-?\d+)?/g, [na, nb] = [String(a).match(z) || [], String(b).match(z) || []];
  return String(a).replace(z, '#') === String(b).replace(z, '#') && na.length === nb.length && na.every((v, i) => Math.abs(v - nb[i]) <= 0.05);
}
// Bewegungen der Gartenseite in gleichem Abstand zum Garten-Anfang lesen
const garten = (p) => p.evaluate(() => {
  const st = (id) => { const e = document.getElementById(id); return e ? e.style.transform : null; };
  const w = [...document.querySelectorAll('#statement span')].slice(0, 6).map((s) => s.style.opacity);
  return {
    floats: [...document.querySelectorAll('.float')].map((f) => f.style.transform).join('|'),
    hut: st('hat'), hutOpacity: document.getElementById('hat').style.opacity, move: st('gMove'),
    cue: (document.getElementById('cue') || {}).style ? document.getElementById('cue').style.opacity : null,
    heroPaused: document.getElementById('hero').classList.contains('paused'), satz: w.join(','),
  };
});

(async () => {
  const exe = process.env.CHROME;
  const browser = await chromium.launch(exe ? { executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] } : {});
  console.log('Browser:', exe ? await browser.version() : `Playwright-Chromium ${browser.version()}`, '· Urwald-Quelle:', ECHT ? `${QUELLE} (echt)` : `${URWALD} (lokal)`);
  if (BILDER) fs.mkdirSync(BILDER, { recursive: true });

  for (const ansicht of ['desktop', 'handy']) {
    console.log(`\n== Intro ${ansicht}`);
    const { ctx, p, log } = await seite(browser, ansicht);
    const t0 = Date.now();
    let l = await lage(p);
    while (l.bilder <= 0 && Date.now() - t0 < 30000) { await pause(50); l = await lage(p); }
    melde(l.an, 'Intro eingeschaltet (uw-an)');
    melde(l.bilder > 0 && l.bereit, 'erstes Filmbild gezeichnet', `${l.jetzt} ms nach Start der Navigation, Fassung ${l.geladen && l.geladen[2]}, Quelle ${l.art}, bis dahin ${log.urwaldAnfragen.length} Dateien / ${(log.urwaldBytes / 1048576).toFixed(1)} MB von der Urwald-Quelle`);
    melde(l.loadEnde > 0 && l.loadEnde < l.jetzt + 50, '«load» der Seite wartet nicht auf den Film', `load fertig nach ${l.loadEnde} ms`);
    melde(Math.abs(l.introHoehe / l.buehne - 14.75) < 0.01, 'Scrollweg 14,75 Bildschirmhöhen', +(l.introHoehe / l.buehne).toFixed(3));
    melde(l.farbe === '#0c130b', 'Browserleiste dunkel im Intro', l.farbe);
    melde(!l.video.laeuft && l.video.preload === 'none', 'Garten-Video wartet', l.video);
    melde(l.gIntro, 'Sonne und Blüten ruhen (g-intro)');
    await bild(p, `${ansicht}-0-start`);
    for (const h of [3, 6, 9, 11.5, 13.4]) {
      await springeZu(p, Math.round(h * l.buehne));
      const w = await warteBild(p);
      melde(w.ok, `Kamera folgt bei ${h} Höhen`, `Bild ${Math.round(w.z)} in ${w.ms} ms`);
      await bild(p, `${ansicht}-${String(h).replace('.', '_')}`);
      await filmbild(p, `film-${ansicht}-${String(h).replace('.', '_')}`);
    }
    await springeZu(p, Math.round(13.75 * l.buehne) - 2);
    await pause(2600);
    l = await lage(p);
    melde(l.fenster === 4, 'am Ende 4 Projektfenster sichtbar', l.fenster);
    melde(l.weiter && !l.vor, 'am Ende «Weiter» statt «Zu den Projekten»');
    await bild(p, `${ansicht}-ende`);
    // Übergang: halb Intro, halb Garten
    await springeZu(p, Math.round(14.25 * l.buehne));
    await pause(900);
    await bild(p, `${ansicht}-uebergang`);
    // im Garten: Intro ruht, Garten läuft
    await springeZu(p, l.gartenOben + 120);
    await pause(1800);
    const a = await lage(p); await pause(1000); const b = await lage(p);
    melde(a.takte === b.takte, 'Intro ruht, sobald der Garten oben ist', `${a.takte} → ${b.takte} Takte`);
    melde(!b.gIntro && b.farbe === '#F4F3EF', 'Sonne, Blüten und helle Browserleiste wieder da', b.farbe);
    melde(b.video.laeuft || b.video.src !== '', 'Garten-Video startet', b.video);
    await bild(p, `${ansicht}-garten`);
    // Knopf «Zu den Projekten» oben im Intro
    await springeZu(p, 0); await pause(700);
    await p.click('#uw-vor');
    await pause(2500);
    l = await lage(p);
    const fokus = await p.evaluate(() => document.activeElement && document.activeElement.closest('#uw-projekte') ? document.activeElement.textContent.trim() : (document.activeElement || {}).id);
    melde(Math.abs(l.scrollY - 13.75 * l.buehne) < 3, '«Zu den Projekten» springt ans Ende des Flugs', `${l.scrollY} px`);
    melde(fokus === 'HKBa Coach', 'Fokus auf dem ersten Projektfenster', fokus);
    // Knopf «Weiter»
    await p.click('#uw-weiter');
    await pause(1800);
    l = await lage(p);
    const fokus2 = await p.evaluate(() => document.activeElement.tagName);
    melde(Math.abs(l.scrollY - l.gartenOben) < 3, '«Weiter» führt zum Garten', `${l.scrollY} / ${l.gartenOben} px`);
    melde(fokus2 === 'MAIN', 'Fokus auf dem Hauptinhalt', fokus2);
    // «Nach oben» (Hut) aus der Tiefe: an den Anfang des Gartens
    await springeZu(p, l.gartenOben + 3000); await pause(600);
    await p.evaluate(() => document.getElementById('hatHit').click());
    await pause(2600);
    l = await lage(p);
    melde(Math.abs(l.scrollY - l.gartenOben) < 3, '«Nach oben» endet am Garten-Anfang', `${l.scrollY} / ${l.gartenOben} px`);
    // Sprunglink zu den Projekten
    await springeZu(p, 0); await pause(400);
    await p.focus('.skip'); await p.keyboard.press('Enter');
    await pause(4500);
    const proj = await p.evaluate(() => Math.round(document.getElementById('projekte').getBoundingClientRect().top));
    melde(Math.abs(proj - 24) < 30, 'Sprunglink «Zu den Projekten» trifft #projekte', `${proj} px vom oberen Rand`);
    if (ansicht === 'handy') {
      // Drehen im Garten lädt nicht neu
      await springeZu(p, l.gartenOben + 800); await pause(500);
      await p.evaluate(() => { window.__marke = 1; });
      await p.setViewportSize({ width: 844, height: 390 }); await pause(1500);
      const marke = await p.evaluate(() => window.__marke === 1);
      melde(marke, 'Drehen im Garten lädt die Seite nicht neu');
      await p.setViewportSize({ width: 390, height: 844 }); await pause(800);
    }
    melde(!log.seitenfehler.length, 'keine Skriptfehler', log.seitenfehler.join(' | ') || '0');
    melde(!log.konsole.length, 'keine Konsolenfehler oder -warnungen', log.konsole.slice(0, 5).join(' | ') || '0');
    await ctx.close();
  }

  // Garten gleich wie live: Bewegungen in gleichem Abstand zum Garten-Anfang
  for (const ansicht of ['desktop', 'handy']) {
    console.log(`\n== Garten wie live (${ansicht})`);
    const live = await seite(browser, ansicht, { html: BASIS });
    const neu = await seite(browser, ansicht);
    const g0 = (await lage(neu.p)).gartenOben;
    const l0 = (await lage(live.p)).gartenOben;
    melde(l0 === 0, 'ohne Intro beginnt der Garten bei 0', l0);
    let gleich = 0, total = 0, abw = [];
    for (const d of [0, 60, 240, 520, 900, 1600, 2600]) {
      await springeZu(live.p, d); await springeZu(neu.p, g0 + d);
      await pause(700);
      const [x, y] = [await garten(live.p), await garten(neu.p)];
      for (const k of Object.keys(x)) { total++; if (gleichWert(x[k], y[k])) gleich++; else abw.push(`${d}px ${k}: ${String(x[k]).slice(0, 40)} ≠ ${String(y[k]).slice(0, 40)}`); }
    }
    melde(gleich === total, `Schweben, Hut, Video-Bewegung, Hinweis und Satz gleich wie live (${gleich}/${total})`, abw.slice(0, 4).join(' | ') || undefined);
    await live.ctx.close(); await neu.ctx.close();
  }

  // Reduzierte Bewegung
  {
    console.log('\n== Reduzierte Bewegung (desktop)');
    const { ctx, p, log } = await seite(browser, 'desktop', { motion: 'reduce' });
    const t0 = Date.now(); let l = await lage(p);
    while (l.bilder <= 0 && Date.now() - t0 < 30000) { await pause(100); l = await lage(p); }
    melde(l.bilder > 0, 'Film zeigt Bilder', l.bilder);
    await p.click('#uw-vor'); await pause(2500);   // Sprung ans Ende; ohne Ruheschleife muss die Überblendung trotzdem fertig werden
    await filmbild(p, 'film-ruhig-sprung-ende');
    await springeZu(p, Math.round(13.75 * l.buehne) - 2); await pause(2500);
    const a = await lage(p); await pause(1000); const b = await lage(p);
    melde(a.takte === b.takte && b.fenster === 4, 'am Ende keine Ruheschleife, Fenster stehen', `${a.takte} → ${b.takte}, ${b.fenster} Fenster`);
    melde(!log.seitenfehler.length, 'keine Skriptfehler', log.seitenfehler.join(' | ') || '0');
    await ctx.close();
  }

  // Ausfälle: ohne Quelle, ohne Filmverzeichnis, ohne Skript
  for (const [name, opt] of [['Urwald-Quelle nicht erreichbar', { quelle: 'weg' }], ['film/info.js fehlt', { quelle: 'ohne-info' }], ['ohne JavaScript', { js: false }]]) {
    console.log(`\n== ${name}`);
    const { ctx, p, log } = await seite(browser, 'desktop', opt);
    await pause(1500);
    const r = await p.evaluate(() => ({ an: document.documentElement.classList.contains('uw-an'), oben: Math.round(document.getElementById('hero').getBoundingClientRect().top + scrollY), hoehe: document.documentElement.scrollHeight }));
    melde(!r.an && r.oben === 0, 'Intro weg, Garten oben wie bisher', r);
    melde(!log.seitenfehler.length, 'keine Skriptfehler', log.seitenfehler.join(' | ') || '0');
    await ctx.close();
  }

  await browser.close();
  if (BILDER) fs.writeFileSync(path.join(BILDER, 'filmbilder.json'), JSON.stringify(filmbilder, null, 1));
  console.log(`\n${fehler ? `${fehler} FEHLER` : 'Alles grün'} (${ergebnisse.length} Prüfungen)`);
  process.exitCode = fehler ? 1 : 0;
})();
