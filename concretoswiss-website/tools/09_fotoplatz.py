#!/usr/bin/env python3
"""Schritt 9: ein echtes Foto für einen Fotoplatz aufbereiten (Startseite und Wer wir sind).

Jeder Fotoplatz nennt seinen Dateipfad, zum Beispiel assets/img/fotos/rueckbau-800.webp. Aus einem
Foto entstehen genau diese Dateien:
  assets/img/fotos/<name>-1600.webp   1600 x 1200 px (4:3), WebP, Qualität 82
  assets/img/fotos/<name>-800.webp     800 x 600 px
Die Bildbearbeitung ist dieselbe wie in Schritt 8 (08_referenzbilder.py): nach der Lage der Kamera
gedreht (EXIF), in sRGB umgerechnet, mittig auf 4:3 zugeschnitten (mit --kein-zuschnitt ganz, auf
dunklem Grund), ohne Metadaten (kein EXIF, keine GPS-Position). Am Schluss stehen das fertige <img>
und die Stelle, an die es gehört, in der Ausgabe. Vorhandene Bilder werden nur mit --ueberschreiben
ersetzt. Der Name muss zu einem Platz auf den Seiten passen; den Pfad des Platzes (etwa
assets/img/fotos/team-800.webp) nimmt das Werkzeug ebenfalls.

Beispiel (im Ordner der Website):
  python3 tools/09_fotoplatz.py rueckbau foto.jpg --alt "Was auf dem Foto zu sehen ist"

Fotos von Personen nur mit deren Einverständnis verwenden, Fotos von Baustellen nur mit dem der
Auftraggeberin oder des Auftraggebers.
Exit-Codes: 0 in Ordnung, 1 Bilder schon vorhanden oder Foto nicht lesbar, 2 ungültige Angaben.
"""
import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True          # beim Laden von Schritt 8 kein __pycache__ anlegen

SCHRITT_8 = Path(__file__).resolve().with_name('08_referenzbilder.py')
# Breite eines Platzes: ab 720 px drei Spalten (höchstens 386 px), darunter die ganze Breite
SIZES = '(min-width: 1280px) 386px, (min-width: 720px) 31vw, 100vw'
PLATZ = re.compile(r'assets/img/fotos/([a-z0-9]+(?:-[a-z0-9]+)*)-800\.webp')
PFAD_ALS_NAME = re.compile(r'(?:.*/)?([a-z0-9]+(?:-[a-z0-9]+)*)-(?:800|1600)(?:\.webp)?')


def schritt_8_laden():
    """Lädt 08_referenzbilder.py als Modul (der Dateiname beginnt mit einer Ziffer)."""
    try:
        spec = importlib.util.spec_from_file_location('referenzbilder_08', SCHRITT_8)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
    except FileNotFoundError:
        sys.exit(f'Fehler: {SCHRITT_8.name} fehlt neben diesem Werkzeug; Schritt 9 nutzt dessen '
                 'Bildbearbeitung.')
    except ImportError as f:
        if getattr(f, 'name', '') == 'PIL' or 'PIL' in str(f):
            sys.exit('Fehler: Das Paket Pillow fehlt. Installieren mit: python3 -m pip install Pillow')
        raise
    return modul


r8 = schritt_8_laden()
Abbruch = r8.Abbruch


def _parser():
    ap = r8._Parser(description=__doc__, formatter_class=r8._Hilfe, add_help=False)
    ap._optionals.title = 'Optionen'
    ap._positionals.title = 'Angaben'
    ap.add_argument('-h', '--help', action='help', help='diese Hilfe anzeigen und beenden')
    ap.add_argument('name', metavar='NAME',
                    help='Name des Platzes wie im Dateipfad, zum Beispiel rueckbau oder team')
    ap.add_argument('foto', metavar='FOTO', help='das Foto (JPEG, PNG, WebP, TIFF …)')
    ap.add_argument('--alt', required=True, metavar='TEXT',
                    help='was auf dem Foto zu sehen ist (Pflicht, für Screenreader und Suchmaschinen)')
    ap.add_argument('--kein-zuschnitt', action='store_true',
                    help='ganzes Foto zeigen, auf dunklem Grund statt mittig auf 4:3 zuschneiden')
    ap.add_argument('--ueberschreiben', action='store_true', help='vorhandene Bilder ersetzen')
    ap.add_argument('--ordner', default=str(Path(__file__).resolve().parent.parent),
                    help='Ordner der Website (Standard: der Ordner über tools/)')
    return ap


def plaetze_finden(ordner):
    """{Name: [(Datei, Zeile, noch leer?), …]} aller Stellen, die assets/img/fotos/<Name>-800.webp
    nennen: jeder offene Platz (span.fotoplatz__pfad) und je Seite das erste eingesetzte Bild
    (ein <img> nennt den Pfad in src und srcset)."""
    plaetze = {}
    for seite in sorted(ordner.glob('*.html')):
        try:
            text = seite.read_text('utf-8', 'replace')
        except OSError:
            continue
        for m in PLATZ.finditer(text):
            anfang = text.rfind('\n', 0, m.start()) + 1
            ende = text.find('\n', m.end())
            offen = 'fotoplatz__pfad' in text[anfang:ende if ende >= 0 else len(text)]
            eintrag = (seite.name, text.count('\n', 0, m.start()) + 1, offen)
            stellen = plaetze.setdefault(m.group(1), [])
            if offen:
                if not any(s[:2] == eintrag[:2] for s in stellen):
                    stellen.append(eintrag)
            elif not any(s[0] == seite.name and not s[2] for s in stellen):
                stellen.append(eintrag)
    return plaetze


def angaben_pruefen(args, ordner):
    roh = ' '.join(args.name.split())
    m = PFAD_ALS_NAME.fullmatch(roh)
    name = m.group(1) if m else roh
    if not r8.SLUG.fullmatch(name) or len(name) > r8.SLUG_MAX:
        raise Abbruch(f'NAME «{roh}»: nur Kleinbuchstaben a bis z, Ziffern und einzelne Bindestriche '
                      f'(keine Umlaute, ü als ue), höchstens {r8.SLUG_MAX} Zeichen, zum Beispiel rueckbau.')
    alt = ' '.join(args.alt.split())
    if not alt:
        raise Abbruch('--alt darf nicht leer sein: kurz beschreiben, was auf dem Foto zu sehen ist.')
    try:
        if not ordner.is_dir():
            raise Abbruch(f'Den Ordner {ordner} gibt es nicht.')
        seiten = [p for p in ordner.glob('*.html') if p.is_file()]
    except OSError as f:
        raise Abbruch(f'Der Ordner {ordner} lässt sich nicht prüfen ({f.strerror or f}).')
    if not seiten:
        raise Abbruch(f'Im Ordner {ordner} gibt es keine Seiten (*.html). Ist das der Ordner der Website?')
    plaetze = plaetze_finden(ordner)
    if name not in plaetze:
        bekannt = ', '.join(sorted(plaetze)) or 'keine'
        raise Abbruch(f'Keine Seite nennt den Platz assets/img/fotos/{name}-800.webp. Plätze auf den '
                      f'Seiten: {bekannt}. Für einen neuen Platz zuerst den Platz mit diesem Pfad in die '
                      'Seite einfügen.')
    foto = Path(args.foto)
    try:
        if not foto.is_file():
            raise Abbruch(f'{foto} ist ein Ordner, kein Foto.' if foto.is_dir()
                          else f'Die Datei {foto} gibt es nicht.')
    except OSError as f:                       # Name zu lang, keine Rechte
        raise Abbruch(f'Die Datei {foto} lässt sich nicht prüfen ({f.strerror or f}).')
    return name, alt, foto, plaetze[name]


def bild_html(name, alt):
    p = f'assets/img/fotos/{name}'
    return '\n'.join([
        f'<img src="{p}-800.webp"',
        f'     srcset="{p}-800.webp 800w, {p}-1600.webp 1600w"',
        f'     sizes="{SIZES}"',
        f'     width="800" height="600" alt="{r8.e(alt)}" loading="lazy" decoding="async">',
    ])


def ausfuehren(args):
    ordner = Path(args.ordner)
    name, alt, foto, stellen = angaben_pruefen(args, ordner)
    zielordner = ordner / 'assets' / 'img' / 'fotos'
    ziele = [zielordner / f'{name}-{b}.webp' for b, _ in r8.GROESSEN]
    try:
        vorhanden = [z for z in ziele if z.exists()]
    except OSError as f:
        raise Abbruch(f'Der Ordner {zielordner} lässt sich nicht prüfen ({f.strerror or f}).', 1)
    if vorhanden and not args.ueberschreiben:
        raise Abbruch('Diese Bilder gibt es schon: ' + ', '.join(z.name for z in vorhanden)
                      + f' (in {zielordner}). Mit --ueberschreiben ersetzen.', 1)

    # Erst im Speicher aufbereiten: Ist das Foto nicht lesbar, wird nichts geschrieben
    bild = r8.laden(foto)
    w, h = bild.size
    ausgaben, faktor, flaeche = r8.aufbereiten(bild, not args.kein_zuschnitt)
    # Wie in Schritt 8 nur, wenn die Fassung 1600 x 1200 vergrössert werden muss (Faktor gerundet über
    # 1,00): Bei 1599 px Breite käme sonst «um den Faktor 1,00 vergrössert».
    if round(faktor, 2) > 1:
        r8.warnen(f'{foto.name} ist kleiner als 1600 x 1200 px (genutzt {flaeche[0]:.0f} x {flaeche[1]:.0f} '
                  f'px). Die grosse Fassung wird um den Faktor {r8.zahl(faktor)} vergrössert und wirkt '
                  'unscharf; wenn möglich das Originalfoto verwenden.')
    dateien, teile = [], []
    for (b, h2), bild_aus in ausgaben.items():
        daten = r8.webp(bild_aus)
        dateien.append((zielordner / f'{name}-{b}.webp', daten))
        teile.append(f'{name}-{b}.webp {b} x {h2} ({max(1, round(len(daten) / 1024))} KB)')
    try:
        zielordner.mkdir(parents=True, exist_ok=True)
        for ziel, daten in dateien:
            ziel.write_bytes(daten)
    except OSError as f:
        raise Abbruch(f'Speichern in {zielordner} fehlgeschlagen ({f}). Schon gespeicherte Bilder bitte '
                      'prüfen und den Aufruf mit --ueberschreiben wiederholen.', 1)

    print(f'Bilder in {zielordner}:')
    print(f'  {foto.name} ({w} x {h} px): ' + ', '.join(teile))
    print()
    print('Bild für den Fotoplatz:')
    print()
    print(bild_html(name, alt))
    print()
    offen = [s for s in stellen if s[2]]
    for datei, zeile, _ in offen:
        print(f'Platz: {datei}, Zeile {zeile}')
    for datei, zeile, _ in (s for s in stellen if not s[2]):
        print(f'Schon eingesetzt: {datei}, Zeile {zeile} (die Bilddateien sind jetzt ersetzt)')
    if offen:
        print()
        print('So setzen Sie das Foto ein:')
        print('  1. Im Platz den Rahmen <div class="fotoplatz__rahmen"> … </div> (mit «Foto folgt» und dem')
        print('     Pfad) durch das <img> oben ersetzen.')
        print('  2. Die Bildunterschrift <figcaption class="fotoplatz__text"> an das Foto anpassen.')
        print('  3. Sind alle Fotos des Abschnitts eingesetzt, beim Abschnitt <section … data-platzhalter="foto"')
        print('     hidden> die Angaben data-platzhalter und hidden entfernen. Plätze ohne Foto vorher löschen')
        print('     (das ganze <li>).')
    print('Die Bilder enthalten keine Metadaten (EXIF, GPS). Fotos von Personen nur mit deren Einverständnis')
    print('verwenden, Fotos von Baustellen nur mit dem der Auftraggeberin oder des Auftraggebers.')
    if r8.WARNUNGEN:
        print(f'Bitte beachten: {len(r8.WARNUNGEN)} Warnung(en), siehe oben.', file=sys.stderr)
    return 0


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(errors='backslashreplace')
        except AttributeError:
            pass
    args = _parser().parse_args(sys.argv[1:] if argv is None else list(argv))
    try:
        return ausfuehren(args)
    except Abbruch as f:
        print(f'Fehler: {f}', file=sys.stderr)
        return f.code


if __name__ == '__main__':
    sys.exit(main())
