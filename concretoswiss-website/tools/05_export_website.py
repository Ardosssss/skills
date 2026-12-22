#!/usr/bin/env python3
"""Schritt 5: Bilder für die Website exportieren.

Eingang : <work>/emblem_up_shift.png (Schritt 1), <work>/out/ (Schritte 2 und 3),
          <work>/tex/ (Schritt 4)
Ausgang : im Website-Ordner (Standard: Ordner oberhalb von tools/)
  logo/concretoswiss-emblem-freigestellt.png   1216 x 1216, transparent, ohne Schweizer Flagge
  logo/concretoswiss-emblem-freigestellt-mit-flagge.png   dasselbe mit der Flagge des Originals
  assets/img/emblem-1216.webp, -608, -192       freigestelltes Emblem ohne Flagge
  assets/img/emblem-ring-blur.webp              Metallring mit Bewegungsunschärfe (30°)
  assets/img/emblem-core.webp                   Betonmitte ohne Schrift und ohne Flagge (r <= 463)
  assets/img/beton-*.webp, kosmetik-*.webp      Texturen und kleinere Varianten
  assets/img/grain.webp                         kachelbares Korn (160 x 160, WebP verlustfrei)
  assets/icons/favicon-32.png, icon-192.png, apple-touch-icon.png
und im Arbeitsordner:
  web/geometry.json   Lage der Ebenen in Pixeln (1216er-Raster)
  web/layers.css      Positionen der Ebenen als CSS, mit den Bildmasken als Daten (WebP,
                      verlustfrei, in --mask), damit sie auch über file:// laden. Bei geänderten
                      Masken die Regeln .emblem__el--* und .emblem__core in assets/css/styles.css
                      ersetzen.
"""
import argparse
import base64
import io
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

S, C, R = 1216, 608.0, 605.38      # Kantenlänge, Kreismitte, gemessener Radius (2x)
LAYERS = ['g', 't', 'slash', 'word', 'swiss']    # die Flagge (Ebene cross aus Schritt 2) entfällt
LANCZOS = Image.Resampling.LANCZOS
FLAG = (566, 897, 656, 987)          # Schweizer Flagge unter SWISS: x0, y0, x1, y1 im 1216er-Raster


def ohne_flagge(rgb):
    """Ersetzt die Schweizer Flagge durch Beton und Geröll aus der Umgebung.

    Die linke Hälfte der Lücke kommt aus dem Bereich 105 px weiter links, die rechte aus dem
    Bereich 105 px weiter rechts, beide 3 px höher, weil der Kraterrand zur Seite hin ansteigt.
    Naht in der Mitte und Rand sind weich. Der Rand schliesst den dunklen Schatten der Flagge ein.
    """
    x0, y0, x1, y1 = FLAG
    src = rgb.astype(np.float32)
    m = np.zeros((S, S), np.float32)
    m[y0 - 2:y1 + 8, x0 - 14:x1 + 16] = 1
    m = np.clip((ndi.gaussian_filter(m, 5.0) - 0.02) / 0.96, 0, 1)[..., None]
    seam = np.clip((np.arange(S, dtype=np.float32) - ((x0 + x1) / 2 - 8)) / 16, 0, 1)[None, :, None]
    left = ndi.shift(src, (3, 105, 0), order=1, mode='nearest')     # Pixel von (x - 105, y - 3)
    right = ndi.shift(src, (3, -105, 0), order=1, mode='nearest')   # Pixel von (x + 105, y - 3)
    donor = left * (1 - seam) + right * seam
    return np.clip(src * (1 - m) + donor * m, 0, 255).round().astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--work', default='work', help='Arbeitsordner (Standard: work)')
    ap.add_argument('--ziel', default=str(Path(__file__).resolve().parent.parent),
                    help='Website-Ordner (Standard: Ordner oberhalb von tools/)')
    args = ap.parse_args()
    work, ziel = Path(args.work), Path(args.ziel)
    img_dir, icon_dir, logo_dir, web_dir = ziel / 'assets/img', ziel / 'assets/icons', ziel / 'logo', work / 'web'
    for d in (img_dir, icon_dir, logo_dir, web_dir):
        d.mkdir(parents=True, exist_ok=True)

    yy, xx = np.mgrid[0:S, 0:S]
    rad = np.sqrt((xx + 0.5 - C) ** 2 + (yy + 0.5 - C) ** 2)

    # ---- freigestelltes Emblem: Schnitt 0.8 px innerhalb der schwarzen Kante, ca. 1 px Kantenglättung
    orig_flagge = np.asarray(Image.open(work / 'emblem_up_shift.png').convert('RGB'))
    orig = ohne_flagge(orig_flagge)
    alpha = np.clip((R - 0.8) - rad + 0.5, 0, 1)

    def freistellen(rgb):
        rgba = np.dstack([rgb, (alpha * 255).round().astype(np.uint8)])
        rgba[alpha == 0, :3] = 0             # transparente Pixel schwarz: kleinere Dateien, keine Farbsäume
        return Image.fromarray(rgba)

    im = freistellen(orig)
    freistellen(orig_flagge).save(logo_dir / 'concretoswiss-emblem-freigestellt-mit-flagge.png', optimize=True)
    im.save(img_dir / 'emblem-1216.webp', quality=88, method=6)
    im.resize((608, 608), LANCZOS).save(img_dir / 'emblem-608.webp', quality=88, method=6)
    im.resize((192, 192), LANCZOS).save(img_dir / 'emblem-192.webp', quality=90, method=6)
    im.save(logo_dir / 'concretoswiss-emblem-freigestellt.png', optimize=True)

    # ---- Ring mit Bewegungsunschärfe für die schnelle Drehung am Anfang (Laptop und Tablet).
    # Gleiche Ringmaske wie in CSS (74 bis 75 % des Radius). Der Ring hat 12 Zähne, also 30° pro Zahn.
    # Über 30° gemittelt verschwimmen die Zähne zu einem gleichmässigen Band wie bei einer laufenden Bohrkrone.
    ring_a = alpha * np.clip((rad - 0.74 * C) / (0.01 * C), 0, 1)
    pre = np.dstack([orig.astype(np.float32) * ring_a[..., None], ring_a]).astype(np.float32)
    layers = [Image.fromarray(pre[..., i]) for i in range(4)]
    acc = np.zeros_like(pre)
    angles = np.linspace(-15, 15, 121)
    for ang in angles:
        for i, layer in enumerate(layers):
            acc[..., i] += np.asarray(layer.rotate(ang, resample=Image.Resampling.BICUBIC, center=(C, C)))
    acc /= len(angles)
    a_blur = np.clip(acc[..., 3], 0, 1)
    rgb_blur = np.where(a_blur[..., None] > 1e-4, acc[..., :3] / np.maximum(a_blur[..., None], 1e-4), 0)
    blur = np.dstack([np.clip(rgb_blur, 0, 255), a_blur * 255]).round().astype(np.uint8)
    blur[blur[..., 3] == 0, :3] = 0
    Image.fromarray(blur).save(img_dir / 'emblem-ring-blur.webp', quality=80, method=6)

    # ---- Betonmitte, auf r <= 464 zugeschnitten
    cen = ohne_flagge(np.asarray(Image.open(work / 'out/center_synth.png').convert('RGB')))
    a2 = np.clip(463 - rad + 0.5, 0, 1)
    r0, r1 = int(C - 464), int(C + 464)
    c_rgba = np.dstack([cen, (a2 * 255).round().astype(np.uint8)])[r0:r1, r0:r1]
    c_rgba[c_rgba[..., 3] == 0, :3] = 0
    Image.fromarray(c_rgba).save(img_dir / 'emblem-core.webp', quality=82, method=6)

    # ---- Bildmasken, jeweils auf die Ausdehnung der Ebene zugeschnitten
    geo = {'size': S, 'core': {'x': r0, 'y': r0, 'w': r1 - r0, 'h': r1 - r0}, 'layers': {}}
    mask_data = {}
    for k in LAYERS:
        m = np.load(work / f'out/m_{k}.npy')
        ys, xs = np.nonzero(m > 0.004)
        x0, x1 = max(xs.min() - 2, 0), min(xs.max() + 3, S)
        y0, y1 = max(ys.min() - 2, 0), min(ys.max() + 3, S)
        crop = m[y0:y1, x0:x1]
        la = np.dstack([np.full(crop.shape, 255, np.uint8), (crop * 255).round().astype(np.uint8)])
        buf = io.BytesIO()
        Image.fromarray(la, 'LA').convert('RGBA').save(buf, 'WEBP', lossless=True, quality=100, method=6, exact=True)
        mask_data[k] = base64.b64encode(buf.getvalue()).decode('ascii')
        geo['layers'][k] = {'x': int(x0), 'y': int(y0), 'w': int(x1 - x0), 'h': int(y1 - y0)}
    (web_dir / 'geometry.json').write_text(json.dumps(geo, indent=1))

    # ---- Icons
    im.resize((32, 32), LANCZOS).save(icon_dir / 'favicon-32.png', optimize=True)
    im.resize((192, 192), LANCZOS).save(icon_dir / 'icon-192.png', optimize=True)
    # Apple-Touch-Icon: Emblem auf Anthrazit (iOS zeigt keine Transparenz)
    bg = Image.new('RGBA', (180, 180), (22, 21, 21, 255))
    bg.alpha_composite(im.resize((164, 164), LANCZOS), (8, 8))
    bg.convert('RGB').save(icon_dir / 'apple-touch-icon.png', optimize=True)

    # ---- Texturen und kleinere Varianten für 1x-Bildschirme
    tex = work / 'tex'
    for n in ('beton-flaeche', 'beton-schnitt', 'kosmetik-vorher', 'kosmetik-nachher'):
        shutil.copyfile(tex / f'{n}.webp', img_dir / f'{n}.webp')
    Image.open(tex / 'beton-flaeche.webp').resize((1000, 750), LANCZOS).save(
        img_dir / 'beton-flaeche-1000.webp', quality=80, method=6)
    for n in ('kosmetik-vorher', 'kosmetik-nachher'):
        Image.open(tex / f'{n}.webp').resize((800, 600), LANCZOS).save(
            img_dir / f'{n}-800.webp', quality=82, method=6)

    # ---- kachelbares Korn (weisses Rauschen ist von sich aus kachelbar)
    rng = np.random.default_rng(3)
    L = (rng.random((160, 160)) * 255).astype(np.uint8)
    A = np.full((160, 160), 18, np.uint8)
    Image.fromarray(np.dstack([L, A])).save(img_dir / 'grain.webp', lossless=True, method=6)

    # ---- Ebenenlage als CSS (Prozentwerte relativ zum Emblem)
    lines = []
    for k, v in geo['layers'].items():
        x, y, w, h = v['x'], v['y'], v['w'], v['h']
        lines.append(
            f".emblem__el--{k} {{ left: {x/S*100:.4f}%; top: {y/S*100:.4f}%; width: {w/S*100:.4f}%; height: {h/S*100:.4f}%; "
            f"background-size: {S/w*100:.4f}% {S/h*100:.4f}%; background-position: {x/(S-w)*100:.4f}% {y/(S-h)*100:.4f}%; "
            f"--mask: url(\"data:image/webp;base64,{mask_data[k]}\"); }}")
    c = geo['core']
    lines.append(f".emblem__core {{ left: {c['x']/S*100:.4f}%; top: {c['y']/S*100:.4f}%; "
                 f"width: {c['w']/S*100:.4f}%; height: {c['h']/S*100:.4f}%; }}")
    (web_dir / 'layers.css').write_text('\n'.join(lines) + '\n')
    print('Export abgeschlossen:', ziel)
    print('Ebenen-CSS:', web_dir / 'layers.css')


if __name__ == '__main__':
    main()
