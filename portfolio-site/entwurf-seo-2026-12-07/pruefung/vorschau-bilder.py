# Vorschaubilder «Entwurf – nicht live» aus den Aufnahmen in pruefung/roh/ zusammenstellen.
# Aufruf aus dem Ordner entwurf-seo-2026-12-07:  python3 -I pruefung/vorschau-bilder.py
# Vorher: node pruefung/vorschau.js
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAW, OUT = 'pruefung/roh', 'vorschau'
os.makedirs(OUT, exist_ok=True)
RED, INK, BG, GAP = (180, 35, 24), (15, 46, 70), (232, 230, 224), 48
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, size)


def band(width, text, h=96):
    im = Image.new('RGB', (width, h), RED)
    d = ImageDraw.Draw(im)
    f = font(40)
    w = d.textlength(text, font=f)
    d.text(((width - w) / 2, (h - 48) / 2), text, font=f, fill='white')
    return im


def label(width, text, h=84):
    im = Image.new('RGB', (width, h), BG)
    d = ImageDraw.Draw(im)
    d.text((8, 20), text, font=font(36), fill=INK)
    return im


def stack(parts, bg=BG):
    w = max(p.width for p in parts)
    out = Image.new('RGB', (w, sum(p.height for p in parts)), bg)
    y = 0
    for p in parts:
        out.paste(p, (0, y)); y += p.height
    return out


def side(parts, gap=GAP, pad=GAP, bg=BG):
    h = max(p.height for p in parts)
    w = sum(p.width for p in parts) + gap * (len(parts) - 1) + 2 * pad
    out = Image.new('RGB', (w, h + 2 * pad), bg)
    x = pad
    for p in parts:
        out.paste(p, (x, pad)); x += p.width + gap
    return out


def save(im, name, q=84):
    path = os.path.join(OUT, name)
    im.save(path, 'JPEG', quality=q, optimize=True, progressive=True)
    print(f'{path}: {im.width}x{im.height}, {os.path.getsize(path)} B')


def quiet_cut(arr, target, span=260):
    # Schnittzeile in der Nähe von target suchen, die möglichst einfarbig ist (kein Text wird zerschnitten)
    lo, hi = max(1, target - span), min(arr.shape[0] - 1, target + span)
    std = arr[lo:hi].std(axis=(1, 2))
    return lo + int(np.argmin(std + np.abs(np.arange(lo, hi) - target) * 1e-4))


desk = Image.open(f'{RAW}/qv-seite-desktop.png').convert('RGB')   # 2880 px breit (1440 px, 2-fach)
phone = Image.open(f'{RAW}/qv-seite-390.png').convert('RGB')      # 780 px breit (390 px, 2-fach)

# 1) Erster Blick: Desktop 1440x900 und Handy 390x844 nebeneinander, beide 2-fach
first = side([
    stack([label(2880, 'Desktop 1440 px – erster Bildschirm'), desk.crop((0, 0, 2880, 1800))]),
    stack([label(780, 'Handy 390 px'), phone.crop((0, 0, 780, 1688))]),
])
save(stack([band(first.width, 'ENTWURF – NICHT LIVE · ardit.ch/projekte/qv-assistent/ · Vorschau vom 7.12.2026'), first]), '01-qv-seite-erster-blick.jpg')

# 2) Desktop ganze Seite
save(stack([band(desk.width, 'ENTWURF – NICHT LIVE · Projektseite QV-Assistent · Desktop 1440 px, ganze Seite'), desk]), '02-qv-seite-desktop-ganz.jpg', q=80)

# 3) Handy ganze Seite in drei Spalten (Schnitte an ruhigen Zeilen)
arr = np.asarray(phone).astype(np.int16)
h = phone.height
c1 = quiet_cut(arr, h // 3)
c2 = quiet_cut(arr, 2 * h // 3)
cols = [phone.crop((0, a, 780, b)) for a, b in ((0, c1), (c1, c2), (c2, h))]
cols = [stack([label(780, f'Teil {i + 1} von 3'), c]) for i, c in enumerate(cols)]
sheet = side(cols)
save(stack([band(sheet.width, 'ENTWURF – NICHT LIVE · Projektseite · Handy 390 px, ganze Seite'), sheet]), '03-qv-seite-390-ganz.jpg', q=82)

# 4) und 5) Startseite: QV-Karte vorher (live) und nachher (Entwurf)
for dev, title in (('desktop', 'Desktop 1440 px'), ('390', 'Handy 390 px')):
    a = Image.open(f'{RAW}/karte-vorher-{dev}.png').convert('RGB')
    b = Image.open(f'{RAW}/karte-nachher-{dev}.png').convert('RGB')
    pair = side([stack([label(a.width, 'vorher (live)'), a]), stack([label(b.width, 'nachher (Entwurf)'), b])])
    nr = '04' if dev == 'desktop' else '05'
    save(stack([band(pair.width, f'ENTWURF – NICHT LIVE · Startseite, QV-Karte · {title}'), pair]), f'{nr}-startseite-qv-karte-{dev}.jpg')

# 6) Startseite mit normaler Bewegung, Desktop, nachher (zeigt Garten, Karte und neuen Knopf im echten Ablauf)
mv = Image.open(f'{RAW}/karte-bewegt-nachher-desktop.png').convert('RGB')
save(stack([band(mv.width, 'ENTWURF – NICHT LIVE · Startseite nachher, normale Bewegung · Desktop 1440 px'), mv]), '06-startseite-bewegt-nachher.jpg', q=80)
