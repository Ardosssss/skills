# Baut aus dem Live-Stand (basis-live/index.html, Startseite mit Urwald-Intro) die Fassung ohne Garten-Hero:
# - der Hero-Abschnitt (Gartenbild und -video, Porträt, Karten, Unterschrift, Hinweis) fällt weg; die H1 bleibt unsichtbar
# - der Hut hebt im letzten Bild des Urwald-Films von Ardits Kopf ab und fliegt von dort wie bisher mit durch die Seite
# - Sonne und Blüten ruhen, solange das Intro zu sehen ist
# Jede Ersetzung muss genau einmal passen; sonst bricht das Skript ab.
# Aufruf aus dem Ordner entwurf-hut-2026-12-31:  python3 -I pruefung/bauen.py
import difflib
import hashlib

BASIS_SHA = '191e40d07b9ece6488a60c71fc2e11d0fae4cf9dede0b971f64d35a39701b15b'
raw = open('basis-live/index.html', 'rb').read()
assert hashlib.sha256(raw).hexdigest() == BASIS_SHA, 'basis-live/index.html ist nicht der erwartete Live-Stand'
t = raw.decode('utf-8')


def rep(old, new):
    global t
    n = t.count(old)
    assert n == 1, f'{n} Treffer für: {old[:80]}'
    t = t.replace(old, new)


def schneiden(anfang, ende, neu=''):
    """Ersetzt den Bereich von anfang (inklusive) bis ende (inklusive); beide genau einmal vorhanden."""
    global t
    assert t.count(anfang) == 1, f'Anfang nicht eindeutig: {anfang[:70]}'
    a = t.index(anfang)
    b = t.index(ende, a)
    assert t.count(ende, a) >= 1
    t = t[:a] + neu + t[b + len(ende):]


# ---------- Stil ----------
rep("""/* Urwald-Intro oben: Film, Bilder, Stil und Ablauf kommen von der Adresse in #urwald[data-quelle].
   Ohne Skript oder ohne Quelle bleibt es weg. Die Höhe entspricht dem Scrollweg in film/info.js. */
.uw{display:none}
.uw-an .uw{display:block;position:relative;z-index:38;height:1475vh;height:1475lvh;background:#0c130b}""",
    """/* Urwald-Intro oben: Film, Bilder, Stil und Ablauf kommen von der Adresse in #urwald[data-quelle].
   Ohne Skript oder ohne Quelle bleibt es weg. Die Höhe entspricht dem Scrollweg in film/info.js.
   Ebene 0: Der Hut (Ebene 1) fliegt über dem Film; Sonne und Blüten ruhen, solange das Intro zu sehen ist. */
.uw{display:none}
.uw-an .uw{display:block;position:relative;z-index:0;height:1475vh;height:1475lvh;background:#0c130b}""")
rep('.g-intro .sun,.g-intro .petals{visibility:hidden}',
    '.sun,.petals{transition:opacity .6s}\n'
    '.g-intro .sun,.g-intro .petals{opacity:0;visibility:hidden;transition:opacity .6s,visibility 0s .6s}')

# ---------- Markup: Hero-Abschnitt weg, Überschrift bleibt für Suchmaschinen und Screenreader ----------
schneiden('  <section class="hero" id="hero">\n', '\n  </section>\n',
          '  <h1 class="sr">Ardit Selimi <span>Webdesign, Web-Apps und digitale Lernprojekte</span></h1>\n')

# ---------- Garten-Skript ----------
rep("""  const hero = document.getElementById('hero');
  const floats = [...document.querySelectorAll('.float')].map((el) => ({ el, depth: +el.dataset.depth }));
  let heroLive = true;
  const hat = document.getElementById('hat');
  const hatHit = document.getElementById('hatHit');
  const portrait = document.querySelector('.portrait');
  const hatAnchor = document.getElementById('hatAnchor');
  const scene = document.getElementById('scene');
  // Lage des Huts im Porträt (Anteile von Breite und Höhe) und Grundmass des Hut-Elements
  const HAT = { base: 200, ratio: 0.6312 };   // Grundmass des Hut-Elements; die Lage im Porträt gibt .hat-anchor vor
  let portraitOff = 0, hatK = -1, hatZone = '';
""", """  const hat = document.getElementById('hat');
  const hatHit = document.getElementById('hatHit');
  const intro = document.getElementById('urwald');
  const HAT = { base: 200, ratio: 0.6312 };   // Grundmass des Hut-Elements (Bild 751 × 474)
  let hatK = -1, hatZone = '';
  // Abflug des Huts: von Ardits Kopf im letzten Bild des Urwald-Films. Lage in Filmpixeln der breiten Fassung
  // (1920 × 1080); die schmale Fassung ist derselbe Ausschnitt, mittig. b = Breite des Hut-Elements.
  const HUT_IM_FILM = { x: 957, y: 402, b: 69 };
  // Startpunkt (Lage und Grösse auf dem Bildschirm) und Scrollstelle, ab der der Hut abhebt.
  // Mit Intro: Ardits Kopf, sobald das letzte Filmbild erreicht ist. Ohne Intro: oben in der Mitte knapp über
  // dem Bildrand; der Hut fliegt dann von oben herein. Solange das Intro noch lädt, hebt er nicht ab.
  function hatStart(vw) {
    if (!intro || !root.classList.contains('uw-an')) return { x: vw / 2, y: -80, w: 120, ab: 0 };
    const m = window.URWALD && window.URWALD.mess, F = window.FILMINFO;
    if (!m || !m.geladen || !F) return { x: vw / 2, y: -80, w: 120, ab: Infinity };
    const D = Object.assign({}, F.gemeinsam, F[m.geladen[2]]);
    const b = document.getElementById('uw-buehne').getBoundingClientRect();
    const s = Math.max(b.width / D.breite, b.height / 1080);   // wie object-fit: cover
    const fx = HUT_IM_FILM.x - (1920 - D.breite) / 2;
    return {
      x: b.left + b.width / 2 + (fx - D.breite / 2) * s,
      y: b.top + b.height / 2 + (HUT_IM_FILM.y - 540) * s,
      w: HUT_IM_FILM.b * s,
      ab: intro.getBoundingClientRect().top + scrollY + D.weg[D.weg.length - 1][0] * b.height,
    };
  }
""")
rep("""    // lesen
    const heroY = -hero.getBoundingClientRect().top;   // Scrollstrecke ab Beginn des Gartens; darüber kann das Intro stehen
    const heroP = clamp(heroY / hero.offsetHeight);
    const sr = statement.getBoundingClientRect();
    const pr = hatAnchor.getBoundingClientRect();   // berücksichtigt auch die 3D-Neigung
    const vw = root.clientWidth;
""", """    // lesen
    const sr = statement.getBoundingClientRect();
    const vw = root.clientWidth;
    const hs = hatStart(vw);
""")
rep("""    // schreiben
    if (!soft && (heroP < 1 || heroLive)) {
      heroLive = heroP < 1;
      for (const f of floats) f.el.style.transform = `translate3d(0,${-heroP * f.depth * 150}px,0)`;
    }

    // Hut: bei k = 0 deckungsgleich auf dem Kopf, bei k = 1 frei schwebend auf einer Bahn, die der Scroll-Position folgt
    if (!soft) {
      const sy = heroY;
      const lin = clamp(sy / (vh * 0.6));
      const k = lin * lin * (3 - 2 * lin);
      const nextOff = heroLive ? -heroP * 0.3 * 150 : portraitOff;   // das Porträt wird in diesem Frame erst verschoben
      const ax = pr.left + pr.width / 2;
      const ay = pr.top + pr.height / 2 + (nextOff - portraitOff);
      portraitOff = nextOff;
      const aw = pr.width;
""", """    // schreiben
    // Hut: bei k = 0 deckungsgleich auf Ardits Kopf im letzten Filmbild, bei k = 1 frei schwebend auf einer Bahn,
    // die der Scroll-Position folgt
    if (!soft) {
      const sy = Number.isFinite(hs.ab) ? scrollY - hs.ab : -1;   // Scrollstrecke seit dem letzten Filmbild
      const lin = clamp(sy / (vh * 0.6));
      const k = lin * lin * (3 - 2 * lin);
      const ax = hs.x, ay = hs.y, aw = hs.w;
""")
rep("""      if (kr !== hatK) { hatK = kr; hat.style.setProperty('--k', kr); hat.style.opacity = Math.min(1, kr * 25); }   // auf dem Kopf trägt das Foto den Hut selbst
      // die Neigung klingt beim Wegscrollen aus, damit der Hut sauber abhebt
      cue.style.opacity = sy > 4 ? Math.max(0, 0.55 * (1 - sy / 160)) : '';
      const gain = 1 - clamp(sy / (vh * 0.25));
      if (gain !== tiltGain) { tiltGain = gain; tiltKick(); }
    }
""", """      // auf dem Kopf trägt der Film den Hut selbst; solange er dort sitzt, ist auch die Klickfläche weg
      if (kr !== hatK) { hatK = kr; hat.style.setProperty('--k', kr); hat.style.opacity = Math.min(1, kr * 25); hatHit.style.visibility = kr > 0 ? '' : 'hidden'; }
    }
""")
schneiden('  // 3D-Neigung des Hero-Blocks:', "  root.addEventListener('pointerleave', () => { aimX = aimY = 0; tiltKick(); });\n\n")
rep("""    if (soft) {
      for (const f of floats) f.el.style.transform = '';
      portraitOff = 0;
      aimX = aimY = 0; tiltKick();
    }
    heroLive = true;
    paint();
""", """    paint();
""")
rep("""  const cue = document.getElementById('cue');

  // Schweben anhalten, sobald der Hero nicht mehr zu sehen ist
  new IntersectionObserver(([en]) => hero.classList.toggle('paused', !en.isIntersecting)).observe(hero);
""", '')
rep("  portrait.addEventListener('animationend', request);\n", '')
schneiden('  // --- Unterschrift:', "  sig.addEventListener('click', sign);\n\n")
rep("    const top = hero.getBoundingClientRect().top + scrollY;   // Anfang des Gartens (ohne Intro: 0)",
    "    const hs = hatStart(root.clientWidth), top = Number.isFinite(hs.ab) ? hs.ab : 0;   // dorthin, wo der Hut abhebt: letztes Filmbild (ohne Intro: ganz oben)")
rep("calm.addEventListener('change', () => { start(calm.matches); if (soft) { dismissHats(); for (const a of sigAnims) a.cancel(); sigAnims = []; for (const s of strokes) s.el.style.strokeDasharray = ''; } });",
    "calm.addEventListener('change', () => { start(calm.matches); if (soft) dismissHats(); });")

# ---------- Zweites Skript: ohne Garten-Video und Video-Bewegung ----------
schneiden("""/* Garten: Video, Blütenblätter, Sonnenlicht */""", """  document.addEventListener('visibilitychange', videoState);
  calm.addEventListener('change', videoState);
""", """/* Garten: Blütenblätter und Sonnenlicht */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }

  /* ---- Solange das Urwald-Intro zu sehen ist, ruhen Blüten, Staub und Sonne (sie lägen sonst über dem Film) ---- */
  const intro = document.getElementById('urwald');
  const introDa = () => !!intro && document.documentElement.classList.contains('uw-an') && intro.getBoundingClientRect().bottom > 0;
  let imIntro = introDa();
  document.documentElement.classList.toggle('g-intro', imIntro);
  if (intro) new IntersectionObserver(() => {
    imIntro = introDa();
    document.documentElement.classList.toggle('g-intro', imIntro);
    animState();
  }).observe(intro);
""")
schneiden('  /* ---- Scrollen: Video zieht langsamer mit und kommt leicht näher ---- */\n',
          "  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(frame); } }, { passive: true });\n\n")
rep("""  sizeCanvas();
  animState();
  videoState();
  frame();
})();""", """  sizeCanvas();
  animState();
})();""")

# ---------- Kontrolle: nichts mehr, das auf den Hero zeigt ----------
for alt in ["getElementById('hero')", 'hatAnchor', 'heroLive', 'portraitOff', 'tiltKick', 'gVideo', 'gMove', 'sigAnims', "getElementById('cue')", 'class="hero"']:
    assert alt not in t, alt

out = t.encode('utf-8')
open('index.html', 'wb').write(out)
diff = difflib.unified_diff(raw.decode('utf-8').splitlines(True), t.splitlines(True), 'basis-live/index.html', 'index.html', n=1)
open('index.html.diff', 'w', encoding='utf-8').writelines(diff)
print(f'Basis: {len(raw)} B, {-(-len(raw) // 4096)} Blöcke à 4 KiB')
print(f'Neu:   {len(out)} B, {-(-len(out) // 4096)} Blöcke, sha256 {hashlib.sha256(out).hexdigest()}')
