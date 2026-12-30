# Baut aus dem Live-Stand (basis-live/index.html) die Startseite mit Urwald-Intro.
# Jede Ersetzung muss genau einmal passen; sonst bricht das Skript ab.
# Aufruf aus dem Ordner entwurf-urwald-intro-2026-12-30:
#   python3 -I pruefung/bauen.py [Adresse der Urwald-Quelle]
# Ohne Adresse gilt https://ardit-urwald.pages.dev/ (Cloudflare-Pages-Projekt aus dem Repo ardit-urwald).
import difflib
import hashlib
import sys

BASIS_SHA = '41dbdd7c8a554cec551529e4307d01cf9b7ffef470126840ec3bdf8cd9d20b0b'
QUELLE = sys.argv[1] if len(sys.argv) > 1 else 'https://ardit-urwald.pages.dev/'
assert QUELLE.endswith('/'), 'Die Adresse muss mit / enden'

raw = open('basis-live/index.html', 'rb').read()
assert hashlib.sha256(raw).hexdigest() == BASIS_SHA, 'basis-live/index.html ist nicht der erwartete Live-Stand'
t = raw.decode('utf-8')


def rep(old, new):
    global t
    n = t.count(old)
    assert n == 1, f'{n} Treffer für: {old[:70]}'
    t = t.replace(old, new)


# 1) Stil: Hülle des Intros (Höhe des Scrollwegs, klebende Bühne) und Garten-Ebenen, solange das Intro oben steht
rep('</style>', """
/* Urwald-Intro oben: Film, Bilder, Stil und Ablauf kommen von der Adresse in #urwald[data-quelle].
   Ohne Skript oder ohne Quelle bleibt es weg. Die Höhe entspricht dem Scrollweg in film/info.js. */
.uw{display:none}
.uw-an .uw{display:block;position:relative;z-index:38;height:1475vh;height:1475lvh;background:#0c130b}
.uw-buehne{position:sticky;top:0;height:100vh;height:100lvh;overflow:hidden;background:#0c130b center/cover no-repeat}
.g-intro .sun,.g-intro .petals{visibility:hidden}
@media print{.uw-an .uw{display:none}}
</style>""")

# 2) Intro-Abschnitt direkt nach dem Sprunglink, vor allen Garten-Ebenen
rep('<a class="skip" href="#projekte">Zu den Projekten</a>\n', f"""<a class="skip" href="#projekte">Zu den Projekten</a>

<section class="uw" id="urwald" aria-label="Intro: Flug durch den Urwald" data-quelle="{QUELLE}"><div class="uw-buehne" id="uw-buehne"></div></section>
<script>
/* Urwald-Intro laden. Kommt intro.js nicht, bleibt die Seite wie bisher (Garten oben). */
(() => {{
  const root = document.documentElement, q = document.getElementById('urwald').dataset.quelle;
  const aus = () => root.classList.remove('uw-an');
  root.classList.add('uw-an');
  document.getElementById('uw-buehne').style.backgroundImage = `url("${{q}}bilder/start.webp")`;
  const s = document.createElement('script');
  s.src = q + 'intro.js';
  s.onerror = aus;
  document.head.append(s);
  setTimeout(() => {{ if (!window.URWALD) aus(); }}, 12000);
}})();
</script>
""")

# 3) Garten-Skript: Scrollstrecke ab Beginn des Gartens statt ab Seitenanfang (oben steht jetzt das Intro)
rep('    const heroP = clamp(scrollY / hero.offsetHeight);',
    '    const heroY = -hero.getBoundingClientRect().top;   // Scrollstrecke ab Beginn des Gartens; darüber kann das Intro stehen\n'
    '    const heroP = clamp(heroY / hero.offsetHeight);')
rep('      const sy = scrollY;', '      const sy = heroY;')

# 4) «Nach oben» führt an den Anfang des Gartens, nicht zurück durch den ganzen Film
rep("""  function goTop() {
    if (burst.sweeping) return;
    if (soft || !burst.hats.length) { scrollTo({ top: 0, behavior: soft ? 'auto' : 'smooth' }); return; }""",
    """  function goTop() {
    if (burst.sweeping) return;
    const top = hero.getBoundingClientRect().top + scrollY;   // Anfang des Gartens (ohne Intro: 0)
    if (soft || !burst.hats.length) { scrollTo({ top, behavior: soft ? 'auto' : 'smooth' }); return; }""")
rep('    const startY = scrollY, D = Math.min(1700, 900 + startY * 0.07);',
    '    const startY = scrollY, D = Math.min(1700, 900 + (startY - top) * 0.07);')
rep("      if (!cancelled) scrollTo({ top: Math.round(startY * (1 - ease(t))), behavior: 'instant' });",
    "      if (!cancelled) scrollTo({ top: Math.round(top + (startY - top) * (1 - ease(t))), behavior: 'instant' });")

# 5) Garten-Video, Blüten und Sonne: erst, wenn der Garten ins Bild kommt
rep('  let heroSeen = true;',
    '  let heroSeen = hero.getBoundingClientRect().top < innerHeight;   // steht oben das Intro, lädt das Video noch nicht\n'
    '  let imIntro = hero.getBoundingClientRect().top >= innerHeight;    // über dem Garten (im Intro): Blüten, Staub und Sonne ruhen')
rep('  new IntersectionObserver((e) => { heroSeen = e[0].isIntersecting; videoState(); }).observe(hero);',
    "  new IntersectionObserver((e) => {\n"
    "    heroSeen = e[0].isIntersecting;\n"
    "    imIntro = !heroSeen && e[0].boundingClientRect.top > 0;\n"
    "    document.documentElement.classList.toggle('g-intro', imIntro);\n"
    "    videoState(); animState();\n"
    "  }).observe(hero);")
rep('    const run = !calm.matches && !document.hidden;', '    const run = !calm.matches && !document.hidden && !imIntro;')
rep('    const p = clamp(scrollY / hh);', '    const p = clamp(-hero.getBoundingClientRect().top / hh);')

out = t.encode('utf-8')
open('index.html', 'wb').write(out)
diff = difflib.unified_diff(raw.decode('utf-8').splitlines(True), t.splitlines(True), 'basis-live/index.html', 'index.html', n=1)
open('index.html.diff', 'w', encoding='utf-8').writelines(diff)
n = len(out)
print(f'Quelle {QUELLE}')
print(f'Basis: {len(raw)} B, {-(-len(raw) // 4096)} Blöcke à 4 KiB')
print(f'Mit Intro: {n} B, {-(-n // 4096)} Blöcke, sha256 {hashlib.sha256(out).hexdigest()}')
