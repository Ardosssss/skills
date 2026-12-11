#!/usr/bin/env python3
"""Schritt 4: Betontexturen für die interaktive Materialansicht (vollständig selbst erzeugt).

Ausgang (in <work>/tex):
  beton-flaeche.webp    1600 x 1200  Sichtbeton mit Poren, Schalungsfugen und Ankerlöchern,
                                     Licht von links oben
  beton-schnitt.webp     900 x 900   diamantgesägte Schnittfläche mit Zuschlagkörnern
  kosmetik-vorher.webp  1200 x 900   Betonkante mit Abplatzungen, Lunkern und Haarriss
  kosmetik-nachher.webp 1200 x 900   dieselbe Probe, Kante und Oberfläche ausgebessert

Alle Zufallsgeneratoren haben feste Startwerte: derselbe Lauf ergibt dieselben Bilder.
"""
import argparse
import os
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--work', default='work', help='Arbeitsordner (Standard: work)')
TEX = os.path.join(ap.parse_args().work, 'tex')
os.makedirs(TEX, exist_ok=True)
LIGHT = np.array([-0.55, -0.62, 0.56]); LIGHT = LIGHT/np.linalg.norm(LIGHT)


def fbm(h, w, scale, octaves, rng, persistence=0.5):
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        s = max(scale / (2**o), 1.5)
        gh, gw = int(h/s) + 4, int(w/s) + 4
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        up = cv2.resize(g, (int(gw*s), int(gh*s)), interpolation=cv2.INTER_CUBIC)
        oy, ox = rng.integers(0, max(1, up.shape[0]-h)), rng.integers(0, max(1, up.shape[1]-w))
        acc += up[oy:oy+h, ox:ox+w]*amp; tot += amp; amp *= persistence
    acc /= tot
    return acc/ (acc.std() + 1e-6)


def shade(height, strength=1.0):
    gy, gx = np.gradient(height)
    n = np.dstack([-gx*strength, -gy*strength, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    d = (n*LIGHT).sum(2)
    flat = LIGHT[2]
    return d/flat


def disc_stamp(arr, cx, cy, r, val, mode='min', soft=1.0):
    h, w = arr.shape
    x0, x1 = int(max(cx-r-3, 0)), int(min(cx+r+4, w)); y0, y1 = int(max(cy-r-3, 0)), int(min(cy+r+4, h))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xx-cx)**2 + (yy-cy)**2)
    prof = np.clip((r - d)/soft, 0, 1)
    if mode == 'min':
        arr[y0:y1, x0:x1] = np.minimum(arr[y0:y1, x0:x1], 1 - prof*(1-val))
    elif mode == 'add':
        arr[y0:y1, x0:x1] += prof*val


def concrete_face(h, w, rng, base=(122, 116, 112), pores=True, pore_density=1.0, mottle=0.07):
    """Returns (albedo float RGB, height map)."""
    m1 = fbm(h, w, 320, 4, rng)
    m2 = fbm(h, w, 60, 3, rng)
    grain = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.6)
    grain /= grain.std()
    tone = 1 + mottle*m1 + 0.025*m2 + 0.035*grain
    # sand specks
    sp = rng.random((h, w)).astype(np.float32)
    tone += np.where(sp > 0.9975, 0.10, 0) - np.where(sp < 0.002, 0.12, 0)
    alb = np.dstack([tone*base[0], tone*base[1], tone*base[2]]).astype(np.float32)
    # subtle hue drift (concrete is never perfectly grey)
    hue = fbm(h, w, 500, 2, rng)
    alb[..., 0] *= 1 + 0.012*hue; alb[..., 2] *= 1 - 0.012*hue
    height = 0.8*m2 + 0.35*grain
    pore_map = np.ones((h, w), np.float32)
    if pores:
        n = int(h*w/3800*pore_density)
        # clustered pores: more of them near random cluster centres
        centers = rng.random((max(3, n//60), 2)) * [w, h]
        for i in range(n):
            if rng.random() < 0.55:
                c = centers[rng.integers(len(centers))]
                x, y = c + rng.standard_normal(2)*[w*0.06, h*0.05]
            else:
                x, y = rng.random()*w, rng.random()*h
            r = float(np.clip(rng.lognormal(0.35, 0.5), 0.7, 5.5))
            disc_stamp(pore_map, x, y, r, 0.0, 'min', soft=0.9)
        pore_depth = 1 - pore_map
        height -= pore_depth*9
        alb *= (1 - 0.55*pore_depth)[..., None]
    return alb, height, pore_map


def finish(alb, height, strength=0.9, vignette=None):
    s = shade(cv2.GaussianBlur(height, (0, 0), 0.7), strength)
    img = alb * (0.80 + 0.20*s)[..., None]
    if vignette is not None:
        img *= vignette[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def save(img, name, q=82):
    Image.fromarray(img).save(os.path.join(TEX, f'{name}.webp'), quality=q, method=6)


# ------------------------------------------------------------------ slab
def make_slab():
    rng = np.random.default_rng(11)
    W, H = 1600, 1200
    alb, height, _ = concrete_face(H, W, rng, base=(124, 118, 114), pore_density=1.0, mottle=0.045)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # formwork panel joints (fine ridge + slightly darker line)
    for x in (int(W*0.705),):
        d = np.abs(xx - x)
        height += np.exp(-(d/1.3)**2)*2.2
        alb *= (1 - 0.10*np.exp(-(d/2.0)**2))[..., None]
    for y in (int(H*0.335),):
        d = np.abs(yy - y)
        height += np.exp(-(d/1.3)**2)*2.2
        alb *= (1 - 0.10*np.exp(-(d/2.0)**2))[..., None]
    # tie holes (plugged, slightly recessed)
    holes = [(0.14, 0.17), (0.14, 0.83), (0.50, 0.17), (0.50, 0.83), (0.86, 0.17), (0.86, 0.83)]
    for fx, fy in holes:
        cx, cy, r = fx*W, fy*H, 13
        d = np.sqrt((xx-cx)**2 + (yy-cy)**2)
        rim = np.clip((r+2 - d)/2.0, 0, 1)
        plug = np.clip((r-2 - d)/1.5, 0, 1)
        height -= rim*6 - plug*2.5
        alb *= (1 - 0.30*rim + 0.12*plug)[..., None]
        alb[..., 0] -= plug*4; alb[..., 2] += plug*3
    vign = 1.06 - 0.16*(((xx/W - 0.30)**2)*0.9 + ((yy/H - 0.25)**2)*1.1)
    img = finish(alb, height, 1.0, vign)
    save(img, 'beton-flaeche', 80)
    return img


# --------------------------------------------------------------- cut face
def make_cut():
    rng = np.random.default_rng(5)
    W = H = 900
    matrix = 1 + 0.05*fbm(H, W, 120, 3, rng) + 0.03*cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)
    img = np.dstack([matrix*150, matrix*145, matrix*139]).astype(np.float32)
    palette = np.array([[112, 108, 106], [140, 133, 126], [163, 152, 139], [86, 82, 80], [181, 173, 164],
                        [124, 112, 99], [97, 96, 98], [150, 146, 141]], np.float32)
    n = 1500
    for i in range(n):
        r = float(np.clip(rng.lognormal(1.6, 0.6), 2, 30))
        cx, cy = rng.random()*W, rng.random()*H
        k = rng.integers(5, 9)
        ang = np.sort(rng.random(k))*2*np.pi
        rr = r*(0.65 + 0.35*rng.random(k))
        sx = 1 + rng.random()*0.5
        pts = np.stack([cx + np.cos(ang)*rr*sx, cy + np.sin(ang)*rr], 1)
        rot = rng.random()*np.pi
        c, s = np.cos(rot), np.sin(rot)
        pts = (pts - [cx, cy]) @ np.array([[c, -s], [s, c]]) + [cx, cy]
        col = palette[rng.integers(len(palette))] * (0.92 + 0.16*rng.random())
        mask = np.zeros((H, W), np.uint8)
        cv2.fillPoly(mask, [np.round(pts*4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        a = (mask/255.0)[..., None]
        tex = 1 + 0.05*rng.standard_normal()
        img = img*(1-a) + (col*tex)*a
    # fine saw arcs of the diamond blade
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    arcs = np.sin(np.sqrt((xx+1400)**2 + (yy-300)**2)/2.3)
    img *= (1 + 0.018*arcs)[..., None]
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.6)
    img *= (1 + 0.025*grain/grain.std())[..., None]
    save(np.clip(img, 0, 255).astype(np.uint8), 'beton-schnitt', 80)


# ----------------------------------------------------- Betonkosmetik pair
def jagged_polygon(rng, x0, x1, top, depth, n=14):
    """Irregular breakout outline below an edge at y=top between x0..x1."""
    xs = np.linspace(x0, x1, n)
    prof = np.sin(np.linspace(0, np.pi, n))**0.8
    ys = top + depth*prof*(0.6 + 0.5*rng.random(n))
    ys[0] = ys[-1] = top
    xs[1:-1] += rng.normal(0, (x1-x0)/n*0.35, n-2)
    pts = [(x0 - 6, top - 30)] + list(zip(xs, ys)) + [(x1 + 6, top - 30)]
    return np.array(pts, np.float32)


def make_kosmetik():
    rng = np.random.default_rng(23)
    W, H = 1200, 900
    EDGE = 300
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    alb, height, pore_map = concrete_face(H, W, rng, base=(132, 126, 121), pore_density=0.35, mottle=0.06)
    # backdrop above the edge: dark studio gradient (page anthracite)
    back = np.dstack([np.full((H, W), v, np.float32) for v in (24, 22, 22)])
    back *= (1.15 - 0.35*(yy/EDGE))[..., None].clip(0.7, 1.2)
    rng2 = np.random.default_rng(99)
    # ---------- AFTER: clean edge with a small chamfer highlight ----------
    face_mask = np.clip(yy - EDGE + 0.5, 0, 1)
    chamfer = np.exp(-((yy - EDGE - 3.5)/2.6)**2)
    h_after = height.copy()
    # repaired spots: a touch smoother and very slightly lighter
    breakouts = [(70, 330, 118), (400, 515, 58), (585, 870, 150), (950, 1120, 84)]
    repair = np.zeros((H, W), np.float32)
    polys = []
    for x0, x1, dep in breakouts:
        poly = jagged_polygon(rng2, x0, x1, EDGE, dep)
        polys.append(poly)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.round(poly*4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        repair = np.maximum(repair, cv2.GaussianBlur(m.astype(np.float32)/255, (0, 0), 6))
    alb_after = alb.copy()
    alb_after *= (1 + 0.018*repair)[..., None]
    # pores mostly filled after the repair
    filled = 1 - (1 - pore_map)*0.12
    alb_after = alb_after / np.maximum(1 - 0.55*(1-pore_map), 0.3)[..., None] * (1 - 0.55*(1-filled))[..., None]
    h_after = h_after + (1 - pore_map)*9*0.88
    img_after = finish(alb_after, h_after, 0.9)
    img_after = img_after.astype(np.float32) * (1 + 0.55*chamfer)[..., None]
    img_after = back*(1-face_mask[..., None]) + img_after*face_mask[..., None]
    # soft contact shadow of the edge onto nothing: slight darkening right under chamfer
    img_after *= (1 - 0.10*np.exp(-((yy - EDGE - 12)/6)**2))[..., None]
    img_after = np.clip(img_after, 0, 255).astype(np.uint8)

    # ---------- BEFORE: spalled edge, open pores, hairline crack ----------
    alb_b = alb.copy(); h_b = height.copy()
    # extra, larger open pores (Lunker)
    lunk = np.ones((H, W), np.float32)
    for i in range(85):
        x, y = rng2.random()*W, EDGE + 40 + rng2.random()*(H-EDGE-60)
        r = float(np.clip(rng2.lognormal(1.25, 0.45), 2.0, 9))
        disc_stamp(lunk, x, y, r, 0.0, 'min', soft=1.0)
    alb_b *= (1 - 0.62*(1-lunk))[..., None]; h_b -= (1-lunk)*10
    # hairline crack from the large breakout downwards
    crack = np.zeros((H, W), np.uint8)
    def walk(x, y, steps, drift):
        pts = [(x, y)]
        for i in range(steps):
            px, py = pts[-1]
            pts.append((px + rng2.normal(drift, 6), py + 11 + rng2.normal(0, 4)))
        return pts
    main = walk(735, EDGE + 128, 44, 1.5)
    branch = walk(*main[18], 16, 7)
    for pts, w in ((main, 1), (branch, 1)):
        cv2.polylines(crack, [np.round(np.array(pts)*4).astype(np.int32)], False, 255, w, cv2.LINE_AA, shift=2)
    crack_f = cv2.GaussianBlur(crack.astype(np.float32)/255, (0, 0), 0.55)
    alb_b *= (1 - 0.42*crack_f)[..., None]; h_b -= crack_f*3
    img_b = finish(alb_b, h_b, 0.9).astype(np.float32)
    img_b *= (1 + 0.55*chamfer)[..., None]
    # breakouts: rough exposed core with aggregate, outlined by a shadowed rim
    rough_alb, rough_h, _ = concrete_face(H, W, rng2, base=(104, 98, 94), pore_density=1.6, mottle=0.12)
    agg = fbm(H, W, 7, 2, rng2)
    rough_h += 6*np.clip(agg, 0, None)
    rough_alb *= (1 + 0.10*np.clip(agg, -1, 1.5))[..., None]
    hole = np.zeros((H, W), np.float32)
    for poly in polys:
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.round(poly*4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        hole = np.maximum(hole, m.astype(np.float32)/255)
    # concave fracture: deeper towards the (missing) edge, steep wall at the outline
    dist_in = cv2.distanceTransform((hole > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    toward_edge = np.clip(1 - (yy - EDGE)/160, 0, 1)
    scoop = -np.clip(dist_in/10, 0, 1)**0.7 * (14 + 26*toward_edge)
    rough_h = rough_h*1.4 + scoop
    rough = finish(rough_alb, rough_h, 1.25).astype(np.float32)
    rim = np.clip(cv2.GaussianBlur(hole, (0, 0), 1.6) - hole*0.98, 0, 1)
    img_b = img_b*(1-hole[..., None]) + rough*hole[..., None]
    img_b *= (1 - 0.55*rim*1.8)[..., None].clip(0.3, 1)
    # cut the silhouette: above EDGE only where no breakout -> breakouts open to the backdrop
    face_b = face_mask.copy()
    top_open = np.zeros((H, W), np.float32)
    for poly in polys:
        m = np.zeros((H, W), np.uint8)
        # upper part of breakout polygon (first ~45% of depth) is missing material
        p2 = poly.copy(); p2[1:-1, 1] = EDGE + (p2[1:-1, 1] - EDGE)*0.55
        cv2.fillPoly(m, [np.round(p2*4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        top_open = np.maximum(top_open, m.astype(np.float32)/255)
    face_b = face_b*(1-top_open)
    img_b = back*(1-face_b[..., None]) + img_b*face_b[..., None]
    img_b *= (1 - 0.10*np.exp(-((yy - EDGE - 12)/6)**2))[..., None]
    img_b = np.clip(img_b, 0, 255).astype(np.uint8)
    save(img_b, 'kosmetik-vorher', 82)
    save(img_after, 'kosmetik-nachher', 82)


if __name__ == '__main__':
    make_slab()
    make_cut()
    make_kosmetik()
    print('Texturen erstellt in', TEX)
