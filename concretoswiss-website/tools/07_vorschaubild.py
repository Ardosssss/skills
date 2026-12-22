#!/usr/bin/env python3
"""Schritt 7: Vorschaubild für geteilte Links (og:image), 1200 x 630 px.

Ausgang: <ziel>/assets/img/og-image.jpg

Links stehen die drei Leistungen aus der Instagram-Bio, «Beton ist unser Element.» und der
Firmenname mit der Domain, rechts das Emblem in seiner runden Vertiefung wie auf Laptop und
Tablet. Eine feine Schnittlinie im Winkel des Emblems (27,4°) läuft durch den Strich zwischen
G und T. Hintergrund und Korn wie auf der Website.

Braucht nur die fertigen Bilder in ../assets/img (Emblem und Korn), weder Quellbild noch Modell.
Schrift: Arial, wenn vorhanden, sonst die gleich breite Liberation Sans.
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--ziel', default=str(Path(__file__).resolve().parent.parent),
                help='Ordner der Website (Standard: der Ordner über tools/)')
ap.add_argument('--schrift', help='Pfad zu Arial Bold (sonst wird gesucht)')
ap.add_argument('--schrift-normal', help='Pfad zu Arial Regular (sonst wird gesucht)')
args = ap.parse_args()

SITE = Path(args.ziel)
IMG = SITE / 'assets' / 'img'
W, H = 1200, 630
SS = 2                       # doppelt zeichnen, am Schluss verkleinern (glatte Kanten)

BG = (0x16, 0x15, 0x15)
BED = (0x13, 0x12, 0x12)
TEXT = (0xf7, 0xf5, 0xf4)
STEEL = (0xb3, 0xac, 0xa9)
MUTED = (0xbd, 0xb6, 0xb2)
ANGLE = 27.4

BOLD = [args.schrift, '/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf', '/usr/share/fonts/truetype/msttcorefonts/arialbd.ttf',
        'C:/Windows/Fonts/arialbd.ttf', '/Library/Fonts/Arial Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf']
REGULAR = [args.schrift_normal, '/usr/share/fonts/truetype/msttcorefonts/Arial.ttf', '/usr/share/fonts/truetype/msttcorefonts/arial.ttf',
           'C:/Windows/Fonts/arial.ttf', '/Library/Fonts/Arial.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf',
           '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', '/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf']


def find(paths):
    for p in paths:
        if p and Path(p).is_file():
            return p
    raise SystemExit('Keine passende Schrift gefunden: mit --schrift und --schrift-normal angeben.')


bold_path, regular_path = find(BOLD), find(REGULAR)
font = lambda path, px: ImageFont.truetype(path, int(round(px * SS)))


def text_width(f, s, tracking):
    return sum(f.getlength(ch) for ch in s) + tracking * f.size * (len(s) - 1)


def draw_text(d, xy, s, f, fill, tracking=0.0):
    """Zeichen einzeln setzen, damit der Buchstabenabstand wie im CSS (em) stimmt."""
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking * f.size


# ---------- Hintergrund mit Korn
canvas = Image.new('RGBA', (W * SS, H * SS), BG + (255,))
grain = Image.open(IMG / 'grain.webp').convert('LA')
grain = grain.resize((grain.width * SS, grain.height * SS), Image.NEAREST)
tile = Image.new('RGBA', grain.size)
lum, alpha = grain.split()
tile = Image.merge('RGBA', (lum, lum, lum, alpha))
layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
for ty in range(0, canvas.height, tile.height):
    for tx in range(0, canvas.width, tile.width):
        layer.paste(tile, (tx, ty))
canvas = Image.alpha_composite(canvas, layer)

# ---------- Emblem: Lage
R = 262                                  # Radius in px (Endgrösse)
CX, CY = 905, 315
SLASH = (0.503289, 0.414885)             # Mitte des Strichs zwischen G und T, Anteile des Emblems (wie .hero__cutline)


def S(v):
    return int(round(v * SS))


# ---------- Schnittlinie durch den Strich, an beiden Enden ausgeblendet
line = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
px0 = (CX - R + 2 * R * SLASH[0]) * SS
py0 = (CY - R + 2 * R * SLASH[1]) * SS
half = 1500 * SS
dx, dy = math.cos(math.radians(ANGLE)), -math.sin(math.radians(ANGLE))
ld = ImageDraw.Draw(line)
steps = 600
for i in range(steps):
    t0 = i / steps
    t1 = (i + 1) / steps
    tm = (t0 + t1) / 2
    # wie der Verlauf im CSS: 0 bis 6 % unsichtbar, ab 38 % voll, ab 62 % abnehmend, ab 94 % unsichtbar
    a = 0.0
    if 0.06 < tm < 0.38:
        a = (tm - 0.06) / 0.32
    elif 0.38 <= tm <= 0.62:
        a = 1.0
    elif 0.62 < tm < 0.94:
        a = (0.94 - tm) / 0.32
    if a <= 0:
        continue
    xa, ya = px0 + (t0 * 2 - 1) * half * dx, py0 + (t0 * 2 - 1) * half * dy
    xb, yb = px0 + (t1 * 2 - 1) * half * dx, py0 + (t1 * 2 - 1) * half * dy
    ld.line([(xa, ya), (xb, yb)], fill=STEEL + (int(255 * 0.3 * a),), width=SS)
canvas = Image.alpha_composite(canvas, line)


# ---------- Runde Vertiefung (wie .emblem__bed auf Laptop und Tablet)
def disc(radius, cx, cy, size=canvas.size):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=255)
    return m


def shifted(mask, ox, oy):
    out = Image.new('L', mask.size, 0)
    out.paste(mask, (int(ox), int(oy)))
    return out


def inset_shadow(mask, ox, oy, blur, spread, color, opacity):
    """Innerer Schatten wie box-shadow: inset ox oy blur -spread color."""
    m = mask.filter(ImageFilter.MinFilter(spread * 2 + 1)) if spread > 0 else mask
    outside = Image.eval(shifted(m, ox, oy), lambda v: 255 - v)
    soft = outside.filter(ImageFilter.GaussianBlur(blur / 2))
    a = np.asarray(soft, np.float32) * (np.asarray(mask, np.float32) / 255.0) * opacity
    lay = Image.new('RGBA', mask.size, color + (0,))
    lay.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return lay


bed_r = R * 1.038
bed = disc(S(bed_r), S(CX), S(CY))
bed_layer = Image.new('RGBA', canvas.size, BED + (0,))
bed_layer.putalpha(bed)
canvas = Image.alpha_composite(canvas, bed_layer)
# Korn auch auf dem Boden der Vertiefung
grain_bed = layer.copy()
ga = np.asarray(grain_bed.split()[3], np.float32) * (np.asarray(bed, np.float32) / 255.0)
grain_bed.putalpha(Image.fromarray(ga.astype(np.uint8)))
canvas = Image.alpha_composite(canvas, grain_bed)
canvas = Image.alpha_composite(canvas, inset_shadow(bed, S(10), S(14), S(16), S(4), (0, 0, 0), 0.86))
canvas = Image.alpha_composite(canvas, inset_shadow(bed, S(-6), S(-8), S(10), S(4), (221, 216, 214), 0.17))

# Schlagschatten des Emblems auf den Boden der Vertiefung
for ox, oy, blur, op in [(7, 11, 12, 0.82), (2, 3, 4, 0.65)]:
    sh = disc(S(R), S(CX + ox), S(CY + oy)).filter(ImageFilter.GaussianBlur(S(blur) / 2))
    a = np.asarray(sh, np.float32) * op * (np.asarray(bed, np.float32) / 255.0)
    lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    lay.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    canvas = Image.alpha_composite(canvas, lay)

# ---------- Emblem
emblem = Image.open(IMG / 'emblem-1216.webp').convert('RGBA').resize((S(2 * R), S(2 * R)), Image.LANCZOS)
lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
lay.paste(emblem, (S(CX - R), S(CY - R)))
canvas = Image.alpha_composite(canvas, lay)
# Lichtkante oben links (wie .emblem__body::after)
rim = disc(S(R), S(CX), S(CY))
canvas = Image.alpha_composite(canvas, inset_shadow(rim, S(2), S(3), S(2), S(1), (255, 252, 248), 0.2))
canvas = Image.alpha_composite(canvas, inset_shadow(rim, S(-1), S(-2), S(2), S(1), (0, 0, 0), 0.5))

# ---------- Text links
d = ImageDraw.Draw(canvas)
X = 72
MAXW = 515

# Kleine Überzeile mit Schnittstrich, wie .eyebrow
eye = font(bold_path, 16)
eye_text = 'RÜCKBAU · DIAMANTTECHNIK · BETONKOSMETIK'
EY = 150
d.line([(S(X + 1.5), S(EY + 12.5)), (S(X + 25.5), S(EY + 1.5))], fill=STEEL, width=S(2))
draw_text(d, (S(X + 27 + 12), S(EY - 1)), eye_text, eye, STEEL, tracking=0.16)

# Leitsatz, so gross wie möglich in zwei Zeilen
lines = ['Beton ist', 'unser Element.']
size = 84
while size > 40:
    f = font(bold_path, size)
    if max(text_width(f, s, -0.028) for s in lines) <= MAXW * SS:
        break
    size -= 1
head = font(bold_path, size)
y = 196
for s in lines:
    draw_text(d, (S(X), S(y)), s, head, TEXT, tracking=-0.028)
    y += size * 1.04

# Firma und Domain
name = font(bold_path, 30)
dom = font(regular_path, 23)
y += 30
draw_text(d, (S(X), S(y)), 'T&G ConcretoSwiss', name, TEXT, tracking=-0.005)
draw_text(d, (S(X), S(y + 42)), 'concretoswiss.ch', dom, MUTED)

out = canvas.resize((W, H), Image.LANCZOS).convert('RGB')
target = IMG / 'og-image.jpg'
out.save(target, 'JPEG', quality=90, optimize=True, progressive=True, subsampling=0)
print(f'{target} {out.size[0]} x {out.size[1]}, Leitsatz {size} px, Schrift {Path(bold_path).name}, {target.stat().st_size // 1024} KB')
