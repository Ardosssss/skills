#!/usr/bin/env python3
"""Schritt 6: Wandflächen für das Materialbeispiel «Montage & Renovation» (vollständig selbst erzeugt).

Ausgang (in <ziel>/assets/img):
  wand-alt.webp, wand-alt-800.webp   1200 x 900 und 800 x 600  alte, gestrichene Innenwand: leicht fleckig,
                                     helle Stelle eines abmontierten Regals, drei Dübellöcher und ein Riss
  wand-neu.webp, wand-neu-800.webp   1200 x 900 und 800 x 600  frisch gestrichene Wand mit feiner Rollerstruktur

Die Lage der Löcher und des Risses steht unten in HOLES und CRACK (Anteile der Breite und Höhe).
Die Regeln .mo__patch in ../assets/css/styles.css setzen die Spachtelstellen genau dorthin.
Alle Zufallsgeneratoren haben feste Startwerte: derselbe Lauf ergibt dieselben Bilder.
"""
import argparse
import os
from pathlib import Path
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--ziel', default=str(Path(__file__).resolve().parent.parent),
                help='Ordner der Website (Standard: der Ordner über tools/)')
OUT = Path(ap.parse_args().ziel) / 'assets' / 'img'
OUT.mkdir(parents=True, exist_ok=True)
LIGHT = np.array([-0.55, -0.62, 0.56]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
W, H = 1200, 900

# Lage in Anteilen (x, y); identisch im CSS (.mo__patch)
HOLES = [(0.645, 0.265), (0.855, 0.265), (0.745, 0.640)]
CRACK = [(0.905, 0.430), (0.918, 0.500), (0.908, 0.560), (0.926, 0.640), (0.919, 0.720), (0.934, 0.800)]


def fbm(h, w, scale, octaves, rng, persistence=0.5):
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        s = max(scale / (2 ** o), 1.5)
        gh, gw = int(h / s) + 4, int(w / s) + 4
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        up = cv2.resize(g, (int(gw * s), int(gh * s)), interpolation=cv2.INTER_CUBIC)
        oy, ox = rng.integers(0, max(1, up.shape[0] - h)), rng.integers(0, max(1, up.shape[1] - w))
        acc += up[oy:oy + h, ox:ox + w] * amp; tot += amp; amp *= persistence
    acc /= tot
    return acc / (acc.std() + 1e-6)


def shade(height, strength=1.0):
    gy, gx = np.gradient(height)
    n = np.dstack([-gx * strength, -gy * strength, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return (n * LIGHT).sum(2) / LIGHT[2]


def finish(alb, height, strength=0.9, lo=0.84):
    s = shade(cv2.GaussianBlur(height, (0, 0), 0.7), strength)
    img = alb * (lo + (1 - lo) * s)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def save(img, name):
    Image.fromarray(img).save(OUT / f'{name}.webp', quality=80, method=6)
    small = cv2.resize(img, (800, 600), interpolation=cv2.INTER_AREA)
    Image.fromarray(small).save(OUT / f'{name}-800.webp', quality=80, method=6)


def light_falloff():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Licht von links oben, unten etwas dunkler
    return 1.03 - 0.06 * (xx / W) - 0.07 * (yy / H) ** 1.4


def make_old():
    rng = np.random.default_rng(21)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([150, 143, 137], np.float32)
    stains = fbm(H, W, 340, 4, rng)
    cloud = fbm(H, W, 90, 3, rng)
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)
    grain /= grain.std()
    tone = 1 + 0.045 * stains + 0.018 * cloud + 0.03 * grain
    # Schmutz zum Boden hin und ein paar waagrechte Streifspuren (Möbel)
    tone -= 0.05 * np.clip((yy / H - 0.55) / 0.45, 0, 1) ** 1.5
    for cy, cx, wx in ((0.86, 0.30, 0.16), (0.90, 0.62, 0.10), (0.82, 0.80, 0.07)):
        tone -= 0.035 * np.exp(-((yy - cy * H) / 7) ** 2 - ((xx - cx * W) / (wx * W)) ** 6)
    # Helle Fläche, wo lange ein Regal hing (weniger vergilbt)
    gx0, gx1, gy0, gy1 = 0.61 * W, 0.89 * W, 0.235 * H, 0.300 * H
    ghost = ((xx > gx0) & (xx < gx1) & (yy > gy0) & (yy < gy1)).astype(np.float32)
    ghost = cv2.GaussianBlur(ghost, (0, 0), 6)
    tone += 0.035 * ghost
    alb = np.dstack([tone * base[0], tone * base[1], tone * base[2]])
    # leichte Vergilbung oben rechts
    hue = fbm(H, W, 500, 2, rng)
    alb[..., 2] *= 1 - 0.015 * hue - 0.01

    # Putzstruktur: feiner Rollerputz unter alter Farbe
    height = 0.55 * fbm(H, W, 7, 3, rng) + 0.25 * grain + 0.6 * cloud * 0.2

    # Dübellöcher mit abgeplatzter Farbe am Rand
    for fx, fy in HOLES:
        cx, cy = fx * W, fy * H
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        ang = np.arctan2(yy - cy, xx - cx)
        chip_r = 13 + 4 * np.sin(3 * ang + fx * 10) + 2.5 * np.sin(7 * ang + fy * 7)
        chip = np.clip((chip_r - d) / 1.5, 0, 1)
        hole = np.clip((6.5 - d) / 1.2, 0, 1)
        # abgeplatzte Farbe: etwas heller (Gips), leicht vertieft
        alb *= (1 + 0.10 * chip * (1 - hole))[..., None]
        height -= chip * 1.2
        # Loch: tief und dunkel
        alb *= (1 - 0.78 * hole)[..., None]
        height -= hole * 10
        # Bohrstaub unter dem Loch
        dust = np.exp(-((xx - cx) / 9) ** 2 - ((yy - cy - 16) / 12) ** 2)
        alb *= (1 + 0.05 * dust)[..., None]

    # Riss: dünne, unregelmässige Linie mit feinen Abzweigungen
    crack = np.zeros((H, W), np.float32)
    pts = np.array([(x * W, y * H) for x, y in CRACK], np.float32)
    dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, 40, endpoint=False):
            p = a + (b - a) * t
            dense.append(p + rng.normal(0, 1.4, 2))
    dense.append(pts[-1])
    dense = np.array(dense, np.int32)
    cv2.polylines(crack, [dense], False, 1.0, 2, cv2.LINE_AA)
    for i in (25, 90, 150):
        p = dense[i]
        branch = [p]
        dirx = rng.choice([-1, 1])
        for k in range(14):
            p = p + np.array([dirx * rng.uniform(1.0, 2.2), rng.uniform(0.6, 2.0)])
            branch.append(p)
        cv2.polylines(crack, [np.array(branch, np.int32)], False, 0.7, 1, cv2.LINE_AA)
    edge = cv2.GaussianBlur(crack, (0, 0), 2.2)
    alb *= (1 + 0.06 * np.clip(edge * 3, 0, 1) - 0.55 * crack)[..., None]
    height -= crack * 5

    img = finish(alb * light_falloff()[..., None], height, strength=0.8)
    save(img, 'wand-alt')


def make_new():
    rng = np.random.default_rng(33)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([218, 213, 207], np.float32)
    soft = fbm(H, W, 420, 3, rng)
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.6)
    grain /= grain.std()
    # Rollerbahnen: kaum sichtbare senkrechte Bahnen
    lanes = 0.006 * np.sin(xx / W * np.pi * 7 + 0.6) * (0.6 + 0.4 * fbm(H, W, 200, 2, rng))
    tone = 1 + 0.012 * soft + 0.012 * grain + lanes
    alb = np.dstack([tone * base[0], tone * base[1], tone * base[2]])
    # Orangenhaut der Farbrolle
    stipple = fbm(H, W, 3.2, 2, rng)
    height = 0.55 * stipple + 0.2 * grain
    img = finish(alb * light_falloff()[..., None], height, strength=0.55, lo=0.9)
    save(img, 'wand-neu')


make_old()
make_new()
for n in ('wand-alt', 'wand-alt-800', 'wand-neu', 'wand-neu-800'):
    print(n, os.path.getsize(OUT / f'{n}.webp') // 1024, 'KB')
