#!/usr/bin/env python3
# Schneidet den echten Efeu von der linken Felswand aus dem Garten-Video aus und packt die Blattgruppen in einen Atlas.
# Eingabe: das hochgerechnete Standbild des Videos (Median aller Bilder, Real-ESRGAN x2, 3840 x 2880).
# Aufruf: python3 tools/ranken-aus-video.py plate-x2.png assets/vine-atlas.webp tools/vine-atlas.json
# Ablauf: Blattfarbe (Farbton, Sättigung, Helligkeit) -> Trimap -> Closed-Form-Matting (pymatting)
#         -> Vordergrundfarben ohne Fels -> Blattgruppen mit Ansatz- und Endpunkt -> Atlas (WebP mit Alpha) + JSON.
import sys, json, time, numpy as np, cv2
from PIL import Image
from pymatting import estimate_alpha_cf, estimate_foreground_ml

def cut(img, box, poly, name, hi=0.8, lo=0.25, er=2, di=5, hmin=44, smin=0.55, vmin=0.07):
    t0=time.time()
    x0,y0,x1,y1=box; c=img[y0:y1,x0:x1]
    hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV_FULL).astype(np.float32)
    H=hsv[...,0]*360/256; S=hsv[...,1]/255; V=hsv[...,2]/255
    cl=lambda x:np.clip(x,0,1)
    s=cv2.GaussianBlur(cl((H-hmin)/14)*cl((S-smin)/0.25)*cl((V-vmin)/0.12),(0,0),0.8)
    reg=np.zeros(s.shape,np.uint8); cv2.fillPoly(reg,[np.array(poly,np.int32)],1)
    fg=((s>hi)&(reg>0)).astype(np.uint8)
    fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    # kleine Inseln weg
    n,lab,st,_=cv2.connectedComponentsWithStats(fg,8)
    keep=np.zeros(n,bool); keep[1:]=st[1:,cv2.CC_STAT_AREA]>=60; fg=keep[lab].astype(np.uint8)
    maybe=((s>lo)&(reg>0)).astype(np.uint8)
    near=cv2.dilate(fg,np.ones((2*di+1,2*di+1),np.uint8))
    tri=np.zeros(s.shape,np.float64)
    tri[:]=0; tri[(near>0)&(maybe>0)]=0.5; tri[cv2.erode(fg,np.ones((2*er+1,2*er+1),np.uint8))>0]=1
    tri[(near>0)&(maybe==0)]=0.5*(cv2.dilate(fg,np.ones((3,3),np.uint8))[(near>0)&(maybe==0)]>0)
    rgb=cv2.cvtColor(c,cv2.COLOR_BGR2RGB).astype(np.float64)/255
    a=estimate_alpha_cf(rgb,tri)
    a[tri==0]=0; a[tri==1]=1
    a=np.where(a<0.04,0,a)
    F=estimate_foreground_ml(rgb,a)
    out=np.dstack([np.clip(F*255,0,255),np.clip(a*255,0,255)]).round().astype(np.uint8)
    print(name,out.shape,f'{time.time()-t0:.0f}s',flush=True)
    return out

A = 0.75                      # Atlas-Massstab gegenüber dem hochgerechneten Standbild
iv = cut(cv2.imread(sys.argv[1]), (480, 150, 1010, 1500), [(150, 0), (370, 0), (450, 450), (450, 780), (390, 950), (300, 1300), (70, 1300), (95, 1000), (150, 700)], 'ivy').astype(np.float32) / 255
rgb, a = iv[..., :3].copy(), iv[..., 3].copy()
# Helligkeit so anheben, wie die Blätter im Video vor dem dunklen Fels wirken (Farbton bleibt)
l = rgb.max(axis=2, keepdims=True) + 1e-4
rgb = np.clip(rgb * (np.clip(1.3 * l ** 0.85, 0, 1) / l), 0, 1)
a[a < 0.08] = 0
m = (a > 0.24).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((5, 5), np.uint8)), 8)
labd = lab
pieces = []
def add(mask, kind):
    ys, xs = np.nonzero(mask * (a > 0.24))
    if len(ys) < 130: return
    x0, x1, y0, y1 = xs.min() - 4, xs.max() + 5, ys.min() - 4, ys.max() + 5
    x0, y0 = max(0, x0), max(0, y0)
    sub_a = (a * cv2.dilate(mask.astype(np.uint8), np.ones((7, 7), np.uint8)))[y0:y1, x0:x1]
    sub = np.dstack([rgb[y0:y1, x0:x1] * sub_a[..., None], sub_a])   # vormultipliziert skalieren
    h, w = sub.shape[:2]
    W, H = max(2, round(w * A)), max(2, round(h * A))
    sc = cv2.resize(sub, (W, H), interpolation=cv2.INTER_AREA)
    al = np.clip(sc[..., 3], 0, 1); col = np.where(al[..., None] > 1e-3, sc[..., :3] / np.maximum(al[..., None], 1e-3), 0)
    rgba = np.dstack([np.clip(col, 0, 1), al])
    # Ansatz: Mitte der obersten Blattmasse; Ende: Mitte der untersten
    mass = (al > 0.3)
    rows = np.nonzero(mass.any(axis=1))[0]
    top, bot = rows.min(), rows.max()
    band = max(3, (bot - top) // 8)
    yy, xx = np.nonzero(mass[top:top + band]); ax = xx.mean(); ay = top + 2
    yy, xx = np.nonzero(mass[bot - band:bot + 1]); bx = xx.mean(); by = bot
    pieces.append(dict(img=rgba, ax=ax, ay=ay, bx=bx, by=by, kind=kind, area=int(mass.sum())))
for i in range(1, n):
    comp = (labd == i)
    real = int((m * comp).sum())
    if real < 130: continue
    add(comp, 'leaf' if real < 1000 else 'spray')
    # grosse Gruppen zusätzlich an der dünnsten Stelle teilen: mehr Abwechslung
    if real > 8000:
        ys, xs = np.nonzero(comp * m)
        y0, y1 = ys.min(), ys.max()
        prof = np.array([(comp[y] * m[y]).sum() for y in range(y0, y1 + 1)], np.float32)
        prof = np.convolve(prof, np.ones(15) / 15, 'same')
        lo, hi = int(len(prof) * 0.35), int(len(prof) * 0.65)
        cut = y0 + lo + int(np.argmin(prof[lo:hi]))
        up = comp.copy(); up[cut:] = False
        dn = comp.copy(); dn[:cut] = False
        add(up, 'spray'); add(dn, 'spray')
# Atlas packen (Regale)
AW = 720; x = y = rowh = 0; pad = 2
for p in sorted(pieces, key=lambda p: -p['img'].shape[0]):
    h, w = p['img'].shape[:2]
    if x + w + pad > AW: x = 0; y += rowh + pad; rowh = 0
    p['x'], p['y'] = x, y; x += w + pad; rowh = max(rowh, h)
AH = y + rowh
atlas = np.zeros((AH, AW, 4), np.float32)
for p in pieces:
    h, w = p['img'].shape[:2]; atlas[p['y']:p['y'] + h, p['x']:p['x'] + w] = p['img']
out = Image.fromarray((atlas * 255).round().astype(np.uint8), 'RGBA')
out.save(sys.argv[2], 'WEBP', quality=90, alpha_quality=100, method=6)
meta = [[int(p['x']), int(p['y']), int(p['img'].shape[1]), int(p['img'].shape[0]), round(float(p['ax']), 1), round(float(p['ay']), 1), round(float(p['bx']), 1), round(float(p['by']), 1), 1 if p['kind'] == 'leaf' else 0] for p in pieces]
json.dump(dict(w=AW, h=AH, scale=A, p=meta), open(sys.argv[3], 'w'))
print(len(pieces), 'Stücke', AW, 'x', AH, sum(1 for p in pieces if p['kind'] == 'leaf'), 'Einzelblätter')
