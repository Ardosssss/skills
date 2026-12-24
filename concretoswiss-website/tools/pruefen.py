#!/usr/bin/env python3
"""Prüfwerkzeug für die statische Website von T&G ConcretoSwiss.

Aufruf:
    python3 tools/pruefen.py                 Entwicklungsstand prüfen
    python3 tools/pruefen.py --livegang      vor dem Hochladen: Livegang-Blocker sind FEHLER
    python3 tools/pruefen.py --ordner PFAD   einen anderen Ordner prüfen

Ohne --ordner wird der Ordner über tools/ geprüft, also die Website selbst. Das Werkzeug
liest nur: Es ändert keine Datei und greift nicht aufs Netz zu. Es braucht nur die
Standardbibliothek von Python (ab Version 3.9).

Ausgabe: Meldungen nach Stufe (FEHLER, WARNUNG, HINWEIS), wo möglich mit Datei:Zeile,
am Schluss eine Zusammenfassung. Rückgabewert 1 bei mindestens einem FEHLER, sonst 0.

Geprüft wird:
   1  Grösse: Seiten (Einzeldatei-Demo), styles.css, main.js, Bilder
   2  Verweise: Dateien, Sprungziele, <use>-Symbole, doppelte ids, id-Bezüge (for, aria-…),
      externe Links, fremde Adressen in Stilen (url(), @import) und Skripten, Adressen im
      JSON-LD
   3  Kontakt: mailto (auch cc/bcc), tel, wa.me, andere E-Mail-Adressen, Nummern in Text
      und Attributen, offensichtliche Test- oder Beispielnummern; WhatsApp: sichtbar genannt,
      aber auf keiner Seite ein sichtbarer gültiger wa.me-Link, oder verlinkt, aber in der
      Datenschutzerklärung nicht erwähnt (beides Livegang-Blocker)
   4  Kopf: title, description, lang, canonical, og:url, noindex, 404.html
   5  robots.txt und sitemap.xml
   6  JSON-LD (LocalBusiness)
   7  Platzhalter (data-platzhalter, data-kontakt, CSS-Regel für hidden) und Platzhalterinhalt,
      der ausserhalb eines verborgenen Platzhalters stehen geblieben ist (Fotoplätze mit
      «Foto folgt», «Orte und Regionen folgen», «Telefonnummer folgt» …); die Musterkarten
      der Referenzen (referenz-muster) im <template> stehen als eigener Hinweis, nicht unter
      den offenen Platzhaltern; eine verborgene Muster- oder Projektkarte ausserhalb davon
      ist ein Fehler
   8  Offene Rechtstexte (span.legal-todo, offene «[… ergänzen]»-Stellen)
   9  Texte: Eszett (auch als Entität, auch in *.md), verbotene Begriffe (nicht in *.md; in
      den Seiten auch in Kommentaren, <script> und <style>), Überbleibsel, UTF-8
  10  Bilder: alt, width, height, loading
  11  Hochladen: .htaccess (Sperren, Syntax, noindex) und Dateien, die nicht auf den
      Server gehören; dazu die Content-Security-Policy der .htaccess, auch die
      auskommentierte Beispielzeile: Ihre Hashes ('sha256-…') müssen zu den Inline-Skripten
      der Seiten passen. Fehlt einer: WARNUNG mit dem richtigen Hash, solange die Zeile
      auskommentiert ist oder als Content-Security-Policy-Report-Only nur meldet; FEHLER,
      sobald sie als Content-Security-Policy blockiert

Stile und Skripte sind alle *.css unter assets/css und alle *.js unter assets/js, auch in
Unterordnern, dazu jede lokale Datei, die eine Seite mit <link rel="stylesheet"> oder
<script src> lädt oder ein Stylesheet mit @import, auch ausserhalb dieser Ordner.
"""
from __future__ import annotations

import argparse
import base64
import bisect
import datetime as dt
import hashlib
import json
import os
import posixpath
import re
import sys
import traceback
import unicodedata
import xml.etree.ElementTree as ET
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


# ---------------------------------------------------------------------------
# Feste Angaben der Website
# ---------------------------------------------------------------------------

BASIS_URL = 'https://concretoswiss.ch/'
EIGENE_HOSTS = frozenset({'concretoswiss.ch', 'www.concretoswiss.ch'})
E_MAIL = 'concretoswiss@gmail.com'
SITEMAP_URL = BASIS_URL + 'sitemap.xml'
SITEMAP_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'

KB = 1024
GRENZE_HTML = 300 * KB   # grösser ist fast sicher die Einzeldatei-Demo (rund 3,5 MB)
GRENZE_CSS = 200 * KB
GRENZE_JS = 150 * KB
GRENZE_BILD = 600 * KB

TEL_MUSTER = re.compile(r'^tel:\+41[1-9]\d{8}$')
WA_MUSTER = re.compile(r'^https://wa\.me/41[1-9]\d{8}$')
WHATSAPP_HOSTS = frozenset({'wa.me', 'www.wa.me', 'api.whatsapp.com', 'web.whatsapp.com'})
# Gültiger WhatsApp-Link für die Prüfung «WhatsApp»: https://wa.me/ und 8 bis 15 Ziffern, wie
# tools/kontakt_eintragen.py ihn setzt (ob die Nummer schweizerisch ist, prüft «Kontakt»)
WA_LINK = re.compile(r'https://wa\.me/[0-9]{8,15}')
# WhatsApp im Text: der Name in jeder Gross- und Kleinschreibung, auch mit Leerraum oder Bindestrich
# (auch U+2010, U+2011) zwischen «Whats» und «App», oder ein Verweis auf wa.me bzw. www.wa.me (nicht
# etwa «kiwa.media» oder «wa.me.example»). Gesucht wird im bereinigten Text (Bereinigt,
# TextIndex.suchtext): Zeichenreferenzen aufgelöst, auch doppelt kodierte wie &amp;#87;, unsichtbare
# Zeichen entfernt, Zeichen ausserhalb von ASCII nach NFKC (ausser freistehenden Akzenten, siehe
# nfkc_zeichen), über Inline-Tags hinweg, nicht aber über Blockgrenzen («Whats</p><p>App» zählt
# nicht). Ein Endtag ohne offenes Element zählt wie im Browser nicht als Grenze, ausser «</p>»
# (der Browser setzt dort einen leeren Absatz); </body> und </html> zählen nie.
# Gegenstelle: Dieselben Regeln stehen in tools/kontakt_eintragen.py (WHATSAPP_BEZUG, UNSICHTBAR,
# INLINE, _normalisieren, seitentext). Dieses Werkzeug importiert es nicht (es läuft auch allein und
# mit python3 -I); bei einer Änderung deshalb beide Dateien nachführen. Gewollte Abweichung: Nur
# tools/kontakt_eintragen.py liest auch %-kodierte Attribute (w%61.me), vorsichtshalber. Bei
# fehlerhaftem HTML (fehlende oder verirrte Endtags) bauen die beiden Werkzeuge die Seite
# verschieden vereinfacht auf; dort können sie voneinander und vom Browser abweichen.
WHATSAPP_TEXT = re.compile(r'whats[\s\-\u2010\u2011]*app|(?<![\w.-])(?:www\.)?wa\.me(?![\w-]|\.\w)',
                           re.IGNORECASE)
# Zeichenreferenzen wie in html.unescape (&#87; &#x57; &shy; &amp; …, auch ohne Semikolon); dieselbe
# wie ZEICHENREFERENZ in tools/kontakt_eintragen.py
ZEICHENREFERENZ = re.compile(r'&(#[0-9]+;?|#[xX][0-9a-fA-F]+;?|[^\t\n\f <&#;]{1,32};?)')
# Grenze im Suchtext für WhatsApp (Blockelemente): Über sie hinweg passt kein Suchmuster
GRENZE = '\x00'

PLATZHALTER_ARTEN = ('telefon', 'whatsapp', 'einsatzgebiet', 'ablauf', 'foto',
                     'referenz-muster', 'schadstoff-hinweis')
# Musterkarten der Referenzen: bleiben dauerhaft verborgen, als Vorlage für echte Projekte
# (README, «Referenzen ergänzen»). Sie sind darum kein offener Platzhalter und nie eine
# Warnung, auch nicht mit --livegang. Das gilt nur im <template> von referenzen.html: Eine
# verborgene Musterkarte ausserhalb (abgeschrieben, ohne data-platzhalter und hidden zu
# entfernen) fehlte auf der Live-Website und ist ein Fehler.
VORLAGEN_ARTEN = ('referenz-muster',)
KONTAKT_ARTEN = ('telefon', 'whatsapp')
# Die sechs Seiten der Website; noindex ist hier fast sicher ein Versehen
HAUPTSEITEN = ('index.html', 'dienstleistungen.html', 'referenzen.html', 'wer-wir-sind.html',
               'impressum.html', 'datenschutz.html')
# Texte, die nur in verborgenen Platzhaltern stehen und auf der Live-Website nie sichtbar sein
# dürfen: Kontakt, Fotoplätze, Einsatzgebiet und die Musterkarten der Referenzen (auch die
# Vorlage im README und der frühere Wortlaut «Zwei bis drei Sätze:» der Musterkarten).
# Bewusst sichtbare Zwischenstände gehören nicht dazu, etwa
# «Projektbeispiele folgen.» und «Die ersten Beispiele folgen.» auf referenzen.html: Diese
# Texte blendet die Seite selbst aus, sobald das erste Projekt eingetragen ist.
PLATZHALTERTEXT = re.compile(
    r'\b(?:Telefon|WhatsApp-?)[Nn]ummer\s+folgt\b|\bFoto\s+folgt\b|'
    r'\bOrte\s+und\s+Regionen\s+folg(?:en|t)\b|\bTitel\s+des\s+Projekts\b|\bOrt,\s+Jahr\b|'
    r'\b(?:Zwei\s+bis\s+drei|Ein\s+bis\s+zwei)\s+Sätze:|'
    r'\bEin\s+bis\s+zwei\s+Sätze\s+zur\s+Aufgabe\b')
# Klassen eines Fotoplatzes ohne Foto: der Rahmen mit «Foto folgt» und der Dateipfad
FOTOPLATZ_KLASSEN = ('fotoplatz__rahmen', 'fotoplatz__pfad')

ADRESSE_SOLL = (
    ('streetAddress', 'Hauptstrasse 3'),
    ('postalCode', '6222'),
    ('addressLocality', 'Gunzwil'),
    ('addressCountry', 'CH'),
)

# schema.org-Typen, die als «LocalBusiness» gelten (dazu alles auf …Business oder …Contractor)
LOKALE_GESCHAEFTSTYPEN = frozenset({
    'LocalBusiness', 'HomeAndConstructionBusiness', 'GeneralContractor', 'HousePainter',
    'Electrician', 'Plumber', 'RoofingContractor', 'HVACBusiness', 'Locksmith',
    'MovingCompany', 'ProfessionalService',
})
# JSON-LD-Schlüssel, die nie vorkommen dürfen
JSONLD_VERBOTEN = {
    'aggregateRating': 'Bewertungen gibt es keine bestätigten',
    'review': 'Bewertungen gibt es keine bestätigten',
    'reviews': 'Bewertungen gibt es keine bestätigten',
    'vatID': 'keine UID- oder MWST-Nummer angeben',
    'taxID': 'keine UID- oder MWST-Nummer angeben',
}
# JSON-LD-Schlüssel, die nur mit bestätigten Angaben des Inhabers stehen dürfen
JSONLD_UNBESTAETIGT = ('openingHours', 'openingHoursSpecification', 'priceRange',
                       'foundingDate', 'award', 'hasCredential', 'numberOfEmployees')

# Eszett, klein und gross, auch als HTML-Entität: in der Schweiz immer «ss»
ESZETT = re.compile(r'[\u00df\u1e9e]|&szlig;?|&#0*223;|&#[xX]0*[dD][fF];|&#0*7838;|&#[xX]0*1[eE]9[eE];')

# Begriffe, die nicht auf der Website stehen sollen. Geprüft werden die Seiten (sichtbarer
# Text, Attribute, Kommentare, <script> und <style>), das JSON-LD und alle Dateien, die auf
# den Server kommen oder Text in die Seiten schreiben (Skripte und Stile, auch in
# Unterordnern und jede Datei, die eine Seite lädt, dazu PHP und Werkzeuge).
# Markdown-Unterlagen (README.md, docs/*.md) kommen nie auf den Server; dort dürfen die
# Begriffe in Hinweisen wie «gibt es nicht» stehen.
# «\b\w*?» findet das ganze Wort (z. B. «Betriebshaftpflicht») und bleibt auch bei sehr
# langen Wörtern (Base64, minifizierter Code) schnell; «\w*» allein wäre quadratisch.
VERBOTENE_BEGRIFFE = (
    ('UID', re.compile(r'\bUID\b', re.IGNORECASE)),
    ('CHE-Nummer', re.compile(r'\bCHE[\s\u00a0\u2010\u2011.-]*\d{3}', re.IGNORECASE)),
    ('MWST', re.compile(r'\bMWST\b|\b\w*?Mehrwertsteuer\w*', re.IGNORECASE)),
    ('SUVA', re.compile(r'\bSUVA\b', re.IGNORECASE)),
    ('Haftpflicht', re.compile(r'\b\w*?Haftpflicht\w*', re.IGNORECASE)),
    ('Versicherung', re.compile(r'\b\w*?Versicherung\w*', re.IGNORECASE)),
    ('Zertifikat/Zertifizierung', re.compile(r'\b\w*?zertifi[zk]\w*', re.IGNORECASE)),
)

# Genau diese Sätze sind trotz eines verbotenen Begriffs in Ordnung. Leerraum (auch
# geschützte Leerzeichen und Zeilenumbrüche) darf abweichen, der Wortlaut nicht.
ERLAUBTE_SAETZE = (
    # datenschutz.html, Abschnitt 9 «Bekanntgabe ins Ausland»: Zertifizierung der Google LLC
    # nach dem Data Privacy Framework. Ändert sich der Satz dort, hier nachführen.
    'Die Google LLC ist nach dem Swiss-U.S. Data Privacy Framework und dem EU-U.S. Data '
    'Privacy Framework zertifiziert.',
    'Für zertifizierte Unternehmen gilt der Datenschutz in den USA als angemessen, nach '
    'Anhang 1 DSV und nach dem Angemessenheitsbeschluss der EU-Kommission vom 10. Juli 2023.',
)


def satz_muster(satz):
    """Regulärer Ausdruck für einen erlaubten Satz; Leerraum ist beliebig."""
    return re.compile(r'\s+'.join(re.escape(wort) for wort in satz.split()))


ERLAUBT_HTML = tuple(satz_muster(s) for s in ERLAUBTE_SAETZE)
# In Code und Beispieldateien (nicht in HTML) ist ausserdem «TLS-/SSL-Zertifikat» erlaubt
ERLAUBT_TEXTDATEIEN = ERLAUBT_HTML + (
    re.compile(r'\b(?:TLS|SSL)-Zertifikat\w*', re.IGNORECASE),
)
# «Erfundene Zertifikate» meint Nachweise des Betriebs. In Code und Beispieldateien (nicht in
# HTML) zählt ein «Zertifikat» nicht, wenn die Zeile technisch vom Server-Zertifikat
# spricht oder das Wort verneint ist («keine Zertifikate»).
TECHNISCHES_ZERTIFIKAT = re.compile(
    r'\b(?:TLS|SSL|STARTTLS|HTTPS?|Let.?s.?Encrypt|localhost|CN=|cafile|openssl|SMTP|Domain|'
    r'DNS|Hosting|Browser)\b|https?://|selbst\s+(?:signiert|ausgestellt)\w*', re.IGNORECASE)
VERNEINUNG_DAVOR = re.compile(r'\bkein(?:e[mnrs]?)?\s+$', re.IGNORECASE)
# Unsichtbare Zeichen, die ein Wort trennen können, ohne dass man es sieht: alle Formatzeichen
# (Unicode-Kategorie Cf, darunter das weiche Trennzeichen &shy;, Breite-null-Zeichen, Wortverbinder,
# BOM und Richtungsmarken), dazu diese hier (Grapheme Joiner, Hangul-Füllzeichen,
# Variantenselektoren); siehe unsichtbar(). Dieselbe Regel wie UNSICHTBAR in
# tools/kontakt_eintragen.py.
UNSICHTBAR = frozenset('\u034f\u115f\u1160\u3164\uffa0' + ''.join(map(chr, range(0xfe00, 0xfe10))))
_NICHT_ASCII = re.compile(r'[^\x00-\x7f]+')

# Überbleibsel aus Entwürfen, die nie sichtbar sein dürfen
UEBERBLEIBSEL = (
    ('TODO', re.compile(r'\bTODO\b')),
    ('FIXME', re.compile(r'\bFIXME\b')),
    ('XXX', re.compile(r'\bXXX\b')),
    ('Lorem', re.compile(r'\bLorem\b', re.IGNORECASE)),
    ('{{', re.compile(r'\{\{')),
    ('8400 Winterthur', re.compile(r'8400\s+Winterthur', re.IGNORECASE)),
)
# Attribute, deren Wert sichtbar ist, vorgelesen, mitgesendet oder von Suchmaschinen gelesen
# wird (data-bildtext ist die Bildunterschrift in der Bildansicht der Referenzen)
TEXT_ATTRIBUTE = ('alt', 'title', 'aria-label', 'aria-description', 'aria-roledescription',
                  'aria-valuetext', 'aria-placeholder', 'content', 'placeholder', 'value', 'label',
                  'data-bildtext')

# Der Lookbehind lässt einen Treffer nur am Anfang einer Zeichenfolge beginnen; ohne ihn
# wäre die Suche bei langen Zeichenfolgen ohne «@» (Base64, Minifiziertes) quadratisch.
E_MAIL_MUSTER = re.compile(r'(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+'
                           r'(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
E_MAIL_ATTRIBUTE = frozenset({'alt', 'title', 'aria-label', 'aria-description', 'content',
                              'placeholder', 'value'})
# «name@2x.png» ist keine Adresse
DATEIENDUNGEN = frozenset({'png', 'jpg', 'jpeg', 'webp', 'avif', 'gif', 'svg', 'ico', 'css', 'js'})
# reservierte Beispieldomains (RFC 2606), in Code-Kommentaren unbedenklich
RESERVIERTE_DOMAINS = ('example.com', 'example.org', 'example.net', '.example', '.test',
                       '.invalid', '.localhost')

# Mögliche Telefonnummer im Fliesstext (wird danach genau geprüft)
NUMMER_KANDIDAT = re.compile(r'(?<![\w+])(?:\+|00)?\d[\d \u00a0\u202f./()-]{7,}\d(?!\w)')

IGNORIERTE_SCHEMATA = frozenset({'mailto', 'tel', 'sms', 'javascript', 'data', 'blob',
                                 'about', 'whatsapp', 'callto', 'geo'})
# link rel, bei denen der Browser etwas lädt
RESSOURCEN_REL = frozenset({'stylesheet', 'preload', 'modulepreload', 'prefetch', 'preconnect',
                            'dns-prefetch', 'icon', 'apple-touch-icon',
                            'apple-touch-icon-precomposed', 'manifest', 'mask-icon'})
META_BILDER = frozenset({'og:image', 'og:image:url', 'og:image:secure_url', 'twitter:image',
                         'twitter:image:src'})
# Attribute, die auf ids derselben Seite verweisen (Beschriftungen, Bezüge für Screenreader)
ID_BEZUEGE = ('for', 'aria-controls', 'aria-labelledby', 'aria-describedby', 'aria-owns',
              'aria-activedescendant', 'aria-details', 'aria-errormessage', 'aria-flowto',
              'list', 'form', 'headers')
# Adresse in einer Zeichenkette eines Skripts: 'https://host…', "//host…" oder `…`
_SKRIPT_ADRESSE = re.compile(r'''(['"`])((?:https?:)?//([A-Za-z0-9.-]+)[^'"`\s]*)''')
# Namensräume (SVG, Schema), keine Ladeadressen
ERLAUBTE_SKRIPT_HOSTS = frozenset({'www.w3.org', 'schema.org'})

# Ordner und Dateien, die .htaccess sperren soll
HTACCESS_ZIELE = ('tools/', 'docs/', 'logo/', '*.md')
# Dateien, die nicht auf den Server gehören (Systemreste, Sicherungen, Archive)
BALLAST = re.compile(r'(?:^\.DS_Store$|^Thumbs\.db$|^desktop\.ini$|'
                     r'\.(?:bak|orig|tmp|swp|log|zip)$|~$)', re.IGNORECASE)

BEREICHE = ('Grösse', 'Verweise', 'Kontakt', 'Kopf', 'Sitemap', 'JSON-LD', 'Platzhalter',
            'Rechtstexte', 'Texte', 'Bilder', 'Hochladen', 'Intern')
STUFEN = ('FEHLER', 'WARNUNG', 'HINWEIS')


# ---------------------------------------------------------------------------
# Bericht
# ---------------------------------------------------------------------------

class Meldung:
    __slots__ = ('stufe', 'bereich', 'datei', 'zeile', 'text', 'nr')

    def __init__(self, stufe, bereich, datei, zeile, text, nr):
        self.stufe = stufe
        self.bereich = bereich
        self.datei = datei
        self.zeile = zeile
        self.text = text
        self.nr = nr


class Bericht:
    """Sammelt die Meldungen und gibt sie gruppiert aus."""

    def __init__(self, livegang):
        self.livegang = livegang
        self.meldungen = []
        self._gesehen = set()

    def _neu(self, stufe, bereich, datei, zeile, text):
        schluessel = (stufe, bereich, datei, zeile, text)
        if schluessel in self._gesehen:
            return
        self._gesehen.add(schluessel)
        self.meldungen.append(Meldung(stufe, bereich, datei, zeile, text, len(self.meldungen)))

    def fehler(self, bereich, datei, zeile, text):
        self._neu('FEHLER', bereich, datei, zeile, text)

    def warnung(self, bereich, datei, zeile, text):
        self._neu('WARNUNG', bereich, datei, zeile, text)

    def hinweis(self, bereich, datei, zeile, text):
        self._neu('HINWEIS', bereich, datei, zeile, text)

    def blocker(self, bereich, datei, zeile, text):
        """Livegang-Blocker: sonst WARNUNG, mit --livegang FEHLER."""
        if self.livegang:
            self.fehler(bereich, datei, zeile, text)
        else:
            self.warnung(bereich, datei, zeile, text)

    def anzahl(self, stufe):
        return sum(1 for m in self.meldungen if m.stufe == stufe)

    def ausgeben(self, aus, ordner, seiten):
        schreib = aus.write
        schreib('Prüfung der Website T&G ConcretoSwiss\n')
        schreib(f'Ordner: {ordner}\n')
        if self.livegang:
            schreib('Modus:  Livegang – offene Rechtstexte, WhatsApp ohne Link oder ohne '
                    'Erwähnung im Datenschutz und eine fehlende oder lückenhafte .htaccess zählen '
                    'als FEHLER, offene Platzhalter als WARNUNG\n')
        else:
            schreib('Modus:  Entwicklung (mit --livegang zählen Livegang-Blocker als FEHLER)\n')
        namen = ', '.join(s.name for s in seiten) if seiten else 'keine'
        schreib(f'Seiten: {len(seiten)} ({namen})\n\n')
        for stufe in STUFEN:
            liste = [m for m in self.meldungen if m.stufe == stufe]
            liste.sort(key=lambda m: (BEREICHE.index(m.bereich), m.datei or '', m.zeile or 0, m.nr))
            schreib(f'{stufe} ({len(liste)})\n')
            if not liste:
                schreib('  keine\n')
            for m in liste:
                if m.datei and m.zeile:
                    ort = f'{m.datei}:{m.zeile}: '
                elif m.datei:
                    ort = f'{m.datei}: '
                else:
                    ort = ''
                zeilen = m.text.split('\n')
                schreib(f'  {ort}[{m.bereich}] {zeilen[0]}\n')
                for weitere in zeilen[1:]:
                    schreib(f'      {weitere}\n')
            schreib('\n')
        nf, nw, nh = (self.anzahl(s) for s in STUFEN)
        modus = ' (Livegang)' if self.livegang else ''
        schluss = 'bitte die Fehler beheben.' if nf else 'keine Fehler.'
        schreib(f'Ergebnis{modus}: {nf} Fehler, {nw} Warnung{"en" if nw != 1 else ""}, '
                f'{nh} Hinweis{"e" if nh != 1 else ""} – {schluss}\n')


# ---------------------------------------------------------------------------
# Leichtes DOM mit html.parser
# ---------------------------------------------------------------------------

# Elemente ohne Endtag
LEERE_ELEMENTE = frozenset(
    'area base br col embed hr img input link meta param source track wbr '
    'basefont bgsound frame keygen'.split())
# Elemente, die den Textfluss nicht unterbrechen; alle anderen trennen Textblöcke.
# <wbr> steht mitten im Wort («Ver<wbr>sicherung» ist ein Wort).
INLINE_ELEMENTE = frozenset(
    'a abbr acronym b bdi bdo big blink cite code data del dfn em font i ins kbd label mark '
    'nobr q s samp small span strike strong sub sup time tt u var wbr'.split())
# Inhalt zählt nicht als sichtbarer Text
UNSICHTBARE_ELEMENTE = frozenset({'script', 'style'})
# Start-Tags, die ein offenes <p> schliessen (wie im HTML-Standard)
P_SCHLIESSER = frozenset(
    'address article aside blockquote center details dialog dir div dl dd dt fieldset '
    'figcaption figure footer form h1 h2 h3 h4 h5 h6 header hgroup hr li listing main '
    'menu nav ol p pre search section summary table ul'.split())
BEREICHSGRENZEN = frozenset(
    'applet caption html marquee object table td th template svg math'.split())
LISTEN_GRENZEN = BEREICHSGRENZEN | {'ul', 'ol', 'menu'}
DL_GRENZEN = BEREICHSGRENZEN | {'dl'}
P_GRENZEN = BEREICHSGRENZEN | {'button'}
TABELLEN_GRENZEN = frozenset({'table', 'html', 'template'})
ZELLEN_GRENZEN = TABELLEN_GRENZEN | {'tr'}
ZEILEN_GRENZEN = TABELLEN_GRENZEN | {'thead', 'tbody', 'tfoot'}


class Text:
    """Textstück mit der Zeile, in der es beginnt."""
    __slots__ = ('text', 'zeile')

    def __init__(self, text, zeile):
        self.text = text
        self.zeile = zeile


class Knoten:
    """Element: Tag, Attribute, Eltern, Kinder (Knoten und Text), Zeilennummern."""
    __slots__ = ('tag', 'attrs', 'eltern', 'kinder', 'zeile', 'attr_zeilen')

    def __init__(self, tag, attrs, eltern, zeile):
        self.tag = tag
        self.attrs = attrs
        self.eltern = eltern
        self.kinder = []
        self.zeile = zeile
        self.attr_zeilen = {}

    def zeile_von(self, attr):
        """Zeile, in der das Attribut steht (Start-Tags reichen oft über mehrere Zeilen)."""
        return self.attr_zeilen.get(attr, self.zeile)

    def klassen(self):
        return (self.attrs.get('class') or '').split()

    def vorfahren(self):
        k = self.eltern
        while k is not None and k.eltern is not None:   # Dokumentknoten auslassen
            yield k
            k = k.eltern

    def text(self):
        """Text aller Nachkommen ohne script und style."""
        teile = []
        stapel = [self]
        while stapel:
            k = stapel.pop()
            if isinstance(k, Text):
                teile.append(k.text)
            elif k is self or k.tag not in UNSICHTBARE_ELEMENTE:
                stapel.extend(reversed(k.kinder))
        return ''.join(teile)

    def inhalt_roh(self):
        """Roher Inhalt (für script und style) und die Zeile, in der er beginnt."""
        stuecke = [t for t in self.kinder if isinstance(t, Text)]
        if not stuecke:
            return '', self.zeile
        return ''.join(t.text for t in stuecke), stuecke[0].zeile


_TAGNAME_ROH = re.compile(r'<[^\s/>]+')
_ATTR_ROH = re.compile(r'''([^\s/>"'=]+)(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]*))?''')


def attribut_zeilen(roh, zeile):
    """Zeile jedes Attributs, ermittelt aus dem rohen Start-Tag."""
    erg = {}
    m = _TAGNAME_ROH.match(roh)
    for t in _ATTR_ROH.finditer(roh, m.end() if m else 0):
        name = t.group(1).lower()
        if name not in erg:
            erg[name] = zeile + roh.count('\n', 0, t.start())
    return erg


class DomParser(HTMLParser):
    """Baut das leichte DOM. Leere Elemente, fehlende </p>, </li>, </dd>, </td> und
    überzählige Endtags werden wie im Browser behandelt (vereinfacht). </body> und </html>
    übergeht der Browser ganz, auch mitten im Text; hier also auch."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.dokument = Knoten('#dokument', {}, None, 1)
        self.stapel = [self.dokument]
        self.elemente = []
        self.kommentare = []   # Text (Inhalt ohne «<!--» und «-->», Zeile des Anfangs)

    def handle_starttag(self, tag, attrs):
        self._oeffnen(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self._oeffnen(tag, attrs, True)

    def _oeffnen(self, tag, attrs, selbst_geschlossen):
        zeile = self.getpos()[0]
        self._implizit_schliessen(tag)
        werte = {}
        for name, wert in attrs:
            if name not in werte:   # wie im Browser zählt das erste Vorkommen
                werte[name] = wert
        eltern = self.stapel[-1]
        knoten = Knoten(tag, werte, eltern, zeile)
        knoten.attr_zeilen = attribut_zeilen(self.get_starttag_text() or '', zeile)
        eltern.kinder.append(knoten)
        self.elemente.append(knoten)
        if not selbst_geschlossen and tag not in LEERE_ELEMENTE:
            self.stapel.append(knoten)

    def handle_endtag(self, tag):
        if tag == 'br':         # </br> setzt der Browser als <br> ein, in SVG und MathML als Ausbruch
            self._implizit_schliessen('br')
            eltern = self.stapel[-1]
            knoten = Knoten('br', {}, eltern, self.getpos()[0])
            eltern.kinder.append(knoten)
            self.elemente.append(knoten)
            return
        if tag in LEERE_ELEMENTE or tag in ('body', 'html'):
            return      # </body> und </html> schliessen im Browser nichts («Whats</body>App»)
        for i in range(len(self.stapel) - 1, 0, -1):
            if self.stapel[i].tag == tag:
                del self.stapel[i:]
                return
        # Endtag ohne offenes Element: wie im Browser übergehen. Nur ein verwaistes </p> setzt der
        # Browser als leeren Absatz ein, also als Blockgrenze («Whats</p>App» zeigt zwei Zeilen).
        if tag == 'p':
            eltern = self.stapel[-1]
            knoten = Knoten('p', {}, eltern, self.getpos()[0])
            eltern.kinder.append(knoten)
            self.elemente.append(knoten)

    def handle_data(self, daten):
        if daten:
            self.stapel[-1].kinder.append(Text(daten, self.getpos()[0]))

    def handle_comment(self, daten):
        # Kein Teil des Dokuments, kommt aber mit dem Quelltext zu jedem Besucher
        if daten:
            self.kommentare.append(Text(daten, self.getpos()[0]))

    def _schliesse(self, namen, grenzen):
        for i in range(len(self.stapel) - 1, 0, -1):
            tag = self.stapel[i].tag
            if tag in namen:
                del self.stapel[i:]
                return
            if tag in grenzen:
                return

    def _implizit_schliessen(self, tag):
        if tag == 'li':
            self._schliesse(('li',), LISTEN_GRENZEN)
        elif tag in ('dd', 'dt'):
            self._schliesse(('dd', 'dt'), DL_GRENZEN)
        elif tag in ('td', 'th'):
            self._schliesse(('td', 'th'), ZELLEN_GRENZEN)
        elif tag == 'tr':
            self._schliesse(('tr',), ZEILEN_GRENZEN)
        elif tag in ('option', 'optgroup'):
            if self.stapel[-1].tag == 'option':
                self.stapel.pop()
            if tag == 'optgroup' and self.stapel[-1].tag == 'optgroup':
                self.stapel.pop()
        if tag in P_SCHLIESSER:
            self._schliesse(('p',), P_GRENZEN)


class TextIndex:
    """Sichtbarer Text einer Seite als eine Zeichenkette, mit Rückweg zur Zeilennummer und
    zum Element, in dem ein Textstück steht. Blockelemente sind durch Zeilenumbrüche
    getrennt (ohne Zeilennummer)."""

    def __init__(self, teile):
        self.starts, self.zeilen, self.texte, self.knoten = [], [], [], []
        self.grenzen = []   # bei Trennern das Element, an dessen Anfang oder Ende er steht
        pos = 0
        for teil in teile:
            text, zeile = teil[0], teil[1]
            self.starts.append(pos)
            self.zeilen.append(zeile)
            self.texte.append(text)
            self.knoten.append(teil[2] if len(teil) > 2 else None)
            self.grenzen.append(teil[3] if len(teil) > 3 else None)
            pos += len(text)
        self.s = ''.join(self.texte)
        self._bereinigt = self._suchtext = None

    def bereinigt(self):
        """Der Text ohne unsichtbare Zeichen (Bereinigt), Stellen wie in s."""
        if self._bereinigt is None:
            self._bereinigt = Bereinigt(self.s)
        return self._bereinigt

    def suchtext(self):
        """Text für die Suche nach WhatsApp, wie seitentext() in tools/kontakt_eintragen.py:
        jedes Textstück für sich bereinigt, mit einer Zeichenreferenz-Auflösung mehr als im
        Parser (so zählt auch &amp;#87;). Inline-Elemente trennen kein Wort, <br> zählt als
        Leerraum, jede andere Elementgrenze als GRENZE. Stellen (orig) wie in s."""
        if self._suchtext is None:
            stuecke = []
            for start, zeile, text, grenze in zip(self.starts, self.zeilen, self.texte,
                                                  self.grenzen):
                if zeile is None:
                    text = ' ' if grenze is not None and grenze.tag == 'br' else GRENZE
                stuecke.append((start, text))
            self._suchtext = Bereinigt(stuecke=stuecke, zeichenreferenzen=1)
        return self._suchtext

    def _teil(self, offset):
        i = bisect.bisect_right(self.starts, offset) - 1
        while i > 0 and self.zeilen[i] is None:
            i -= 1
        return i

    def zeile(self, offset):
        i = self._teil(offset)
        if i < 0 or self.zeilen[i] is None:
            return None
        return self.zeilen[i] + self.texte[i].count('\n', 0, max(0, offset - self.starts[i]))

    def element(self, offset):
        """Element, in dem der Text an dieser Stelle steht (oder None)."""
        i = self._teil(offset)
        return self.knoten[i] if i >= 0 else None


def sichtbare_teile(dokument):
    """Textstücke (Text, Zeile, Element) in Dokumentreihenfolge, ohne script und style;
    Blöcke getrennt durch Trenner ('\\n', None, None, Element am Anfang oder Ende)."""
    teile = []
    stapel = [(dokument, iter(dokument.kinder))]
    while stapel:
        knoten, kinder = stapel[-1]
        kind = next(kinder, None)
        if kind is None:
            stapel.pop()
            if knoten is not dokument and knoten.tag not in INLINE_ELEMENTE:
                teile.append(('\n', None, None, knoten))
            continue
        if isinstance(kind, Text):
            teile.append((kind.text, kind.zeile, knoten))
            continue
        if kind.tag in UNSICHTBARE_ELEMENTE:
            continue
        if kind.tag not in INLINE_ELEMENTE:
            teile.append(('\n', None, None, kind))
        stapel.append((kind, iter(kind.kinder)))
    return teile


def dekodiere(roh):
    """Text als UTF-8; bei ungültigen Bytes Ersatzzeichen und die erste betroffene Zeile."""
    try:
        return roh.decode('utf-8'), None
    except UnicodeDecodeError as fehler:
        return roh.decode('utf-8', errors='replace'), roh.count(b'\n', 0, fehler.start) + 1


def lies_text(pfad):
    """Text einer Datei; ein BOM am Anfang wird entfernt (Suchmaschinen und Browser
    übergehen es auch, bei robots.txt sonst zum Beispiel die erste Regel)."""
    return dekodiere(pfad.read_bytes())[0].lstrip('\ufeff')


# Kommentare (auch «<!-->» und «<!--->»), Elemente mit Rohtext, zuletzt ein offenes «<!--»
_KOMMENTAR_ODER_ROHTEXT = re.compile(
    r'<!---?>|<!--.*?--!?>|<(script|style|textarea|title)\b[^>]*>.*?</\1\s*>|(<!--)',
    re.DOTALL | re.IGNORECASE)


class Seite:
    """Eine HTML-Seite direkt im Website-Ordner."""

    def __init__(self, ordner, pfad):
        self.pfad = pfad
        self.name = pfad.relative_to(ordner).as_posix()
        self.roh = pfad.read_bytes()
        self.text, self.utf8_fehler_zeile = dekodiere(self.roh)
        parser = DomParser()
        self.lesefehler = None
        try:
            parser.feed(self.text.lstrip('\ufeff'))
            parser.close()
        except Exception as fehler:   # html.parser bricht nur bei sehr kaputtem Markup ab
            self.lesefehler = (parser.getpos()[0], str(fehler))
        self.dokument = parser.dokument
        self.elemente = parser.elemente
        self.kommentare = parser.kommentare
        self.ids = {}
        for k in self.elemente:
            wert = k.attrs.get('id')
            if wert:
                self.ids.setdefault(wert, []).append(k.zeile_von('id'))
        # Sprungziele: ids und (wie im Browser) <a name="…">
        self.sprungziele = set(self.ids) | {k.attrs['name'] for k in self.elemente
                                            if k.tag == 'a' and k.attrs.get('name')}
        # Ein Kommentar ohne «-->» verschluckt im Browser den ganzen Rest der Seite. «<!--» in
        # script, style, textarea und title ist dagegen gewöhnlicher Text.
        self.offener_kommentar = None
        for m in _KOMMENTAR_ODER_ROHTEXT.finditer(self.text):
            if m.group(2):
                self.offener_kommentar = self.text.count('\n', 0, m.start()) + 1
                break
        self._textindex = None
        self._noindex = None
        self.noindex_zeile = None

    def textindex(self):
        if self._textindex is None:
            self._textindex = TextIndex(sichtbare_teile(self.dokument))
        return self._textindex

    def noindex(self):
        if self._noindex is None:
            self._noindex = False
            self.noindex_zeile = None
            for k in self.elemente:
                if k.tag == 'meta' and (k.attrs.get('name') or '').strip().lower() in (
                        'robots', 'googlebot'):
                    werte = {t.strip() for t in (k.attrs.get('content') or '').lower().split(',')}
                    if 'noindex' in werte or 'none' in werte:
                        self._noindex = True
                        self.noindex_zeile = self.noindex_zeile or k.zeile_von('content')
        return self._noindex


# ---------------------------------------------------------------------------
# Hilfsfunktionen
# ---------------------------------------------------------------------------

def soll_canonical(name):
    return BASIS_URL if name == 'index.html' else BASIS_URL + name


def wird_hochgeladen(rel):
    """True für Dateien, die auf den Server gehören: Seiten, anfrage.php, robots.txt,
    sitemap.xml, .htaccess und alles unter assets/ (nicht: *.md, docs/, tools/, logo/)."""
    teile = rel.split('/')
    if teile[0] == 'assets':
        return True
    return len(teile) == 1 and (rel == '.htaccess'
                                or rel.lower().endswith(('.html', '.php', '.txt', '.xml')))


def indexierbar(seite):
    """Seiten ohne noindex gehören mit canonical in die Sitemap; 404.html nie."""
    return not seite.noindex() and seite.name != '404.html'


def groesse(n):
    if n >= 1024 * 1024:
        return f'{n / (1024 * 1024):.1f} MB'.replace('.', ',')
    return f'{n / 1024:.1f} KB'.replace('.', ',')


def kurz(text, laenge=80):
    text = ' '.join(text.split())
    return text if len(text) <= laenge else text[:laenge - 1] + '…'


def ausschnitt(text, start, ende, rand=30):
    a = max(0, start - rand)
    e = min(len(text), ende + rand)
    stueck = ' '.join(text[a:e].split())
    return ('…' if a > 0 else '') + stueck + ('…' if e < len(text) else '')


def zeilenliste(zeilen, hoechstens=8):
    zeilen = list(zeilen)
    teil = ', '.join(str(z) for z in zeilen[:hoechstens])
    return teil + (f' und {len(zeilen) - hoechstens} weitere' if len(zeilen) > hoechstens else '')


def srcset_urls(wert):
    """Adressen aus srcset/imagesrcset (Kandidaten «url [Deskriptor]», durch Kommas getrennt)."""
    urls = []
    i, n = 0, len(wert)
    while i < n:
        while i < n and (wert[i].isspace() or wert[i] == ','):
            i += 1
        if i >= n:
            break
        j = i
        while j < n and not wert[j].isspace():
            j += 1
        url = wert[i:j]
        i = j
        if url.endswith(','):
            url = url.rstrip(',')
        else:
            tiefe = 0
            while i < n:   # Deskriptoren bis zum nächsten Komma ausserhalb von Klammern
                zeichen = wert[i]
                i += 1
                if zeichen == '(':
                    tiefe += 1
                elif zeichen == ')':
                    tiefe = max(0, tiefe - 1)
                elif zeichen == ',' and tiefe == 0:
                    break
        if url:
            urls.append(url)
    return urls


_CSS_KOMMENTAR = re.compile(r'/\*.*?\*/', re.DOTALL)
_CSS_URL = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)\s'"]*))\s*\)''', re.IGNORECASE)
_CSS_IMPORT = re.compile(r'''@import\s+(?:"([^"]*)"|'([^']*)')''', re.IGNORECASE)


def _als_luecke(m):
    """Ersetzt einen Treffer durch Leerzeichen gleicher Länge (Zeilenumbrüche bleiben)."""
    return re.sub(r'[^\n]', ' ', m.group(0))


def ohne_css_kommentare(text):
    return _CSS_KOMMENTAR.sub(_als_luecke, text)


def css_verweise(text):
    """(Adresse, Position) aus url(…) und @import, ohne data: und #id."""
    for muster in (_CSS_URL, _CSS_IMPORT):
        for m in muster.finditer(text):
            wert = next((g for g in m.groups() if g is not None), '').strip()
            if not wert or wert.startswith('#') or wert.lower().startswith('data:'):
                continue
            yield wert, m.start()


def maskiere(text, muster_liste):
    for muster in muster_liste:
        text = muster.sub(_als_luecke, text)
    return text


def unsichtbar(zeichen):
    """True für Zeichen, die ein Wort nicht sichtbar trennen (Kategorie Cf und UNSICHTBAR)."""
    return unicodedata.category(zeichen) == 'Cf' or zeichen in UNSICHTBAR


def nfkc_zeichen(zeichen):
    """NFKC eines Zeichens (vollbreite Buchstaben, Ligaturen, geschütztes Leerzeichen …), ausser
    bei freistehenden Akzenten wie «´» (U+00B4, oft statt eines Apostrophs getippt) oder «¨»:
    Ihre NFKC-Form beginnt mit einem Leerzeichen und trennte ein Wort («Let´s» würde «Let ́s»).
    Sie bleiben, wie sie sind. Das gilt nicht für Wortzeichen (Buchstaben wie U+037A oder die
    arabischen Einzelformen U+FE70 …): Unverändert würden sie die Wortgrenzen der Suchmuster
    aufheben («SUVA» + U+037A würde nicht erkannt). Dieselbe Regel wie _nfkc_zeichen in
    tools/kontakt_eintragen.py."""
    n = unicodedata.normalize('NFKC', zeichen)
    return zeichen if len(n) > 1 and n[0] == ' ' and not zeichen.isalnum() else n


def _bereinigen(roh, stellen, durchgaenge=0):
    """(Text, Herkunft je Zeichen): Zeichenreferenzen durchgaenge-mal aufgelöst, unsichtbare
    Zeichen entfernt, andere Zeichen ausserhalb von ASCII nach NFKC (nfkc_zeichen: vollbreite
    Buchstaben, geschütztes Leerzeichen). stellen[i] ist die Herkunft von roh[i]; Zeichen aus einer
    Zeichenreferenz stammen von deren «&». Dieselben Regeln wie _normalisieren in
    tools/kontakt_eintragen.py (dort zwei Durchgänge auf dem Quelltext, hier liefert der Parser
    Text und Attribute schon einmal aufgelöst)."""
    for _ in range(durchgaenge):
        if '&' not in roh:
            break
        teile, neu, i = [], [], 0
        for m in ZEICHENREFERENZ.finditer(roh):
            teile.append(roh[i:m.start()])
            neu.extend(stellen[i:m.start()])
            ersatz = unescape(m.group())
            teile.append(ersatz)
            neu.extend([stellen[m.start()]] * len(ersatz))
            i = m.end()
        teile.append(roh[i:])
        neu.extend(stellen[i:])
        roh, stellen = ''.join(teile), neu
    if roh.isascii():
        return roh, list(stellen)
    teile, neu, i = [], [], 0
    for m in _NICHT_ASCII.finditer(roh):
        teile.append(roh[i:m.start()])
        neu.extend(stellen[i:m.start()])
        for k in range(m.start(), m.end()):
            if not unsichtbar(roh[k]):
                n = nfkc_zeichen(roh[k])
                teile.append(n)
                neu.extend([stellen[k]] * len(n))
        i = m.end()
    teile.append(roh[i:])
    neu.extend(stellen[i:])
    return ''.join(teile), neu


class Bereinigt:
    """Text, wie ihn der Leser liest, mit Rückweg zu den Positionen im ursprünglichen Text:
    ohne unsichtbare Zeichen (&shy;, Breite-null-Zeichen usw., siehe unsichtbar()), Zeichen
    ausserhalb von ASCII nach NFKC (etwa vollbreite Buchstaben). «Ver&shy;sicherung» ist für den
    Leser ein Wort, also auch hier.

    zeichenreferenzen: so oft werden Zeichenreferenzen aufgelöst, die noch im Text stehen; 1 für
    Text und Attribute aus dem Parser (so zählt auch doppelt kodiertes &amp;#87;), 2 für Rohtext.
    stuecke statt text: Liste von (Stelle, Text); jedes Stück wird für sich bereinigt, keine
    Zeichenreferenz reicht über eine Stückgrenze, und orig() nennt die Stellen der Stücke."""

    def __init__(self, text='', zeichenreferenzen=0, stuecke=None):
        self._herkunft = None
        if stuecke is None:
            self._ende = len(text)
            if text.isascii() and not (zeichenreferenzen and '&' in text):
                self.s = text
                return
            stuecke = [(0, text)]
        teile, herkunft, self._ende = [], [], 0
        for start, stueck in stuecke:
            z, h = _bereinigen(stueck, range(start, start + len(stueck)), zeichenreferenzen)
            teile.append(z)
            herkunft.extend(h)
            self._ende = start + len(stueck)
        self.s = ''.join(teile)
        self._herkunft = herkunft

    def orig(self, i):
        """Position im ursprünglichen Text zur Position i im bereinigten Text."""
        if self._herkunft is None:
            return i
        return self._herkunft[i] if i < len(self._herkunft) else self._ende

    def bereich(self, m):
        """(Start, Ende) eines Treffers im ursprünglichen Text."""
        return self.orig(m.start()), (self.orig(m.end() - 1) + 1 if m.end() > m.start()
                                      else self.orig(m.start()))


def technisches_zertifikat(text, m):
    """True, wenn «Zertifikat…» an dieser Stelle technisch gemeint (TLS-Zertifikat des
    Servers) oder verneint ist. Gilt nur für Code und Beispieldateien, nie für HTML."""
    zeilenanfang = text.rfind('\n', 0, m.start()) + 1
    zeilenende = text.find('\n', m.end())
    if zeilenende < 0:
        zeilenende = len(text)
    umgebung = text[max(zeilenanfang, m.start() - 150):min(zeilenende, m.end() + 150)]
    if TECHNISCHES_ZERTIFIKAT.search(umgebung):
        return True
    return bool(VERNEINUNG_DAVOR.search(text[max(zeilenanfang, m.start() - 30):m.start()]))


def finde_verbotene(text, erlaubt, textdatei=False):
    """(Bezeichnung, Start, Ende, Wort) verbotener Begriffe; erlaubte Stellen sind
    ausgenommen. Start und Ende gelten im ursprünglichen Text, das Wort ist ohne
    unsichtbare Trennzeichen. textdatei=True: Code und Beispieldateien (TLS-Zertifikate)."""
    b = Bereinigt(text)
    maskiert = maskiere(b.s, erlaubt)
    treffer = []
    for bezeichnung, muster in VERBOTENE_BEGRIFFE:
        for m in muster.finditer(maskiert):
            if (textdatei and bezeichnung == 'Zertifikat/Zertifizierung'
                    and technisches_zertifikat(b.s, m)):
                continue
            treffer.append((bezeichnung,) + b.bereich(m) + (m.group(0),))
    return sorted(treffer, key=lambda t: t[1])


def finde_ueberbleibsel(text):
    """(Bezeichnung, Start, Ende, Wort) von Überbleibseln wie TODO oder Lorem."""
    b = Bereinigt(text)
    treffer = []
    for bezeichnung, muster in UEBERBLEIBSEL:
        for m in muster.finditer(b.s):
            treffer.append((bezeichnung,) + b.bereich(m) + (m.group(0),))
    return sorted(treffer, key=lambda t: t[1])


def ist_dateiname(adresse):
    return adresse.rsplit('.', 1)[-1].lower() in DATEIENDUNGEN


def ist_reserviert(adresse):
    domain = adresse.rsplit('@', 1)[-1].lower()
    return any(domain == r.lstrip('.') or domain.endswith(r if r.startswith('.') else '.' + r)
               for r in RESERVIERTE_DOMAINS)


def mailto_adressen(href):
    """Alle Empfänger eines mailto-Links: vor dem «?» und in den Feldern to, cc und bcc."""
    rest = href.strip()[len('mailto:'):]
    vorne, _, abfrage = rest.partition('?')
    roh = [vorne]
    for feld in abfrage.split('&'):
        name, _, wert = feld.partition('=')
        if unquote(name).strip().lower() in ('to', 'cc', 'bcc'):
            roh.append(wert)
    return [a.strip() for r in roh for a in unquote(r).split(',') if a.strip()]


def ist_whatsapp(href):
    try:
        teile = urlsplit(href.strip())
    except ValueError:
        return False
    if teile.scheme.lower() == 'whatsapp':
        return True
    return teile.scheme.lower() in ('http', 'https') and (teile.hostname or '') in WHATSAPP_HOSTS


def e164_ziffern(href):
    """Ziffern (41…) eines gültigen tel:- oder wa.me-Links, sonst None."""
    href = href.strip()
    if TEL_MUSTER.match(href):
        return href[len('tel:+'):]
    if WA_MUSTER.match(href):
        return href.rsplit('/', 1)[1]
    return None


def schweizer_nummer(text):
    """Normiert eine Schweizer Telefonnummer aus Fliesstext zu 41XXXXXXXXX, sonst None."""
    text = text.strip()
    ziffern = re.sub(r'\D', '', text)
    if ziffern.startswith('0041'):
        ziffern = ziffern[2:]
    elif text.startswith('+') and ziffern.startswith('41'):
        pass
    elif ziffern.startswith('0') and len(ziffern) == 10:
        ziffern = '41' + ziffern[1:]
    else:
        return None
    if len(ziffern) == 12 and ziffern.startswith('410'):   # +41 (0)41 …
        ziffern = '41' + ziffern[3:]
    if len(ziffern) == 11 and ziffern[2] != '0':
        return ziffern
    return None


def ist_testnummer(ziffern):
    """True für offensichtliche Test- oder Beispielnummern (41 und neun Ziffern): Die
    letzten sieben Ziffern sind alle gleich (etwa sieben Nullen) oder eine lückenlose Folge
    (etwa 1234567)."""
    teil = ziffern[-7:]
    if len(teil) < 7:
        return False
    if len(set(teil)) == 1:
        return True
    schritte = {int(b) - int(a) for a, b in zip(teil, teil[1:])}
    return schritte in ({1}, {-1})


def nummer_anzeige(ziffern):
    """41XXXXXXXXX als «+41 XX XXX XX XX»."""
    n = ziffern[2:]
    return f'+41 {n[:2]} {n[2:5]} {n[5:7]} {n[7:]}' if len(n) == 9 else '+' + ziffern


def platzhalter_von(knoten):
    """Nächstes Element mit data-platzhalter (das Element selbst eingeschlossen) oder None."""
    k = knoten
    while k is not None:
        if 'data-platzhalter' in k.attrs:
            return k
        k = k.eltern
    return None


def kontakt_platzhalter_von(knoten):
    """Nächstes Element mit data-platzhalter="telefon" oder "whatsapp" oder None."""
    k = knoten
    while k is not None:
        if (k.attrs.get('data-platzhalter') or '').strip() in KONTAKT_ARTEN:
            return k
        k = k.eltern
    return None


def verborgen_durch(knoten):
    """Nächstes Element mit hidden (das Element selbst eingeschlossen) oder None."""
    k = knoten
    while k is not None:
        if 'hidden' in k.attrs:
            return k
        k = k.eltern
    return None


def hat_vorfahr(knoten, bedingung):
    k = knoten
    while k is not None:
        if bedingung(k):
            return True
        k = k.eltern
    return False


def in_vorlage(knoten):
    """True, wenn das Element in einem <template> steht. Dessen Inhalt zeigt der Browser nie
    an; erst ein Skript setzt ihn ein (hier nur in der Entwurfsansicht)."""
    return hat_vorfahr(knoten, lambda k: k.tag == 'template')


def in_muster_vorlage(knoten):
    """True, wenn das Element im <template data-platzhalter-vorlage> steht. Nur dieses setzt
    main.js ein, und nur in der Entwurfsansicht; ein anderes <template> erscheint nie."""
    return hat_vorfahr(knoten, lambda k: k.tag == 'template' and 'data-platzhalter-vorlage' in k.attrs)


def jsonld_objekte(daten):
    """Alle JSON-Objekte (dict) in Dokumentreihenfolge."""
    stapel = [daten]
    while stapel:
        d = stapel.pop()
        if isinstance(d, dict):
            yield d
            stapel.extend(reversed(list(d.values())))
        elif isinstance(d, list):
            stapel.extend(reversed(d))


def jsonld_texte(daten):
    """(Schlüssel, Text) für alle Zeichenketten in JSON-LD."""
    stapel = [(None, daten)]
    while stapel:
        schluessel, d = stapel.pop()
        if isinstance(d, str):
            yield schluessel, d
        elif isinstance(d, dict):
            stapel.extend(reversed(list(d.items())))
        elif isinstance(d, list):
            stapel.extend((schluessel, w) for w in reversed(d))


def jsonld_typen(objekt):
    typ = objekt.get('@type')
    typen = typ if isinstance(typ, list) else [typ]
    erg = []
    for t in typen:
        if isinstance(t, str):
            erg.append(re.split(r'[/:#]', t)[-1])
    return erg


def ist_lokales_geschaeft(typ):
    return typ in LOKALE_GESCHAEFTSTYPEN or typ.endswith('Business') or typ.endswith('Contractor')


def json_zeile(inhalt, start, schluessel, standard):
    """Zeile, in der ein Schlüssel im JSON-LD-Skript zum ersten Mal steht."""
    i = inhalt.find(f'"{schluessel}"')
    return start + inhalt.count('\n', 0, i) if i >= 0 else standard


class Kontext:
    """Gemeinsamer Zustand aller Prüfungen."""

    def __init__(self, ordner, bericht):
        self.ordner = ordner
        self.b = bericht
        self.seiten = []
        self.nummern = set()        # Ziffern aller gültigen tel:- und wa.me-Links
        self.externe_links = {}     # Adresse -> [(Datei, Zeile)]
        self.testnummern = {}       # (Datei, Ziffern) -> [Zeilen]
        self._namen = {}
        self._ids = {}
        self._texte = {}
        self._utf8_gemeldet = set()
        self._stile_skripte = None   # siehe stile_und_skripte()

    def text_von(self, pfad):
        """Text einer Datei ohne BOM. Ungültiges UTF-8 wird einmal je Datei gemeldet."""
        if pfad not in self._texte:
            text, zeile = dekodiere(pfad.read_bytes())
            if zeile:
                self.utf8_melden(pfad.relative_to(self.ordner).as_posix(), zeile)
            self._texte[pfad] = text.lstrip('\ufeff')
        return self._texte[pfad]

    def utf8_melden(self, rel, zeile):
        """FEHLER bei Dateien für den Server, WARNUNG bei Unterlagen und Werkzeugen."""
        if rel in self._utf8_gemeldet:
            return
        self._utf8_gemeldet.add(rel)
        text = 'Die Datei ist kein gültiges UTF-8 (Umlaute würden falsch angezeigt).'
        if wird_hochgeladen(rel) and rel != '.htaccess':   # Apache stören nur Bytes vor Zeile 1
            self.b.fehler('Texte', rel, zeile, text)
        else:
            self.b.warnung('Texte', rel, zeile, text)

    def seite(self, name):
        for s in self.seiten:
            if s.name == name:
                return s
        return None

    def namen_in(self, ordner):
        if ordner not in self._namen:
            try:
                self._namen[ordner] = set(os.listdir(ordner))
            except OSError:
                self._namen[ordner] = set()
        return self._namen[ordner]

    def finde(self, rel):
        """Sucht einen Pfad mit exakter Gross-/Kleinschreibung (der Server läuft unter
        Linux). Rückgabe (Pfad, None), sonst (None, richtige Schreibweise oder None)."""
        teile = [t for t in rel.split('/') if t]
        aktuell = self.ordner
        for i, teil in enumerate(teile):
            namen = self.namen_in(aktuell)
            if teil in namen:
                aktuell = aktuell / teil
                continue
            klein = {n.lower(): n for n in namen}
            if teil.lower() in klein:
                return None, '/'.join(teile[:i] + [klein[teil.lower()]] + teile[i + 1:])
            return None, None
        return aktuell, None

    def ids_von(self, rel):
        """Sprungziele (ids, bei HTML auch <a name>) einer HTML- oder SVG-Datei (None, wenn
        sie sich nicht lesen lässt)."""
        if rel in self._ids:
            return self._ids[rel]
        seite = self.seite(rel)
        ids = None
        if seite is not None:
            ids = set(seite.sprungziele)
        else:
            pfad = self.ordner / rel
            if pfad.is_file():
                text = self.text_von(pfad)
                if rel.lower().endswith(('.html', '.htm')):
                    parser = DomParser()
                    try:
                        parser.feed(text)
                        parser.close()
                    except Exception:
                        pass
                    ids = {k.attrs['id'] for k in parser.elemente if k.attrs.get('id')}
                    ids |= {k.attrs['name'] for k in parser.elemente
                            if k.tag == 'a' and k.attrs.get('name')}
                elif rel.lower().endswith('.svg'):
                    ids = set(re.findall(r'''\bid\s*=\s*["']([^"']+)["']''', text))
        self._ids[rel] = ids
        return ids


def lade_seiten(ctx):
    b = ctx.b
    for pfad in sorted(ctx.ordner.glob('*.html')):
        if not pfad.is_file():
            continue
        seite = Seite(ctx.ordner, pfad)
        if seite.utf8_fehler_zeile:
            ctx.utf8_melden(seite.name, seite.utf8_fehler_zeile)
        if seite.lesefehler:
            b.fehler('Intern', seite.name, seite.lesefehler[0],
                     f'HTML liess sich nicht vollständig lesen: {seite.lesefehler[1]}')
        if seite.offener_kommentar:
            b.fehler('Verweise', seite.name, seite.offener_kommentar,
                     'Kommentar «<!--» ohne «-->»: Der Browser blendet alles danach aus, also '
                     'den ganzen Rest der Seite.')
        ctx.seiten.append(seite)
    if not ctx.seiten:
        b.fehler('Kopf', None, None, f'Keine HTML-Seiten in {ctx.ordner} gefunden.')
    elif ctx.seite('index.html') is None:
        b.fehler('Kopf', None, None, 'index.html fehlt.')
    for seite in ctx.seiten:
        for k in seite.elemente:
            href = k.attrs.get('href')
            if href:
                ziffern = e164_ziffern(href)
                if ziffern:
                    ctx.nummern.add(ziffern)


def zaehle_platzhalter(ctx, art):
    return sum(1 for s in ctx.seiten for k in s.elemente
               if (k.attrs.get('data-platzhalter') or '').strip() == art)


def lokale_datei(ctx, basis, wert):
    """Datei im Website-Ordner, die ein Verweis lädt (relativ zu basis, mit «/» am Anfang
    oder als https://concretoswiss.ch/…), sonst None. Meldet nichts: Fehlende Dateien,
    fremde Server und Verweise nach ausserhalb meldet die Prüfung «Verweise»."""
    wert = (wert or '').strip()
    if not wert or '\\' in wert:
        return None
    try:
        teile = urlsplit(wert)
        host = (teile.hostname or '').lower()
    except ValueError:
        return None
    schema = teile.scheme.lower()
    if schema in ('http', 'https') or (not schema and wert.startswith('//')):
        if host not in EIGENE_HOSTS:
            return None
    elif schema:
        return None
    pfad = unquote(teile.path)
    if not pfad:
        return None
    roh = pfad.lstrip('/') if pfad.startswith('/') else posixpath.join(basis, pfad)
    ziel = posixpath.normpath(roh) if roh else '.'
    if ziel in ('.', '..') or ziel.startswith('../'):
        return None
    gefunden = ctx.finde(ziel)[0]
    return gefunden if gefunden is not None and gefunden.is_file() else None


def stile_und_skripte(ctx):
    """(Stylesheets, Skripte) als sortierte Listen: alle *.css unter assets/css und alle *.js
    unter assets/js, auch in Unterordnern, dazu jede lokale Datei, die eine Seite mit
    <link rel="stylesheet"> oder <script src> lädt, auch ausserhalb dieser Ordner, und jedes
    Stylesheet, das ein <style> der Seiten oder ein anderes Stylesheet mit @import lädt."""
    if ctx._stile_skripte is not None:
        return ctx._stile_skripte
    o = ctx.ordner
    stile = {p for p in (o / 'assets' / 'css').rglob('*.css') if p.is_file()}
    skripte = {p for p in (o / 'assets' / 'js').rglob('*.js') if p.is_file()}
    quellen = []   # (Basis, CSS-Text), in denen ein @import stehen kann
    for seite in ctx.seiten:
        for k in seite.elemente:
            if k.tag == 'link' and 'stylesheet' in (k.attrs.get('rel') or '').lower().split():
                pfad = lokale_datei(ctx, '', k.attrs.get('href'))
                if pfad is not None:
                    stile.add(pfad)
            elif k.tag == 'script' and k.attrs.get('src'):
                pfad = lokale_datei(ctx, '', k.attrs['src'])
                if pfad is not None:
                    skripte.add(pfad)
            elif k.tag == 'style':
                quellen.append(('', k.inhalt_roh()[0]))
    # @import "x.css" und @import url(x.css): auch verschachtelt, bis nichts Neues dazukommt
    offen = sorted(stile)
    while quellen or offen:
        if quellen:
            basis, text = quellen.pop()
        else:
            pfad = offen.pop()
            basis = posixpath.dirname(pfad.relative_to(o).as_posix())
            text = ctx.text_von(pfad)
        for wert, _ in css_verweise(ohne_css_kommentare(text)):
            try:
                ist_css = urlsplit(wert).path.lower().endswith('.css')
            except ValueError:
                continue
            datei = lokale_datei(ctx, basis, wert) if ist_css else None
            if datei is not None and datei not in stile:
                stile.add(datei)
                offen.append(datei)
    ctx._stile_skripte = (sorted(stile), sorted(skripte))
    return ctx._stile_skripte


# ---------------------------------------------------------------------------
# 1  Grösse
# ---------------------------------------------------------------------------

def pruefe_groessen(ctx):
    b = ctx.b
    for seite in ctx.seiten:
        n = len(seite.roh)
        if n > GRENZE_HTML:
            b.fehler('Grösse', seite.name, None,
                     f'{groesse(n)} gross (Grenze {groesse(GRENZE_HTML)}). Das sieht nach der '
                     'Einzeldatei-Demo aus; auf den Server gehören die einzelnen Seiten mit dem '
                     'Ordner assets/.')
    for rel, grenze in (('assets/css/styles.css', GRENZE_CSS), ('assets/js/main.js', GRENZE_JS)):
        pfad = ctx.ordner / rel
        if pfad.is_file() and pfad.stat().st_size > grenze:
            b.warnung('Grösse', rel, None,
                      f'{groesse(pfad.stat().st_size)} gross (Budget {groesse(grenze)}).')
    bilder = ctx.ordner / 'assets' / 'img'
    if bilder.is_dir():
        for pfad in sorted(bilder.rglob('*')):
            if pfad.is_file() and pfad.stat().st_size > GRENZE_BILD:
                b.warnung('Grösse', pfad.relative_to(ctx.ordner).as_posix(), None,
                          f'Bild ist {groesse(pfad.stat().st_size)} gross (Budget '
                          f'{groesse(GRENZE_BILD)}). Bitte verkleinern oder stärker komprimieren.')


# ---------------------------------------------------------------------------
# 2  Verweise
# ---------------------------------------------------------------------------

def verweise_der_seite(seite):
    """Alle Verweise einer Seite als (Art, Attribut, Wert, Zeile, Knoten).

    Art: 'link' (a, area, link ohne Ladewirkung), 'ressource' (lädt der Browser),
    'formular', 'use' (SVG-Symbol) oder 'meta' (og:image und Ähnliches)."""
    for k in seite.elemente:
        a = k.attrs
        tag = k.tag
        if tag in ('a', 'area'):
            if a.get('href') is not None:
                yield 'link', 'href', a['href'], k.zeile_von('href'), k
        elif tag == 'link':
            rel = set((a.get('rel') or '').lower().split())
            if 'canonical' not in rel and a.get('href') is not None:   # canonical: siehe Kopf
                art = 'ressource' if rel & RESSOURCEN_REL else 'link'
                yield art, 'href', a['href'], k.zeile_von('href'), k
            if a.get('imagesrcset'):
                for url in srcset_urls(a['imagesrcset']):
                    yield 'ressource', 'imagesrcset', url, k.zeile_von('imagesrcset'), k
        elif tag in ('use', 'image', 'feimage'):
            art = 'use' if tag == 'use' else 'ressource'
            for attr in ('href', 'xlink:href'):
                if a.get(attr) is not None:
                    yield art, attr, a[attr], k.zeile_von(attr), k
        elif tag == 'form':
            if a.get('action') is not None:
                yield 'formular', 'action', a['action'], k.zeile_von('action'), k
        elif tag == 'meta':
            eigenschaft = (a.get('property') or a.get('name') or '').strip().lower()
            if eigenschaft in META_BILDER and a.get('content') is not None:
                yield 'meta', 'content', a['content'], k.zeile_von('content'), k
        elif tag == 'style':
            inhalt, start = k.inhalt_roh()
            text = ohne_css_kommentare(inhalt)
            for url, pos in css_verweise(text):
                yield 'ressource', 'style', url, start + text.count('\n', 0, pos), k
        else:
            for attr in ('src', 'poster'):
                if a.get(attr) is not None:
                    yield 'ressource', attr, a[attr], k.zeile_von(attr), k
            if tag == 'object' and a.get('data') is not None:
                yield 'ressource', 'data', a['data'], k.zeile_von('data'), k
            if a.get('srcset'):
                for url in srcset_urls(a['srcset']):
                    yield 'ressource', 'srcset', url, k.zeile_von('srcset'), k
        if a.get('formaction') is not None:
            yield 'formular', 'formaction', a['formaction'], k.zeile_von('formaction'), k
        stil = a.get('style')
        if stil and 'url(' in stil.lower():
            for url, _ in css_verweise(stil):
                yield 'ressource', 'style', url, k.zeile_von('style'), k


def melde_extern(ctx, datei, zeile, art, attr, wert, schema, knoten):
    b = ctx.b
    if art in ('link', 'meta'):
        ctx.externe_links.setdefault(wert, []).append((datei, zeile))
        if schema == 'http':
            b.warnung('Verweise', datei, zeile,
                      f'Unverschlüsselter Link «{wert}» – bitte https:// verwenden.')
    elif art == 'formular':
        b.warnung('Verweise', datei, zeile, f'Formular sendet an einen fremden Server: «{wert}».')
    else:
        wo = f'<{knoten.tag}> {attr}' if knoten is not None else 'CSS url()'
        b.fehler('Verweise', datei, zeile,
                 f'Externe Ressource «{kurz(wert)}» ({wo}) – die Website lädt keine fremden '
                 'Skripte, Schriften, Bilder oder CDNs.')


def pruefe_verweis(ctx, datei, basis, wert, zeile, art, attr, knoten):
    """Prüft einen Verweis. Rückgabe: 'fragment', 'dokument' (dokumentrelativ), 'wurzel'
    (beginnt mit /), 'eigen' (https://concretoswiss.ch/…), 'extern', 'schema' oder None."""
    b = ctx.b
    wert = wert.strip()
    if not wert:
        if art != 'formular':
            b.warnung('Verweise', datei, zeile, f'Leerer Verweis ({attr}="").')
        return None
    if '\\' in wert:
        b.fehler('Verweise', datei, zeile,
                 f'Verweis «{kurz(wert)}» enthält einen Backslash – im Web trennt nur «/».')
        return None
    try:
        teile = urlsplit(wert)
        host = (teile.hostname or '').lower()
    except ValueError:
        b.fehler('Verweise', datei, zeile, f'Verweis «{kurz(wert)}» ist keine gültige Adresse.')
        return None
    schema = teile.scheme.lower()
    if schema in IGNORIERTE_SCHEMATA:
        return 'schema'
    if schema == 'file':
        b.fehler('Verweise', datei, zeile,
                 f'Verweis «{kurz(wert)}» zeigt auf eine Datei dieses Computers (file:); '
                 'auf dem Server gibt es sie nicht.')
        return None
    eigen = False
    if schema in ('http', 'https') or (not schema and wert.startswith('//')):
        if host not in EIGENE_HOSTS:
            melde_extern(ctx, datei, zeile, art, attr, wert, schema, knoten)
            return 'extern'
        eigen = True
        if schema == 'http':
            b.warnung('Verweise', datei, zeile,
                      f'Eigene Adresse mit http:// («{wert}») – bitte https:// verwenden.')
        pfad = teile.path or '/'
    elif schema:
        b.warnung('Verweise', datei, zeile, f'Unbekanntes Schema «{schema}:» in «{kurz(wert)}».')
        return None
    else:
        pfad = teile.path
    pfad = unquote(pfad)
    hat_fragment = '#' in wert
    fragment = unquote(teile.fragment)

    if pfad == '':
        ergebnis = 'fragment' if hat_fragment else 'dokument'
        ziel = datei
    else:
        if pfad.startswith('/'):
            roh_ziel = pfad.lstrip('/')
            ergebnis = 'eigen' if eigen else 'wurzel'
        else:
            roh_ziel = posixpath.join(basis, pfad) if basis else pfad
            ergebnis = 'dokument'
        ziel = posixpath.normpath(roh_ziel) if roh_ziel else '.'
        if ziel == '.':
            ziel = ''
        if ziel == '..' or ziel.startswith('../'):
            b.fehler('Verweise', datei, zeile,
                     f'Verweis «{kurz(wert)}» zeigt ausserhalb des Website-Ordners.')
            return ergebnis
        gefunden, richtig = ctx.finde(ziel)
        if gefunden is None:
            if richtig:
                b.fehler('Verweise', datei, zeile,
                         f'Verweis «{kurz(wert)}»: Gross-/Kleinschreibung stimmt nicht, vorhanden '
                         f'ist «{richtig}». Auf dem Server (Linux) wäre der Verweis tot.')
            else:
                b.fehler('Verweise', datei, zeile, f'Verweis «{kurz(wert)}»: {ziel or "/"} fehlt.')
            return ergebnis
        if gefunden.is_dir():
            index = (ziel + '/' if ziel else '') + 'index.html'
            if ctx.finde(index)[0] is None:
                b.fehler('Verweise', datei, zeile,
                         f'Verweis «{kurz(wert)}» zeigt auf den Ordner {ziel or "/"} ohne index.html.')
                return ergebnis
            ziel = index
        elif pfad.endswith('/'):
            b.fehler('Verweise', datei, zeile,
                     f'Verweis «{kurz(wert)}»: {ziel} ist eine Datei, kein Ordner.')
            return ergebnis

    # «#top» (in beliebiger Schreibweise) springt im Browser immer an den Seitenanfang
    if hat_fragment and fragment and fragment.lower() != 'top' and not fragment.startswith(':~:'):
        klein = ziel.lower()
        if klein.endswith(('.html', '.htm')) or (art == 'use' and klein.endswith('.svg')):
            ids = ctx.ids_von(ziel)
            if ids is not None and fragment not in ids:
                if art == 'use':
                    wo = 'auf dieser Seite' if ziel == datei else f'in {ziel}'
                    b.fehler('Verweise', datei, zeile,
                             f'<use {attr}="{wert}">: Das Symbol «{fragment}» fehlt {wo}.')
                elif ziel == datei:
                    b.fehler('Verweise', datei, zeile,
                             f'Sprungziel «#{fragment}» gibt es auf dieser Seite nicht.')
                else:
                    b.fehler('Verweise', datei, zeile,
                             f'Verweis «{kurz(wert)}»: Sprungziel «#{fragment}» gibt es in '
                             f'{ziel} nicht.')
    return ergebnis


def beispiele(liste, hoechstens=4):
    teile = [f'Zeile {z} «{kurz(w, 50)}»' for z, w in liste[:hoechstens]]
    rest = len(liste) - hoechstens
    return ', '.join(teile) + (f' und {rest} weitere' if rest > 0 else '')


def pruefe_verweise(ctx):
    b = ctx.b
    for seite in ctx.seiten:
        for wert, zeilen in sorted(seite.ids.items(), key=lambda t: t[1][0]):
            if len(zeilen) > 1:
                b.fehler('Verweise', seite.name, zeilen[1],
                         f'id «{wert}» kommt {len(zeilen)}-mal vor (Zeilen {zeilenliste(zeilen)}). '
                         'Jede id darf auf einer Seite nur einmal stehen.')
        for k in seite.elemente:
            for attr in ID_BEZUEGE:
                wert = k.attrs.get(attr)
                if not wert or (attr == 'for' and k.tag not in ('label', 'output')):
                    continue
                for ref in wert.split():
                    if ref not in seite.ids:
                        b.warnung('Verweise', seite.name, k.zeile_von(attr),
                                  f'<{k.tag} {attr}="{kurz(wert, 40)}">: Es gibt kein Element mit '
                                  f'id «{ref}» auf dieser Seite (Beschriftung oder Bezug für '
                                  'Screenreader fehlt).')
        dokumentrelativ, wurzelrelativ = [], []
        for art, attr, wert, zeile, knoten in verweise_der_seite(seite):
            if art == 'meta' and not re.match(r'https?://', wert.strip(), re.IGNORECASE):
                meta_name = knoten.attrs.get('property') or knoten.attrs.get('name')
                b.warnung('Verweise', seite.name, zeile,
                          f'{attr}="{kurz(wert)}" in <meta {meta_name}> braucht eine absolute '
                          'https-Adresse, sonst finden geteilte Links das Vorschaubild nicht.')
            ergebnis = pruefe_verweis(ctx, seite.name, '', wert, zeile, art, attr, knoten)
            if ergebnis == 'dokument' and wert.strip():
                dokumentrelativ.append((zeile, wert.strip()))
            elif ergebnis == 'wurzel':
                wurzelrelativ.append((zeile, wert.strip()))
        if seite.name == '404.html':
            if dokumentrelativ:
                n = len(dokumentrelativ)
                b.warnung('Verweise', seite.name, dokumentrelativ[0][0],
                          f'{n} dokumentrelative{"r Pfad" if n == 1 else " Pfade"}: '
                          f'{beispiele(dokumentrelativ)}. Der Server zeigt die Fehlerseite auch '
                          'unter tiefen Adressen wie /a/b; dort fehlen dann CSS, Bilder und Links. '
                          'Bitte Pfade mit «/» beginnen lassen (etwa /assets/css/styles.css).')
        elif wurzelrelativ:
            n = len(wurzelrelativ)
            b.warnung('Verweise', seite.name, wurzelrelativ[0][0],
                      f'{n} wurzelrelative{"r Pfad" if n == 1 else " Pfade"} (beginnt mit «/»): '
                      f'{beispiele(wurzelrelativ)}. Das funktioniert nicht, wenn die Seite direkt '
                      'von der Festplatte (file://) geöffnet wird.')
    # Stylesheets (auch in Unterordnern und jedes, das eine Seite lädt): url() und @import
    stile, skript_dateien = stile_und_skripte(ctx)
    for css in stile:
        rel = css.relative_to(ctx.ordner).as_posix()
        text = ohne_css_kommentare(ctx.text_von(css))
        for wert, pos in css_verweise(text):
            pruefe_verweis(ctx, rel, posixpath.dirname(rel), wert, text.count('\n', 0, pos) + 1,
                           'css', 'url()', None)

    # Adressen im JSON-LD (logo, image, url …) wie Links prüfen; @id ist nur ein Name
    for seite in ctx.seiten:
        for k in seite.elemente:
            if k.tag != 'script' or (k.attrs.get('type') or '').strip().lower() != 'application/ld+json':
                continue
            inhalt, start = k.inhalt_roh()
            try:
                daten = json.loads(inhalt)
            except ValueError:
                continue   # meldet die Prüfung JSON-LD
            for schluessel, wert in jsonld_texte(daten):
                if (schluessel or '@').startswith('@') or not re.match(r'https?://', wert.strip(), re.I):
                    continue
                i = inhalt.find(wert)
                zeile = start + inhalt.count('\n', 0, i) if i >= 0 else k.zeile
                pruefe_verweis(ctx, seite.name, '', wert, zeile, 'meta', f'JSON-LD {schluessel}', k)

    # Skripte (auch in Unterordnern, jedes, das eine Seite lädt, und Inline-Skripte): keine
    # Adressen fremder Server (Tracking, CDN, Schriften)
    skripte = []
    for js in skript_dateien:
        skripte.append((js.relative_to(ctx.ordner).as_posix(), ctx.text_von(js), 1))
    for seite in ctx.seiten:
        for k in seite.elemente:
            if k.tag == 'script' and not k.attrs.get('src') and (
                    k.attrs.get('type') or '').strip().lower() != 'application/ld+json':
                inhalt, start = k.inhalt_roh()
                skripte.append((seite.name, inhalt, start))
    for rel, text, start in skripte:
        for m in _SKRIPT_ADRESSE.finditer(text):
            host = m.group(3).lower()
            if host in EIGENE_HOSTS or host in WHATSAPP_HOSTS or host in ERLAUBTE_SKRIPT_HOSTS:
                continue
            b.warnung('Verweise', rel, start + text.count('\n', 0, m.start()),
                      f'Skript enthält die fremde Adresse «{kurz(m.group(2), 70)}». Die Website lädt '
                      'nichts von fremden Servern (keine externen Skripte, Schriften, CDNs oder '
                      'Tracking).')

    for url in sorted(ctx.externe_links):
        orte = ctx.externe_links[url]
        datei, zeile = orte[0]
        zusatz = f' ({len(orte)}-mal verlinkt)' if len(orte) > 1 else ''
        b.hinweis('Verweise', datei, zeile,
                  f'Externer Link, ohne Netzzugriff nicht geprüft: {url}{zusatz}')


# ---------------------------------------------------------------------------
# 3  Kontakt
# ---------------------------------------------------------------------------

def pruefe_kontakt(ctx):
    b = ctx.b
    for seite in ctx.seiten:
        for k in seite.elemente:
            for attr in ('href', 'action', 'formaction'):
                wert = k.attrs.get(attr)
                if wert is None:
                    continue
                w = wert.strip()
                klein = w.lower()
                zeile = k.zeile_von(attr)
                if klein.startswith('mailto:'):
                    adressen = mailto_adressen(w)
                    if not adressen:
                        b.fehler('Kontakt', seite.name, zeile,
                                 f'mailto-Link ohne Adresse – vorgesehen ist mailto:{E_MAIL}.')
                    for adresse in adressen:
                        if adresse != E_MAIL:
                            b.fehler('Kontakt', seite.name, zeile,
                                     f'mailto-Adresse «{adresse}» – erlaubt ist nur {E_MAIL}.')
                    continue
                if klein.startswith('tel:'):
                    sorte = 'tel:-Link'
                    if not TEL_MUSTER.match(w):
                        b.fehler('Kontakt', seite.name, zeile,
                                 f'tel:-Link «{w}» hat nicht die Form tel:+41XXXXXXXXX '
                                 '(E.164 ohne Leerzeichen, keine 0 nach +41).')
                elif ist_whatsapp(w):
                    sorte = 'WhatsApp-Link'
                    if not WA_MUSTER.match(w):
                        b.fehler('Kontakt', seite.name, zeile,
                                 f'WhatsApp-Link «{w}» hat nicht die Form https://wa.me/41XXXXXXXXX '
                                 '(nur Ziffern, ohne +, keine 0 nach 41).')
                else:
                    continue
                ziffern = e164_ziffern(w)
                if ziffern and ist_testnummer(ziffern):
                    ctx.testnummern.setdefault((seite.name, ziffern), []).append(zeile)
                # Nur ein Telefon- oder WhatsApp-Platzhalter muss beim Eintragen weg; in einem
                # anderen Platzhalter (etwa Einsatzgebiet) darf ein Nummernlink verborgen stehen.
                ph = kontakt_platzhalter_von(k)
                if ph is not None:
                    b.fehler('Kontakt', seite.name, zeile,
                             f'{sorte} «{w}» steht in einem Platzhalter (data-platzhalter='
                             f'"{ph.attrs.get("data-platzhalter") or ""}", Zeile '
                             f'{ph.zeile_von("data-platzhalter")}). Ist die Nummer eingetragen, '
                             'müssen hidden und data-platzhalter weg.')

        idx = seite.textindex()
        for m in E_MAIL_MUSTER.finditer(idx.s):
            adresse = m.group(0)
            if adresse != E_MAIL and not ist_dateiname(adresse):
                b.fehler('Kontakt', seite.name, idx.zeile(m.start()),
                         f'Andere E-Mail-Adresse im sichtbaren Text: «{adresse}» – erlaubt ist '
                         f'nur {E_MAIL}.')
        for k in seite.elemente:
            for attr, wert in k.attrs.items():
                if not wert or (attr not in E_MAIL_ATTRIBUTE and not attr.startswith('data-')):
                    continue
                for m in E_MAIL_MUSTER.finditer(wert):
                    adresse = m.group(0)
                    if adresse != E_MAIL and not ist_dateiname(adresse):
                        b.fehler('Kontakt', seite.name, k.zeile_von(attr),
                                 f'Andere E-Mail-Adresse im Attribut {attr}: «{adresse}» – '
                                 f'erlaubt ist nur {E_MAIL}.')
        # Nummern im sichtbaren Text und in sichtbaren Attributen (placeholder, aria-label …)
        fundstellen = [(m, idx.zeile(m.start()), 'im sichtbaren Text')
                       for m in NUMMER_KANDIDAT.finditer(idx.s)]
        for k in seite.elemente:
            for attr in TEXT_ATTRIBUTE:
                wert = k.attrs.get(attr)
                if wert:
                    fundstellen += [(m, k.zeile_von(attr), f'im Attribut {attr} von <{k.tag}>')
                                    for m in NUMMER_KANDIDAT.finditer(wert)]
        for m, zeile, wo in fundstellen:
            nummer = schweizer_nummer(m.group(0))
            if not nummer:
                continue
            if ist_testnummer(nummer):
                ctx.testnummern.setdefault((seite.name, nummer), []).append(zeile)
            elif nummer not in ctx.nummern:
                b.warnung('Kontakt', seite.name, zeile,
                          f'Telefonnummer «{" ".join(m.group(0).split())}» {wo}, aber kein tel:- '
                          'oder wa.me-Link mit dieser Nummer. Nur vom Inhaber bestätigte Nummern '
                          'verwenden.')

    for (datei, ziffern), zeilen in ctx.testnummern.items():
        zeilen = sorted(set(z for z in zeilen if z))
        b.fehler('Kontakt', datei, zeilen[0] if zeilen else None,
                 f'Die Nummer {nummer_anzeige(ziffern)} sieht nach einer Test- oder Beispielnummer '
                 f'aus (Zeile{"n" if len(zeilen) != 1 else ""} {zeilenliste(zeilen)}). Auf die '
                 'Website gehört nur die vom Inhaber bestätigte Nummer.')

    # Code, der auf dem Server oder im Browser läuft (PHP und alle Skripte wie in «Verweise»):
    # keine weitere Absender- oder Empfängeradresse
    code = sorted(ctx.ordner.glob('*.php'))
    code += [p for p in stile_und_skripte(ctx)[1] if p not in code]
    for pfad in code:
        rel = pfad.relative_to(ctx.ordner).as_posix()
        text = ctx.text_von(pfad)
        for m in E_MAIL_MUSTER.finditer(text):
            adresse = m.group(0)
            if adresse == E_MAIL or ist_dateiname(adresse) or ist_reserviert(adresse):
                continue
            b.warnung('Kontakt', rel, text.count('\n', 0, m.start()) + 1,
                      f'E-Mail-Adresse «{adresse}» – vorgesehen ist nur {E_MAIL}.')


# WhatsApp über alle Seiten: genannt nur mit Link, verlinkt nur mit Datenschutzerklärung

def nennt_whatsapp(text, zeichenreferenzen=1):
    """True, wenn der Text WhatsApp nennt (WHATSAPP_TEXT im bereinigten Text, siehe Bereinigt).
    Text und Attribute hat der Parser schon einmal aufgelöst; hier wird noch einmal aufgelöst,
    wie beim zweiten Durchgang in tools/kontakt_eintragen.py. Rohtext (JSON-LD): zweimal."""
    return WHATSAPP_TEXT.search(Bereinigt(text, zeichenreferenzen).s) is not None


# JSON-Zeichenkette im Rohtext, um die Zeile eines Werts zu finden (auch mit \u-Escapes)
_JSON_ZEICHENKETTE = re.compile(r'"(?:[^"\\]|\\.)*"', re.DOTALL)


def json_stelle(inhalt, wert):
    """Stelle der JSON-Zeichenkette mit diesem Wert im Rohtext inhalt, sonst -1."""
    for m in _JSON_ZEICHENKETTE.finditer(inhalt):
        try:
            if json.loads(m.group()) == wert:
                return m.start()
        except ValueError:
            continue
    return -1


def ist_whatsapp_link(knoten):
    """True für <a> und <area>, die auf WhatsApp zeigen oder data-kontakt="whatsapp" tragen."""
    return knoten.tag in ('a', 'area') and (
        ist_whatsapp(knoten.attrs.get('href') or '')
        or (knoten.attrs.get('data-kontakt') or '').strip() == 'whatsapp')


def whatsapp_links(ctx):
    """(Links, gemeldet). Links: sichtbare <a> und <area> mit gültigem WhatsApp-Link (WA_LINK)
    als (Datei, Zeile). gemeldet: «Kontakt» meldet schon einen WhatsApp-Link als FEHLER, weil er
    nicht die Form https://wa.me/41… hat oder in einem Telefon- oder WhatsApp-Platzhalter steht."""
    links, gemeldet = [], False
    for seite in ctx.seiten:
        for k in seite.elemente:
            for attr in ('href', 'action', 'formaction'):   # wie pruefe_kontakt
                w = (k.attrs.get(attr) or '').strip()
                if not ist_whatsapp(w):
                    continue
                if not WA_MUSTER.match(w) or kontakt_platzhalter_von(k) is not None:
                    gemeldet = True
                if (attr == 'href' and k.tag in ('a', 'area') and WA_LINK.fullmatch(w)
                        and sichtbar_live(k)):
                    links.append((seite.name, k.zeile_von('href')))
    return links, gemeldet


def whatsapp_bezuege(seite):
    """Sichtbare WhatsApp-Bezüge einer Seite als (Zeile, Beschreibung), nach Zeilen geordnet, je
    Zeile einer: Elemente mit data-kontakt-inhalt="whatsapp", <a data-kontakt="whatsapp">, Text
    und sichtbare Attribute (alt, title, aria-label …), die WhatsApp nennen, und das JSON-LD.

    Sichtbar heisst wie in sichtbar_live(): nicht in einem Platzhalter, nicht in einem Element mit
    hidden, nicht in <template>; Kommentare, <script> und <style> zählen nicht. Was in einem schon
    genannten Element steht, zählt nicht noch einmal. Platzhaltertext wie «WhatsApp-Nummer folgt»
    meldet schon die Prüfung «Platzhalter» als FEHLER; er zählt hier nicht. Erkannt wird WhatsApp
    nach denselben Regeln wie in tools/kontakt_eintragen.py (siehe WHATSAPP_TEXT; bei
    fehlerhaftem HTML nur ungefähr); dieses meldet nach --ohne-whatsapp aber auch verborgene
    Stellen, mit dem Vermerk «(verborgen)»."""
    funde = []
    genannt = set()

    def in_genanntem(knoten):
        return hat_vorfahr(knoten, lambda v: v in genannt)

    for k in seite.elemente:
        if ((k.attrs.get('data-kontakt-inhalt') or '').strip() != 'whatsapp'
                and not (k.tag == 'a' and (k.attrs.get('data-kontakt') or '').strip() == 'whatsapp')):
            continue
        if in_genanntem(k) or not sichtbar_live(k):
            continue
        genannt.add(k)
        text = ' '.join(k.text().split())
        funde.append((k.zeile, f'<{k.tag}>' + (f' «{kurz(text, 50)}»' if text else '')))

    idx = seite.textindex()
    such = idx.suchtext()   # «Whats&shy;App» ist für den Leser ein Wort, «Whats</p><p>App» nicht
    bereinigt = idx.bereinigt()
    platzhaltertexte = [bereinigt.bereich(m) for m in PLATZHALTERTEXT.finditer(bereinigt.s)]
    for m in WHATSAPP_TEXT.finditer(such.s):
        a, e = such.bereich(m)
        el = idx.element(a)
        if el is None or not sichtbar_live(el) or in_genanntem(el):
            continue
        if any(s < e and a < t for s, t in platzhaltertexte):
            continue   # meldet melde_sichtbare_platzhalter
        if hat_vorfahr(el, lambda v: 'data-kontakt-nummer' in v.attrs
                       and 'folgt' in Bereinigt(v.text()).s.lower()):
            continue   # meldet pruefe_platzhalter
        # Auszug aus der Zeile der Fundstelle (ohne Text benachbarter Elemente)
        anfang = max(such.s.rfind('\n', 0, m.start()), such.s.rfind(GRENZE, 0, m.start())) + 1
        ende = min([x for x in (such.s.find('\n', m.end()), such.s.find(GRENZE, m.end()))
                    if x >= 0] or [len(such.s)])
        zeile_text = such.s[anfang:ende]
        funde.append((idx.zeile(a), '«' + ausschnitt(zeile_text, m.start() - anfang,
                                                     m.end() - anfang, 25) + '»'))

    for k in seite.elemente:
        if k.tag == 'input' and (k.attrs.get('type') or '').strip().lower() == 'hidden':
            continue
        for attr in TEXT_ATTRIBUTE:
            wert = k.attrs.get(attr)
            if wert and nennt_whatsapp(wert) and sichtbar_live(k) and not in_genanntem(k):
                funde.append((k.zeile_von(attr), f'{attr}="{kurz(wert, 40)}"'))

    # Das JSON-LD zeigen Suchmaschinen an. Der Parser löst darin keine Zeichenreferenzen auf;
    # gesucht wird trotzdem wie in tools/kontakt_eintragen.py, mit zweimal aufgelösten
    for k in seite.elemente:
        if (k.tag != 'script' or in_vorlage(k)
                or (k.attrs.get('type') or '').strip().lower() != 'application/ld+json'):
            continue
        inhalt, start = k.inhalt_roh()
        try:
            daten = json.loads(inhalt)
        except ValueError:
            continue   # meldet die Prüfung «JSON-LD»
        for _, wert in jsonld_texte(daten):
            if nennt_whatsapp(wert, zeichenreferenzen=2):
                i = json_stelle(inhalt, wert)
                funde.append((start + inhalt.count('\n', 0, i) if i >= 0 else k.zeile,
                              f'JSON-LD «{kurz(wert, 40)}»'))
                break

    erg, zeilen = [], set()
    for zeile, was in sorted(funde, key=lambda f: f[0] or 0):
        if zeile not in zeilen:
            zeilen.add(zeile)
            erg.append((zeile, was))
    return erg


def datenschutz_nennt_whatsapp(seite):
    """True, wenn die Seite WhatsApp sichtbar im Hauptinhalt nennt (in <main>, ohne <main> auf
    der ganzen Seite), ausserhalb von WhatsApp-Links. Die Links in Menü und Fusszeile
    («WhatsApp: 0XX …») sind Kontaktangaben, keine Erklärung. Ein sichtbarer offener Prüfvermerk
    zu WhatsApp zählt als Erwähnung; ihn meldet schon die Prüfung «Rechtstexte». Gesucht wird
    im Suchtext der Seite (TextIndex.suchtext) wie in whatsapp_bezuege()."""
    idx = seite.textindex()
    such = idx.suchtext()
    mit_main = any(k.tag == 'main' for k in seite.elemente)
    for m in WHATSAPP_TEXT.finditer(such.s):
        el = idx.element(such.orig(m.start()))
        if el is None or not sichtbar_live(el) or hat_vorfahr(el, ist_whatsapp_link):
            continue
        if mit_main and not hat_vorfahr(el, lambda v: v.tag == 'main'):
            continue
        return True
    return False


def stellenliste(liste, hoechstens=4):
    """«Datei:Zeile Beschreibung» der ersten Stellen, durch Kommas getrennt, der Rest gezählt."""
    teile = []
    for datei, zeile, was in liste[:hoechstens]:
        ort = f'{datei}:{zeile}' if zeile else datei
        teile.append(f'{ort} {was}' if was else ort)
    rest = len(liste) - hoechstens
    return ', '.join(teile) + (f' und {rest} weitere' if rest > 0 else '')


def pruefe_whatsapp(ctx):
    """WhatsApp stimmig auf allen Seiten (Livegang-Blocker: sonst WARNUNG, mit --livegang FEHLER):

    a) Nennt eine Seite WhatsApp sichtbar (siehe whatsapp_bezuege), braucht es auf mindestens
       einer Seite einen sichtbaren gültigen WhatsApp-Link. Meldet «Kontakt» schon einen
       WhatsApp-Link als FEHLER (falsche Form, im Platzhalter), entfällt die Meldung: Die Ursache
       ist dieselbe.
    b) Gibt es einen sichtbaren gültigen WhatsApp-Link, muss die Datenschutzerklärung WhatsApp
       sichtbar nennen (siehe datenschutz_nennt_whatsapp)."""
    b = ctx.b
    links, gemeldet = whatsapp_links(ctx)
    if not links:
        if gemeldet:
            return
        funde = [(s.name, z, w) for s in ctx.seiten for z, w in whatsapp_bezuege(s)]
        if funde:
            b.blocker('Kontakt', funde[0][0], funde[0][1],
                      'WhatsApp wird genannt, aber keine Seite hat einen sichtbaren WhatsApp-Link '
                      '(https://wa.me/ und die Nummer in Ziffern). '
                      f'Fundstelle{"n" if len(funde) > 1 else ""}: {stellenliste(funde)}. '
                      'Die Nummer mit tools/kontakt_eintragen.py eintragen oder diese Stellen '
                      'entfernen.')
        return
    seite = ctx.seite('datenschutz.html')
    if seite is not None and datenschutz_nennt_whatsapp(seite):
        return
    wo = stellenliste([(d, z, '') for d, z in links], 3)
    if seite is None:
        b.blocker('Rechtstexte', None, None,
                  'Datenschutzerklärung erwähnt WhatsApp nicht: datenschutz.html fehlt, die Website '
                  f'verlinkt aber auf WhatsApp ({wo}).')
    else:
        b.blocker('Rechtstexte', seite.name, None,
                  'Datenschutzerklärung erwähnt WhatsApp nicht, obwohl die Website auf WhatsApp '
                  f'verlinkt ({wo}). Einen Absatz zu WhatsApp ergänzen und prüfen lassen oder die '
                  'WhatsApp-Links entfernen (tools/kontakt_eintragen.py --ohne-whatsapp).')


# ---------------------------------------------------------------------------
# 4  Kopf
# ---------------------------------------------------------------------------

def pruefe_kopf(ctx):
    b = ctx.b
    titel_seiten, beschreibung_seiten = {}, {}
    for seite in ctx.seiten:
        name = seite.name
        html = next((k for k in seite.elemente if k.tag == 'html'), None)
        if html is None:
            b.fehler('Kopf', name, None, 'Kein <html>-Element.')
        else:
            lang = html.attrs.get('lang')
            if lang is None:
                b.fehler('Kopf', name, html.zeile, '<html> ohne lang – erwartet wird lang="de-CH".')
            elif lang.strip().lower() != 'de-ch':
                b.fehler('Kopf', name, html.zeile_von('lang'),
                         f'<html lang="{lang}"> – erwartet wird lang="de-CH".')
        titel = [k for k in seite.elemente
                 if k.tag == 'title' and not any(v.tag == 'svg' for v in k.vorfahren())]
        titeltext = ''
        if not titel:
            b.fehler('Kopf', name, None, 'Kein <title>.')
        elif len(titel) > 1:
            b.fehler('Kopf', name, titel[1].zeile,
                     f'{len(titel)} <title>-Elemente (Zeilen {zeilenliste(t.zeile for t in titel)}) '
                     '– erlaubt ist genau eines.')
        else:
            titeltext = ' '.join(titel[0].text().split())
            if not titeltext:
                b.fehler('Kopf', name, titel[0].zeile, 'Leerer <title>.')

        if name == '404.html' and not seite.noindex():
            b.fehler('Kopf', name, None,
                     '404.html braucht <meta name="robots" content="noindex">, sonst kann die '
                     'Fehlerseite in den Suchindex geraten.')
        if name in HAUPTSEITEN and seite.noindex():
            if name == 'index.html':
                b.fehler('Kopf', name, seite.noindex_zeile,
                         'Die Startseite hat <meta name="robots" content="noindex"> und würde aus '
                         'den Suchmaschinen verschwinden.')
            else:
                b.warnung('Kopf', name, seite.noindex_zeile,
                          f'{name} hat <meta name="robots" content="noindex"> und erscheint nicht '
                          'in Suchmaschinen. Nur so lassen, wenn das gewollt ist.')
        if not indexierbar(seite):
            continue   # braucht weder canonical noch description

        if titeltext:
            titel_seiten.setdefault(titeltext, []).append(name)
        beschreibungen = [k for k in seite.elemente if k.tag == 'meta'
                          and (k.attrs.get('name') or '').strip().lower() == 'description']
        if not beschreibungen:
            b.fehler('Kopf', name, None, '<meta name="description"> fehlt.')
        else:
            if len(beschreibungen) > 1:
                b.fehler('Kopf', name, beschreibungen[1].zeile,
                         f'{len(beschreibungen)} meta descriptions – erlaubt ist genau eine.')
            text = ' '.join((beschreibungen[0].attrs.get('content') or '').split())
            if not 50 <= len(text) <= 160:
                b.warnung('Kopf', name, beschreibungen[0].zeile_von('content'),
                          f'meta description hat {len(text)} Zeichen (empfohlen 50 bis 160).')
            if text:
                beschreibung_seiten.setdefault(text, []).append(name)

        soll = soll_canonical(name)
        kanonisch = [k for k in seite.elemente if k.tag == 'link'
                     and 'canonical' in (k.attrs.get('rel') or '').lower().split()]
        if not kanonisch:
            b.fehler('Kopf', name, None, f'<link rel="canonical"> fehlt – erwartet {soll}.')
        elif len(kanonisch) > 1:
            b.fehler('Kopf', name, kanonisch[1].zeile,
                     f'{len(kanonisch)} canonical-Angaben – erlaubt ist genau eine.')
        else:
            ist = (kanonisch[0].attrs.get('href') or '').strip()
            if ist != soll:
                b.fehler('Kopf', name, kanonisch[0].zeile_von('href'),
                         f'canonical ist «{ist}», erwartet wird {soll}.')
        og = [k for k in seite.elemente if k.tag == 'meta'
              and (k.attrs.get('property') or '').strip().lower() == 'og:url']
        if not og:
            b.warnung('Kopf', name, None, f'<meta property="og:url"> fehlt – erwartet {soll}.')
        else:
            wert = (og[0].attrs.get('content') or '').strip()
            if wert != soll:
                b.fehler('Kopf', name, og[0].zeile_von('content'),
                         f'og:url ist «{wert}» und stimmt nicht mit der kanonischen Adresse {soll} '
                         'überein.')
    for text, namen in titel_seiten.items():
        if len(namen) > 1:
            b.warnung('Kopf', namen[1], None, f'Gleicher <title> wie {namen[0]}: «{text}».')
    for text, namen in beschreibung_seiten.items():
        if len(namen) > 1:
            b.warnung('Kopf', namen[1], None,
                      f'Gleiche meta description wie {namen[0]}: «{kurz(text, 60)}».')


# ---------------------------------------------------------------------------
# 5  robots.txt und sitemap.xml
# ---------------------------------------------------------------------------

LASTMOD = re.compile(r'^(\d{4})-(\d{2})-(\d{2})'
                     r'(?:T(\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?(Z|[+-]\d{2}:\d{2}))?$')


def lastmod_problem(wert, heute=None, jetzt=None):
    """None, wenn lastmod in Ordnung ist, sonst 'ungültig' oder 'Zukunft'."""
    m = LASTMOD.match(wert)
    if not m:
        return 'ungültig'
    try:
        datum = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return 'ungültig'
    if m.group(4):
        stunde, minute, sekunde = int(m.group(4)), int(m.group(5)), int(m.group(6) or 0)
        if stunde > 23 or minute > 59 or sekunde > 59:
            return 'ungültig'
        zone = m.group(7)
        if zone == 'Z':
            versatz = 0
        else:
            versatz = (int(zone[1:3]) * 60 + int(zone[4:6])) * (-1 if zone[0] == '-' else 1)
            if int(zone[1:3]) > 14 or int(zone[4:6]) > 59:
                return 'ungültig'
        zeitpunkt = dt.datetime(datum.year, datum.month, datum.day, stunde, minute, sekunde,
                                tzinfo=dt.timezone(dt.timedelta(minutes=versatz)))
        if zeitpunkt > (jetzt or dt.datetime.now(dt.timezone.utc)):
            return 'Zukunft'
    elif datum > (heute or dt.date.today()):
        return 'Zukunft'
    return None


def lokal(tag):
    return tag.rsplit('}', 1)[-1]


def pruefe_robots_sitemap(ctx):
    b = ctx.b
    robots = ctx.ordner / 'robots.txt'
    if not robots.is_file():
        b.fehler('Sitemap', 'robots.txt', None, 'robots.txt fehlt.')
    else:
        gruppen = []          # [(Agenten, Regeln)]
        aktuelle = None
        in_regeln = False
        sitemaps = []
        for nr, zeile in enumerate(ctx.text_von(robots).splitlines(), 1):
            inhalt = zeile.split('#', 1)[0].strip()
            if ':' not in inhalt:
                continue
            feld, wert = inhalt.split(':', 1)
            feld, wert = feld.strip().lower(), wert.strip()
            if feld == 'sitemap':
                sitemaps.append(wert)
            elif feld == 'user-agent':
                if aktuelle is None or in_regeln:
                    aktuelle = ([], [])
                    gruppen.append(aktuelle)
                    in_regeln = False
                aktuelle[0].append(wert.lower())
            elif feld in ('allow', 'disallow') and aktuelle is not None:
                in_regeln = True
                aktuelle[1].append((feld, wert, nr))
        if SITEMAP_URL not in sitemaps:
            gefunden = f' (gefunden: {", ".join(sitemaps)})' if sitemaps else ''
            b.fehler('Sitemap', 'robots.txt', None,
                     f'Die Zeile «Sitemap: {SITEMAP_URL}» fehlt{gefunden}.')
        for agenten, regeln in gruppen:
            for feld, wert, nr in regeln:
                if feld == 'disallow' and wert in ('/', '/*'):
                    if '*' in agenten:
                        b.fehler('Sitemap', 'robots.txt', nr,
                                 f'«Disallow: {wert}» sperrt die ganze Website für alle '
                                 'Suchmaschinen.')
                    else:
                        b.warnung('Sitemap', 'robots.txt', nr,
                                  f'«Disallow: {wert}» sperrt die Website für {", ".join(agenten)}.')

    sitemap = ctx.ordner / 'sitemap.xml'
    erwartet = {soll_canonical(s.name): s.name for s in ctx.seiten if indexierbar(s)}
    ohne_index = {soll_canonical(s.name): s.name for s in ctx.seiten if not indexierbar(s)}
    if not sitemap.is_file():
        b.fehler('Sitemap', 'sitemap.xml', None, 'sitemap.xml fehlt.')
        return
    text = ctx.text_von(sitemap)
    try:
        wurzel = ET.fromstring(text.encode('utf-8'))
    except ET.ParseError as fehler:
        zeile = fehler.position[0] if getattr(fehler, 'position', None) else None
        b.fehler('Sitemap', 'sitemap.xml', zeile, f'sitemap.xml ist kein gültiges XML: {fehler}.')
        return

    # Zeilen der <loc>-Einträge in Reihenfolge (eine Adresse kann ein Anfang einer anderen
    # sein, etwa https://concretoswiss.ch/; darum genau zwischen <loc> und </loc> suchen)
    loc_stellen = {}
    for m in re.finditer(r'<(?:[\w.-]+:)?loc\b[^>]*>\s*([^<]*?)\s*</(?:[\w.-]+:)?loc\s*>', text):
        roh = (m.group(1).replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')
               .replace('&apos;', "'").replace('&amp;', '&'))
        loc_stellen.setdefault(roh, []).append(m.start(1))

    def loc_stelle(adresse):
        stellen = loc_stellen.get(adresse)
        return stellen.pop(0) if stellen else text.find(adresse)

    def lastmod_zeile(wert, loc_pos):
        """Zeile des lastmod im selben <url>-Eintrag wie die Adresse."""
        ab = max(0, text.rfind('<url', 0, loc_pos)) if loc_pos >= 0 else 0
        m = re.compile(r'<(?:[\w.-]+:)?lastmod\b[^>]*>\s*' + re.escape(wert)).search(text, ab)
        return text.count('\n', 0, m.start()) + 1 if m else None

    if lokal(wurzel.tag) != 'urlset':
        b.fehler('Sitemap', 'sitemap.xml', None,
                 f'Das Wurzelelement ist <{lokal(wurzel.tag)}>, erwartet wird <urlset>.')
        return
    if not wurzel.tag.startswith('{' + SITEMAP_NS + '}'):
        b.warnung('Sitemap', 'sitemap.xml', None, f'<urlset> ohne xmlns="{SITEMAP_NS}".')
    locs = {}
    for url in wurzel:
        if lokal(url.tag) != 'url':
            continue
        loc = next((c for c in url if lokal(c.tag) == 'loc'), None)
        lastmod = next((c for c in url if lokal(c.tag) == 'lastmod'), None)
        if loc is None or not (loc.text or '').strip():
            b.fehler('Sitemap', 'sitemap.xml', None, '<url> ohne <loc>.')
            continue
        adresse = loc.text.strip()
        loc_pos = loc_stelle(adresse)
        zeile = text.count('\n', 0, loc_pos) + 1 if loc_pos >= 0 else None
        if adresse in locs:
            b.warnung('Sitemap', 'sitemap.xml', zeile, f'{adresse} steht doppelt in der sitemap.xml.')
        else:
            locs[adresse] = zeile
        if lastmod is not None:
            wert = (lastmod.text or '').strip()
            problem = lastmod_problem(wert)
            if problem == 'ungültig':
                b.fehler('Sitemap', 'sitemap.xml', lastmod_zeile(wert, loc_pos) or zeile,
                         f'lastmod «{wert}» bei {adresse} ist kein gültiges Datum (JJJJ-MM-TT).')
            elif problem == 'Zukunft':
                b.fehler('Sitemap', 'sitemap.xml', lastmod_zeile(wert, loc_pos) or zeile,
                         f'lastmod «{wert}» bei {adresse} liegt in der Zukunft.')
    for adresse, zeile in locs.items():
        if adresse in ohne_index:
            b.fehler('Sitemap', 'sitemap.xml', zeile,
                     f'{ohne_index[adresse]} ist nicht indexierbar (noindex oder Fehlerseite) und '
                     f'darf nicht in der sitemap.xml stehen ({adresse}).')
        elif adresse not in erwartet:
            b.fehler('Sitemap', 'sitemap.xml', zeile,
                     f'{adresse} steht in der sitemap.xml, passt aber zu keiner indexierbaren Seite.')
    for adresse, name in sorted(erwartet.items(), key=lambda t: t[1]):
        if adresse not in locs:
            b.fehler('Sitemap', 'sitemap.xml', None,
                     f'{name} fehlt in der sitemap.xml (erwartet <loc>{adresse}</loc>).')


# ---------------------------------------------------------------------------
# 6  JSON-LD
# ---------------------------------------------------------------------------

def pruefe_lokales_geschaeft(ctx, seite, obj, inhalt, start, standard, telefon_ph, einsatz_ph):
    b = ctx.b

    def zeile(schluessel):
        return json_zeile(inhalt, start, schluessel, standard)

    typ = '/'.join(jsonld_typen(obj))
    name = obj.get('name')
    if not isinstance(name, str) or not name.strip():
        b.fehler('JSON-LD', seite.name, standard, f'{typ}: name fehlt.')
    url = obj.get('url')
    if not isinstance(url, str) or not url.strip():
        b.fehler('JSON-LD', seite.name, standard, f'{typ}: url fehlt.')
    elif url.strip() not in (BASIS_URL, BASIS_URL.rstrip('/')):
        b.fehler('JSON-LD', seite.name, zeile('url'), f'{typ}: url ist «{url}», erwartet {BASIS_URL}.')
    if 'email' not in obj:
        b.fehler('JSON-LD', seite.name, standard, f'{typ}: email fehlt – erwartet {E_MAIL}.')
    adresse = obj.get('address')
    if not isinstance(adresse, dict):
        b.fehler('JSON-LD', seite.name, zeile('address'),
                 f'{typ}: address fehlt oder ist kein PostalAddress-Objekt.')
    else:
        for feld, soll in ADRESSE_SOLL:
            ist = adresse.get(feld)
            if isinstance(ist, dict):
                ist = ist.get('name')
            if ist is None:
                b.fehler('JSON-LD', seite.name, zeile('address'),
                         f'{typ}: address.{feld} fehlt – erwartet «{soll}».')
            elif str(ist).strip() != soll:
                b.fehler('JSON-LD', seite.name, zeile(feld),
                         f'{typ}: address.{feld} ist «{ist}», erwartet «{soll}».')
    telefon = obj.get('telephone')
    if telefon:
        ziffern = schweizer_nummer(str(telefon))
        if ziffern and ist_testnummer(ziffern):
            b.fehler('JSON-LD', seite.name, zeile('telephone'),
                     f'{typ}: telephone «{telefon}» sieht nach einer Test- oder Beispielnummer aus. '
                     'Hier gehört nur die vom Inhaber bestätigte Nummer hin.')
        if telefon_ph:
            b.fehler('JSON-LD', seite.name, zeile('telephone'),
                     f'{typ}: telephone «{telefon}» ist eingetragen, aber es gibt noch {telefon_ph} '
                     'Telefon-Platzhalter (data-platzhalter="telefon"). Seiten und JSON-LD bitte '
                     'gemeinsam nachführen.')
        else:
            if not re.match(r'^\+41[\d ]+$', str(telefon).strip()):
                b.warnung('JSON-LD', seite.name, zeile('telephone'),
                          f'{typ}: telephone «{telefon}» – vorgesehen ist die Form «+41 …».')
            if re.sub(r'\D', '', str(telefon)) not in ctx.nummern:
                b.warnung('JSON-LD', seite.name, zeile('telephone'),
                          f'{typ}: telephone «{telefon}» passt zu keinem tel:-Link der Seiten.')
    elif not telefon_ph:
        b.warnung('JSON-LD', seite.name, standard,
                  f'{typ}: Es gibt keine Telefon-Platzhalter mehr, aber kein telephone im JSON-LD. '
                  'Bitte die Nummer auch hier eintragen.')
    if 'areaServed' in obj and einsatz_ph:
        b.warnung('JSON-LD', seite.name, zeile('areaServed'),
                  f'{typ}: areaServed ist gesetzt, aber es gibt noch {einsatz_ph} '
                  'Einsatzgebiet-Platzhalter – das Einsatzgebiet ist noch nicht bestätigt.')


def pruefe_jsonld(ctx):
    b = ctx.b
    telefon_ph = zaehle_platzhalter(ctx, 'telefon')
    einsatz_ph = zaehle_platzhalter(ctx, 'einsatzgebiet')
    geschaefte = 0
    for seite in ctx.seiten:
        for k in seite.elemente:
            if k.tag != 'script' or (k.attrs.get('type') or '').strip().lower() != 'application/ld+json':
                continue
            inhalt, start = k.inhalt_roh()
            try:
                daten = json.loads(inhalt)
            except ValueError as fehler:
                zeile = start + getattr(fehler, 'lineno', 1) - 1
                b.fehler('JSON-LD', seite.name, zeile,
                         f'JSON-LD lässt sich nicht lesen: {getattr(fehler, "msg", fehler)}.')
                continue
            wurzeln = daten if isinstance(daten, list) else [daten]
            for w in wurzeln:
                if isinstance(w, dict) and '@context' not in w:
                    b.warnung('JSON-LD', seite.name, k.zeile, 'JSON-LD ohne @context.')
            for obj in jsonld_objekte(daten):
                for schluessel in obj:
                    if schluessel in JSONLD_VERBOTEN:
                        b.fehler('JSON-LD', seite.name, json_zeile(inhalt, start, schluessel, k.zeile),
                                 f'«{schluessel}» im JSON-LD – {JSONLD_VERBOTEN[schluessel]}.')
                    elif schluessel in JSONLD_UNBESTAETIGT:
                        b.warnung('JSON-LD', seite.name, json_zeile(inhalt, start, schluessel, k.zeile),
                                  f'«{schluessel}» im JSON-LD – nur mit vom Inhaber bestätigten '
                                  'Angaben.')
                if 'email' in obj and obj['email'] != E_MAIL:
                    b.fehler('JSON-LD', seite.name, json_zeile(inhalt, start, 'email', k.zeile),
                             f'email im JSON-LD ist «{obj["email"]}», erlaubt ist nur {E_MAIL}.')
                if any(ist_lokales_geschaeft(t) for t in jsonld_typen(obj)):
                    geschaefte += 1
                    pruefe_lokales_geschaeft(ctx, seite, obj, inhalt, start, k.zeile,
                                             telefon_ph, einsatz_ph)
            if ESZETT.search(inhalt) is None and any(ESZETT.search(w) for _, w in jsonld_texte(daten)):
                # Eszett als JSON-Escape: im Quelltext unsichtbar, in Suchergebnissen aber sichtbar
                b.fehler('Texte', seite.name, k.zeile,
                         'Das JSON-LD enthält ein Eszett als Unicode-Escape (etwa \\u00DF). '
                         'In der Schweiz «ss» schreiben.')
            for schluessel, wert in jsonld_texte(daten):
                zeile = json_zeile(inhalt, start, schluessel, k.zeile) if schluessel else k.zeile
                for bezeichnung, a, e, wort in finde_verbotene(wert, ERLAUBT_HTML):
                    b.fehler('JSON-LD', seite.name, zeile,
                             f'Verbotener Begriff «{wort}» ({bezeichnung}) im JSON-LD: '
                             f'«{ausschnitt(wert, a, e)}».')
                for _, a, e, wort in finde_ueberbleibsel(wert):
                    b.fehler('JSON-LD', seite.name, zeile,
                             f'Überbleibsel «{wort}» im JSON-LD: «{ausschnitt(wert, a, e)}».')
                for m in E_MAIL_MUSTER.finditer(wert):
                    if m.group(0) != E_MAIL and not ist_dateiname(m.group(0)) and schluessel != 'email':
                        b.fehler('JSON-LD', seite.name, zeile,
                                 f'Andere E-Mail-Adresse im JSON-LD: «{m.group(0)}».')
    if not geschaefte:
        b.warnung('JSON-LD', 'index.html' if ctx.seite('index.html') else None, None,
                  'Kein LocalBusiness-Eintrag als JSON-LD gefunden (vorgesehen: '
                  'HomeAndConstructionBusiness in index.html).')


# ---------------------------------------------------------------------------
# 7  Platzhalter
# ---------------------------------------------------------------------------

def platzhalter_tabelle(tabelle):
    def ordnung(schluessel):
        art, datei = schluessel
        rang = PLATZHALTER_ARTEN.index(art) if art in PLATZHALTER_ARTEN else len(PLATZHALTER_ARTEN)
        return rang, art, datei

    reihen = sorted(tabelle, key=ordnung)
    breite_art = max([len('Art')] + [len(a or '(leer)') for a, _ in reihen])
    breite_datei = max([len('Datei')] + [len(d) for _, d in reihen])
    zeilen = [f'{"Art":<{breite_art}}  {"Datei":<{breite_datei}}  Anzahl  Zeilen']
    total = 0
    for art, datei in reihen:
        nummern = tabelle[(art, datei)]
        total += len(nummern)
        zeilen.append(f'{(art or "(leer)"):<{breite_art}}  {datei:<{breite_datei}}  '
                      f'{len(nummern):>6}  {zeilenliste(nummern, 12)}')
    zeilen.append(f'{"Total":<{breite_art}}  {"":<{breite_datei}}  {total:>6}')
    return '\n'.join(zeilen)


_CSS_DEKLARATIONEN = re.compile(r'\{([^{}]*)\}')
_DISPLAY_NONE_WICHTIG = re.compile(r'display\s*:\s*none\s*!\s*important', re.IGNORECASE)
_HIDDEN_SELEKTOR_TEIL = re.compile(r'\[(?:hidden|data-platzhalter)\]|\*', re.IGNORECASE)


def hat_hidden_regel(css):
    """True, wenn eine Regel wie [data-platzhalter][hidden] oder [hidden] alle verborgenen
    Platzhalter mit display: none !important ausblendet. (Der Selektor wird vom «{» aus
    rückwärts gesucht; ein Muster mit dem Selektor vorne bräuchte bei langen Zeilen ohne
    Klammern, etwa eingebetteten Bildern, quadratisch viel Zeit.)"""
    css = ohne_css_kommentare(css)
    for m in _CSS_DEKLARATIONEN.finditer(css):
        if not _DISPLAY_NONE_WICHTIG.search(m.group(1)):
            continue
        anfang = max(css.rfind(z, 0, m.start()) for z in '{};') + 1
        for selektor in css[anfang:m.start()].split(','):
            s = ''.join(selektor.split())
            if '[hidden]' in s.lower() and not _HIDDEN_SELEKTOR_TEIL.sub('', s):
                return True
    return False


def platzhalter_css_regel(ctx):
    """Sucht die Schutzregel für hidden in den Stylesheets (siehe stile_und_skripte) und in
    <style> der Seiten."""
    for pfad in stile_und_skripte(ctx)[0]:
        if hat_hidden_regel(ctx.text_von(pfad)):
            return True
    for seite in ctx.seiten:
        for k in seite.elemente:
            if k.tag == 'style' and hat_hidden_regel(k.inhalt_roh()[0]):
                return True
    return False


def sichtbar_live(knoten):
    """True, wenn das Element auf der Live-Website zu sehen wäre: Es steht weder in einem
    Platzhalter noch in einem Element mit hidden noch in einem <template>."""
    return (platzhalter_von(knoten) is None and verborgen_durch(knoten) is None
            and not in_vorlage(knoten))


def _fotoplatz_teil(knoten):
    return any(c in FOTOPLATZ_KLASSEN for c in knoten.klassen())


def melde_sichtbare_platzhalter(ctx, seite):
    """FEHLER für Platzhalterinhalt ausserhalb eines verborgenen Platzhalters, etwa wenn beim
    Freischalten ein Fotoplatz ohne Foto stehen bleibt oder der Text des Einsatzgebiets nicht
    ersetzt wurde. Jede Stelle einmal: ein Fotoplatz als Ganzes, sonst der Text. Gesucht wird im
    bereinigten Text: «fol&shy;gen» liest der Besucher als «folgen»."""
    b = ctx.b
    gemeldet = set()
    for k in seite.elemente:
        if _fotoplatz_teil(k):
            if hat_vorfahr(k.eltern, _fotoplatz_teil):
                continue   # gehört zum Rahmen darüber
            klasse = next(c for c in k.klassen() if c in FOTOPLATZ_KLASSEN)
            was = f'<{k.tag} class="{klasse}">'
            tipp = ' Den Rahmen durch das Foto ersetzen oder den Platz ohne Foto löschen.'
        elif 'data-einsatzgebiet' in k.attrs and re.search(r'\bfolg(?:en|t)\b',
                                                            Bereinigt(k.text()).s, re.IGNORECASE):
            was = f'<{k.tag} data-einsatzgebiet>'
            tipp = ' Zuerst die bestätigten Orte und Regionen eintragen.'
        else:
            continue
        if not sichtbar_live(k):
            continue
        gemeldet.add(k)
        text = ' '.join(Bereinigt(k.text()).s.split())
        zitat = f' «{kurz(text, 90)}»' if text else ''
        b.fehler('Platzhalter', seite.name, k.zeile,
                 f'{was}{zitat} steht ausserhalb eines Platzhalters und wäre auf der '
                 f'Live-Website sichtbar.{tipp}')
    # Platzhaltertexte auch ausserhalb dieser Elemente; in einem Element mit
    # data-kontakt-nummer meldet pruefe_platzhalter den Text schon
    idx = seite.textindex()
    bereinigt = idx.bereinigt()
    for m in PLATZHALTERTEXT.finditer(bereinigt.s):
        a = bereinigt.orig(m.start())
        el = idx.element(a)
        if el is None or not sichtbar_live(el):
            continue
        if hat_vorfahr(el, lambda v: v in gemeldet or 'data-kontakt-nummer' in v.attrs):
            continue   # schon gemeldet
        b.fehler('Platzhalter', seite.name, idx.zeile(a),
                 f'«{" ".join(m.group(0).split())}» steht ausserhalb eines Platzhalters und '
                 'wäre auf der Live-Website sichtbar.')


def pruefe_platzhalter(ctx):
    b = ctx.b
    tabelle = {}
    ausserhalb = 0                  # Musterkarten ausserhalb der Vorlage (nicht in der Tabelle)
    for seite in ctx.seiten:
        for k in seite.elemente:
            # Karten in einem <template>: main.js setzt nur das <template data-platzhalter-vorlage>
            # ein, und nur in der Entwurfsansicht
            if 'ref' in k.klassen() and in_vorlage(k) and not in_muster_vorlage(k):
                b.fehler('Platzhalter', seite.name, k.zeile,
                         f'<{k.tag} class="ref"> steht in einem <template> ohne '
                         'data-platzhalter-vorlage und erscheint nie, auch nicht in der '
                         'Entwurfsansicht. Das <template> entfernen; für ein echtes Projekt '
                         'ausserdem data-platzhalter und hidden entfernen (README, «Referenzen '
                         'ergänzen»).')
                continue
            if 'ref' in k.klassen() and in_vorlage(k) and 'data-platzhalter' not in k.attrs:
                b.fehler('Platzhalter', seite.name, k.zeile,
                         f'<{k.tag} class="ref"> ohne data-platzhalter steht in der Vorlage '
                         '(<template data-platzhalter-vorlage>) und erscheint nur in der '
                         'Entwurfsansicht, nie auf der Live-Website. Die Karte aus dem <template> '
                         'heraus ins Raster setzen (README, «Referenzen ergänzen»).')
                continue
            if ('ref' in k.klassen() and 'hidden' in k.attrs and 'data-platzhalter' not in k.attrs
                    and not in_vorlage(k)):
                b.fehler('Platzhalter', seite.name, k.zeile_von('hidden'),
                         f'<{k.tag} class="ref"> mit hidden – ohne JavaScript bleibt die '
                         'Projektkarte auf der Live-Website verborgen, und die Hinweise '
                         '«Projektbeispiele folgen.» und «Die ersten Beispiele folgen.» fehlen '
                         'trotzdem; mit JavaScript zeigt main.js die Karte an. hidden entfernen '
                         '(README, «Referenzen ergänzen»).')
            if 'data-platzhalter' in k.attrs:
                art = (k.attrs.get('data-platzhalter') or '').strip()
                zeile = k.zeile_von('data-platzhalter')
                if 'hidden' not in k.attrs:
                    # Den Inhalt eines <template> zeigt der Browser nie an. main.js setzt nur die
                    # Vorlage ein, nur in der Entwurfsansicht, und blendet dort jeden Platzhalter
                    # ein; ohne hidden ändert sich dort also nichts.
                    if not in_vorlage(k):
                        b.fehler('Platzhalter', seite.name, zeile,
                                 f'<{k.tag} data-platzhalter="{art}"> ohne hidden – der '
                                 'Platzhalter wäre auf der Live-Website und ohne JavaScript '
                                 'sichtbar.')
                elif (k.attrs.get('hidden') or '').strip().lower() == 'until-found':
                    b.warnung('Platzhalter', seite.name, k.zeile_von('hidden'),
                              f'<{k.tag} data-platzhalter="{art}" hidden="until-found"> – so '
                              'verborgen findet die Suche im Browser den Text und blendet den '
                              'Platzhalter ein. Vorgesehen ist hidden ohne Wert.')
                if art not in PLATZHALTER_ARTEN:
                    b.warnung('Platzhalter', seite.name, zeile,
                              f'Unbekannte Platzhalter-Art «{art}» (vorgesehen: '
                              f'{", ".join(PLATZHALTER_ARTEN)}).')
                if art in VORLAGEN_ARTEN and not in_vorlage(k):
                    # ohne hidden meldet das schon die Prüfung oben (wäre sichtbar)
                    if 'hidden' in k.attrs:
                        b.fehler('Platzhalter', seite.name, zeile,
                                 f'<{k.tag} data-platzhalter="{art}"> steht ausserhalb der '
                                 'Vorlage (<template>) und fehlt auf der Live-Website. Für ein '
                                 'echtes Projekt data-platzhalter und hidden entfernen und die '
                                 'Mustertexte ersetzen (README, «Referenzen ergänzen»), sonst die '
                                 'Karte löschen.')
                    ausserhalb += 1
                else:
                    tabelle.setdefault((art, seite.name), []).append(zeile)
            if k.tag == 'a' and 'data-kontakt' in k.attrs:
                art = (k.attrs.get('data-kontakt') or '').strip()
                zeile = k.zeile_von('data-kontakt')
                href = k.attrs.get('href')
                ph = platzhalter_von(k)
                if art not in KONTAKT_ARTEN:
                    b.warnung('Platzhalter', seite.name, zeile,
                              f'Unbekannte Kontakt-Art data-kontakt="{art}" (vorgesehen: telefon, '
                              'whatsapp).')
                if href is None:
                    if ph is None:
                        b.fehler('Platzhalter', seite.name, zeile,
                                 f'<a data-kontakt="{art}"> ohne href steht ausserhalb eines '
                                 'Platzhalters – ein toter Link auf der Live-Website.')
                    continue
                h = href.strip()
                ist_nummernlink = h.lower().startswith('tel:') or ist_whatsapp(h)
                if ph is not None and not ist_nummernlink:   # tel:/wa.me meldet schon «Kontakt»
                    b.fehler('Platzhalter', seite.name, zeile,
                             f'<a data-kontakt="{art}" href="{kurz(h, 40)}"> steht in einem '
                             'Platzhalter – solange er Platzhalter ist, hat der Link kein href.')
                if art == 'telefon' and not h.lower().startswith('tel:'):
                    b.fehler('Platzhalter', seite.name, k.zeile_von('href'),
                             f'<a data-kontakt="telefon"> mit href «{kurz(h, 40)}» – erwartet '
                             'tel:+41…')
                elif art == 'whatsapp' and not ist_whatsapp(h):
                    b.fehler('Platzhalter', seite.name, k.zeile_von('href'),
                             f'<a data-kontakt="whatsapp"> mit href «{kurz(h, 40)}» – erwartet '
                             'https://wa.me/41…')
            if 'data-kontakt-nummer' in k.attrs and platzhalter_von(k) is None:
                text = ' '.join(Bereinigt(k.text()).s.split())
                if 'folgt' in text.lower():
                    b.fehler('Platzhalter', seite.name, k.zeile,
                             f'«{text}» steht ausserhalb eines Platzhalters und wäre auf der '
                             'Live-Website sichtbar.')
        # Fotoplätze, «Orte und Regionen folgen», «Telefonnummer folgt» … ausserhalb eines
        # verborgenen Platzhalters stünden auf der Live-Website
        melde_sichtbare_platzhalter(ctx, seite)
    if (tabelle or ausserhalb) and not platzhalter_css_regel(ctx):
        css = 'assets/css/styles.css'
        b.warnung('Platzhalter', css if (ctx.ordner / css).is_file() else None, None,
                  'Keine CSS-Regel «[data-platzhalter][hidden] { display: none !important; }» '
                  'gefunden. Ohne sie hebt eine Klasse mit display (flex, grid, block …) das '
                  'hidden auf, und der Platzhalter ist auf der Live-Website sichtbar.')
    offen = {s: z for s, z in tabelle.items() if s[0] not in VORLAGEN_ARTEN}
    vorlagen = {s: z for s, z in tabelle.items() if s[0] in VORLAGEN_ARTEN}
    if offen:
        text = ('Offene Platzhalter (liefert der Inhaber; auf der Live-Website verborgen):\n'
                + platzhalter_tabelle(offen))
        if ctx.b.livegang:
            b.warnung('Platzhalter', None, None, text)
        else:
            b.hinweis('Platzhalter', None, None, text)
    else:
        b.hinweis('Platzhalter', None, None, 'Keine offenen Platzhalter.')
    if vorlagen:
        b.hinweis('Platzhalter', None, None,
                  'Musterkarten der Referenzen (bleiben verborgen, Vorlage für echte Projekte; '
                  'nichts zu tun):\n' + platzhalter_tabelle(vorlagen))


# ---------------------------------------------------------------------------
# 8  Offene Rechtstexte
# ---------------------------------------------------------------------------

# «[Name, Sitz und Serverstandort ergänzen]»: Anweisung in eckigen Klammern
OFFENE_STELLE = re.compile(
    r'\[[^\[\]\n]{0,200}?\b(?:ergänzen|einfügen|eintragen|einsetzen|nachtragen|ersetzen|'
    r'anpassen|folgt)\b[^\[\]\n]{0,200}?\]', re.IGNORECASE)


def _legal_todo(knoten):
    return 'legal-todo' in knoten.klassen()


def melde_offene_stelle(ctx, seite, knoten, zeile, was):
    """Sichtbar: Livegang-Blocker. In einem verborgenen Element: nur ein Hinweis (mit
    --livegang eine Warnung), denn sichtbar wird die Stelle erst, wenn jemand das Element
    einblendet, etwa beim Eintragen der Nummer."""
    versteck = verborgen_durch(knoten) if knoten is not None else None
    if versteck is None:
        ctx.b.blocker('Rechtstexte', seite.name, zeile,
                      f'{was} – auf der Live-Website sichtbar; vor dem nächsten Hochladen ersetzen.')
        return
    art = versteck.attrs.get('data-platzhalter')
    if art is not None:
        wo = (f'steht im verborgenen Platzhalter data-platzhalter="{art.strip()}" (Zeile '
              f'{versteck.zeile_von("data-platzhalter")}): auf der Live-Website unsichtbar, aber '
              'sichtbar, sobald dieser Platzhalter ausgefüllt wird. Spätestens dann ersetzen.')
    else:
        wo = (f'steht in einem verborgenen Element (<{versteck.tag} hidden>, Zeile '
              f'{versteck.zeile_von("hidden")}): auf der Live-Website unsichtbar, solange kein '
              'Skript es einblendet.')
    if ctx.b.livegang:
        ctx.b.warnung('Rechtstexte', seite.name, zeile, f'{was} {wo}')
    else:
        ctx.b.hinweis('Rechtstexte', seite.name, zeile, f'{was} {wo}')


def pruefe_rechtstexte(ctx):
    for seite in ctx.seiten:
        for k in seite.elemente:
            if _legal_todo(k) and not hat_vorfahr(k.eltern, _legal_todo):
                melde_offene_stelle(ctx, seite, k, k.zeile,
                                    f'Offener Rechtstext-Platzhalter «{kurz(k.text(), 100)}»')
        # Offene Stellen ohne die Klasse legal-todo; in Platzhaltern sind sie gewollt
        idx = seite.textindex()
        for m in OFFENE_STELLE.finditer(idx.s):
            el = idx.element(m.start())
            if el is not None and (hat_vorfahr(el, _legal_todo) or platzhalter_von(el) is not None):
                continue
            melde_offene_stelle(ctx, seite, el, idx.zeile(m.start()),
                                f'Offene Stelle «{kurz(" ".join(m.group(0).split()), 100)}» '
                                '(ohne class="legal-todo")')


# ---------------------------------------------------------------------------
# 9  Texte
# ---------------------------------------------------------------------------

def textdateien(ctx):
    """Dateien für die Prüfung «Texte», jede einmal: Seiten, Markdown-Unterlagen, Skripte und
    Stile (auch in Unterordnern und jede Datei, die eine Seite lädt; siehe
    stile_und_skripte), PHP und die Werkzeuge ausser diesem."""
    ordner = ctx.ordner
    dateien = sorted(ordner.glob('*.html')) + sorted(ordner.glob('*.md'))
    docs = ordner / 'docs'
    if docs.is_dir():
        dateien += sorted(docs.rglob('*.md')) + sorted(docs.rglob('*.php'))
    stile, skripte = stile_und_skripte(ctx)
    dateien += skripte + stile
    dateien += sorted(ordner.glob('*.php'))
    dateien += [p for p in sorted((ordner / 'tools').glob('*.py')) if p.name != 'pruefen.py']
    erg, gesehen = [], set()
    for p in dateien:
        if p not in gesehen and p.is_file():
            gesehen.add(p)
            erg.append(p)
    return erg


def pruefe_texte(ctx):
    b = ctx.b
    for pfad in textdateien(ctx):
        rel = pfad.relative_to(ctx.ordner).as_posix()
        text = ctx.text_von(pfad)
        for nr, zeile in enumerate(text.split('\n'), 1):
            treffer = list(ESZETT.finditer(zeile))
            if treffer:
                anzahl = f' ({len(treffer)}-mal)' if len(treffer) > 1 else ''
                stelle = ausschnitt(zeile, treffer[0].start(), treffer[0].end())
                b.fehler('Texte', rel, nr,
                         f'Eszett{anzahl} in «{stelle}» – in der Schweiz «ss» schreiben.')
        # HTML prüft die Schleife unten über den sichtbaren Text, die Attribute, die
        # Kommentare und den Inhalt von <script> und <style>.
        # Markdown-Unterlagen kommen nie auf den Server (die .htaccess sperrt sie) und
        # dürfen die Begriffe nennen, etwa in «gibt es nicht»; dort gilt nur die Eszett-Regel.
        if pfad.suffix.lower() not in ('.html', '.md'):
            for bezeichnung, a, e, wort in finde_verbotene(text, ERLAUBT_TEXTDATEIEN,
                                                           textdatei=True):
                b.fehler('Texte', rel, text.count('\n', 0, a) + 1,
                         f'Verbotener Begriff «{wort}» ({bezeichnung}): '
                         f'«{ausschnitt(text, a, e)}».')
    for seite in ctx.seiten:
        idx = seite.textindex()
        for bezeichnung, a, e, wort in finde_verbotene(idx.s, ERLAUBT_HTML):
            b.fehler('Texte', seite.name, idx.zeile(a),
                     f'Verbotener Begriff «{wort}» ({bezeichnung}) im sichtbaren Text: '
                     f'«{ausschnitt(idx.s, a, e)}».')
        for _, a, e, wort in finde_ueberbleibsel(idx.s):
            b.fehler('Texte', seite.name, idx.zeile(a),
                     f'Überbleibsel «{wort}» im sichtbaren Text: '
                     f'«{ausschnitt(idx.s, a, e)}».')
        for k in seite.elemente:
            for attr in TEXT_ATTRIBUTE:
                wert = k.attrs.get(attr)
                if not wert:
                    continue
                zeile = k.zeile_von(attr)
                for bezeichnung, a, e, wort in finde_verbotene(wert, ERLAUBT_HTML):
                    b.fehler('Texte', seite.name, zeile,
                             f'Verbotener Begriff «{wort}» ({bezeichnung}) im Attribut {attr} '
                             f'von <{k.tag}>: «{ausschnitt(wert, a, e)}».')
                for _, a, e, wort in finde_ueberbleibsel(wert):
                    b.fehler('Texte', seite.name, zeile,
                             f'Überbleibsel «{wort}» im Attribut {attr} von <{k.tag}>: '
                             f'«{ausschnitt(wert, a, e)}».')
        # Kommentare, <script> und <style> kommen mit dem Quelltext zu jedem Besucher, Text
        # aus einem Stil (content:) oder Skript erscheint sogar auf der Seite. Hier gelten die
        # Regeln für Code wie in ausgelagerten Skripten und Stilen. Das JSON-LD bleibt bei der
        # Prüfung «JSON-LD», die es strenger prüft (mit den Regeln für sichtbaren Text).
        stuecke = [(t.text, t.zeile, 'im HTML-Kommentar') for t in seite.kommentare]
        for k in seite.elemente:
            if k.tag in ('script', 'style') and (
                    k.attrs.get('type') or '').strip().lower() != 'application/ld+json':
                inhalt, start = k.inhalt_roh()
                stuecke.append((inhalt, start, f'im <{k.tag}>'))
        for text, start, wo in stuecke:
            for bezeichnung, a, e, wort in finde_verbotene(text, ERLAUBT_TEXTDATEIEN,
                                                           textdatei=True):
                b.fehler('Texte', seite.name, start + text.count('\n', 0, a),
                         f'Verbotener Begriff «{wort}» ({bezeichnung}) {wo}: '
                         f'«{ausschnitt(text, a, e)}».')


# ---------------------------------------------------------------------------
# 10  Bilder
# ---------------------------------------------------------------------------

def pruefe_bilder(ctx):
    b = ctx.b
    for seite in ctx.seiten:
        for k in seite.elemente:
            if k.tag != 'img':
                continue
            src = (k.attrs.get('src') or '').strip()
            bez = f'<img src="{kurz(src, 60)}">' if src else '<img> ohne src'
            fehlend = [a for a in ('alt', 'width', 'height') if a not in k.attrs]
            if fehlend:
                b.fehler('Bilder', seite.name, k.zeile, f'{bez} ohne {", ".join(fehlend)}.')
            for a in ('width', 'height'):
                wert = k.attrs.get(a)
                if wert is not None and not re.fullmatch(r'\s*\d+\s*', wert):
                    b.fehler('Bilder', seite.name, k.zeile_von(a),
                             f'{bez}: {a}="{wert}" ist keine ganze Zahl.')
            oben = any('site-header' in v.klassen() or 'hero' in v.klassen()
                       for v in [k] + list(k.vorfahren()))
            if not oben:
                laden = (k.attrs.get('loading') or '').strip().lower()
                prioritaet = (k.attrs.get('fetchpriority') or '').strip().lower()
                if laden != 'lazy' and prioritaet != 'high':
                    b.warnung('Bilder', seite.name, k.zeile,
                              f'{bez} ausserhalb von .site-header und .hero ohne loading="lazy" '
                              '(oder fetchpriority="high").')
            try:
                pfad = unquote(urlsplit(src).path) if src else ''
            except ValueError:
                pfad = ''
            normiert = posixpath.normpath(pfad.lstrip('/')) if pfad else ''
            if normiert.startswith('assets/img/') and re.search(r'\.(?:jpe?g|png)$', normiert, re.I):
                b.hinweis('Bilder', seite.name, k.zeile_von('src'),
                          f'{bez}: JPEG oder PNG – WebP oder AVIF wäre deutlich kleiner.')


# ---------------------------------------------------------------------------
# 11  Hochladen
# ---------------------------------------------------------------------------

def _ziel_muster(name):
    return re.compile(r'(?<![A-Za-z0-9_-])' + re.escape(name) + r'(?![A-Za-z0-9_-])', re.IGNORECASE)


_HT_ZIELE = {'tools/': _ziel_muster('tools'), 'docs/': _ziel_muster('docs'),
             'logo/': _ziel_muster('logo'), '*.md': _ziel_muster('md')}
_SPERR_STATUS = ('403', '404', '410', 'gone')


def _sperr_flags(flags):
    """True, wenn RewriteRule-Flags den Zugriff sperren ([F], [G], [R=403/404/410])."""
    m = re.search(r'\[([^\]]*)\]', flags)
    if not m:
        return False
    for flag in m.group(1).split(','):
        flag = flag.strip().lower()
        if flag in ('f', 'g', 'forbidden', 'gone') or re.fullmatch(r'r(?:edirect)?=4\d\d', flag):
            return True
    return False


# Beispielpfade je Ziel (relativ zum Website-Ordner), falls der Ordner fehlt oder leer ist.
# Für die Ordner kommt immer eine Datei mit unbekannter Endung dazu: Gesperrt ist ein Ordner
# erst, wenn auch Dateien gesperrt sind, die später dazukommen.
HT_NEUE_DATEI = 'neue-datei.unbekannt'
HT_BEISPIELE = {
    'tools/': ('tools/pruefen.py', 'tools/README.md', 'tools/requirements.txt'),
    'docs/': ('docs/LIVEGANG.md', 'docs/anfrage-konfig.beispiel.php'),
    'logo/': ('logo/emblem.png',),
    '*.md': ('README.md',),
}
# Nur in der Server-Konfiguration erlaubt. In einer .htaccess bricht Apache ab und
# antwortet auf der ganzen Website mit Fehler 500.
HT_NUR_SERVER_BLOECKE = frozenset({'directory', 'directorymatch', 'location', 'locationmatch',
                                   'virtualhost', 'proxy', 'proxymatch'})
HT_NUR_SERVER_BEFEHLE = frozenset({
    'alias', 'aliasmatch', 'allowoverride', 'allowoverridelist', 'customlog', 'documentroot',
    'errorlog', 'include', 'includeoptional', 'keepalive', 'listen', 'loadmodule', 'logformat',
    'proxypass', 'proxypassreverse', 'rewritemap', 'scriptalias', 'scriptaliasmatch',
    'serveradmin', 'serveralias', 'servername', 'serverroot', 'servertokens',
    'sslcertificatefile', 'sslcertificatekeyfile', 'sslengine', 'timeout', 'transferlog'})
# Blöcke, deren Inhalt wie ohne sie gilt (Bedingung an Modul oder Version, Require-Gruppen)
HT_DURCHLAESSIG = frozenset({'ifmodule', 'ifdefine', 'ifversion', 'ifdirective', 'iffile',
                             'ifsection', 'requireall', 'requireany', 'requirenone'})
_HT_WORT = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\S+')


def _ht_zeilen(text):
    """(Zeilennummer, logische Zeile): «\» am Zeilenende verbindet mit der nächsten Zeile."""
    erg, stuecke, start = [], [], None
    for nr, zeile in enumerate(text.split('\n'), 1):
        zeile = zeile.rstrip('\r')
        if start is None:
            start = nr
        if zeile.endswith('\\'):
            stuecke.append(zeile[:-1])
            continue
        stuecke.append(zeile)
        erg.append((start, ' '.join(stuecke)))
        stuecke, start = [], None
    if stuecke:
        erg.append((start, ' '.join(stuecke)))
    return erg


def _ht_woerter(zeile):
    """Argumente wie bei Apache: Anführungszeichen fassen Leerzeichen ein; «\\» vor dem
    Anführungszeichen oder vor «\» fällt weg, sonst bleibt der Rückstrich stehen."""
    woerter = []
    for w in _HT_WORT.findall(zeile):
        q = w[0] if len(w) >= 2 and w[0] == w[-1] and w[0] in '"\'' else ''
        if q:
            w = w[1:-1]
        aus, i = [], 0
        while i < len(w):
            if w[i] == '\\' and i + 1 < len(w) and (w[i + 1] == '\\' or (q and w[i + 1] == q)):
                i += 1
            aus.append(w[i])
            i += 1
        woerter.append(''.join(aus))
    return woerter


def _ht_flags(text):
    m = re.search(r'\[([^\]]*)\]', text)
    return {f.strip().lower() for f in m.group(1).split(',')} if m else set()


def _ht_regex(muster, gross_klein_egal=False):
    """Apache-Regex (PCRE) mit Pythons re; None, wenn re sie nicht versteht."""
    try:
        return re.compile(muster, re.IGNORECASE if gross_klein_egal else 0)
    except (re.error, OverflowError, RecursionError, ValueError):
        return None


def _ht_platzhalter(muster):
    """<Files "name">: Apache-Platzhalter (* ? [...]) als Regex für den ganzen Namen."""
    teile, i = [], 0
    while i < len(muster):
        z = muster[i]
        ende = muster.find(']', i + 1) if z == '[' else -1
        if z == '*':
            teile.append('[^/]*')
        elif z == '?':
            teile.append('[^/]')
        elif ende > i:
            teile.append(muster[i:ende + 1])
            i = ende
        else:
            teile.append(re.escape(z))
        i += 1
    return '^' + ''.join(teile) + '$'


def _ht_dateiblock(typ, argument):
    """Regex, mit der <Files> oder <FilesMatch> Dateinamen prüft, oder None."""
    woerter = _ht_woerter(argument)
    if not woerter:
        return None
    if typ == 'filesmatch':
        return _ht_regex(woerter[0])
    if len(woerter) >= 2 and woerter[0] == '~':
        return _ht_regex(woerter[1])
    return _ht_regex(_ht_platzhalter(woerter[0]))


def _ht_bedingung(test, muster, flags, pfad):
    """Wert einer RewriteCond für den Pfad (ohne «/» am Anfang) oder None, wenn sie sich
    ohne Server nicht auswerten lässt (etwa -f, -d oder andere Variablen)."""
    werte = {'%{REQUEST_URI}': '/' + pfad, '%{REQUEST_FILENAME}': '/web/' + pfad,
             '%{SCRIPT_FILENAME}': '/web/' + pfad, '%{THE_REQUEST}': f'GET /{pfad} HTTP/1.1'}
    if test not in werte:
        return None
    nicht = muster.startswith('!')
    if nicht:
        muster = muster[1:]
    if not muster or muster[0] in '-=<>':
        return None
    rx = _ht_regex(muster, 'nc' in flags or 'nocase' in flags)
    if rx is None:
        return None
    return bool(rx.search(werte[test])) != nicht


def _ht_bedingungen(bedingungen, pfad):
    """Gelten alle RewriteCond (mit [OR] verknüpft) für den Pfad? None: nicht auswertbar."""
    werte = [_ht_bedingung(t, m, f, pfad) for t, m, f in bedingungen]
    if None in werte:
        return None
    gruppe = []
    for wert, (_, _, flags) in zip(werte, bedingungen):
        gruppe.append(wert)
        if 'or' in flags or 'ornext' in flags:
            continue
        if not any(gruppe):
            return False
        gruppe = []
    return any(gruppe) if gruppe else True


def htaccess_analyse(text, beispiele=None):
    """Was eine .htaccess sperrt und ob Apache sie überhaupt annimmt. Die Regeln werden mit
    Beispielpfaden durchgespielt: RewriteRule sieht den Pfad in .htaccess ohne «/» am
    Anfang, RedirectMatch und Redirect mit «/». Was sich so nicht auswerten lässt (etwa
    RewriteCond mit -f oder <If>), zählt, wenn es das Ziel beim Namen nennt.
    beispiele: {Ziel: Pfade} ersetzt die Beispielpfade aus HT_BEISPIELE.
    Rückgabe: dict mit True/False je Ziel aus HTACCESS_ZIELE, 'offen' (Ziel -> Pfade, die
    trotz einzelner Regeln erreichbar bleiben), 'errordocument_404' (Pfad oder None),
    'indexes_aus' und 'meldungen' [(Stufe, Zeile, Text)] zu Syntaxfehlern (Fehler 500),
    Regeln, die nie greifen, und noindex für die ganze Website."""
    proben = dict(HT_BEISPIELE)
    proben.update(beispiele or {})
    for ziel in proben:
        if ziel.endswith('/'):
            proben[ziel] = tuple(proben[ziel]) + (ziel + HT_NEUE_DATEI,)
    erg = {ziel: False for ziel in HTACCESS_ZIELE}
    erg['errordocument_404'] = None
    erg['indexes_aus'] = False
    erg['offen'] = {}
    meldungen = erg['meldungen'] = []
    gesperrt = {ziel: set() for ziel in HTACCESS_ZIELE}
    rewrite_gesperrt = {ziel: set() for ziel in HTACCESS_ZIELE}
    genannt, rewrite_genannt = set(), set()   # nur am Namen erkannt (nicht auswertbar)
    rewrite_an = False
    bedingungen = []
    bloecke = []   # [Typ, Name wie geschrieben, Argument, sperrt, Zeile]

    def fehler500(nr, text):
        meldungen.append(('FEHLER', nr, f'{text} Apache bricht dann ab und antwortet auf der '
                                        'ganzen Website mit Fehler 500.'))

    def einordnen(nr, regel, nennt, pruefung, sperre, namen, hinweis):
        """Trägt ein, welche Beispielpfade die Regel sperrt; warnt, wenn sie ein Ziel nennt,
        aber für keinen seiner Pfade greift."""
        for ziel, muster in _HT_ZIELE.items():
            if pruefung is None:
                if muster.search(nennt):
                    namen.add(ziel)
                continue
            treffer = [p for p in proben[ziel] if pruefung(p)]
            sperre[ziel].update(treffer)
            if not treffer and muster.search(nennt):
                meldungen.append(('WARNUNG', nr, f'«{kurz(regel, 70)}» nennt {ziel}, greift aber '
                                                 f'nicht (geprüft mit /{proben[ziel][0]}).'
                                                 + (f' {hinweis}' if hinweis else '')))

    def block_sperrt(typ, argument):
        if typ in ('files', 'filesmatch'):
            # gilt für Dateinamen in allen Ordnern, nicht für die Ordner selbst
            rx = _ht_dateiblock(typ, argument)
            if rx is None:
                if _HT_ZIELE['*.md'].search(argument):
                    genannt.add('*.md')
                return
            gesperrt['*.md'].update(p for p in proben['*.md'] if rx.search(posixpath.basename(p)))
        elif typ in ('if', 'elseif'):
            for ziel, muster in _HT_ZIELE.items():
                if muster.search(argument):
                    genannt.add(ziel)

    def x_robots_tag(nr, s, woerter):
        w = woerter[1:]
        if w and w[0].lower() in ('always', 'onsuccess'):
            w = w[1:]
        if (len(w) < 3 or w[0].lower() not in ('set', 'add', 'append', 'merge', 'setifempty')
                or w[1].lower() != 'x-robots-tag'
                or not re.search(r'\b(?:noindex|none)\b', w[2], re.IGNORECASE)
                or any(x.lower().startswith(('env=', 'expr=')) for x in w[3:])):
            return
        for blk in reversed(bloecke):
            if blk[0] in HT_DURCHLAESSIG:
                continue
            if blk[0] in ('files', 'filesmatch'):
                rx = _ht_dateiblock(blk[0], blk[2])
                if rx is None or not rx.search('index.html'):
                    return   # gilt nur für andere Dateien, etwa 404.html
                continue
            return   # <If>, <Limit> …: ohne Server nicht auswertbar
        meldungen.append(('FEHLER', nr, f'«{kurz(s, 70)}» gilt auch für index.html und die '
                                        'übrigen Seiten: Suchmaschinen nähmen die Website nicht '
                                        'auf. Nur in einem Block wie <Files "404.html"> '
                                        'verwenden.'))

    for nr, roh in _ht_zeilen(text):
        s = roh.strip()
        if not s or s.startswith('#'):
            continue
        if s.startswith('</'):
            m = re.match(r'</\s*([A-Za-z]+)\s*>$', s)
            typ = m.group(1).lower() if m else ''
            if not m or not any(blk[0] == typ for blk in bloecke):
                fehler500(nr, f'«{kurz(s, 40)}» schliesst keinen offenen Block.')
                continue
            if bloecke[-1][0] != typ:
                oben = bloecke[-1]
                fehler500(nr, f'«{kurz(s, 40)}» passt nicht zu <{oben[1]}> aus Zeile {oben[4]}.')
                while bloecke[-1][0] != typ:
                    bloecke.pop()
            typ, _, argument, sperrt, _ = bloecke.pop()
            if sperrt:
                block_sperrt(typ, argument)
            continue
        if s.startswith('<'):
            m = re.match(r'<\s*([A-Za-z]+)(.*?)(>?)$', s)
            if not m:
                fehler500(nr, f'«{kurz(s, 40)}» ist kein gültiger Block.')
                continue
            name, argument = m.group(1), m.group(2).strip()
            if not m.group(3):
                fehler500(nr, f'«{kurz(s, 40)}»: Der Block ist nicht mit «>» abgeschlossen.')
            elif name.lower() in HT_NUR_SERVER_BLOECKE:
                fehler500(nr, f'<{name}> ist in einer .htaccess nicht erlaubt (nur in der '
                              'Server-Konfiguration).')
            bloecke.append([name.lower(), name, argument, False, nr])
            continue
        woerter = _ht_woerter(s)
        befehl = woerter[0].lower()
        args = [w.lower() for w in woerter[1:]]
        if befehl in HT_NUR_SERVER_BEFEHLE:
            fehler500(nr, f'«{woerter[0]}» ist in einer .htaccess nicht erlaubt (nur in der '
                          'Server-Konfiguration).')
        elif (befehl == 'require' and args[:2] == ['all', 'denied']) or (
                befehl == 'deny' and 'all' in args):
            block = next((blk for blk in reversed(bloecke) if blk[0] not in HT_DURCHLAESSIG), None)
            if block is not None:
                block[3] = True
            elif befehl == 'require':
                meldungen.append(('FEHLER', nr, '«Require all denied» steht ausserhalb von <Files> '
                                                'oder <FilesMatch> und sperrt die ganze Website '
                                                '(Fehler 403 auf jeder Seite).'))
        elif befehl in ('redirectmatch', 'redirect') and len(woerter) >= 3:
            if args[0] not in _SPERR_STATUS:
                continue
            muster = woerter[2]
            if befehl == 'redirectmatch':
                rx = _ht_regex(muster)
                pruefung = None if rx is None else (lambda p, rx=rx: bool(rx.search('/' + p)))
                hinweis = ('RedirectMatch prüft den ganzen Pfad mit «/» am Anfang (^/tools/ statt '
                           '^tools/).' if muster.startswith('^') and not
                           re.match(r'\^[(?:]*/', muster) else '')
            else:
                def pruefung(p, praefix=muster.rstrip('/')):
                    return bool(praefix) and ('/' + p == praefix or ('/' + p).startswith(praefix + '/'))
                hinweis = ('Redirect braucht den Pfad mit «/» am Anfang (/tools).'
                           if not muster.startswith('/') else '')
            einordnen(nr, s, muster, pruefung, gesperrt, genannt, hinweis)
        elif befehl == 'rewriteengine' and args:
            rewrite_an = args[0] == 'on'
        elif befehl == 'rewritecond' and len(woerter) >= 3:
            bedingungen.append((woerter[1], woerter[2], _ht_flags(' '.join(woerter[3:]))))
        elif befehl == 'rewriterule' and len(woerter) >= 3:
            flags_text = ' '.join(woerter[3:])
            if _sperr_flags(flags_text):
                muster = woerter[1]
                nicht = muster.startswith('!')
                flags = _ht_flags(flags_text)
                rx = _ht_regex(muster[1:] if nicht else muster, 'nc' in flags or 'nocase' in flags)
                bed = list(bedingungen)
                if rx is None or _ht_bedingungen(bed, 'x') is None:
                    pruefung = None
                else:
                    def pruefung(p, rx=rx, bed=bed, nicht=nicht):
                        return bool(_ht_bedingungen(bed, p)) and (bool(rx.search(p)) != nicht)
                hinweis = ''
                if re.match(r'!?\^[(?:]*/(?![?*])', muster):
                    hinweis = ('In .htaccess prüft RewriteRule den Pfad ohne «/» am Anfang (^tools/ '
                               'statt ^/tools/).')
                elif any(t == '%{REQUEST_URI}' and re.match(r'!?\^[(?:]*[^/(?:\\]', m)
                         for t, m, _ in bed):
                    hinweis = 'RewriteCond %{REQUEST_URI} prüft den Pfad mit «/» am Anfang.'
                nennt = ' '.join([muster] + [m for _, m, _ in bed])
                einordnen(nr, s, nennt, pruefung, rewrite_gesperrt, rewrite_genannt, hinweis)
            bedingungen = []   # RewriteCond gilt nur für die nächste RewriteRule
        elif befehl == 'errordocument' and len(woerter) >= 3 and woerter[1] == '404':
            erg['errordocument_404'] = woerter[2]
        elif befehl == 'options' and '-indexes' in args:
            erg['indexes_aus'] = True
        elif befehl == 'header':
            x_robots_tag(nr, s, woerter)
    for blk in bloecke:
        fehler500(blk[4], f'<{blk[1]}> wird nie geschlossen (</{blk[1]}> fehlt).')
    if rewrite_an:
        for ziel in HTACCESS_ZIELE:
            gesperrt[ziel] |= rewrite_gesperrt[ziel]
        genannt |= rewrite_genannt
    for ziel in HTACCESS_ZIELE:
        offen = [p for p in proben[ziel] if p not in gesperrt[ziel]]
        erg[ziel] = not offen or ziel in genannt
        echte = [p for p in offen if not p.endswith('/' + HT_NEUE_DATEI)]
        if echte and gesperrt[ziel] and ziel not in genannt:
            erg['offen'][ziel] = echte
    return erg


def ordner_gesperrt(ordner):
    """True, wenn ordner/.htaccess den ganzen Ordner sperrt."""
    ht = ordner / '.htaccess'
    if not ht.is_file():
        return False
    for zeile in lies_text(ht).splitlines():
        s = zeile.strip().lower()
        if s.startswith('#'):
            continue
        if re.match(r'require\s+all\s+denied\b', s) or re.match(r'deny\s+from\s+all\b', s):
            return True
    return False


def pruefe_hochladen(ctx):
    b = ctx.b
    o = ctx.ordner
    ht = o / '.htaccess'
    if not ht.is_file():
        b.blocker('Hochladen', None, None,
                  '.htaccess fehlt. Ohne sie wären tools/, docs/, logo/ und *.md öffentlich '
                  'abrufbar, falls der ganze Ordner hochgeladen wird.')
    else:
        if ht.read_bytes().startswith((b'\xef\xbb\xbf', b'\xff\xfe', b'\xfe\xff')):
            b.fehler('Hochladen', '.htaccess', 1,
                     '.htaccess beginnt mit einem BOM (unsichtbares Zeichen vor der ersten '
                     'Zeile). Apache versteht die erste Zeile dann nicht und antwortet auf der '
                     'ganzen Website mit Fehler 500. Als UTF-8 ohne BOM speichern.')
        # Beispielpfade: die Dateien, die wirklich in den Ordnern liegen
        beispiele = {}
        for name in ('tools', 'docs', 'logo'):
            if (o / name).is_dir():
                dateien = sorted(q.relative_to(o).as_posix() for q in (o / name).rglob('*')
                                 if q.is_file())
                if dateien:
                    beispiele[name + '/'] = tuple(dateien)
        md_dateien = sorted(q.name for q in o.glob('*.md') if q.is_file())
        if md_dateien:
            beispiele['*.md'] = tuple(md_dateien)
        erg = htaccess_analyse(ctx.text_von(ht), beispiele)
        for stufe, zeile, text in erg['meldungen']:
            (b.fehler if stufe == 'FEHLER' else b.warnung)('Hochladen', '.htaccess', zeile, text)
        for name in ('tools', 'docs', 'logo'):
            if not erg[name + '/'] and ordner_gesperrt(o / name):
                erg[name + '/'] = True
        offen = [ziel for ziel in HTACCESS_ZIELE if not erg[ziel]]
        erreichbar = [p for ziel in offen for p in erg['offen'].get(ziel, ())]
        if offen:
            b.blocker('Hochladen', '.htaccess', None,
                      f'.htaccess sperrt nicht: {", ".join(offen)}. Erwartet sind Regeln wie '
                      '«RedirectMatch 404 ^/(tools|docs|logo)(/|$)» und '
                      '«<FilesMatch "\\.md$"> Require all denied </FilesMatch>».'
                      + (f' Die Regeln sperren nur einzelne Dateien; erreichbar blieben etwa '
                         f'{", ".join(erreichbar[:3])}.' if erreichbar else ''))
        fehlerseite = erg['errordocument_404']
        if (o / '404.html').is_file() and not fehlerseite:
            b.warnung('Hochladen', '.htaccess', None,
                      '404.html ist vorhanden, aber «ErrorDocument 404 /404.html» fehlt.')
        if fehlerseite and fehlerseite.startswith('/') and ctx.finde(fehlerseite.lstrip('/'))[0] is None:
            b.fehler('Hochladen', '.htaccess', None,
                     f'ErrorDocument 404 zeigt auf {fehlerseite}, die Datei fehlt.')
        if not erg['indexes_aus']:
            b.hinweis('Hochladen', '.htaccess', None,
                      '«Options -Indexes» fehlt; ohne index.html könnte der Server Ordnerinhalte '
                      'auflisten (etwa assets/img/).')
    if (o / 'anfrage-konfig.php').exists():
        b.warnung('Hochladen', 'anfrage-konfig.php', None,
                  'Die Konfiguration mit dem App-Passwort liegt im Website-Ordner. Sie gehört eine '
                  'Ebene darüber, ausserhalb des Web-Ordners (und nie ins Git).')
    kandidaten = [p for p in o.iterdir() if p.is_file()]
    if (o / 'assets').is_dir():
        kandidaten += [p for p in (o / 'assets').rglob('*') if p.is_file()]
    for pfad in sorted(kandidaten):
        if BALLAST.search(pfad.name):
            b.warnung('Hochladen', pfad.relative_to(o).as_posix(), None,
                      'Diese Datei gehört nicht auf den Server (Systemrest, Sicherung, Archiv '
                      'oder Protokoll).')

    def vorhanden(name):
        return ' (vorhanden)' if (o / name).exists() else ''

    md = sorted(p.name for p in o.glob('*.md'))
    versteckt = sorted(p.name for p in o.iterdir() if p.name.startswith('.') and p.name != '.htaccess')
    caches = sorted(p.relative_to(o).as_posix() for p in o.rglob('__pycache__') if p.is_dir())
    liste = [
        'Nicht auf den Server hochladen:',
        f'- tools/ (Python-Werkzeuge, auch dieses Prüfwerkzeug){vorhanden("tools")}',
        f'- docs/ (Dokumentation, Beispielkonfiguration){vorhanden("docs")}',
        f'- logo/ (Logodateien in voller Auflösung){vorhanden("logo")}',
        '- README.md und alle anderen *.md-Dateien'
        + (f' (vorhanden: {", ".join(md)})' if md else ''),
        '- .git/, .gitignore und andere Punkt-Dateien ausser .htaccess'
        + (f' (vorhanden: {", ".join(versteckt)})' if versteckt else ''),
        '- __pycache__/-Ordner' + (f' (vorhanden: {", ".join(caches)})' if caches else ''),
        '- anfrage-konfig.php mit dem App-Passwort: eine Ebene über den Web-Ordner legen',
        '- die Einzeldatei-Demo (eine HTML-Datei mit über 300 KB) statt der einzelnen Seiten',
        'Auf den Server gehören: die *.html-Seiten, assets/, robots.txt, sitemap.xml, .htaccess '
        'und anfrage.php (falls vorhanden).',
    ]
    b.hinweis('Hochladen', None, None, '\n'.join(liste))


# Content-Security-Policy (CSP) in der .htaccess: Erlaubt sie die Inline-Skripte der Seiten?
# Der Browser prüft ein <script> gegen die CSP, wenn er es ausführen würde: bei einem fehlenden
# oder leeren type, bei einem JavaScript-Typ aus JS_MIME_TYPEN (HTML-Standard: «JavaScript MIME
# type essence match», ohne Zusätze wie «; charset=…») und bei den Typen in SKRIPT_TYPEN_SONST.
# Alles andere (etwa application/ld+json) ist ein Datenblock: nie ausgeführt, nie geprüft.
JS_MIME_TYPEN = frozenset((
    'application/ecmascript', 'application/javascript', 'application/x-ecmascript',
    'application/x-javascript', 'text/ecmascript', 'text/javascript', 'text/javascript1.0',
    'text/javascript1.1', 'text/javascript1.2', 'text/javascript1.3', 'text/javascript1.4',
    'text/javascript1.5', 'text/jscript', 'text/livescript', 'text/x-ecmascript',
    'text/x-javascript'))
# Auch eine Import-Map und Spekulationsregeln (JSON) braucht in der CSP einen Hash, sonst
# blockiert sie der Browser. Gross- und Kleinschreibung zählt nicht; Leerraum davor und danach
# fällt hier wie im HTML-Standard weg (Chromium erkennt diese drei Typen nur ohne Leerraum).
SKRIPT_TYPEN_SONST = frozenset(('module', 'importmap', 'speculationrules'))
# Elemente, in denen der Browser kein <script> erzeugt oder keines ausführt (nur als HTML-Element:
# <noscript> oder <template> in SVG hält kein Skript auf)
CSP_OHNE_SKRIPT = frozenset(('template', 'noscript', 'iframe', 'noembed', 'noframes', 'textarea',
                             'title', 'xmp', 'plaintext'))
# SVG und MathML: Bei diesen Start-Tags (font nur mit color, face oder size) und bei </br> und </p>
# schliesst der Browser die offenen SVG- und MathML-Elemente und fährt in HTML fort.
FREMD_AUSBRUCH = frozenset((
    'b', 'big', 'blockquote', 'body', 'br', 'center', 'code', 'dd', 'div', 'dl', 'dt', 'em',
    'embed', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'head', 'hr', 'i', 'img', 'li', 'listing',
    'menu', 'meta', 'nobr', 'ol', 'p', 'pre', 'ruby', 's', 'small', 'span', 'strong', 'strike',
    'sub', 'sup', 'table', 'tt', 'u', 'ul', 'var'))
# Stellen in SVG und MathML, in denen wieder HTML gilt (Integrationspunkte)
SVG_HTML_STELLEN = frozenset(('foreignobject', 'desc', 'title'))
MATHML_TEXT_STELLEN = frozenset(('mi', 'mo', 'mn', 'ms', 'mtext'))
# Besondere HTML-Elemente (HTML-Standard: «special»): An ihnen bleibt ein Endtag ohne passendes
# Element stehen, statt weiter aussen zu schliessen
HTML_BESONDERE = frozenset(
    'address applet area article aside base basefont bgsound blockquote body br button caption '
    'center col colgroup dd details dir div dl dt embed fieldset figcaption figure footer form '
    'frame frameset h1 h2 h3 h4 h5 h6 head header hgroup hr html iframe img input keygen li link '
    'listing main marquee menu meta nav noembed noframes noscript object ol p param plaintext pre '
    'script search section select source style summary table tbody td template textarea tfoot th '
    'thead title tr track ul wbr xmp'.split())
_CSP_HASH = re.compile(r"'(sha256|sha384|sha512)-([A-Za-z0-9+/_-]+={0,2})'", re.IGNORECASE)
_CSP_NONCE = re.compile(r"'nonce-([A-Za-z0-9+/_-]+={0,2})'", re.IGNORECASE)
_CSP_HEADER = ('content-security-policy', 'content-security-policy-report-only')
_HT_LEERRAUM = ' \t\n\f\r'


def csp_zeilen(text):
    """Content-Security-Policy-Zeilen einer .htaccess, aktive und mit «#» auskommentierte, als
    Liste von (Zeile, aktiv, nur_melden, Wert, Blöcke). nur_melden: Report-Only (meldet nur,
    blockiert nichts). Blöcke: die offenen Blöcke [(Typ, Argument)] um die Zeile, etwa
    ('filesmatch', '"\\.html$"')."""
    erg, bloecke = [], []
    for nr, roh in _ht_zeilen(text):
        s = roh.strip()
        aktiv = not s.startswith('#')
        if not aktiv:
            s = s.lstrip('#').strip()
        elif s.startswith('</'):
            m = re.match(r'</\s*([A-Za-z]+)', s)
            typ = m.group(1).lower() if m else ''
            if any(blk[0] == typ for blk in bloecke):
                while bloecke.pop()[0] != typ:
                    pass
            continue
        elif s.startswith('<'):
            m = re.match(r'<\s*([A-Za-z]+)(.*?)>?$', s)
            if m:
                bloecke.append((m.group(1).lower(), m.group(2).strip()))
            continue
        woerter = _ht_woerter(s)
        if len(woerter) < 4 or woerter[0].lower() != 'header':
            continue
        w = woerter[1:]
        if w[0].lower() in ('always', 'onsuccess'):
            w = w[1:]
        name = w[1].lower().rstrip(':') if len(w) >= 3 else ''
        if w[0].lower() in ('set', 'add', 'append', 'merge', 'setifempty') and name in _CSP_HEADER:
            erg.append((nr, aktiv, name.endswith('-report-only'), w[2], list(bloecke)))
    return erg


def _csp_gilt_fuer(bloecke, name):
    """False, wenn ein <Files>- oder <FilesMatch>-Block um die CSP-Zeile die Seite ausschliesst.
    Andere Blöcke (<IfModule>, <If> …) schliessen nichts aus."""
    for typ, argument in bloecke:
        if typ in ('files', 'filesmatch'):
            rx = _ht_dateiblock(typ, argument)
            if rx is not None and not rx.search(name):
                return False
    return True


def csp_skript_quellen(wert):
    """Je Richtlinie im Header-Wert (mehrere durch Komma getrennt) die Direktive, die für
    Inline-Skripte gilt (script-src-elem, sonst script-src, sonst default-src), und ihre
    Quellen: [(Direktive, [Quelle, …])]. Ohne diese Direktiven ist nichts eingeschränkt."""
    erg = []
    for richtlinie in wert.split(','):
        direktiven = {}
        for teil in richtlinie.split(';'):
            woerter = teil.split()
            if woerter:
                direktiven.setdefault(woerter[0].lower(), woerter[1:])   # die erste zählt
        for name in ('script-src-elem', 'script-src', 'default-src'):
            if name in direktiven:
                erg.append((name, direktiven[name]))
                break
    return erg


def csp_hash(inhalt, algorithmus='sha256'):
    """Hash eines Inline-Skripts wie im Browser: UTF-8, Base64, mit Algorithmus als Präfix."""
    wert = base64.b64encode(hashlib.new(algorithmus, inhalt.encode('utf-8')).digest())
    return f"'{algorithmus}-{wert.decode('ascii')}'"


def csp_erlaubt(quellen, inhalt, nonce=None, spekulationsregeln=False):
    """Erlaubt die Quellenliste das Inline-Skript (Quelltext wie im Browser)? Wie CSP Level 3:
    'unsafe-inline' zählt nicht, sobald ein Hash, ein Nonce oder 'strict-dynamic' dasteht.
    spekulationsregeln: <script type="speculationrules"> unter script-src oder script-src-elem;
    dafür zählt in Chromium auch 'inline-speculation-rules', unter denselben Bedingungen."""
    hashes = [m for m in map(_CSP_HASH.fullmatch, quellen) if m]
    nonces = [m.group(1) for m in map(_CSP_NONCE.fullmatch, quellen) if m]
    klein = [q.lower() for q in quellen]
    if not hashes and not nonces and "'strict-dynamic'" not in klein:
        return "'unsafe-inline'" in klein or (
            spekulationsregeln and "'inline-speculation-rules'" in klein)
    if nonce and nonce in nonces:
        return True
    for m in hashes:
        soll = m.group(2).replace('-', '+').replace('_', '/')    # base64url wie base64
        if csp_hash(inhalt, m.group(1).lower()) == f"'{m.group(1).lower()}-{soll}'":
            return True
    return False


def _hash_ohne_fuellzeichen(quelle):
    """('sha256', Wert) eines Hashes in der CSP, Wert als base64 ohne «=» am Ende."""
    m = _CSP_HASH.fullmatch(quelle)
    return m.group(1).lower(), m.group(2).replace('-', '+').replace('_', '/').rstrip('=')


def _ist_integrationspunkt(k, ns):
    """Gilt im SVG- oder MathML-Element k (Namensraum ns) wieder HTML?"""
    if ns == 'svg':
        return k.tag in SVG_HTML_STELLEN
    return ns == 'math' and (k.tag in MATHML_TEXT_STELLEN or k.tag == 'annotation-xml' and (
        k.attrs.get('encoding') or '').lower() in ('text/html', 'application/xhtml+xml'))


def _namensraum(eltern, eltern_ns, k):
    """(Namensraum, Ausbruch) des Elements k im Element eltern (Namensraum eltern_ns: html, svg
    oder math), wie der Browser es anlegt (HTML-Standard, «foreign content», vereinfacht).
    Ausbruch: Mit k verlässt der Browser SVG oder MathML."""
    nach_html = k.tag if k.tag in ('svg', 'math') else 'html'
    if eltern_ns == 'html':
        return nach_html, False
    if eltern_ns == 'svg' and eltern.tag in SVG_HTML_STELLEN:
        return nach_html, False
    if eltern_ns == 'math':
        if eltern.tag in MATHML_TEXT_STELLEN and k.tag not in ('mglyph', 'malignmark'):
            return nach_html, False
        if eltern.tag == 'annotation-xml' and (k.tag == 'svg' or _ist_integrationspunkt(eltern, 'math')):
            return nach_html, False
    if k.tag in FREMD_AUSBRUCH or k.tag == 'font' and not {'color', 'face', 'size'}.isdisjoint(k.attrs):
        return 'html', True
    return eltern_ns, False


def namensraeume(elemente):
    """Namensraum (html, svg oder math) je Element wie im Browser, als {id(Element): Namensraum},
    und die Menge (id) der SVG- und MathML-Elemente, die der Browser schon vor ihrem Endtag
    schliesst: bei einem Ausbruch (<svg><p>…) alle bis zum nächsten HTML-Element. Was danach
    folgt, steht im Browser nicht mehr in ihnen."""
    ns, zu = {}, set()
    for k in elemente:
        eltern = k.eltern
        while eltern is not None and id(eltern) in zu:
            eltern = eltern.eltern
        if eltern is None or id(eltern) not in ns:          # Dokumentknoten
            ns[id(k)] = k.tag if k.tag in ('svg', 'math') else 'html'
            continue
        ns[id(k)], ausbruch = _namensraum(eltern, ns[id(eltern)], k)
        while ausbruch and eltern is not None and ns.get(id(eltern), 'html') != 'html' and \
                not _ist_integrationspunkt(eltern, ns[id(eltern)]):
            zu.add(id(eltern))
            eltern = eltern.eltern
    return ns, zu


def _referenzen_wie_browser(text):
    """Zeichenreferenzen im Text wie der Browser auflösen: wie html.unescape, nur bleiben
    Steuer- und Nichtzeichen aus Referenzen (&#1; …) stehen, statt wegzufallen."""
    def ersetze(m):
        ref = m.group()
        if ref[1] != '#':
            return unescape(ref)
        hexa = ref[2] in 'xX'
        ziffern = (ref[3:] if hexa else ref[2:]).rstrip(';').lstrip('0') or '0'
        zahl = int(ziffern, 16 if hexa else 10) if len(ziffern) <= 8 else 0x110000
        if zahl == 0 or 0xD800 <= zahl <= 0xDFFF or zahl > 0x10FFFF:
            return '\ufffd'
        if 0x80 <= zahl <= 0x9F:
            return unescape(f'&#{zahl};')       # wie im Browser nach Windows-1252 (&#128; ist €)
        return chr(zahl)
    return ZEICHENREFERENZ.sub(ersetze, text)


_FREMD_TAG = re.compile(r'<(/?)([A-Za-z][^\t\n\f />]*)')


def _tag_ende(roh, i):
    """Position nach dem «>» eines Tags, dessen Name bei i endet; Werte in Anführungszeichen
    überspringt sie. -1 ohne «>»."""
    nach_gleich = False
    while i < len(roh):
        z = roh[i]
        if z == '>':
            return i + 1
        if nach_gleich and z in '"\'':
            e = roh.find(z, i + 1)
            if e < 0:
                return -1
            i, nach_gleich = e + 1, False
            continue
        if z == '=':
            nach_gleich = True
        elif z not in ' \t\n\f':
            nach_gleich = False
        i += 1
    return -1


def _endtag_schliesst_skript(name, offen):
    """Schliesst das Endtag </name> im Text eines SVG-<script> das Skript, bevor es läuft? offen:
    (Name, Namensraum) der Vorfahren, der nächste zuerst. Ja, wenn der Browser ein Element dieses
    Namens sicher bis dorthin schliesst: in SVG und MathML bis zum ersten HTML-Element, danach ein
    HTML-Element dieses Namens vor dem ersten besonderen Element (HTML_BESONDERE, Integrationspunkte).
    Sonst gilt das Skript als ausgeführt, auch bei </form>, </body>, </html> und </head>, die es
    nicht schliessen: Im Zweifel verlangt die Prüfung lieber einen Hash zu viel als einen zu wenig."""
    if name in ('html', 'head', 'body', 'form'):
        return False
    for tag, ns in offen:
        if ns == 'html':
            break
        if tag == name:
            return True
    for tag, ns in offen:
        if ns == 'html' and tag == name:
            return True
        if tag in (HTML_BESONDERE if ns == 'html' else SVG_HTML_STELLEN if ns == 'svg' else
                   MATHML_TEXT_STELLEN | {'annotation-xml'}):
            return False
    return False


# svg_skripttext: Quelltext nicht sicher bestimmbar
SVG_SKRIPT_UNSICHER = object()


def svg_skripttext(roh, offen):
    """Quelltext eines <script> in SVG wie im Browser, aus seinem rohen Inhalt (Zeilenenden
    schon als LF; offen: (Name, Namensraum) der Vorfahren, der nächste zuerst). Anders als in
    HTML ist er kein Rohtext: Zeichenreferenzen gelten (&gt; ist «>»), <![CDATA[…]]> ist Text,
    Kommentare und Kindelemente samt ihrem Text zählen nicht. None, wenn der Browser das Skript
    nie ausführt: Ein Tag, mit dem er SVG verlässt (<p>, </p>, <div> …), das Endtag eines
    Vorfahren (_endtag_schliesst_skript) oder ein beim </script> noch offenes Kindelement
    schliesst es ohne Ausführung. SVG_SKRIPT_UNSICHER, wenn das Werkzeug den Quelltext nicht
    sicher bestimmen kann: html.parser beendet den Inhalt beim ersten «</script>»; steht dieses
    im Browser in einem Kommentar, in CDATA oder in einem Attributwert, ist es dort Text, und ein
    inneres <script> bildet ein eigenes Skript. Dann endet der Inhalt hier mitten in einem
    Kommentar, CDATA oder Tag, oder ein <script> ist noch offen."""
    teile, kinder, i = [], [], 0
    while i < len(roh):
        j = roh.find('<', i)
        if j < 0:
            j = len(roh)
        if not kinder:
            teile.append(_referenzen_wie_browser(roh[i:j]))
        if j == len(roh):
            break
        if roh.startswith('<!--', j):
            if roh.startswith('>', j + 4) or roh.startswith('->', j + 4):
                i = roh.index('>', j + 4) + 1           # <!--> und <!--->: leerer Kommentar
                continue
            enden = [e for e in (roh.find('-->', j + 4), roh.find('--!>', j + 4)) if e >= 0]
            if not enden:
                return SVG_SKRIPT_UNSICHER
            i = roh.index('>', min(enden)) + 1
            continue
        if roh.startswith('<![CDATA[', j):
            e = roh.find(']]>', j + 9)
            if e < 0:
                return SVG_SKRIPT_UNSICHER
            if not kinder:
                teile.append(roh[j + 9:e])
            i = e + 3
            continue
        m = _FREMD_TAG.match(roh, j)
        if m is None:
            if roh.startswith(('<!', '<?', '</'), j):   # unechter Kommentar bis «>»; «</>» fällt weg
                e = roh.find('>', j)
                if e < 0:
                    return SVG_SKRIPT_UNSICHER
                i = e + 1
            else:                                         # «<» als Text («1 < 2»)
                if not kinder:
                    teile.append('<')
                i = j + 1
            continue
        ende = _tag_ende(roh, m.end())
        if ende < 0:
            return SVG_SKRIPT_UNSICHER
        name = m.group(2).lower()
        in_html = any(x in SVG_HTML_STELLEN for x in kinder)    # etwa in <foreignObject>
        if m.group(1):                                    # Endtag
            if name in kinder:
                del kinder[len(kinder) - 1 - kinder[::-1].index(name):]
            elif not in_html and (name in ('br', 'p') or _endtag_schliesst_skript(name, offen)):
                return None
        elif not in_html and (name in FREMD_AUSBRUCH or name == 'font' and not {
                'color', 'face', 'size'}.isdisjoint(
                t.group(1).lower() for t in _ATTR_ROH.finditer(roh, m.end(), ende))):
            return None
        elif roh[ende - 2] != '/':
            kinder.append(name)
        i = ende
    if kinder:
        return SVG_SKRIPT_UNSICHER if 'script' in kinder else None
    return ''.join(teile)


def ausfuehrbare_inline_skripte(seite):
    """(Element, Quelltext, Typ) je Inline-Skript, das der Browser gegen die CSP prüft: <script>
    ohne src, mit fehlendem, leerem oder JavaScript-type oder einem Typ aus SKRIPT_TYPEN_SONST
    (module, importmap, speculationrules), nicht leer, nicht in <template> oder <noscript>.
    Datenblöcke wie JSON-LD zählen nicht, ein <script> in MathML auch nicht (läuft nie). Ein
    <script> in SVG gilt wie dort im Browser: externe Quelle über href statt src, ohne language
    und nomodule. Der Quelltext ist aufbereitet wie im Browser: Zeilenenden CRLF und CR als LF,
    NUL als U+FFFD, in SVG wie in svg_skripttext. Typ: '' für klassisch, sonst wie im type.
    Quelltext None: ein <script> in SVG, dessen Quelltext das Werkzeug nicht sicher bestimmen
    kann (SVG_SKRIPT_UNSICHER)."""
    ns, zu = namensraeume(seite.elemente)
    for k in seite.elemente:
        if k.tag != 'script' or ns[id(k)] == 'math':
            continue                    # MathML kennt kein script: der Browser führt es nie aus
        vorfahren = [v for v in k.vorfahren() if id(v) not in zu]
        if any(ns[id(v)] == 'html' and v.tag in CSP_OHNE_SKRIPT for v in vorfahren):
            continue
        svg = ns[id(k)] == 'svg'
        if ('href' in k.attrs or 'xlink:href' in k.attrs) if svg else 'src' in k.attrs:
            continue                    # externes Skript
        if 'type' in k.attrs:
            typ = k.attrs['type'] or ''
        else:
            sprache = '' if svg else k.attrs.get('language') or ''
            typ = 'text/' + sprache if sprache else ''
        typ = typ.strip(_HT_LEERRAUM).lower()
        if typ in JS_MIME_TYPEN:
            typ = ''
        elif typ and typ not in SKRIPT_TYPEN_SONST:
            continue
        if not typ and not svg and 'nomodule' in k.attrs:
            continue                    # klassisches Skript, das neue Browser übergehen
        inhalt = k.inhalt_roh()[0].replace('\r\n', '\n').replace('\r', '\n')
        if svg:
            inhalt = svg_skripttext(inhalt, [(v.tag, ns[id(v)]) for v in vorfahren])
            if inhalt is SVG_SKRIPT_UNSICHER:
                yield k, None, typ
                continue
            if inhalt is None:
                continue
        inhalt = inhalt.replace('\x00', '\ufffd')
        if inhalt:
            yield k, inhalt, typ


def pruefe_csp(ctx):
    """Erlaubt jede Content-Security-Policy der .htaccess (aktiv oder auskommentiert) alle
    Inline-Skripte der Seiten, für die sie gilt? Fehlt ein Hash, blockiert der Browser das
    Skript ohne sichtbare Meldung. Aktive CSP: FEHLER; auskommentierte Zeile oder
    Content-Security-Policy-Report-Only (blockiert nichts): WARNUNG. Die Meldung nennt den
    richtigen Hash."""
    ht = ctx.ordner / '.htaccess'
    if not ht.is_file() or not ctx.seiten:
        return
    skripte = {seite.name: list(ausfuehrbare_inline_skripte(seite)) for seite in ctx.seiten}
    zeilen = list(csp_zeilen(ctx.text_von(ht)))
    for seite in ctx.seiten:
        if not any(_csp_gilt_fuer(bloecke, seite.name) for *_, bloecke in zeilen):
            continue
        for k, inhalt, _ in skripte[seite.name]:
            if inhalt is None:
                ctx.b.warnung('Hochladen', seite.name, k.zeile,
                              '<script> in SVG nicht sicher auswertbar: Ein «</script>» steht hier '
                              'im Browser in einem Kommentar, in CDATA oder in einem Attribut, oder '
                              'das Skript enthält ein weiteres <script>. Ob die '
                              'Content-Security-Policy der .htaccess es erlaubt, im Browser prüfen '
                              '(Konsole).')
    for nr, aktiv, nur_melden, wert, bloecke in zeilen:
        fehlend = {}            # Hash -> [Seite:Zeile]
        quelltexte = {}         # Hash -> Quelltext des Skripts
        direktiven, genutzt, vorhanden = [], set(), []
        for direktive, quellen in csp_skript_quellen(wert):
            vorhanden += [q for q in quellen if _CSP_HASH.fullmatch(q) and q not in vorhanden]
            for seite in ctx.seiten:
                if not _csp_gilt_fuer(bloecke, seite.name):
                    continue
                for k, inhalt, typ in skripte[seite.name]:
                    if inhalt is None:
                        continue        # oben schon als WARNUNG gemeldet
                    for q in quellen:
                        if _CSP_HASH.fullmatch(q) and csp_erlaubt([q], inhalt):
                            genutzt.add(q)
                    if not csp_erlaubt(quellen, inhalt, k.attrs.get('nonce'),
                                       typ == 'speculationrules' and direktive != 'default-src'):
                        fehlend.setdefault(csp_hash(inhalt), []).append(f'{seite.name}:{k.zeile}')
                        quelltexte[csp_hash(inhalt)] = inhalt
                        if direktive not in direktiven:
                            direktiven.append(direktive)
        if not fehlend:
            continue
        liste = '; '.join(f'{h} ({", ".join(orte)})' for h, orte in fehlend.items())
        unbenutzt = [q for q in vorhanden if q not in genutzt]
        text = (f'{"Es fehlt" if len(fehlend) == 1 else "Es fehlen"} in {" und ".join(direktiven)}: '
                f'{liste}.' + (f' Zu keinem Skript passt: {", ".join(unbenutzt)}.' if unbenutzt else ''))
        # Ein Hash ohne die «=» am Ende (Füllzeichen): Chromium nimmt ihn an, nach dem CSP-Standard
        # passt er nicht. Der Schweregrad bleibt; die Meldung sagt, was fehlt.
        for q in unbenutzt:
            for inhalt in quelltexte.values():
                h = csp_hash(inhalt, _hash_ohne_fuellzeichen(q)[0])     # im Algorithmus von q
                zahl = h.count('=') - q.count('=')
                if zahl > 0 and _hash_ohne_fuellzeichen(q) == _hash_ohne_fuellzeichen(h):
                    soll = '=' * h.count('=')
                    wie = (f'mit «{"=" * q.count("=")}» statt «{soll}»' if '=' in q else
                           f'ohne {"das" if zahl == 1 else "die"} «{soll}»')
                    text += (f' {q} ist der Hash {h} {wie} am Ende: Chromium führt das Skript '
                             'damit aus, andere Browser können es blockieren. Den Hash mit '
                             f'«{soll}» am Ende schreiben.')
                    break
        if aktiv and not nur_melden:
            ctx.b.fehler('Hochladen', '.htaccess', nr,
                         'Die Content-Security-Policy blockiert Inline-Skripte der Seiten; der '
                         'Browser führt sie ohne sichtbare Meldung nicht aus. ' + text)
        elif aktiv:
            ctx.b.warnung('Hochladen', '.htaccess', nr,
                          'Die Content-Security-Policy-Report-Only meldet Inline-Skripte der '
                          'Seiten als blockiert. ' + text + ' Vor dem Einschalten der CSP nachführen.')
        else:
            ctx.b.warnung('Hochladen', '.htaccess', nr,
                          'Die auskommentierte Content-Security-Policy passt nicht zu den '
                          'Inline-Skripten der Seiten. ' + text + ' Vor dem Einschalten nachführen.')


# ---------------------------------------------------------------------------
# Ablauf
# ---------------------------------------------------------------------------

PRUEFUNGEN = (
    ('Grösse', pruefe_groessen),
    ('Verweise', pruefe_verweise),
    ('Kontakt', pruefe_kontakt),
    ('WhatsApp', pruefe_whatsapp),
    ('Kopf', pruefe_kopf),
    ('Sitemap', pruefe_robots_sitemap),
    ('JSON-LD', pruefe_jsonld),
    ('Platzhalter', pruefe_platzhalter),
    ('Rechtstexte', pruefe_rechtstexte),
    ('Texte', pruefe_texte),
    ('Bilder', pruefe_bilder),
    ('Hochladen', pruefe_hochladen),
    ('CSP', pruefe_csp),
)


def pruefe(ordner, livegang=False):
    """Führt alle Prüfungen aus und gibt (Bericht, Seiten) zurück."""
    bericht = Bericht(livegang)
    ctx = Kontext(ordner, bericht)
    try:
        lade_seiten(ctx)
    except Exception as fehler:
        traceback.print_exc(file=sys.stderr)
        bericht.fehler('Intern', None, None, f'Die Seiten liessen sich nicht einlesen: {fehler}')
        return bericht, ctx.seiten
    for name, pruefung in PRUEFUNGEN:
        try:
            pruefung(ctx)
        except Exception as fehler:
            traceback.print_exc(file=sys.stderr)
            bericht.fehler('Intern', None, None,
                           f'Die Prüfung «{name}» ist abgebrochen: {type(fehler).__name__}: {fehler}')
    return bericht, ctx.seiten


class _Hilfe(argparse.HelpFormatter):
    """Hilfetext auf Deutsch: «Aufruf:» statt «usage:»."""

    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, prefix='Aufruf: ')


class _Parser(argparse.ArgumentParser):
    """Fehlermeldungen der Befehlszeile auf Deutsch."""

    UEBERSETZUNGEN = (('unrecognized arguments', 'unbekannte Angaben'),
                      ('expected one argument', 'erwartet einen Wert'),
                      ('argument --', 'Option --'))

    def error(self, message):
        for englisch, deutsch in self.UEBERSETZUNGEN:
            message = message.replace(englisch, deutsch)
        self.print_usage(sys.stderr)
        self.exit(2, f'{self.prog}: Fehler: {message}\n')


def main(argv=None):
    parser = _Parser(
        prog='pruefen.py',
        formatter_class=_Hilfe,
        add_help=False,
        description='Prüft die Website von T&G ConcretoSwiss vor dem Hochladen. Liest nur, '
                    'ändert nichts und greift nicht aufs Netz zu.',
        epilog='Livegang-Blocker (mit --livegang FEHLER, sonst WARNUNG): offene Rechtstexte '
               '(span.legal-todo), sichtbar genanntes WhatsApp ohne gültigen WhatsApp-Link auf '
               'irgendeiner Seite, WhatsApp-Links ohne Erwähnung von WhatsApp in der '
               'Datenschutzerklärung und eine fehlende oder lückenhafte .htaccess. Offene '
               'Platzhalter sind mit --livegang eine WARNUNG, sonst ein HINWEIS; die '
               'Musterkarten der Referenzen (referenz-muster) im <template> bleiben als Vorlage '
               'verborgen und sind immer nur ein HINWEIS; eine verborgene Muster- oder '
               'Projektkarte ausserhalb davon ist ein FEHLER. '
               'Platzhalterinhalt ausserhalb eines verborgenen Platzhalters (etwa ein Fotoplatz '
               'mit «Foto folgt») ist immer ein FEHLER. '
               'Bei jedem Lauf werden die Hashes (\'sha256-…\') der Content-Security-Policy in '
               'der .htaccess mit den Inline-Skripten der Seiten verglichen. Fehlt einer, ist '
               'das eine WARNUNG mit dem richtigen Hash, solange die Zeile auskommentiert ist '
               'oder als Content-Security-Policy-Report-Only nur meldet, und ein FEHLER, sobald '
               'sie als Content-Security-Policy blockiert. '
               'Rückgabewert: 1 bei mindestens einem FEHLER, sonst 0.')
    parser._optionals.title = 'Optionen'
    parser.add_argument('-h', '--help', action='help', help='diese Hilfe anzeigen und beenden')
    parser.add_argument('--livegang', action='store_true',
                        help='strenger Modus vor dem Hochladen: Livegang-Blocker gelten als FEHLER')
    parser.add_argument('--ordner', metavar='PFAD',
                        help='Website-Ordner (Standard: der Ordner über tools/)')
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(errors='replace')
        except Exception:
            pass
    ordner = Path(args.ordner).resolve() if args.ordner else Path(__file__).resolve().parent.parent
    if not ordner.is_dir():
        parser.error(f'Ordner nicht gefunden: {ordner}')
    bericht, seiten = pruefe(ordner, args.livegang)
    bericht.ausgeben(sys.stdout, ordner, seiten)
    return 1 if bericht.anzahl('FEHLER') else 0


if __name__ == '__main__':
    sys.exit(main())
