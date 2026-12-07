// Live-Startseite messen: geladene Bilder (dargestellte gegen gelieferte Breite) und Wiederholungsbesuch ohne Cache-Regeln
// Aufruf: node pruefung/bildmessung.js  -> pruefung/roh/bildmessung.json
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const E = path.resolve(__dirname, '..');
const CASES = [
  ['Handy 390 px, 3-fach', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }],
  ['Desktop 1440 px, 2-fach', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 }],
  ['Desktop 1440 px, 1-fach', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }],
];
(async () => {
  const b = await chromium.launch();
  const result = {};
  for (const [name, opt] of CASES) {
    const ctx = await b.newContext({ ...opt, reducedMotion: 'reduce' });
    const p = await ctx.newPage();
    const sizes = {};
    p.on('response', async (r) => { try { const h = r.headers(); sizes[r.url()] = { status: r.status(), len: Number(h['content-length'] || 0), type: h['content-type'] || '', cache: h['cache-control'] || '' }; } catch {} });
    await p.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await p.waitForTimeout(1200);
    const H = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y <= H; y += 600) { await p.evaluate((v) => scrollTo(0, v), y); await p.waitForTimeout(90); }
    await p.waitForTimeout(1500);
    const imgs = await p.evaluate(() => [...document.images].filter((i) => i.complete && i.naturalWidth).map((i) => {
      const r = i.getBoundingClientRect();
      return { src: i.currentSrc, natW: i.naturalWidth, natH: i.naturalHeight, w: Math.round(r.width), h: Math.round(r.height), dpr: devicePixelRatio, srcset: !!i.getAttribute('srcset') };
    }));
    const seen = new Set();
    const rows = [];
    for (const i of imgs) {
      if (seen.has(i.src)) continue; seen.add(i.src);
      const need = Math.max(1, Math.round(i.w * i.dpr));
      const bytes = (sizes[i.src] && sizes[i.src].len) || 0;
      const factor = i.natW / need;
      const saving = factor > 1.15 ? Math.round(bytes * (1 - 1 / (factor * factor))) : 0; // grob: Bytes wachsen etwa mit der Fläche
      rows.push({ datei: i.src.split('/').pop(), geliefert: i.natW, dargestellt: i.w, benoetigt: need, faktor: +factor.toFixed(2), bytes, ersparnis_grob: saving, srcset: i.srcset });
    }
    rows.sort((a, b) => b.ersparnis_grob - a.ersparnis_grob);
    const all = Object.entries(sizes);
    result[name] = {
      anfragen: all.length,
      bytes_bilder: rows.reduce((s, r) => s + r.bytes, 0),
      ersparnis_grob: rows.reduce((s, r) => s + r.ersparnis_grob, 0),
      top: rows.slice(0, 10),
      ohne_cache_control: all.filter(([u, v]) => u.startsWith('https://ardit.ch/') && !v.cache).length,
      webp_ohne_typ: all.filter(([u, v]) => /\.webp(\?|$)/.test(u) && u.startsWith('https://ardit.ch/') && !v.type).length,
    };
    // Wiederholungsbesuch: gleicher Browser-Cache, neue Seite, Uhr 30 Minuten später ist nicht möglich -> Anfragen an den Server zählen
    const p2 = await ctx.newPage(); let net = 0, revalid = 0;
    const cdp = await ctx.newCDPSession(p2); await cdp.send('Network.enable');
    cdp.on('Network.responseReceived', (e) => { if (e.response.url.startsWith('https://ardit.ch/')) { if (e.response.fromDiskCache || e.response.fromMemoryCache) return; net++; if (e.response.status === 304) revalid++; } });
    await p2.goto('https://ardit.ch/', { waitUntil: 'load', timeout: 90000 }); await p2.waitForTimeout(1500);
    result[name].wiederholung_sofort = { anfragen_an_server: net, davon_304: revalid };
    await ctx.close();
    console.error('fertig:', name);
  }
  await b.close();
  fs.mkdirSync(path.join(E, 'pruefung/roh'), { recursive: true });
  fs.writeFileSync(path.join(E, 'pruefung/roh/bildmessung.json'), JSON.stringify(result, null, 1));
  console.log(JSON.stringify(result, null, 1));
})();
