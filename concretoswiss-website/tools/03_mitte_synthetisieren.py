#!/usr/bin/env python3
"""Schritt 3: Betonmitte ohne Buchstaben erzeugen (Hintergrund für den Animationsstart).

Eingang : <work>/emblem_up_shift.png, <work>/out/core_*.npy und m_*.npy (Schritt 2)
Ausgang : <work>/out/center_synth.png (1216 x 1216) und center_synth_small.png (608 x 608)

* Innere Bohrung (r < ca. 340): vollständig neu aufgebaut aus einer glatten Schätzung
  (normierte Faltung im Polarraum, damit die konzentrische Struktur und das Licht erhalten
  bleiben) plus feinem Korn, dessen Stärke der lokalen Textur folgt. Weil die ganze Scheibe
  neu entsteht, gibt es keine Nähte in Buchstabenform.
* Randzone (r 340 bis 452): nur die von Schrift überdeckten Stellen werden ersetzt, jeweils
  durch dieselbe Radiuszone aus einem nahen, sauberen Winkel (eine Drehung pro Stelle).
"""
import argparse
import os

import cv2
import numpy as np
from scipy import ndimage as ndi

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--work', default='work', help='Arbeitsordner (Standard: work)')
WORK = ap.parse_args().work
OUT = os.path.join(WORK, 'out')

S, C, RMAX = 1216, 608.0, 470
R_SYN0, R_SYN1 = 322.0, 352.0         # Überblendung Original <-> synthetisiert
rng = np.random.default_rng(7)
img = cv2.imread(os.path.join(WORK, 'emblem_up_shift.png')).astype(np.float32)          # BGR
NAMES = ['g', 't', 'slash', 'word', 'swiss', 'cross']
cores = {k: np.load(f'{OUT}/core_{k}.npy') for k in NAMES}
layers = {k: np.load(f'{OUT}/m_{k}.npy') for k in NAMES}
yy, xx = np.mgrid[0:S, 0:S]
rad = np.sqrt((xx+0.5-C)**2 + (yy+0.5-C)**2)

union = np.zeros((S, S), bool)
for m in cores.values():
    union |= m > 0.02
lay_union = np.zeros((S, S), bool)
for m in layers.values():
    lay_union |= m > 0.02
M_fill = ndi.binary_dilation(lay_union, iterations=3)
W = (~ndi.binary_dilation(union, iterations=3)) & (rad < 448)

NT, NR = 2048, RMAX


def to_polar(a):
    return cv2.warpPolar(a, (NR, NT), (C, C), RMAX, cv2.WARP_POLAR_LINEAR + cv2.INTER_LINEAR)


def from_polar(p):
    return cv2.warpPolar(p, (S, S), (C, C), RMAX,
                         cv2.WARP_POLAR_LINEAR + cv2.WARP_INVERSE_MAP + cv2.INTER_LINEAR)


def wrap_blur(p, sig_t, sig_r):
    f_t = max(1, int(sig_t // 8)); f_r = max(1, int(sig_r // 4))
    nt, nr = p.shape[0] // f_t, p.shape[1] // f_r
    small = cv2.resize(p, (nr, nt), interpolation=cv2.INTER_AREA) if (f_t > 1 or f_r > 1) else p
    sig = [sig_t / f_t, sig_r / f_r] + ([0] * (small.ndim - 2))
    modes = ['wrap', 'nearest'] + (['nearest'] * (small.ndim - 2))
    out = ndi.gaussian_filter(small, sigma=sig, mode=modes, truncate=3.0)
    if out.shape[:2] != p.shape[:2]:
        out = cv2.resize(out, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_LINEAR)
    return out


def normconv(Pp, Wp, levels):
    out = np.zeros_like(Pp)
    done = np.zeros(Wp.shape, bool)
    for sig_t, sig_r in levels:
        num = wrap_blur(Pp*(Wp[..., None] if Pp.ndim == 3 else Wp), sig_t, sig_r)
        den = wrap_blur(Wp, sig_t, sig_r)
        ok = (den > 0.2) & ~done
        out[ok] = (num[ok] / (den[ok][:, None] if Pp.ndim == 3 else den[ok]))
        done |= ok
    return out


P = to_polar(img)
Wp = (to_polar(W.astype(np.float32)) > 0.999).astype(np.float32)
levels = [(380, 16), (900, 40), (1600, 200)]
base_p = normconv(P, Wp, levels)

# lokale Texturstärke (Streuung des Feindetails) aus sauberen Stellen
detail = img - cv2.GaussianBlur(img, (0, 0), 2.0)
dl = (detail**2).mean(2)
var_p = normconv(to_polar(dl), Wp, levels)
base = from_polar(base_p)
std = np.sqrt(np.maximum(from_polar(var_p), 0))

# Korn: bandbegrenztes Rauschen plus vereinzelte dunkle Poren, skaliert mit der Texturstärke
n1 = cv2.GaussianBlur(rng.standard_normal((S, S)).astype(np.float32), (0, 0), 0.9)
n2 = cv2.GaussianBlur(rng.standard_normal((S, S)).astype(np.float32), (0, 0), 2.2)
grain = n1/n1.std()*0.75 + n2/n2.std()*0.55
pits = cv2.GaussianBlur(rng.random((S, S)).astype(np.float32), (0, 0), 1.6)
pits = np.clip((np.percentile(pits, 2.5) - pits) * 40, 0, 1)
syn = base + (grain*std)[..., None] - (pits*np.maximum(base.mean(2), 8)*0.6)[..., None]

# Überblendung: innen synthetisiert, aussen Original, Schrift immer ersetzt
a_rad = np.clip((R_SYN1 - rad) / (R_SYN1 - R_SYN0), 0, 1)
a = np.maximum(a_rad, cv2.GaussianBlur(M_fill.astype(np.float32), (0, 0), 2.5) * (rad < R_SYN1 + 6))
out = img*(1-a[..., None]) + syn*a[..., None]

# ---- Schrift in der Randzone: saubere Textur aus einem nahen Winkel eindrehen ----------
rim_fill = M_fill & (rad >= R_SYN1 - 6) & (rad < 452)
lab, n = ndi.label(ndi.binary_dilation(rim_fill, iterations=3))
for i in range(1, n+1):
    comp = lab == i
    ys, xs = np.nonzero(comp)
    best = None
    for deg in (4, -4, 7, -7, 10, -10, 14, -14, 18, -18, 24, -24, 30, -30, 40, -40, 55, -55):
        t = np.radians(deg)
        sx = C - 0.5 + (xs+0.5-C)*np.cos(t) - (ys+0.5-C)*np.sin(t)
        sy = C - 0.5 + (xs+0.5-C)*np.sin(t) + (ys+0.5-C)*np.cos(t)
        sxi = np.clip(np.round(sx).astype(int), 0, S-1); syi = np.clip(np.round(sy).astype(int), 0, S-1)
        if (~M_fill[syi, sxi]).mean() > 0.985:
            best = deg; break
    if best is None:
        print('Randstelle ohne saubere Quelle', i, comp.sum()); continue
    t = np.radians(best)
    mx = (C - 0.5 + (xx+0.5-C)*np.cos(t) - (yy+0.5-C)*np.sin(t)).astype(np.float32)
    my = (C - 0.5 + (xx+0.5-C)*np.sin(t) + (yy+0.5-C)*np.cos(t)).astype(np.float32)
    rot = cv2.remap(img, mx, my, cv2.INTER_LINEAR)
    ca = cv2.GaussianBlur(comp.astype(np.float32), (0, 0), 2.0)[..., None]
    out = out*(1-ca) + rot*ca
    print('Randstelle', i, 'Pixel', int(comp.sum()), 'Drehung', best)

out = np.clip(out, 0, 255).astype(np.uint8)
cv2.imwrite(f'{OUT}/center_synth.png', out)
cv2.imwrite(f'{OUT}/center_synth_small.png', cv2.resize(out, (608, 608), interpolation=cv2.INTER_AREA))
print('Betonmitte erstellt')
