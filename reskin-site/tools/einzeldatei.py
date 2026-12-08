#!/usr/bin/env python3
"""Erzeugt vorschau-reskin.html: die ganze Startseite in einer einzigen Datei.

Praktisch zum Weitergeben oder Öffnen per Doppelklick, ohne lokalen Server.
CSS, JavaScript, Schrift und Icons werden eingebettet. Nur Python-Standardbibliothek.

Aufruf im Ordner reskin-site:
    python3 tools/einzeldatei.py
"""
import base64
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'


def data_uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def replace_once(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f'Abbruch: «{what}» wurde in index.html nicht genau einmal gefunden.')
    return text.replace(old, new)


def main():
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    css = (ASSETS / 'site.css').read_text(encoding='utf-8')
    js = (ASSETS / 'site.js').read_text(encoding='utf-8')

    # Schrift direkt ins CSS
    font = 'url(fonts/cormorant-garamond.woff2)'
    if font not in css:
        sys.exit('Abbruch: Schrift-URL in site.css nicht gefunden.')
    css = css.replace(font, 'url(' + data_uri(ASSETS / 'fonts' / 'cormorant-garamond.woff2', 'font/woff2') + ')')

    for marker in ('</style', '</script'):
        if marker in css.lower() or (marker == '</script' and marker in js.lower()):
            sys.exit(f'Abbruch: «{marker}» darf nicht im eingebetteten Code stehen.')

    html = re.sub(r'\n<link rel="preload" href="assets/fonts/[^"]+" as="font"[^>]*>', '', html, count=1)
    html = replace_once(html, '<link rel="stylesheet" href="assets/site.css">', '<style>\n' + css.strip() + '\n</style>', 'site.css')
    html = replace_once(html, '<script src="assets/site.js" defer></script>', '<script>\n' + js.strip() + '\n</script>', 'site.js')
    html = replace_once(html, 'href="assets/favicon.svg"', 'href="' + data_uri(ASSETS / 'favicon.svg', 'image/svg+xml') + '"', 'favicon')
    html = replace_once(html, 'href="assets/apple-touch-icon.png"', 'href="' + data_uri(ASSETS / 'apple-touch-icon.png', 'image/png') + '"', 'apple-touch-icon')
    html = replace_once(html, '<!doctype html>\n', '<!doctype html>\n<!-- Automatisch erzeugt mit tools/einzeldatei.py aus index.html und assets/. Nicht von Hand bearbeiten. -->\n', 'doctype')

    out = ROOT / 'vorschau-reskin.html'
    out.write_text(html, encoding='utf-8')
    print(f'{out.name} geschrieben ({out.stat().st_size / 1024:.0f} kB)')


if __name__ == '__main__':
    main()
