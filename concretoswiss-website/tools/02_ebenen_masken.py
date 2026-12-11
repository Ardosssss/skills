#!/usr/bin/env python3
"""Schritt 2: Bildmasken für die Logoanimation aus dem Originalemblem ableiten.

Eingang : <work>/emblem_up_shift.png (1216 x 1216, Kreismitte 608/608, Radius 605.4)
Ausgang : <work>/out/core_<ebene>.npy  enge Masken (nur das Element selbst)
          <work>/out/m_<ebene>.npy     Ebenenmasken mit Sicherheitsrand für die Animation
          <work>/out/overlay.png       Kontrollbild: Ebenen farbig über dem Emblem
Ebenen  : g, t, slash, word (CONCRETO), swiss (SWISS und rote Linien), cross

Die Regionen sind von Hand vermessene Polygone in 2x-Pixeln (numpy-Indexkonvention).
Innerhalb jeder Region entscheidet die Helligkeit des Originals, was zum Element gehört.
So bleiben G, Strich und T exakt so, wie sie im Original aussehen.
"""
import argparse
import os

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--work', default='work', help='Arbeitsordner (Standard: work)')
WORK = ap.parse_args().work
OUT = os.path.join(WORK, 'out')
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(WORK, 'emblem_up_shift.png')
S = 1216
C = 608.0
R_OUTER = 605.4          # Kante der schwarzen Scheibe
R_RING = 452.0           # Grenze Metallring / Betonmitte (dunkle Rille)

img = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
lum = img[..., 0]*0.299 + img[..., 1]*0.587 + img[..., 2]*0.114
ls = cv2.GaussianBlur(lum, (0, 0), 1.0)
yy, xx = np.mgrid[0:S, 0:S]
rad = np.sqrt((xx+0.5-C)**2 + (yy+0.5-C)**2)


def poly(pts):
    m = np.zeros((S, S), np.uint8)
    p = np.array([[int(round(x*8)), int(round(y*8))] for x, y in pts], np.int32)
    cv2.fillPoly(m, [p], 255, lineType=cv2.LINE_AA, shift=3)
    return m.astype(np.float32)/255.0


# ------------------------------------------------------------------ Strich
# Mittellinien der Fugen ober- und unterhalb des diagonalen Strichs, von links nach rechts
UPPER_GAP = [(306, 656), (340, 640), (380, 617), (420, 593), (460, 573), (500, 549.5),
             (540, 528.5), (580, 505.5), (620, 484), (660, 464), (700, 444.5),
             (740, 424.5), (780, 404), (820, 386), (860, 369), (900, 351), (916, 346)]
LOWER_GAP = [(306, 664), (340, 652), (380, 631), (420, 611), (460, 591), (500, 572),
             (540, 552), (580, 531), (620, 510), (660, 489.5), (700, 467), (740, 447),
             (780, 421), (820, 401), (860, 381), (900, 361), (916, 352)]

G_REGION = ([(292, 280), (770, 272), (790, 300), (792, 398)] +
            [p for p in reversed(UPPER_GAP) if 306 <= p[0] <= 790] +
            [(296, 660), (288, 420)])
PIECE_REGION = ([(460, 590)] + [p for p in LOWER_GAP if 460 <= p[0] <= 630] +
                [(633, 506), (607, 612), (462, 612)])          # Ende des unteren G-Balkens
T_REGION = ([(633, 506)] + [p for p in LOWER_GAP if 640 <= p[0] <= 820] +
            [(872, 430), (931, 447), (897, 531), (790, 728), (628, 728), (612, 612)])
SLASH_REGION = UPPER_GAP + list(reversed(LOWER_GAP))
WORD_REGION = [(242, 731), (1030, 731), (1026, 760), (1012, 832), (230, 832),
               (212, 808), (211, 786), (224, 752)]
SWISS_TXT_REGION = [(440, 834), (782, 834), (782, 890), (440, 890)]
LINE_L_REGION = [(276, 845), (430, 845), (430, 876), (276, 876)]
LINE_R_REGION = [(790, 845), (942, 845), (942, 876), (790, 876)]
CROSS_REGION = [(569, 900), (652, 900), (652, 983), (569, 983)]


def comp_from(reg, thr, seeds=None, min_area=0, dil=3, fill=True):
    m = (reg > 0.5) & (ls > thr)
    lab, n = ndi.label(m)
    keep = np.zeros_like(m)
    if seeds:
        for x, y in seeds:
            if lab[y, x]:
                keep |= lab == lab[y, x]
            else:
                print('   Saatpunkt ausserhalb', (x, y))
    if min_area:
        areas = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n+1))
        for i, a in enumerate(areas, 1):
            if a >= min_area:
                keep |= lab == i
    if fill:
        keep = ndi.binary_fill_holes(keep)
    if dil:
        keep = ndi.binary_dilation(keep, iterations=dil)
    return keep.astype(np.float32) * reg


def feather(m, s=0.8):
    return np.clip(cv2.GaussianBlur(m, (0, 0), s), 0, 1)


reg = {k: poly(v) for k, v in dict(g=G_REGION, piece=PIECE_REGION, t=T_REGION,
                                   slash=SLASH_REGION, word=WORD_REGION, swiss=SWISS_TXT_REGION,
                                   ll=LINE_L_REGION, lr=LINE_R_REGION, cross=CROSS_REGION).items()}


def build(dil_gt, dil_word, dil_swiss):
    m_g = np.maximum(comp_from(reg['g'], 42, [(400, 330), (350, 450), (600, 430), (450, 560), (700, 320)], dil=dil_gt),
                     comp_from(reg['piece'], 42, [(600, 560)], dil=dil_gt))
    m_t = comp_from(reg['t'], 42, [(850, 490), (720, 650)], dil=dil_gt)
    m_slash = reg['slash']
    m_word = comp_from(reg['word'], 60, min_area=150, dil=dil_word, fill=False)
    m_swiss_txt = comp_from(reg['swiss'], 45, min_area=25, dil=dil_swiss, fill=False)
    red = img[..., 0] - 0.5*(img[..., 1] + img[..., 2])
    m_lines = (((reg['ll'] > 0.5) | (reg['lr'] > 0.5)) & (cv2.GaussianBlur(red, (0, 0), 1.0) > 25))
    m_lines = ndi.binary_dilation(m_lines, iterations=dil_swiss).astype(np.float32) * np.maximum(reg['ll'], reg['lr'])
    m_swiss = np.maximum(m_swiss_txt, m_lines)
    m_cross = reg['cross']
    masks = {
        'g': feather(m_g), 't': feather(m_t), 'slash': feather(m_slash, 0.6),
        'word': feather(m_word), 'swiss': feather(m_swiss), 'cross': feather(m_cross, 1.0),
    }
    # Exklusivität an den Nahtstellen: erst der Strich, dann G, dann T
    masks['g'] = masks['g'] * (1 - masks['slash'])
    masks['t'] = masks['t'] * (1 - masks['slash']) * (1 - masks['g'])
    return masks


cores = build(3, 3, 3)
for k, m in cores.items():
    np.save(f'{OUT}/core_{k}.npy', m)
masks = build(10, 7, 5)
for k, m in masks.items():
    np.save(f'{OUT}/m_{k}.npy', m)

# ---------------------------------------------------------------- Kontrollbild
ov = img.copy()
cols = dict(g=(255, 40, 40), t=(40, 120, 255), slash=(40, 255, 80), word=(255, 200, 0),
            swiss=(255, 0, 255), cross=(0, 255, 255))
for k, m in masks.items():
    a = 0.55*m[..., None]
    ov = ov*(1-a) + np.array(cols[k], np.float32)*a
Image.fromarray(np.clip(ov, 0, 255).astype(np.uint8)).save(f'{OUT}/overlay.png')
print('Masken erstellt:', ', '.join(masks))
