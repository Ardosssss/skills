# Vorher/Nachher-Bild für Option B zusammenstellen. Aufruf aus fixpass-2026-12-07: python3 -I pruefung/option-bilder.py
import os
from PIL import Image, ImageDraw, ImageFont

RAW = 'pruefung/roh'
RED, INK, BG, GAP = (180, 35, 24), (15, 46, 70), (232, 230, 224), 40
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
ROWS = [
    ('satz-desktop', 'Satz «Was ich mache», Satzmitte in der Bildmitte (Desktop)', 0.4),
    ('was-ich-mache-390', 'Überschrift «Was ich mache» über dem Gartenbild (Handy)', 1.0),
    ('bildunterschrift-390', 'Bildunterschrift im Abschnitt «Mehr» (Handy)', 1.0),
    ('kontaktknopf-desktop', 'Kontaktknopf «E-Mail senden» (Desktop)', 1.0),
]


def text_bar(w, text, h, size, fill, color='white'):
    im = Image.new('RGB', (w, h), fill)
    ImageDraw.Draw(im).text((16, (h - size) // 2 - 2), text, font=F(size), fill=color)
    return im


blocks = []
for key, title, scale in ROWS:
    a = Image.open(f'{RAW}/option-{key}-vorher.png').convert('RGB')
    b = Image.open(f'{RAW}/option-{key}-nachher.png').convert('RGB')
    if scale != 1.0:
        a = a.resize((int(a.width * scale), int(a.height * scale)), Image.LANCZOS)
        b = b.resize((int(b.width * scale), int(b.height * scale)), Image.LANCZOS)
    w = a.width + b.width + GAP * 3
    row = Image.new('RGB', (w, a.height + 64 + GAP), BG)
    d = ImageDraw.Draw(row)
    d.text((GAP, 12), 'vorher (live)', font=F(30), fill=INK)
    d.text((GAP * 2 + a.width, 12), 'nachher (Option B)', font=F(30), fill=INK)
    row.paste(a, (GAP, 56)); row.paste(b, (GAP * 2 + a.width, 56))
    blocks.append(text_bar(w, title, 64, 30, INK))
    blocks.append(row)
W = max(x.width for x in blocks)
head = text_bar(W, 'ENTWURF – NICHT LIVE · Option B Kontrast · vorher / nachher', 84, 38, RED)
out = Image.new('RGB', (W, head.height + sum(x.height for x in blocks)), BG)
out.paste(head, (0, 0)); y = head.height
for x in blocks:
    out.paste(x, (0, y)); y += x.height
os.makedirs('option-kontrast', exist_ok=True)
out.save('option-kontrast/vorher-nachher.jpg', 'JPEG', quality=82, optimize=True, progressive=True)
print('option-kontrast/vorher-nachher.jpg', out.size, os.path.getsize('option-kontrast/vorher-nachher.jpg'), 'B')
