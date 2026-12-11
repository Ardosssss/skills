#!/usr/bin/env python3
"""Schritt 1: Emblem aus dem Screenshot des Profilbilds ausschneiden und hochskalieren.

Quelle ist der Screenshot des Instagram-Profilbilds (921 x 2000 px). Er liegt bewusst
nicht im Repository. Kreismitte und Radius wurden auf genau diesem Screenshot an der
schwarzen Aussenkante des Emblems gemessen (Kreisanpassung). Für eine andere Quelle
müssen CX, CY und R neu gemessen werden.

Ergebnis im Arbeitsordner:
  emblem_crop_raw.png   608 x 608, Emblem subpixelgenau zentriert
  emblem_edsr2.png      1216 x 1216, mit EDSR x2 hochskaliert
  emblem_up_shift.png   1216 x 1216, um 1 px verschoben: Kreismitte exakt bei 608/608
"""
import argparse
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# gemessen auf dem Screenshot, kontinuierliche Koordinaten (Pixelkante = ganze Zahl)
CX, CY, R = 459.9435, 904.638, 302.64
S = 608  # Kantenlänge des Ausschnitts in Quellpixeln


def fit_circle(lum):
    """Kreis an die dunkle Aussenkante anpassen (Kontrolle nach der Verschiebung)."""
    pts = []
    h, w = lum.shape
    for deg in np.arange(0, 360, 0.5):
        t = math.radians(deg)
        for r10 in range(6080, 5800, -1):
            r = r10 / 10
            x = 607.5 + r * math.cos(t)
            y = 607.5 + r * math.sin(t)
            if x < 0 or y < 0 or x >= w - 1 or y >= h - 1:
                continue
            xi, yi = int(x), int(y)
            fx, fy = x - xi, y - yi
            v = (lum[yi, xi] * (1 - fx) * (1 - fy) + lum[yi, xi + 1] * fx * (1 - fy)
                 + lum[yi + 1, xi] * (1 - fx) * fy + lum[yi + 1, xi + 1] * fx * fy)
            if v < 28:
                pts.append((x, y))
                break
    pts = np.array(pts)
    A = np.c_[2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))]
    c = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]
    return c[0] + 0.5, c[1] + 0.5, math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('quelle', help='Screenshot des Profilbilds (JPEG oder PNG)')
    ap.add_argument('--modell', default='models/EDSR_x2.pb', help='EDSR-x2-Modell für cv2.dnn_superres')
    ap.add_argument('--work', default='work', help='Arbeitsordner (Standard: work)')
    args = ap.parse_args()
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)

    # 1. subpixelgenauer Ausschnitt: die Kreismitte landet in der Mitte des Ausschnitts
    im = Image.open(args.quelle).convert('RGB')
    left, top = CX - S / 2, CY - S / 2
    crop = im.transform((S, S), Image.Transform.AFFINE, (1, 0, left, 0, 1, top),
                        resample=Image.Resampling.BICUBIC)
    crop.save(work / 'emblem_crop_raw.png')

    # 2. EDSR x2 (opencv-contrib, getestet mit OpenCV 4.10)
    sr = cv2.dnn_superres.DnnSuperResImpl_create()
    sr.readModel(str(args.modell))
    sr.setModel('edsr', 2)
    up = sr.upsample(cv2.imread(str(work / 'emblem_crop_raw.png')))
    cv2.imwrite(str(work / 'emblem_edsr2.png'), up)

    # 3. Inhalt um -1 px in x und y verschieben, Rand wiederholen
    a = np.asarray(Image.open(work / 'emblem_edsr2.png').convert('RGB'))
    b = np.empty_like(a)
    b[:-1, :-1] = a[1:, 1:]
    b[-1, :] = b[-2, :]
    b[:, -1] = b[:, -2]
    Image.fromarray(b).save(work / 'emblem_up_shift.png')

    lum = b[..., 0] * 0.299 + b[..., 1] * 0.587 + b[..., 2] * 0.114
    cx, cy, r = fit_circle(lum)
    print(f'emblem_up_shift.png: Kreismitte {cx:.2f}/{cy:.2f} (Soll 608/608), Radius {r:.2f}')


if __name__ == '__main__':
    main()
