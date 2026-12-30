# Vergleicht die Aufnahmen aus intro-test.js mit den echten Bildern des Films.
# Der Film wird aus den Stücken film/<fassung>/NN.js des Repos ardit-urwald wieder zu einer MP4-Datei
# zusammengesetzt; ffmpeg holt daraus das erwartete Bild. Fenster, Knöpfe und Hinweis werden ausgeblendet.
# Aufruf aus dem Ordner entwurf-urwald-intro-2026-12-30 (nach intro-test.js mit demselben Bilder-Ordner):
#   URWALD=/pfad/zu/ardit-urwald python3 -I pruefung/filmbild-check.py <bilder-ordner>
import base64
import glob
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageStat

ORDNER = sys.argv[1]
URWALD = os.environ.get('URWALD', os.path.join(os.path.dirname(__file__), '../../../../ardit-urwald'))
GRENZE = 14   # mittlere Abweichung je Farbkanal (0–255); ein hängendes altes Bild liegt bei 30 und mehr


def film(art):
    ziel = os.path.join(ORDNER, f'film-{art}.mp4')
    if not os.path.exists(ziel):
        with open(ziel, 'wb') as f:
            for p in sorted(glob.glob(os.path.join(URWALD, 'film', art, '*.js'))):
                m = re.match(r'FILMTEIL\((\d+),"([A-Za-z0-9+/=]+)"\)\s*;?\s*$', open(p, encoding='ascii').read())
                f.write(base64.b64decode(m.group(2)))
    return ziel


fehler = 0
for e in json.load(open(os.path.join(ORDNER, 'filmbilder.json'), encoding='utf-8')):
    soll_datei = e['datei'][:-4] + '-soll.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', film(e['art']), '-vf', f"select=eq(n\\,{e['bild']})",
                    '-frames:v', '1', '-update', '1', soll_datei], check=True)
    ist = Image.open(e['datei']).convert('RGB')
    soll = Image.open(soll_datei).convert('RGB')
    vw, vh = ist.size
    s = max(vw / soll.width, vh / soll.height)              # wie object-fit: cover
    sw, sh = round(soll.width * s), round(soll.height * s)
    x0, y0 = (sw - vw) // 2, (sh - vh) // 2
    soll = soll.resize((sw, sh), Image.LANCZOS).crop((x0, y0, x0 + vw, y0 + vh))
    maske = Image.new('L', (vw, vh), 255)
    d = ImageDraw.Draw(maske)
    for r in e['maske']:
        d.rectangle([round(v) for v in r], fill=0)
    diff = ImageStat.Stat(ImageChops.difference(ist, soll), mask=maske).mean
    wert = sum(diff) / 3
    ok = wert < GRENZE
    fehler += not ok
    print(f"{'ok    ' if ok else 'FEHLER'} {os.path.basename(e['datei'])}: Bild {e['bild']} ({e['art']}), Abweichung {wert:.1f}")
print('Alle Aufnahmen zeigen das richtige Filmbild' if not fehler else f'{fehler} Aufnahmen weichen ab')
sys.exit(1 if fehler else 0)
