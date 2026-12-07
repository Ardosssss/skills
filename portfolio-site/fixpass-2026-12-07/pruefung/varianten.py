# Baut aus dem gesicherten Live-Stand die Varianten des Fixpasses (genaue Ersetzungen, jede genau einmal).
# Aufruf aus fixpass-2026-12-07:  python3 -I pruefung/varianten.py [Ordner für Auslagerungstest]
import difflib, hashlib, os, re, sys

BASIS = 'basis-live/index.html'
BASIS_SHA = '109e54ad6206ce714ff116446fc8da0f0be9b7144836371739715d119dec4ee4'

# Paket A: sicher, ohne sichtbare Änderung
A = [
    ('aria-label="E-Mail an selimi@ardit.ch senden"',
     'aria-label="E-Mail senden an selimi@ardit.ch"',
     'WCAG 2.5.3 (Label in Name): Der sichtbare Text «E-Mail senden» steht jetzt am Anfang des zugänglichen Namens.'),
]
# Option B: Kontrast, sichtbar (nur nach Freigabe)
B = [
    ('.eyebrow{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);line-height:1.4}',
     '.eyebrow{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--ink-2);line-height:1.4}',
     'WCAG 1.4.3: «Was ich mache» über dem Gartenbild 2,2–2,7:1 -> dunkler (Kontakt hat eine eigene Farbe und bleibt).'),
    ('text-transform:uppercase;color:var(--muted);text-align:center}',
     'text-transform:uppercase;color:var(--ink-2);text-align:center}',
     'WCAG 1.4.3: Bildunterschrift .sc-cap (Webseiten / Social Media und Apps / Verknüpfte Systeme) 2,5–2,7:1 -> dunkler.'),
    ('border:2px solid var(--accent-soft);background-color:var(--accent);',
     'border:2px solid var(--accent-soft);background-color:#2876AE;',
     'WCAG 1.4.3: Weiss auf dem Kontaktknopf 4,1:1 -> etwas dunkleres Blau, nur dieser Knopf.'),
    ('const q = clamp((vh * 0.9 - sr.top) / (sr.height + vh * 0.45));',
     'const q = clamp((vh * 0.9 - sr.top) / (sr.height + vh * 0.1));',
     'WCAG 1.4.3: Der Satz «Was ich mache» ist jetzt vollständig eingeblendet, sobald er in der Bildmitte steht (Effekt bleibt, endet früher).'),
]


def apply(text, pairs):
    for old, new, _ in pairs:
        n = text.count(old)
        if n != 1:
            sys.exit(f'Ersetzung nicht eindeutig ({n}x): {old[:70]}')
        text = text.replace(old, new)
    return text


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def diff(a, b, la, lb):
    return ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), la, lb, n=1))


raw = open(BASIS, 'rb').read()
if hashlib.sha256(raw).hexdigest() != BASIS_SHA:
    sys.exit('Basis weicht vom gesicherten Live-Stand ab – erst neu sichern.')
base = raw.decode('utf-8')
a = apply(base, A)
ab = apply(a, B)
write('patch/index.html', a)
write('patch/index.html.diff', diff(base, a, 'basis-live/index.html', 'patch/index.html'))
write('option-kontrast/index.html', ab)
write('option-kontrast/index.html.diff', diff(a, ab, 'patch/index.html', 'option-kontrast/index.html'))
for name, t in (('Basis', base), ('Paket A', a), ('A + Option B', ab)):
    n = len(t.encode('utf-8'))
    print(f'{name}: {n} B, {-(-n // 4096)} Blöcke à 4 KiB, Rest im letzten Block {(-n) % 4096} B, sha256 {hashlib.sha256(t.encode("utf-8")).hexdigest()}')

# Nur zur Bewertung: CSS und ausführbare Skripte in Dateien auslagern (JSON-LD bleibt im HTML)
if len(sys.argv) > 1:
    out = sys.argv[1]
    t = a
    css = re.search(r'<style>(.*?)</style>', t, re.S)
    t = t[:css.start()] + '<link rel="stylesheet" href="style.css">' + t[css.end():]
    files = {'style.css': css.group(1)}
    k = 0
    while True:
        m = re.search(r'<script>(.*?)</script>', t, re.S)  # nur Skripte ohne type-Attribut (nicht JSON-LD)
        if not m:
            break
        k += 1
        files[f'app-{k}.js'] = m.group(1)
        t = t[:m.start()] + f'<script src="app-{k}.js"></script>' + t[m.end():]
    write(os.path.join(out, 'index.html'), t)
    for fn, body in files.items():
        write(os.path.join(out, fn), body)
    sizes = {fn: len(body.encode('utf-8')) for fn, body in files.items()}
    sizes['index.html'] = len(t.encode('utf-8'))
    blocks = sum(-(-n // 4096) for n in sizes.values())
    print('Auslagerung:', sizes, '-> Blöcke gesamt', blocks)
