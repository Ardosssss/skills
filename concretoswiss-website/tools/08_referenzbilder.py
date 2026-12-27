#!/usr/bin/env python3
"""Schritt 8: Fotos eines Referenzprojekts für die Seite Referenzen aufbereiten.

Ausgang (in <ordner>/assets/img/referenzen/<projekt>/):
  01-1600.webp, 01-800.webp, 02-…       je Foto 1600 x 1200 und 800 x 600 px (4:3), WebP, Qualität 82
  vorher-1600.webp, vorher-800.webp,     bei einem Vorher-Nachher-Vergleich (--vorher und --nachher)
  nachher-1600.webp, nachher-800.webp

Jedes Foto wird nach der Lage der Kamera gedreht (EXIF), in sRGB umgerechnet und mittig auf 4:3
zugeschnitten. Mit --kein-zuschnitt bleibt das ganze Foto sichtbar, auf dunklem Grund (#161515 wie
die Seite). Die WebP-Dateien enthalten keine Metadaten: kein EXIF, kein XMP, keine GPS-Position.
Am Schluss steht die fertige Karte für referenzen.html in der Ausgabe, bereit zum Einfügen.
Vorhandene Bilder werden nur mit --ueberschreiben ersetzt.

Beispiele (im Ordner der Website):
  python3 tools/08_referenzbilder.py --projekt kurzname --titel "Titel des Projekts" --ort "Ort" \\
      --leistung diamanttechnik --alt "Was Bild 1 zeigt" --alt "Was Bild 2 zeigt" foto-1.jpg foto-2.jpg
  python3 tools/08_referenzbilder.py --projekt kurzname-vergleich --titel "Titel" --ort "Ort" \\
      --leistung betonkosmetik --alt "Was beide Bilder zeigen" --vorher vorher.jpg --nachher nachher.jpg

--alt: ein Text pro Foto, in derselben Reihenfolge wie die Fotos (beim Vergleich zuerst vorher,
dann nachher; ein einziger Text gilt für beide). Fehlt ein Text, steht der Titel da. Besser ist
eine kurze Beschreibung dessen, was auf dem Bild zu sehen ist. --alt kann mehrmals stehen oder
mehrere Texte nacheinander nehmen (--alt "Text 1" "Text 2"); Fotos dürfen direkt danach folgen.

Nur echte, ausgeführte Projekte zeigen, mit Einverständnis der Auftraggeberin oder des
Auftraggebers für Bilder und Ortsangabe.
Exit-Codes: 0 in Ordnung, 1 Bilder schon vorhanden oder Foto nicht lesbar, 2 ungültige Angaben.
"""
import argparse
import html
import io
import re
import sys
import warnings
from datetime import date
from pathlib import Path

try:
    from PIL import Image, ImageOps, UnidentifiedImageError
except ImportError as fehler:          # dieselbe Meldung wie in tools/09_fotoplatz.py
    if getattr(fehler, 'name', '') == 'PIL' or 'PIL' in str(fehler):
        sys.exit('Fehler: Das Paket Pillow fehlt. Installieren mit: python3 -m pip install Pillow')
    raise

HINTERGRUND = (0x16, 0x15, 0x15)          # --c-bg der Website
GROESSEN = ((1600, 1200), (800, 600))
QUALITAET = 82
LANCZOS = getattr(Image, 'Resampling', Image).LANCZOS
LEISTUNGEN = {                             # Schlüssel und Beschriftung (schon als HTML geschrieben)
    'demontagen': 'Demontagen',
    'entkernungen': 'Entkernungen',
    'rueckbau': 'Rückbau',
    'diamanttechnik': 'Diamanttechnik',
    'betonkosmetik': 'Betonkosmetik',
    'montage': 'Montage &amp; Renovation',
}
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')    # mit fullmatch: «$» liesse ein Zeilenende am Schluss zu
SLUG_MAX = 60
SIZES = '(min-width: 1100px) 360px, (min-width: 720px) 50vw, 100vw'
BILDENDUNGEN = {'.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff', '.gif', '.bmp', '.heic', '.heif', '.mpo'}

# Eigene Fotos sind vertrauenswürdig: keine Warnung bei grossen Panoramen. Über rund
# 179 Megapixel bricht Pillow trotzdem ab (siehe laden).
warnings.simplefilter('ignore', Image.DecompressionBombWarning)


WARNUNGEN = []


class Abbruch(Exception):
    """Fehler, der das Werkzeug beendet: code 2 für ungültige Angaben, 1 für alles andere."""

    def __init__(self, text, code=2):
        super().__init__(text)
        self.code = code


def warnen(text):
    print(f'Warnung: {text}', file=sys.stderr, flush=True)
    WARNUNGEN.append(text)


def e(text):
    """Text für HTML (Inhalt und Attribute in doppelten Anführungszeichen)."""
    return html.escape(text, quote=True)


def zahl(x):
    return f'{x:.2f}'.replace('.', ',')


# ---------------------------------------------------------------- Bilder

def laden(pfad):
    """Öffnet ein Foto, dreht es nach EXIF und gibt es als RGB in sRGB zurück."""
    try:
        with Image.open(pfad) as roh:
            roh.seek(0)                    # mehrteilige Dateien (MPO, GIF): erstes Bild
            roh.load()
            try:
                bild = ImageOps.exif_transpose(roh)
            except Exception as f:         # beschädigte EXIF-Daten: Foto trotzdem verwenden
                warnen(f'{pfad.name}: Die Lage laut EXIF liess sich nicht lesen ({f}); das Foto bleibt '
                       'ungedreht.')
                bild = roh.copy()
    except Image.DecompressionBombError:
        raise Abbruch(f'{pfad.name} ist zu gross (über 179 Megapixel). Bitte vorher verkleinern.', 1)
    except UnidentifiedImageError:
        zusatz = (' HEIC-Fotos (iPhone) bitte zuerst als JPEG exportieren oder auf dem iPhone unter '
                  'Einstellungen > Kamera > Formate «Maximale Kompatibilität» wählen.'
                  if pfad.suffix.lower() in ('.heic', '.heif') else '')
        raise Abbruch(f'{pfad.name} ist kein lesbares Bild (JPEG, PNG, WebP, TIFF …).{zusatz}', 1)
    except OSError as f:
        raise Abbruch(f'{pfad.name} lässt sich nicht lesen: {f}', 1)
    return nach_srgb(bild, pfad.name)


def nach_srgb(bild, name):
    """Bringt jedes Foto in 8-Bit-RGB (sRGB): 16 Bit, Graustufen, Palette, CMYK, Farbprofile,
    Transparenz (auf den dunklen Grund der Seite)."""
    modus = bild.mode
    if modus.startswith('I;16') or modus in ('I', 'F'):
        # 16-Bit- und Gleitkomma-Graustufen auf 0 bis 255 bringen
        if modus.startswith('I;16'):
            bild, faktor = bild.convert('I'), 1 / 257
        else:
            hoch = bild.getextrema()[1]
            faktor = 255 if modus == 'F' and hoch <= 1.0 else (1 / 257 if hoch > 255 else 1)
        bild = bild.point(lambda v: v * faktor).convert('L')
    icc = bild.info.get('icc_profile')
    if icc and bild.mode in ('RGB', 'RGBA', 'CMYK'):
        # Farbprofil (z. B. Display P3 vom iPhone, Adobe RGB, CMYK) nach sRGB umrechnen; die
        # Bilder werden ohne Profil gespeichert, Browser lesen sie dann als sRGB
        try:
            from PIL import ImageCms
            quelle = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            ziel = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'))
            bild = ImageCms.profileToProfile(bild, quelle, ziel,
                                             outputMode='RGBA' if bild.mode == 'RGBA' else 'RGB')
        except Exception as f:
            warnen(f'{name}: Das Farbprofil liess sich nicht umrechnen ({f}); die Farben können leicht '
                   'abweichen.')
    transparent = bild.mode in ('RGBA', 'LA', 'PA', 'RGBa', 'La') or 'transparency' in bild.info
    try:
        if transparent:
            rgba = bild.convert('RGBA')
            grund = Image.new('RGBA', rgba.size, HINTERGRUND + (255,))
            grund.alpha_composite(rgba)
            return grund.convert('RGB')
        return bild.convert('RGB')
    except ValueError as f:
        raise Abbruch(f'{name}: Der Farbmodus {modus} wird nicht unterstützt ({f}).', 1)


def ausschnitt(breite, hoehe):
    """Mittiger 4:3-Ausschnitt als Box (x0, y0, x1, y1), mit Bruchteilen von Pixeln."""
    if breite * 3 > hoehe * 4:            # breiter als 4:3: links und rechts gleich viel weg
        b = hoehe * 4 / 3
        x0 = (breite - b) / 2
        return (x0, 0.0, min(x0 + b, float(breite)), float(hoehe))
    h = breite * 3 / 4                    # höher als 4:3: oben und unten gleich viel weg
    y0 = (hoehe - h) / 2
    return (0.0, y0, float(breite), min(y0 + h, float(hoehe)))


def aufbereiten(bild, zuschnitt):
    """Gibt ({(breite, hoehe): Bild}, Vergrösserung für 1600 x 1200, genutzte Fläche) zurück."""
    w, h = bild.size
    ausgaben = {}
    if zuschnitt:
        box = ausschnitt(w, h)
        for groesse in GROESSEN:
            ausgaben[groesse] = bild.resize(groesse, LANCZOS, box=box)
        return ausgaben, GROESSEN[0][0] / (box[2] - box[0]), (box[2] - box[0], box[3] - box[1])
    for gb, gh in GROESSEN:
        s = min(gb / w, gh / h)
        sw, sh = max(1, round(w * s)), max(1, round(h * s))
        leinwand = Image.new('RGB', (gb, gh), HINTERGRUND)
        leinwand.paste(bild.resize((sw, sh), LANCZOS), ((gb - sw) // 2, (gh - sh) // 2))
        ausgaben[(gb, gh)] = leinwand
    return ausgaben, min(GROESSEN[0][0] / w, GROESSEN[0][1] / h), (float(w), float(h))


def webp(bild):
    """WebP ohne Metadaten: frisches Bild ohne info (kein EXIF, XMP, ICC), dann kodieren."""
    sauber = Image.new('RGB', bild.size)
    sauber.paste(bild)
    puffer = io.BytesIO()
    sauber.save(puffer, 'WEBP', quality=QUALITAET, method=6)
    return puffer.getvalue()


# ---------------------------------------------------------------- Karte

def karte_standard(slug, leistungen, titel, meta, text, alts):
    p = f'assets/img/referenzen/{slug}'
    n = len(alts)
    z = [f'<li class="ref" data-leistung="{" ".join(leistungen)}">',
         '  <article class="ref__card">',
         f'    <a class="ref__media" href="{p}/01-1600.webp" data-ref-bild>',
         f'      <img src="{p}/01-800.webp"',
         f'           srcset="{p}/01-800.webp 800w, {p}/01-1600.webp 1600w"',
         f'           sizes="{SIZES}"',
         f'           width="800" height="600" alt="{e(alts[0])}" loading="lazy" decoding="async">']
    if n > 1:
        z.append(f'      <span class="ref__more">{n} Bilder</span>')
    z += ['      <span class="ref__zoom" aria-hidden="true"><svg><use href="#i-zoom"/></svg></span>',
          '    </a>']
    for k in range(2, n + 1):
        z.append(f'    <a href="{p}/{k:02d}-1600.webp" data-ref-bild data-bildtext="{e(alts[k - 1])}" hidden></a>')
    z += koerper(leistungen, titel, meta, text)
    return '\n'.join(z)


def karte_vergleich(slug, leistungen, titel, meta, text, alt_vorher, alt_nachher):
    p = f'assets/img/referenzen/{slug}'
    z = [f'<li class="ref" data-leistung="{" ".join(leistungen)}">',
         '  <article class="ref__card ref__card--vergleich">',
         '    <div class="material material--ref" data-solo-scene="kosmetik">',
         '      <div class="scene scene--kosmetik kos kos--ganz is-active">']
    for ebene, name, wort, alt in (('after', 'nachher', 'Nachher', alt_nachher),
                                   ('before', 'vorher', 'Vorher', alt_vorher)):
        z += [f'        <div class="kos__layer kos__layer--{ebene}">',
              f'          <img class="kos__img" src="{p}/{name}-800.webp"',
              f'               srcset="{p}/{name}-800.webp 800w, {p}/{name}-1600.webp 1600w"',
              f'               sizes="{SIZES}"',
              '               width="1600" height="1200" loading="lazy" decoding="async" draggable="false"',
              f'               alt="{wort}: {e(alt)}">',
              '        </div>']
    z += ['        <span class="kos__label kos__label--before" aria-hidden="true">Vorher</span>',
          '        <span class="kos__label kos__label--after" aria-hidden="true">Nachher</span>',
          '        <div class="kos__divider" aria-hidden="true"></div>',
          '        <div class="kos__knob" role="slider" tabindex="0"',
          f'             aria-label="Vorher-Nachher-Regler: {e(titel)}"',
          '             aria-orientation="horizontal"',
          '             aria-valuemin="0" aria-valuemax="100" aria-valuenow="50"',
          '             aria-valuetext="50 % vorher, 50 % nachher">',
          '          <svg aria-hidden="true"><use href="#i-grip"/></svg>',
          '        </div>',
          '      </div>',
          '    </div>']
    z += koerper(leistungen, titel, meta, text)
    return '\n'.join(z)


def koerper(leistungen, titel, meta, text):
    tags = ' '.join(f'<span class="ref__tag">{LEISTUNGEN[k]}</span>' for k in leistungen)
    z = ['    <div class="ref__body">',
         f'      <p class="ref__tags">{tags}</p>',
         f'      <h3 class="ref__title">{e(titel)}</h3>',
         f'      <p class="ref__meta">{e(meta)}</p>']
    if text:
        z.append(f'      <p class="ref__text">{e(text)}</p>')
    return z + ['    </div>', '  </article>', '</li>']


# ---------------------------------------------------------------- Ablauf

class _Hilfe(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        # parse_intermixed_args (Python bis 3.12) gibt die fertige Zeile ohne die ersten 7 Zeichen
        # («usage: ») zurück; bei «Aufruf: » bliebe sonst ein Leerzeichen zu viel stehen
        if usage is not None:
            usage = usage.lstrip()
        return super().add_usage(usage, actions, groups, 'Aufruf: ')


class _Parser(argparse.ArgumentParser):
    """argparse mit deutschen Fehlermeldungen (die häufigsten werden übersetzt)."""
    UEBERSETZUNG = [
        (r'unrecognized arguments: (.*)', r'unbekannte Angaben: \1'),
        (r'the following arguments are required: (.*)', r'Es fehlt: \1'),
        (r'argument (\S+): expected one argument', r'Bei \1 fehlt der Wert.'),
        (r'argument (\S+): expected at least one argument', r'Bei \1 fehlt der Wert.'),
        (r'argument (\S+): ignored explicit argument (.*)', r'\1 erwartet keinen Wert (\2).'),
        (r'ambiguous option: (\S+) could match (.*)', r'Die Option \1 ist mehrdeutig: \2'),
    ]

    def error(self, message):
        for muster, ersatz in self.UEBERSETZUNG:
            neu, n = re.subn('^' + muster + '$', ersatz, message)
            if n:
                message = neu
                break
        self.print_usage(sys.stderr)
        self.exit(2, f'Fehler: {message}\n')


ALT_ENDE = '--_alt_ende'                  # interne Marke: hier endet die Liste von --alt


def ist_datei(text):
    """Path.is_file ohne Ausnahme: Ein langer Alt-Text (über 255 Byte ohne «/») ist als Dateiname zu
    lang, und Path.is_file bricht dann mit OSError ab, statt False zu melden."""
    try:
        return Path(text).is_file()
    except (OSError, ValueError):
        return False


def alt_liste_beenden(argv):
    """--alt nimmt einen oder mehrere Texte und würde Fotos direkt dahinter ebenfalls als Text
    lesen. Darum endet die Liste vor dem ersten Wert, der ein Foto ist (Bildendung oder vorhandene
    Datei): --alt "Text 1" --alt "Text 2" foto-1.jpg foto-2.jpg geht so wie erwartet."""
    neu, in_alt = [], False
    for i, arg in enumerate(argv):
        if arg == '--':                       # danach nur noch Fotos: unverändert übernehmen
            return neu + list(argv[i:])
        if arg.startswith('-') and len(arg) > 1:
            name = arg.split('=', 1)[0]       # auch abgekürzt (--al), aber nicht --alt=Text
            in_alt = '=' not in arg and len(name) > 2 and '--alt'.startswith(name)
        elif in_alt and (Path(arg).suffix.lower() in BILDENDUNGEN or ist_datei(arg)):
            neu.append(ALT_ENDE)
            in_alt = False
        neu.append(arg)
    return neu


def _parser():
    ap = _Parser(description=__doc__, formatter_class=_Hilfe, add_help=False)
    ap._optionals.title = 'Optionen'
    ap._positionals.title = 'Fotos'
    ap.add_argument('-h', '--help', action='help', help='diese Hilfe anzeigen und beenden')
    ap.add_argument('fotos', nargs='*', metavar='FOTO',
                    help='Fotos in der gewünschten Reihenfolge; das erste ist das Vorschaubild')
    ap.add_argument('--projekt', required=True, metavar='SLUG',
                    help='Kurzname und Ordnername: Kleinbuchstaben, Ziffern, Bindestriche')
    ap.add_argument('--titel', required=True, metavar='TEXT', help='Titel der Karte')
    ap.add_argument('--ort', required=True, metavar='TEXT', help='Ort des Projekts')
    ap.add_argument('--leistung', required=True, action='append', metavar='KEY',
                    help=f'Leistung, auch mehrmals: {", ".join(LEISTUNGEN)}')
    ap.add_argument('--jahr', metavar='JJJJ', help='Jahr der Ausführung (nur wenn bekannt)')
    ap.add_argument('--text', metavar='TEXT', help='ein bis zwei Sätze zum Projekt (optional)')
    ap.add_argument('--alt', action='extend', nargs='+', default=[], metavar='TEXT',
                    help='Alt-Text je Foto (was auf dem Bild zu sehen ist), auch mehrmals')
    ap.add_argument(ALT_ENDE, action='store_true', help=argparse.SUPPRESS)
    ap.add_argument('--vorher', metavar='DATEI', help='Foto vorher (Vorher-Nachher-Vergleich)')
    ap.add_argument('--nachher', metavar='DATEI', help='Foto nachher (Vorher-Nachher-Vergleich)')
    ap.add_argument('--kein-zuschnitt', action='store_true',
                    help='ganzes Foto zeigen, auf dunklem Grund statt mittig auf 4:3 zuschneiden')
    ap.add_argument('--ueberschreiben', action='store_true', help='vorhandene Bilder ersetzen')
    ap.add_argument('--ordner', default=str(Path(__file__).resolve().parent.parent),
                    help='Ordner der Website (Standard: der Ordner über tools/)')
    return ap


def text_pruefen(wert, option, pflicht=True):
    text = ' '.join((wert or '').split())
    if pflicht and not text:
        raise Abbruch(f'{option} darf nicht leer sein.')
    return text


def angaben_pruefen(args):
    """Prüft alle Angaben; gibt ein Wörterbuch mit den bereinigten Werten zurück."""
    if not SLUG.fullmatch(args.projekt) or len(args.projekt) > SLUG_MAX:
        raise Abbruch(f'--projekt «{args.projekt}»: nur Kleinbuchstaben a bis z, Ziffern und einzelne '
                      f'Bindestriche (keine Umlaute, ü als ue), höchstens {SLUG_MAX} Zeichen, zum Beispiel '
                      'treppe-sichtbeton.')
    leistungen = []
    for wert in args.leistung:
        for k in re.split(r'[\s,]+', wert.strip().lower().replace('ü', 'ue')):
            if not k:
                continue
            if k not in LEISTUNGEN:
                raise Abbruch(f'--leistung «{k}» gibt es nicht. Erlaubt: {", ".join(LEISTUNGEN)}.')
            if k not in leistungen:
                leistungen.append(k)
    if not leistungen:
        raise Abbruch(f'--leistung fehlt. Erlaubt: {", ".join(LEISTUNGEN)}.')
    jahr = text_pruefen(args.jahr, '--jahr', pflicht=False)
    if jahr and (not re.fullmatch(r'\d{4}', jahr) or not 1900 <= int(jahr) <= date.today().year):
        raise Abbruch(f'--jahr «{jahr}»: bitte ein Jahr mit vier Ziffern, nicht in der Zukunft.')
    titel = text_pruefen(args.titel, '--titel')
    ort = text_pruefen(args.ort, '--ort')

    # Fotos direkt nach --alt nimmt argparse als weitere Alt-Texte: das zuerst erklären
    alts = [' '.join(a.split()) for a in args.alt]
    verschluckt = [a for a in alts if Path(a).suffix.lower() in BILDENDUNGEN and ist_datei(a)]
    if verschluckt:
        raise Abbruch(f'--alt hat auch {", ".join(verschluckt)} als Text übernommen. Bitte die Fotos vor '
                      '--alt setzen oder -- vor die Fotos schreiben.')

    vergleich = args.vorher is not None or args.nachher is not None
    if vergleich:
        if args.vorher is None or args.nachher is None:
            raise Abbruch('Für den Vorher-Nachher-Vergleich braucht es --vorher und --nachher.')
        if args.fotos:
            raise Abbruch('Entweder Fotos oder --vorher und --nachher angeben, nicht beides.')
        quellen = [(Path(args.vorher), 'vorher'), (Path(args.nachher), 'nachher')]
    else:
        if not args.fotos:
            raise Abbruch('Bitte Fotos angeben (oder --vorher und --nachher).')
        if len(args.fotos) > 99:
            raise Abbruch('Höchstens 99 Fotos pro Projekt.')
        quellen = [(Path(f), f'{i:02d}') for i, f in enumerate(args.fotos, 1)]
    for pfad, _ in quellen:
        try:
            if pfad.is_file():
                continue
            ist_ordner = pfad.is_dir()
        except OSError as f:                   # Name zu lang, keine Rechte
            raise Abbruch(f'Die Datei {pfad} lässt sich nicht prüfen ({f.strerror or f}).')
        raise Abbruch(f'{pfad} ist ein Ordner, kein Foto.' if ist_ordner
                      else f'Die Datei {pfad} gibt es nicht.')

    if vergleich:
        if len(alts) > 2:
            raise Abbruch(f'{len(alts)} Alt-Texte für zwei Bilder: bitte höchstens zwei (vorher, nachher).')
        if len(alts) == 1:
            alts = alts * 2
    elif len(alts) > len(quellen):
        raise Abbruch(f'{len(alts)} Alt-Texte, aber nur {len(quellen)} Fotos.')
    fertig = []
    for i, (pfad, name) in enumerate(quellen):
        alt = alts[i] if i < len(alts) else ''
        if vergleich:          # «Vorher:» und «Nachher:» setzt die Karte selbst davor
            alt = re.sub(r'^(vorher|nachher)\s*:\s*', '', alt, flags=re.I)
        if not alt:
            warnen(f'Für {name} ({pfad.name}) fehlt ein Alt-Text; die Karte verwendet den Titel. Alt-Texte '
                   'sollten beschreiben, was auf dem Bild zu sehen ist (--alt "…").')
            alt = titel
        fertig.append(alt)
    doppelt = {str(p.resolve()) for p, _ in quellen}
    if len(doppelt) < len(quellen):
        warnen('Dasselbe Foto ist mehrmals angegeben.')
    return {
        'slug': args.projekt, 'leistungen': leistungen, 'titel': titel, 'ort': ort, 'jahr': jahr,
        'text': text_pruefen(args.text, '--text', pflicht=False), 'vergleich': vergleich,
        'quellen': quellen, 'alts': fertig,
    }


def ausfuehren(args):
    a = angaben_pruefen(args)
    ordner = Path(args.ordner)
    referenzen = ordner / 'referenzen.html'
    try:
        if not ordner.is_dir():
            raise Abbruch(f'Den Ordner {ordner} gibt es nicht.')
        seite_da = referenzen.is_file()
    except OSError as f:                       # Name zu lang, keine Rechte
        raise Abbruch(f'Der Ordner {ordner} lässt sich nicht prüfen ({f.strerror or f}).')
    if not seite_da:
        warnen(f'Im Ordner {ordner} fehlt referenzen.html. Ist das der Ordner der Website?')
    zielordner = ordner / 'assets' / 'img' / 'referenzen' / a['slug']
    ziele = [zielordner / f'{name}-{b}.webp' for _, name in a['quellen'] for b, _ in GROESSEN]
    try:
        vorhanden = [z for z in ziele if z.exists()]
    except OSError as f:
        raise Abbruch(f'Der Ordner {zielordner} lässt sich nicht prüfen ({f.strerror or f}).', 1)
    if vorhanden and not args.ueberschreiben:
        raise Abbruch('Diese Bilder gibt es schon: ' + ', '.join(z.name for z in vorhanden)
                      + f' (in {zielordner}). Mit --ueberschreiben ersetzen oder einen anderen '
                        '--projekt-Namen wählen.', 1)

    # Erst alles im Speicher aufbereiten: Ist ein Foto nicht lesbar, wird gar nichts geschrieben
    dateien = []
    zeilen = []
    seiten = []
    for pfad, name in a['quellen']:
        bild = laden(pfad)
        w, h = bild.size
        seiten.append(w / h)
        ausgaben, faktor, flaeche = aufbereiten(bild, not args.kein_zuschnitt)
        # Gewarnt wird nur, wenn die Fassung 1600 x 1200 aus dem Foto vergrössert werden muss (Faktor
        # gerundet über 1,00). Ab 1600 px Breite hilft ein grösseres Foto nicht mehr.
        if round(faktor, 2) > 1 and a['vergleich']:
            # Vorher-Nachher-Karten haben keine grosse Ansicht. Erscheint die Karte breiter als
            # 1600 / faktor Bildpunkte, ist das Foto auf dem Bildschirm vergrössert. Die Fassung
            # 1600 x 1200 lädt sie bei hoher Pixeldichte (siehe SIZES), auf Handys also meist. Unter
            # 720 px Fensterbreite ist die Karte rund 91 % so breit wie das Fenster, angezeigt also
            # rund 0,91 x Breite x Pixeldichte Bildpunkte; eine feste Obergrenze gibt es nicht.
            # Gemessen in Chromium: Handys im Hochformat 981 bis 1171 (360 bis 430 px, DPR 2,625 bis 3)
            # und rund 1300 bei DPR 3,5 bis 4,5; im Querformat und auf Faltgeräten bis 1959 (719 px,
            # DPR 3), bei DPR 4 und 4,5 auch rund 2300 und 2700 (640 x 360 und 658 x 320 px).
            ab = GROESSEN[0][0] / faktor
            warnen(f'{pfad.name} ist kleiner als 1600 x 1200 px (genutzt {flaeche[0]:.0f} x {flaeche[1]:.0f} px). '
                   f'Erscheint die Karte breiter als {ab:.0f} Bildpunkte, ist das Foto vergrössert und wirkt '
                   'unscharf. Auf Handys erscheint sie im Hochformat meist rund 1000 bis 1300 Bildpunkte '
                   'breit, im Querformat und auf Faltgeräten bis rund 2000, bei sehr hoher Pixeldichte noch '
                   'breiter. Wenn möglich das Originalfoto verwenden.')
        elif round(faktor, 2) > 1:
            warnen(f'{pfad.name} ist kleiner als 1600 x 1200 px (genutzt {flaeche[0]:.0f} x {flaeche[1]:.0f} px). '
                   f'Die grosse Ansicht zeigt es um den Faktor {zahl(faktor)} vergrössert, also unscharf; '
                   'wenn möglich das Originalfoto verwenden.')
        teile = []
        for (b, h2), bild_aus in ausgaben.items():
            daten = webp(bild_aus)
            dateien.append((zielordner / f'{name}-{b}.webp', daten))
            teile.append(f'{name}-{b}.webp {b} x {h2} ({max(1, round(len(daten) / 1024))} KB)')
        zeilen.append(f'{name}  {pfad.name} ({w} x {h} px): ' + ', '.join(teile))
    if a['vergleich'] and abs(seiten[0] - seiten[1]) / max(seiten) > 0.01:
        warnen(f'Vorher- und Nachher-Foto haben verschiedene Seitenverhältnisse ({zahl(seiten[0])} und '
               f'{zahl(seiten[1])}). Der Vergleich liegt dann nicht genau übereinander; am besten beide '
               'Fotos vom selben Standort im selben Format aufnehmen.')

    try:
        zielordner.mkdir(parents=True, exist_ok=True)
        for ziel, daten in dateien:
            ziel.write_bytes(daten)
    except OSError as f:
        raise Abbruch(f'Speichern in {zielordner} fehlgeschlagen ({f}). Schon gespeicherte Bilder bitte '
                      'prüfen und den Aufruf mit --ueberschreiben wiederholen.', 1)
    print(f'Bilder in {zielordner}:')
    for z in zeilen:
        print(f'  {z}')
    uebrig = sorted(p.name for p in zielordner.iterdir() if p.is_file() and p not in {z for z, _ in dateien})
    if uebrig:
        warnen(f'Im Ordner liegen noch weitere Dateien, die die neue Karte nicht verwendet: {", ".join(uebrig)}. '
               'Bei Bedarf von Hand löschen.')

    meta = f'{a["ort"]}, {a["jahr"]}' if a['jahr'] else a['ort']
    if a['vergleich']:
        karte = karte_vergleich(a['slug'], a['leistungen'], a['titel'], meta, a['text'], a['alts'][0], a['alts'][1])
    else:
        karte = karte_standard(a['slug'], a['leistungen'], a['titel'], meta, a['text'], a['alts'])
    print()
    print('Karte für referenzen.html:')
    print()
    print(karte)
    print()
    try:
        seite = referenzen.read_text('utf-8', 'replace') if referenzen.is_file() else ''
    except OSError:
        seite = ''
    print('So fügen Sie die Karte ein:')
    print('  1. referenzen.html öffnen und die Liste <ul class="refs__grid" data-refs-grid> suchen.')
    print('  2. Die Karte als ersten Eintrag der Liste einfügen, direkt nach dem Kommentar')
    print('     «Projekte hier einfügen …» (das neueste Projekt steht zuoberst).')
    # Vorher-Nachher-Karten haben keine grosse Ansicht: Ein Klick setzt den Regler.
    if a['vergleich']:
        print('  3. Die Seite im Browser öffnen und prüfen: beide Bilder, Regler und Filter.')
    else:
        print('  3. Die Seite im Browser öffnen und prüfen: Bild, grosse Ansicht und Filter.')
    if 'Erste Projektbeispiele folgen.' in seite:
        print('  4. Beim ersten Projekt im Kopf von referenzen.html den Satz «Erste Projektbeispiele')
        print('     folgen.» aus description und og:description streichen.')
    print(f'Die Bilder liegen in assets/img/referenzen/{a["slug"]}/ und enthalten keine Metadaten (EXIF, GPS).')
    print('Bilder und Ortsangabe nur mit Einverständnis der Auftraggeberin oder des Auftraggebers '
          'veröffentlichen.')
    if f'assets/img/referenzen/{a["slug"]}/' in seite:
        print(f'Hinweis: referenzen.html enthält schon eine Karte für «{a["slug"]}». Ersetzen Sie die alte Karte, '
              'statt eine zweite einzufügen.')
    if WARNUNGEN:
        print(f'Bitte beachten: {len(WARNUNGEN)} Warnung(en), siehe oben.', file=sys.stderr)
    return 0


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(errors='backslashreplace')
        except AttributeError:
            pass
    args = _parser().parse_intermixed_args(alt_liste_beenden(sys.argv[1:] if argv is None else list(argv)))
    try:
        return ausfuehren(args)
    except Abbruch as f:
        print(f'Fehler: {f}', file=sys.stderr)
        return f.code


if __name__ == '__main__':
    sys.exit(main())
