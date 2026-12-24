#!/usr/bin/env python3
"""Telefon- und WhatsApp-Nummer in alle Seiten eintragen (nur Python-Standardbibliothek).

Die Seiten tragen für Telefon und WhatsApp Platzhalter:
  <… data-platzhalter="telefon" hidden>          Element, das erst mit der Nummer erscheint
  <a data-kontakt="telefon">                      Link, noch ohne href
  <span data-kontakt-nummer="telefon">…</span>    sichtbare Nummer
dasselbe mit "whatsapp", dazu in index.html das JSON-LD-Objekt HomeAndConstructionBusiness.

Das Werkzeug ändert nur diese Stellen, alles andere bleibt Zeichen für Zeichen gleich:
  - bei den Platzhaltern der eingetragenen Art fällt hidden weg; bei Telefon auch
    data-platzhalter, bei WhatsApp wird daraus die bleibende Kennung data-kontakt-inhalt="whatsapp",
  - Links erhalten href="tel:+41…" bzw. href="https://wa.me/41…"; WhatsApp-Links zudem
    rel="noreferrer" (wie die Instagram-Links), falls sie noch kein rel tragen,
  - die Spans erhalten die Nummer in der Form 0XX XXX XX XX,
  - im JSON-LD steht danach "telephone": "+41 XX XXX XX XX" (direkt nach "email"),
  - mit --ohne-whatsapp fallen alle WhatsApp-Platzhalter samt Inhalt weg, ebenso alle Elemente
    mit data-kontakt-inhalt="whatsapp", also auch WhatsApp-Stellen, die schon eingetragen und
    sichtbar sind (etwa die Absätze in Impressum und Datenschutzerklärung). Diese nennt das
    Werkzeug mit Datei und Zeile.
data-kontakt, data-kontakt-nummer und data-kontakt-inhalt bleiben stehen. Eine Nummer lässt sich
deshalb später mit demselben Befehl ändern, und ein zweiter Lauf mit derselben Nummer ändert nichts.

WhatsApp noch offen? --telefon allein (ohne WhatsApp-Option) lässt die WhatsApp-Plätze verborgen
und vorbereitet; --whatsapp oder --whatsapp-wie-telefon schaltet sie später frei.
--ohne-whatsapp mit --schreiben löscht sie dagegen endgültig: Das Werkzeug kann sie nicht wieder
anlegen. Ein späteres --whatsapp oder --whatsapp-wie-telefon bricht dann mit Exit-Code 2 ab und
schreibt nichts, auch nicht die Telefonnummer. Zurück kommen die Stellen nur aus der
Versionsgeschichte, im Ordner der Website: git log, dann git restore --source=<Commit davor> -- '*.html'.

Widersprüchliche Kennungen meldet das Werkzeug als Warnung mit Datei und Zeile:
  - Trägt ein WhatsApp-Platzhalter schon data-kontakt-inhalt mit einem anderen oder leeren Wert
    (oder das Attribut mehrfach), steht danach genau einmal data-kontakt-inhalt="whatsapp" dort.
  - Ein Platzhalter einer anderen Art (etwa telefon) mit data-kontakt-inhalt="whatsapp" bleibt
    unverändert: Er wird weder freigeschaltet noch von --ohne-whatsapp entfernt.

WhatsApp-Stellen ohne Platzhalter und ohne data-kontakt-inhalt (von Hand eingefügt oder mit einer
älteren Version dieses Werkzeugs freigeschaltet) entfernt --ohne-whatsapp nicht. Es nennt sie als
Warnung mit Datei und Zeile zum Entfernen von Hand: Links und Nummern (data-kontakt,
data-kontakt-nummer), Text und Attribute (href, title, aria-label, alt, content …), die WhatsApp
oder wa.me nennen, und WhatsApp im JSON-LD. Genannt werden auch verborgene Stellen (in <template>,
in einem Element mit hidden, in einem Platzhalter einer anderen Art, in <input type="hidden">),
denn Skripte oder spätere Freischaltungen können sie einblenden; sie tragen den Vermerk
«(verborgen)». tools/pruefen.py bewertet dagegen nur sichtbare Stellen. Erkannt wird «WhatsApp»
in jeder Gross- und Kleinschreibung, mit Leerraum oder Bindestrich zwischen «Whats» und «App», mit
Zeichenreferenzen (&#87;, &shy;, auch doppelt kodiert wie &amp;#87;), mit unsichtbaren Zeichen
(weiches Trennzeichen, Nullbreitenzeichen), in Vollbreite und über Inline-Tags hinweg
(Whats<wbr>App, Whats<span>App</span>), dazu Links auf wa.me, api.whatsapp.com und whatsapp:.
Nicht erkannt werden etwa gleich aussehende Buchstaben anderer Schriften, ein Wort, das ein
Block-Tag teilt (<p>Whats</p><p>App</p>), sowie WhatsApp in Bildern oder in Text, den Skripte
oder Stile erzeugen. Kommentare zählen nicht. Bei gültigem HTML erkennt tools/pruefen.py WhatsApp
nach denselben Regeln (dort WHATSAPP_TEXT). Bei fehlerhaftem HTML (fehlende oder verirrte
Endtags) können die beiden Werkzeuge voneinander und vom Browser abweichen. Bei Änderungen beide
Werkzeuge nachführen.

Ohne --schreiben ist es ein Probelauf: Er zeigt die Änderungen als Diff und schreibt nichts.
Zeilen in Warnungen gelten für die Seite nach dem Schreiben; im Probelauf steht dann «(nach dem
Schreiben)» dabei. Nur die Liste der entfernten WhatsApp-Stellen nennt die Zeile davor.
Bearbeitet werden alle *.html direkt im Ordner der Website (nicht in Unterordnern).

Beispiele (im Ordner der Website; NUMMER durch die bestätigte Nummer ersetzen):
  python3 tools/kontakt_eintragen.py --telefon "NUMMER"
  python3 tools/kontakt_eintragen.py --telefon "NUMMER" --whatsapp-wie-telefon --schreiben
  python3 tools/kontakt_eintragen.py --telefon "NUMMER" --ohne-whatsapp --schreiben
Das erste zeigt im Probelauf, wie nur die Telefonnummer eingetragen würde; WhatsApp bleibt
verborgen und vorbereitet. Das dritte löscht die WhatsApp-Plätze endgültig (siehe oben).

Nummern: Schweizer Festnetz- und Handynummern (Ortsnetze 021 bis 091, auch 058, und Handy 07x),
geschrieben als 0XX XXX XX XX, +41 XX XXX XX XX, 0041 XX XXX XX XX oder +41 (0)XX XXX XX XX, mit
Leerzeichen, Punkten, Schrägstrichen oder Bindestrichen. Unsichtbare Zeichen aus kopierten Nummern
(etwa aus den Kontakten) stören nicht. Abgelehnt werden ausländische Nummern und, bewusst,
Service- und Mehrwertnummern (0800, 084x, 086x, 0878, 090x …): Sie werden anders gruppiert
(0800 XXX XXX), kosten Anrufende teils Geld und taugen nicht für WhatsApp.

Exit-Codes: 0 in Ordnung, 1 eine Seite liess sich nicht bearbeiten oder schreiben,
2 ungültige Angaben (zum Beispiel eine ungültige Nummer oder eine WhatsApp-Nummer, obwohl keine
Seite mehr eine WhatsApp-Stelle hat).
"""
import argparse
import difflib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unicodedata
from bisect import bisect_left
from pathlib import Path
from urllib.parse import unquote

# ---------------------------------------------------------------- Konstanten

# Platzhalter-Arten der Konvention; andere Werte gelten als Tippfehler
ARTEN = ('telefon', 'whatsapp', 'einsatzgebiet', 'ablauf', 'foto', 'referenz-muster', 'schadstoff-hinweis')
# Musterkarten der Referenzen: bleiben als Vorlage verborgen und sind kein offener Platzhalter
# (wie VORLAGEN_ARTEN in tools/pruefen.py)
VORLAGEN = ('referenz-muster',)
NAMEN = {'telefon': 'Telefon', 'whatsapp': 'WhatsApp'}
GESCHAEFT = 'HomeAndConstructionBusiness'

# Bleibende Kennung freigeschalteter Inhalte: Beim Eintragen wird aus data-platzhalter="whatsapp"
# data-kontakt-inhalt="whatsapp". So findet --ohne-whatsapp diese Stellen auch dann, wenn WhatsApp
# schon eingetragen war. Telefon braucht keine Kennung, denn es gibt kein --ohne-telefon; dort
# fallen hidden und data-platzhalter wie bisher ganz weg.
KENNUNG = 'data-kontakt-inhalt'
MIT_KENNUNG = ('whatsapp',)
# WhatsApp in Text und Attributen: der Name in jeder Gross- und Kleinschreibung, auch mit Leerraum
# oder Bindestrich zwischen «Whats» und «App», oder ein Link auf wa.me bzw. www.wa.me (nicht etwa
# «kiwa.media» oder «wa.me.example»). Gesucht wird im normalisierten Text (_normalisieren); dort
# enthalten auch api.whatsapp.com und whatsapp: den Namen.
# Gegenstelle: tools/pruefen.py erkennt WhatsApp nach denselben Regeln (WHATSAPP_TEXT, UNSICHTBAR,
# INLINE_ELEMENTE, _bereinigen, nfkc_zeichen, TextIndex.suchtext). Es importiert dieses Werkzeug
# nicht (es läuft auch allein und mit python3 -I); bei einer Änderung deshalb beide Dateien
# nachführen. Gewollte Abweichung: Nur dieses Werkzeug liest auch %-kodierte Attribute (w%61.me),
# vorsichtshalber (siehe _nennt_whatsapp).
WHATSAPP_BEZUG = re.compile(r'whats[\s\-\u2010\u2011]*app|(?<![\w.-])(?:www\.)?wa\.me(?![\w-]|\.\w)', re.I)
# Zeichenreferenzen wie in html.unescape (&#87; &#x57; &shy; &amp; …, auch ohne Semikolon)
ZEICHENREFERENZ = re.compile(r'&(#[0-9]+;?|#[xX][0-9a-fA-F]+;?|[^\t\n\f <&#;]{1,32};?)')
# Unsichtbare Zeichen, die ein Wort nicht trennen: alle Formatzeichen (Kategorie Cf, darunter das
# weiche Trennzeichen U+00AD und U+200B, U+200C, U+200D, U+2060, U+FEFF), dazu diese hier
# (dieselbe Menge wie UNSICHTBAR in tools/pruefen.py)
UNSICHTBAR = frozenset('\u034f\u115f\u1160\u3164\uffa0' + ''.join(map(chr, range(0xfe00, 0xfe10))))
# Inline-Elemente: Ihre Tags trennen im Text kein Wort (Whats<wbr>App, Whats<span>App</span>);
# dieselbe Liste wie INLINE_ELEMENTE in tools/pruefen.py
INLINE = frozenset('a abbr acronym b bdi bdo big blink cite code data del dfn em font i ins kbd label '
                   'mark nobr q s samp small span strike strong sub sup time tt u var wbr'.split())
TRENNER = '\x00'        # Grenze im Seitentext (Block-Tags): Über sie hinweg passt kein Suchmuster

# Erste Ziffer nach +41: 2 bis 7 (Ortsnetze 021 bis 071, auch 058; Handy 075 bis 079). Mit 8 und 9
# beginnen nur die Ortsnetze 081 (Graubünden) und 091 (Tessin); alle anderen 08x und 09x sind
# Service- und Mehrwertnummern und bewusst ausgeschlossen, siehe oben.
ERSTE_ZIFFER_OK = '234567'
ORTSNETZE_8_9 = ('81', '91')
HANDY = ('75', '76', '77', '78', '79')

LEER = ' \t\n\r\f'      # Leerraum im Sinn von HTML; ein geschütztes Leerzeichen zählt nicht dazu

# Elemente ohne Inhalt und Endtag
LEERE_ELEMENTE = frozenset('area base basefont bgsound br col embed frame hr img input keygen link '
                           'meta param source track wbr'.split())
# Elemente, deren Inhalt reiner Text ist (darin gibt es keine Tags)
ROHTEXT = frozenset('script style xmp iframe noembed noframes textarea title'.split())
FREMD = frozenset(('svg', 'math'))      # dort schliesst «/>» ein Element
# Elemente, deren Endtag weggelassen werden darf
OPTIONALES_ENDE = frozenset('p li dt dd option optgroup rb rt rp rtc tr td th thead tbody tfoot '
                            'colgroup caption'.split())
# Starttags, die ein offenes <p> schliessen
P_SCHLIESSER = frozenset('address article aside blockquote center details dialog dir div dl fieldset '
                         'figcaption figure footer header hgroup main menu nav ol p search section '
                         'summary ul h1 h2 h3 h4 h5 h6 pre listing form li dd dt plaintext table hr '
                         'xmp'.split())
P_GRENZE = frozenset('applet button caption html marquee object table td th template svg math'.split())
# Besondere Elemente (HTML-Standard); ohne address, div und p begrenzen sie die Suche nach <li>, <dt>, <dd>
BESONDERE = frozenset('address applet area article aside base basefont bgsound blockquote body br button '
                      'caption center col colgroup dd details dir div dl dt embed fieldset figcaption '
                      'figure footer form frame frameset h1 h2 h3 h4 h5 h6 head header hgroup hr html '
                      'iframe img input keygen li link listing main marquee menu meta nav noembed '
                      'noframes noscript object ol p param plaintext pre script search section select '
                      'source style summary table tbody td template textarea tfoot th thead title tr '
                      'track ul wbr xmp svg math'.split())
LISTEN_GRENZE = BESONDERE - {'address', 'div', 'p', 'li', 'dd', 'dt'}
# Formatierungselemente: Schliesst ein fremdes Endtag eines davon, setzt der Browser es im nächsten
# Text wieder ein («<li><b hidden>alt</li><li>Text» ist verborgen), ausser das Endtag gehört zu
# einem Marker-Element (MARKER: «<td><b hidden>alt</td><td>Text» ist sichtbar).
FORMATIERUNG = frozenset('a b big code em font i nobr s small strike strong tt u'.split())
MARKER = frozenset('applet caption marquee object td template th'.split())
# Grenzen, über die hinweg ein Endtag kein Element schliesst (HTML-Standard: «in scope»); für die
# Endtags von Tabellenteilen nur html, table und template
BEREICH_GRENZE = frozenset('applet caption html marquee object table td th template foreignobject '
                           'desc mi mo mn ms mtext annotation-xml'.split())
TABELLEN_TEILE = frozenset('caption table tbody td tfoot th thead tr'.split())
UEBERSCHRIFTEN = frozenset('h1 h2 h3 h4 h5 h6'.split())


class NummerFehler(ValueError):
    """Die eingegebene Nummer ist keine gültige Schweizer Festnetz- oder Handynummer."""


class HtmlFehler(Exception):
    """Der Aufbau einer Seite passt nicht; die Seite bleibt dann unverändert."""


# ---------------------------------------------------------------- Nummern

class Nummer:
    """Schweizer Nummer, gespeichert als 9 Ziffern nach +41 (erste Ziffer nicht 0)."""

    def __init__(self, ziffern):
        self.ziffern = ziffern

    def _gruppen(self):
        z = self.ziffern
        return z[:2], z[2:5], z[5:7], z[7:]

    @property
    def anzeige(self):
        """Form für den sichtbaren Text: 0XX XXX XX XX."""
        a, b, c, d = self._gruppen()
        return f'0{a} {b} {c} {d}'

    @property
    def jsonld(self):
        """Form für das JSON-LD: +41 XX XXX XX XX."""
        a, b, c, d = self._gruppen()
        return f'+41 {a} {b} {c} {d}'

    @property
    def tel(self):
        """Link zum Anrufen, E.164 ohne Leerzeichen."""
        return 'tel:+41' + self.ziffern

    @property
    def wa(self):
        """Link zu WhatsApp: nur Ziffern, ohne Plus und ohne führende 0."""
        return 'https://wa.me/41' + self.ziffern


def _ist_trenner(c):
    """Trennzeichen in Nummern: jeder Leerraum, Punkt, Schrägstrich, Binde-, Gedanken- und Minusstriche."""
    return c.isspace() or c in './' or c == '\u2212' or unicodedata.category(c) == 'Pd'


def _zeichen(c):
    """Zeichen für eine Meldung; unsichtbare und ungewöhnliche als U+XXXX."""
    return c if c.isprintable() and not c.isspace() and ord(c) < 0x2000 else f'U+{ord(c):04X}'


def nummer_lesen(eingabe, was='Telefonnummer'):
    """Liest eine Schweizer Nummer und gibt sie als Nummer zurück (sonst NummerFehler)."""
    roh = (eingabe or '').strip()
    # Vollbreite Ziffern und besondere Leerzeichen vereinheitlichen; unsichtbare Formatzeichen
    # (Richtungsmarken U+202A bis U+202E aus kopierten Kontakten, U+200B, U+FEFF) fallen weg
    s = unicodedata.normalize('NFKC', roh)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Cf' and not _ist_trenner(c))
    if not s:
        raise NummerFehler(f'Die {was} ist leer.')
    # «+41 (0)41 …»: die (0) direkt nach der Landesvorwahl fällt weg
    s = re.sub(r'^(\+41|0041)\(0\)', r'\1', s)
    falsch = sorted(set(re.sub(r'[0-9+]', '', s)))
    if falsch:
        raise NummerFehler(f'Die {was} «{roh}» enthält unzulässige Zeichen ({" ".join(map(_zeichen, falsch))}). '
                           'Erlaubt sind Ziffern, ein + am Anfang, Leerzeichen, Punkte, Schrägstriche '
                           'und Bindestriche.')
    if '+' in s[1:]:
        raise NummerFehler(f'Die {was} «{roh}»: Das + darf nur am Anfang stehen.')
    if s.startswith('+') or s.startswith('00'):
        vorwahl = '+41' if s.startswith('+') else '0041'
        if not s.startswith(vorwahl):
            raise NummerFehler(f'Die {was} «{roh}» ist keine Schweizer Nummer. Unterstützt werden nur '
                               'Schweizer Nummern (+41 oder 0041).')
        rest = s[len(vorwahl):]
        if rest.startswith('0'):
            raise NummerFehler(f'Die {was} «{roh}»: Nach {vorwahl} fällt die 0 der Vorwahl weg '
                               f'({vorwahl} 41 … statt {vorwahl} 041 …), oder schreiben Sie +41 (0)41 ….')
        ziffern_gesamt = len(rest)
        soll = '9 Ziffern nach +41'
    elif s.startswith('0'):
        rest = s[1:]
        ziffern_gesamt = len(s)
        soll = '10 Ziffern, geschrieben 0XX XXX XX XX'
    else:
        raise NummerFehler(f'Die {was} «{roh}» muss mit 0 (Vorwahl, z. B. 041 …), +41 oder 0041 beginnen.')
    if len(rest) != 9:
        raise NummerFehler(f'Die {was} «{roh}» hat {ziffern_gesamt} Ziffern. Eine Schweizer Nummer '
                           f'hat {soll}.')
    if rest[0] in '89' and rest[:2] not in ORTSNETZE_8_9:
        raise NummerFehler(f'Die {was} «{roh}» ist eine Service- oder Mehrwertnummer (zum Beispiel 0800, '
                           '084x, 090x). Unterstützt werden Festnetz- und Handynummern (Ortsnetze 021 bis '
                           '091, Handy 07x).')
    if rest[0] not in ERSTE_ZIFFER_OK and rest[:2] not in ORTSNETZE_8_9:
        raise NummerFehler(f'Die {was} «{roh}» hat keine gültige Schweizer Vorwahl '
                           '(Ortsnetze 021 bis 091, Handy 07x).')
    return Nummer(rest)


# ---------------------------------------------------------------- HTML lesen

class Attr:
    """Ein Attribut mit seiner Lage im Text (Name bis Ende des Werts), dem Ende des Namens (nstop)
    und der Lage des Werts."""
    __slots__ = ('name', 'start', 'nstop', 'stop', 'wstart', 'wstop', 'quote', 'wert')


class Tag:
    """Starttag, Endtag, Kommentar oder Sonstiges (<!DOCTYPE …>) mit Lage im Text."""
    __slots__ = ('art', 'name', 'start', 'stop', 'attrs', 'selbst', 'inhalt')

    def __init__(self, art, name, start, stop, attrs=(), selbst=False):
        self.art, self.name, self.start, self.stop = art, name, start, stop
        self.attrs, self.selbst = list(attrs), selbst
        self.inhalt = None          # bei <script> usw.: (start, stop) des Inhalts

    def attr(self, name):
        for a in self.attrs:
            if a.name == name:
                return a
        return None

    def wert(self, name):
        a = self.attr(name)
        return None if a is None else a.wert


# Tagnamen enden wie im Browser nur an Leerraum im Sinn von HTML, «/» oder «>»
_TAGNAME = re.compile(r'[^\t\n\f\r />]*')


def zeile(text, pos):
    return text.count('\n', 0, pos) + 1


def _attribute(text, j):
    """Liest die Attribute eines Tags ab Position j bis zum schliessenden '>'.

    Gibt (attrs, stop, selbstschliessend) zurück oder None, wenn der Text vorher endet.
    Werte in doppelten oder einfachen Anführungszeichen dürfen '>' enthalten.
    """
    n = len(text)
    attrs = []
    while True:
        while j < n and text[j] in LEER:
            j += 1
        if j >= n:
            return None
        if text[j] == '>':
            return attrs, j + 1, False
        if text[j] == '/':
            if text.startswith('/>', j):
                return attrs, j + 2, True
            j += 1
            continue
        a = Attr()
        a.start = j
        j += 1                       # erstes Zeichen gehört immer zum Namen (auch ein '=')
        while j < n and text[j] not in LEER and text[j] not in '/>=':
            j += 1
        a.nstop = j
        a.name = text[a.start:j].lower()
        k = j
        while k < n and text[k] in LEER:
            k += 1
        if k < n and text[k] == '=':
            k += 1
            while k < n and text[k] in LEER:
                k += 1
            if k < n and text[k] in '"\'':
                zu = text.find(text[k], k + 1)
                if zu < 0:
                    return None
                a.quote, a.wstart, a.wstop, j = text[k], k + 1, zu, zu + 1
            else:
                a.quote, a.wstart = '', k
                while k < n and text[k] not in LEER and text[k] != '>':
                    k += 1
                a.wstop = j = k
            a.wert = html.unescape(text[a.wstart:a.wstop])
        else:
            a.quote = a.wstart = a.wstop = None
            a.wert = ''
        a.stop = j
        attrs.append(a)


def tags(text):
    """Alle Tags und Kommentare der Reihe nach, mit Lage im Text.

    Text dazwischen wird übersprungen, ebenso der Inhalt von <script>, <style>, <textarea> und
    <title> (darin gibt es keine Tags). Kommentare können Tags enthalten, die nicht zählen.
    """
    n = len(text)
    i = 0
    liste = []
    while True:
        lt = text.find('<', i)
        if lt < 0 or lt + 1 >= n:
            return liste
        c = text[lt + 1]
        if text.startswith('<!--', lt):
            # «-->» ab lt + 2 suchen, damit auch die kurzen Formen <!--> und <!---> enden wie im
            # Browser; «--!>» beendet einen Kommentar dort ebenfalls
            enden = [(z, z + 3) for z in (text.find('-->', lt + 2),) if z >= 0]
            enden += [(z, z + 4) for z in (text.find('--!>', lt + 4),) if z >= 0]
            stop = min(enden)[1] if enden else n
            liste.append(Tag('kommentar', '', lt, stop))
            i = stop
            continue
        if c in '!?':
            zu = text.find('>', lt + 2)
            stop = n if zu < 0 else zu + 1
            liste.append(Tag('sonst', '', lt, stop))
            i = stop
            continue
        if c == '/':
            d = text[lt + 2] if lt + 2 < n else ''
            if d.isascii() and d.isalpha():
                m = _TAGNAME.match(text, lt + 2)
                r = _attribute(text, m.end())
                if r is None:
                    return liste
                liste.append(Tag('end', m.group().lower(), lt, r[1]))
                i = r[1]
            elif d == '>':
                i = lt + 3                          # «</>» zählt nicht
            else:
                zu = text.find('>', lt + 2)         # «</ …>» gilt als Kommentar
                stop = n if zu < 0 else zu + 1
                liste.append(Tag('sonst', '', lt, stop))
                i = stop
            continue
        if c.isascii() and c.isalpha():
            m = _TAGNAME.match(text, lt + 1)
            name = m.group().lower()
            r = _attribute(text, m.end())
            if r is None:
                return liste
            t = Tag('start', name, lt, r[1], r[0], r[2])
            liste.append(t)
            i = t.stop
            if name in ROHTEXT:
                ende = re.compile(r'</' + re.escape(name) + r'[\t\n\f\r />]', re.I).search(text, t.stop)
                t.inhalt = (t.stop, ende.start() if ende else n)
                if not ende:
                    return liste
                i = ende.start()
            continue
        i = lt + 1                                  # ein '<' im Text, kein Tag


def _implizites_ende(text, pos):
    """Ende eines Elements ohne Endtag: direkt nach dem letzten Zeichen, das kein Leerraum ist."""
    while pos > 0 and text[pos - 1] in LEER:
        pos -= 1
    return pos, pos


def element_ende(text, liste, k):
    """Sucht zum Starttag liste[k] das Ende des Elements.

    Gibt (inhalt_stop, stop) zurück: inhalt_stop ist der Beginn des Endtags, stop die Position
    direkt danach. Berücksichtigt verschachtelte Elemente (auch mit demselben Namen), Elemente
    ohne Endtag (img, br, input …), «/>» in SVG, Kommentare und Skripte. Weggelassene Endtags
    sind nur dort erlaubt, wo HTML sie erlaubt (</li>, </p>, </td> …). Ein verirrtes </body> oder
    </html> schliesst wie im Browser kein Element. Passt etwas nicht zusammen, gibt es einen
    HtmlFehler statt einer Vermutung.
    """
    st = liste[k]
    if st.name in LEERE_ELEMENTE or (st.selbst and st.name in FREMD):
        return st.stop, st.stop
    stapel = [st.name]

    def schliessen(namen, grenzen, t):
        """Schliesst das jüngste offene Element aus namen, wenn keine Grenze dazwischen liegt."""
        for i in range(len(stapel) - 1, -1, -1):
            if stapel[i] in namen:
                for x in stapel[i + 1:]:
                    if x not in OPTIONALES_ENDE:
                        raise HtmlFehler(f'<{x}> ist vor <{t.name}> in Zeile {zeile(text, t.start)} '
                                         'nicht geschlossen.')
                del stapel[i:]
                return
            if stapel[i] in grenzen:
                return

    body_html = None            # erstes verirrtes </body> oder </html>, siehe unten
    for t in liste[k + 1:]:
        if t.art == 'start':
            if t.name in LEERE_ELEMENTE:
                continue
            if t.selbst and (t.name in FREMD or any(x in FREMD for x in stapel)):
                continue
            if t.name == 'li':
                schliessen({'li'}, LISTEN_GRENZE, t)
            elif t.name in ('dt', 'dd'):
                schliessen({'dt', 'dd'}, LISTEN_GRENZE, t)
            elif t.name == 'option' and stapel[-1] == 'option':
                stapel.pop()
            elif t.name == 'optgroup':
                schliessen({'option', 'optgroup'}, {'select', 'datalist'}, t)
            elif t.name == 'tr':
                schliessen({'tr'}, {'table', 'thead', 'tbody', 'tfoot', 'template'}, t)
            elif t.name in ('td', 'th'):
                schliessen({'td', 'th'}, {'tr', 'table', 'template'}, t)
            elif t.name in ('thead', 'tbody', 'tfoot'):
                schliessen({'thead', 'tbody', 'tfoot'}, {'table', 'template'}, t)
            if stapel and t.name in P_SCHLIESSER:
                schliessen({'p'}, P_GRENZE, t)
            if not stapel:
                return _implizites_ende(text, t.start)     # z. B. <li> ohne </li> vor dem nächsten <li>
            stapel.append(t.name)
        elif t.art == 'end':
            if t.name in stapel:
                i = len(stapel) - 1 - stapel[::-1].index(t.name)
                for x in stapel[i + 1:]:
                    if x not in OPTIONALES_ENDE:
                        raise HtmlFehler(f'<{x}> ist vor </{t.name}> in Zeile {zeile(text, t.start)} '
                                         'nicht geschlossen.')
                del stapel[i:]
                if not stapel:
                    return t.start, t.stop
            elif t.name in ('p', 'br'):
                continue                    # </p> ohne <p> und </br> erzeugen nur leere Elemente
            elif t.name in ('body', 'html'):
                # Der Browser übergeht </body> und </html>: Sie schliessen kein Element
                # («<p>Whats</body>App</p>» ist ein Absatz «WhatsApp»)
                body_html = body_html or t
            elif all(x in OPTIONALES_ENDE for x in stapel):
                return _implizites_ende(text, t.start)     # z. B. </ul> nach <li> ohne </li>
            else:
                raise HtmlFehler(f'</{t.name}> in Zeile {zeile(text, t.start)} passt nicht: '
                                 f'<{stapel[-1]}> ist noch offen.')
    if body_html is not None and all(x in OPTIONALES_ENDE for x in stapel):
        # Etwa <p> ohne </p> als Letztes vor </body>: Im Browser reicht es bis ans Ende der Seite;
        # hier endet es vor </body>, damit </body> und </html> nie zum Element gehören
        return _implizites_ende(text, body_html.start)
    raise HtmlFehler(f'Zu <{st.name}> in Zeile {zeile(text, st.start)} fehlt das Endtag.')


def _anwenden(text, aenderungen, schritte=None):
    """Ersetzt die Bereiche (start, stop, neu); sie dürfen sich nicht überlappen.

    schritte (eine Liste) erhält die sortierten Änderungen dieses Schritts. Damit rechnet
    seite_bearbeiten Stellen aus früheren Schritten in den fertigen Text um (_verschieben).
    """
    aenderungen = sorted(aenderungen, key=lambda x: (x[0], x[1]))
    for (a1, b1, _), (a2, _, _) in zip(aenderungen, aenderungen[1:]):
        if a2 < b1:
            raise HtmlFehler(f'Zwei Änderungen überlappen sich in Zeile {zeile(text, a2)}.')
    if schritte is not None:
        schritte.append(aenderungen)
    teile = []
    pos = 0
    for a, b, neu in aenderungen:
        teile.append(text[pos:a])
        teile.append(neu)
        pos = b
    teile.append(text[pos:])
    return ''.join(teile)


def _verschieben(pos, aenderungen):
    """Stelle pos im Text vor den Änderungen (sortiert, aus _anwenden) → dieselbe Stelle danach.
    Liegt pos in einem ersetzten Bereich, zählt der Anfang des Ersatzes."""
    delta = 0
    for a, b, neu in aenderungen:
        if b <= pos:
            delta += len(neu) - (b - a)
        elif a <= pos:
            return a + delta
        else:
            break
    return pos + delta


def platzhalter_art(t):
    return (t.wert('data-platzhalter') or '').strip()


def kennung_widerspruch(t):
    """Art der Kennung (aus MIT_KENNUNG), die ein Platzhalter einer anderen Art trägt, etwa ein
    Telefon-Platzhalter mit data-kontakt-inhalt="whatsapp" (auch als doppeltes Attribut); sonst
    None. Solche Elemente lässt das Werkzeug unverändert, statt zu raten, wozu sie gehören."""
    art = platzhalter_art(t)
    if not art:
        return None
    for a in t.attrs:
        if a.name == KENNUNG and a.wert.strip() in MIT_KENNUNG and a.wert.strip() != art:
            return a.wert.strip()
    return None


def ist_whatsapp_inhalt(t):
    """WhatsApp-Platzhalter oder schon freigeschalteter WhatsApp-Inhalt (Kennung KENNUNG), aber
    kein Platzhalter einer anderen Art (kennung_widerspruch)."""
    if platzhalter_art(t) == 'whatsapp':
        return True
    return (t.wert(KENNUNG) or '').strip() == 'whatsapp' and kennung_widerspruch(t) is None


def _nfkc_zeichen(zeichen):
    """NFKC eines Zeichens, ausser bei freistehenden Akzenten wie «´» (U+00B4) oder «¨»: Ihre
    NFKC-Form beginnt mit einem Leerzeichen und trennte ein Wort. Sie bleiben, wie sie sind.
    Das gilt nicht für Wortzeichen (Buchstaben wie U+037A oder die arabischen Einzelformen
    U+FE70 …): Unverändert würden sie die Wortgrenzen der Suchmuster aufheben («wa.me» + U+037A
    würde nicht erkannt). Dieselbe Regel wie nfkc_zeichen in tools/pruefen.py."""
    n = unicodedata.normalize('NFKC', zeichen)
    return zeichen if len(n) > 1 and n[0] == ' ' and not zeichen.isalnum() else n


def _normalisieren(roh, stellen):
    """Text für die Suche nach WhatsApp: Zeichenreferenzen aufgelöst, und zwar zweimal (also auch
    doppelt kodierte wie &amp;#87;), unsichtbare Zeichen (Kategorie Cf und UNSICHTBAR) weggelassen,
    andere Zeichen ausserhalb von ASCII nach NFKC (vollbreite Buchstaben, geschütztes Leerzeichen;
    freistehende Akzente bleiben, siehe _nfkc_zeichen).

    stellen[i] ist die Herkunft von roh[i] im Quelltext. Gibt (Text, Herkunft je Zeichen) zurück;
    Zeichen aus einer Zeichenreferenz stammen von deren «&».
    """
    for _ in range(2):
        if '&' not in roh:
            break
        teile, neu = [], []
        i = 0
        for m in ZEICHENREFERENZ.finditer(roh):
            teile.append(roh[i:m.start()])
            neu.extend(stellen[i:m.start()])
            ersatz = html.unescape(m.group())      # wie html.unescape für den ganzen Text
            teile.append(ersatz)
            neu.extend([stellen[m.start()]] * len(ersatz))
            i = m.end()
        teile.append(roh[i:])
        neu.extend(stellen[i:])
        roh, stellen = ''.join(teile), neu
    if roh.isascii():
        return roh, list(stellen)
    teile, neu = [], []
    for c, s in zip(roh, stellen):
        if c.isascii():
            teile.append(c)
            neu.append(s)
        elif unicodedata.category(c) != 'Cf' and c not in UNSICHTBAR:
            n = _nfkc_zeichen(c)
            teile.append(n)
            neu.extend([s] * len(n))
    return ''.join(teile), neu


def _normal(wert):
    """wert normalisiert wie der Seitentext, ohne Herkunft."""
    return _normalisieren(wert, [0] * len(wert))[0]


def seitentext(text, liste=None):
    """Text der Seite für die Suche nach WhatsApp: (Text, Herkunft je Zeichen im Quelltext).

    Jedes Stück Text zwischen zwei Tags ist für sich normalisiert (_normalisieren). Kommentare,
    Skripte, Stile und die Tags von Inline-Elementen (INLINE) fehlen, trennen also kein Wort;
    <br> zählt als Leerraum, jedes andere Tag als Grenze (TRENNER). Ein Endtag ohne offenes
    Element gleichen Namens übergeht der Browser («Whats</div>App» zeigt «WhatsApp»), hier also
    auch; nur </p> setzt er als leeren Absatz (Grenze) und </br> als Zeilenumbruch. </body> und
    </html> übergeht er immer, auch mitten im Text; sie fehlen deshalb hier ganz.
    Gezählt wird vereinfacht je Name: Ein Element, das der Browser stillschweigend schliesst,
    gilt hier weiter als offen, sein späteres Endtag also als Grenze. Bei fehlerhaftem HTML kann
    so eine Stelle übersehen werden, die der Browser zeigt.
    """
    if liste is None:
        liste = tags(text)
    zeichen, stellen = [], []
    pos = 0
    offen = {}              # Zahl offener Elemente je Name (ohne leere und Inline-Elemente)

    def stueck(bis):
        z, s = _normalisieren(text[pos:bis], range(pos, bis))
        zeichen.append(z)
        stellen.extend(s)

    for t in liste:
        if t.start > pos:
            stueck(t.start)
        if t.art == 'end' and t.name in ('body', 'html'):
            pass                # übergeht der Browser: kein Element zu, keine Grenze
        elif t.art in ('start', 'end') and t.name not in INLINE and t.name not in ('script', 'style'):
            if t.art == 'start':
                if t.name not in LEERE_ELEMENTE and not (t.selbst and t.name in FREMD):
                    offen[t.name] = offen.get(t.name, 0) + 1
                grenze = True
            elif offen.get(t.name):
                offen[t.name] -= 1
                grenze = True
            else:
                grenze = t.name in ('p', 'br')     # Endtag ohne offenes Element
            if grenze:
                zeichen.append(' ' if t.name == 'br' else TRENNER)
                stellen.append(t.start)
        pos = max(pos, t.stop)
        if t.art == 'start' and t.name in ('script', 'style') and t.inhalt:
            pos = max(pos, t.inhalt[1])
    if pos < len(text):
        stueck(len(text))
    return ''.join(zeichen), stellen


def _ausschnitt(seite, von, bis):
    """Sichtbarer Text aus dem Bereich [von, bis) des Quelltexts mit zusammengefasstem Leerraum
    (seite aus seitentext)."""
    zeichen, stellen = seite
    i, j = bisect_left(stellen, von), bisect_left(stellen, bis)
    return ' '.join(zeichen[i:j].replace(TRENNER, ' ').split())


def _kurz(s, laenge=60):
    """s für eine Meldung: Leerraum (auch Zeilenumbrüche) als ein Leerzeichen, damit jede Meldung
    eine Zeile bleibt, und höchstens laenge Zeichen lang."""
    s = re.sub(r'\s+', ' ', s)
    return s if len(s) <= laenge else s[:laenge - 1].rstrip() + '…'


def _beschreibung(was, inhalt):
    return f'{was} «{_kurz(inhalt)}»' if inhalt else was


# ---------------------------------------------------------------- Änderungen an einer Seite

def whatsapp_entfernen(text):
    """Entfernt jedes Element mit data-platzhalter="whatsapp" oder data-kontakt-inhalt="whatsapp"
    samt Inhalt, also verborgene Platzhalter und schon freigeschaltete WhatsApp-Inhalte. Ein
    Platzhalter einer anderen Art mit data-kontakt-inhalt="whatsapp" bleibt (kennung_widerspruch).

    Bleibt auf der Zeile nur Leerraum übrig, fällt die ganze Zeile weg. Gibt (neuer Text, Anzahl
    entfernter Platzhalter, entfernte freigeschaltete Inhalte) zurück; diese als Liste von (Zeile,
    Beschreibung), die Zeile im Text vor dem Entfernen.
    """
    liste = tags(text)
    bereiche = []
    for k, t in enumerate(liste):
        if t.art == 'start' and ist_whatsapp_inhalt(t):
            bereiche.append((t.start, element_ende(text, liste, k)[1], t))
    aussen = []
    for a, b, t in sorted(bereiche, key=lambda x: x[0]):
        if aussen and a < aussen[-1][1]:
            continue                  # liegt in einem Element, das ohnehin wegfällt
        aussen.append((a, b, t))
    frei = [(a, b, t) for a, b, t in aussen if platzhalter_art(t) != 'whatsapp']
    if frei:
        seite = seitentext(text, liste)
        frei = [(zeile(text, a), _beschreibung(f'<{t.name}>', _ausschnitt(seite, t.stop, b)))
                for a, b, t in frei]
    for a, b, _ in reversed(aussen):
        zs = text.rfind('\n', 0, a) + 1             # Anfang der Zeile mit dem Starttag
        ze = text.find('\n', b)                      # Ende der Zeile mit dem Endtag
        ze = len(text) if ze < 0 else ze
        if not text[zs:a].strip(LEER) and not text[b:ze].strip(LEER):
            text = text[:zs] + text[ze + 1:]
        else:
            text = text[:a] + text[b:]
    return text, len(aussen) - len(frei), frei


def attribute_entfernen(text, t, namen, ausser=None):
    """Änderungen, die die Attribute namen samt Leerraum davor aus dem Starttag t entfernen
    (das Attribut ausser bleibt stehen).

    Folgt nach einem entfernten Attribut direkt (ohne Leerraum) ein weiteres, bleibt ein
    Leerzeichen als Trenner stehen; sonst würde aus <li data-platzhalter="x"class="y"> ein
    <liclass="y">.
    """
    bereiche = []
    for a in t.attrs:
        if a.name not in namen or a is ausser:
            continue
        s = a.start
        while s > t.start and text[s - 1] in LEER:          # samt Leerraum davor
            s -= 1
        if bereiche and s <= bereiche[-1][1]:
            bereiche[-1][1] = a.stop                        # direkt anschliessend: zusammenfassen
        else:
            bereiche.append([s, a.stop])
    return [(s, e, '' if text[e] in LEER or text[e] in '/>' else ' ') for s, e in bereiche]


def platzhalter_freischalten(text, art, hinweise=None, schritte=None):
    """Schaltet jedes Element mit data-platzhalter="<art>" frei: hidden fällt weg.

    Bei den Arten in MIT_KENNUNG (WhatsApp) wird aus dem Namen data-platzhalter die Kennung
    data-kontakt-inhalt; Wert und Anführungszeichen bleiben. Trägt das Element die Kennung schon,
    fällt data-platzhalter ganz weg. Hat die Kennung dort einen anderen oder leeren Wert oder steht
    sie mehrfach da, bleibt nur die erste, mit dem Wert "<art>", und hinweise erhält (Schritt,
    Stelle im Text vor dieser Änderung, Meldung). Bei Telefon fällt data-platzhalter ganz weg. Ein
    Platzhalter mit widersprüchlicher Kennung (kennung_widerspruch) bleibt unverändert.

    Gibt (neuer Text, Zahl der freigeschalteten Elemente) zurück; schritte siehe _anwenden.
    """
    aenderungen = []
    anzahl = 0
    schritt = len(schritte) if schritte is not None else 0
    weg = ('hidden', 'data-platzhalter')
    for t in tags(text):
        if t.art != 'start' or platzhalter_art(t) != art or kennung_widerspruch(t):
            continue
        anzahl += 1
        if art not in MIT_KENNUNG:
            aenderungen += attribute_entfernen(text, t, weg)
            continue
        kennungen = [a for a in t.attrs if a.name == KENNUNG]
        if not kennungen:
            erstes = t.attr('data-platzhalter')
            aenderungen.append((erstes.start, erstes.nstop, KENNUNG))
            aenderungen += attribute_entfernen(text, t, weg, ausser=erstes)
            continue
        erste = kennungen[0]
        falsch = erste.wert.strip() != art
        if falsch and erste.wstart is None:
            aenderungen.append((erste.stop, erste.stop, f'="{art}"'))     # Attribut ohne Wert
        elif falsch:
            aenderungen.append((erste.wstart, erste.wstop, art))         # Anführungszeichen bleiben
        aenderungen += attribute_entfernen(text, t, weg + (KENNUNG,), ausser=erste)
        if (falsch or len(kennungen) > 1) and hinweise is not None:
            hinweise.append((schritt, t.start, _kennung_meldung(t.name, art, kennungen)))
    return _anwenden(text, aenderungen, schritte), anzahl


def _kennung_meldung(name, art, kennungen):
    """Meldung zu einem Platzhalter, dessen Kennung beim Freischalten korrigiert wird."""
    werte = [f'{KENNUNG} ohne Wert' if a.wstart is None else f'{KENNUNG}="{_kurz(a.wert, 30)}"'
             for a in kennungen]
    vorher = werte[0] if len(werte) == 1 else f'{len(werte)}-mal {KENNUNG} ({", ".join(werte)})'
    return (f'Der {NAMEN[art]}-Platzhalter <{name}> trug schon {vorher}. Jetzt steht dort genau einmal '
            f'{KENNUNG}="{art}", damit --ohne-{art} die Stelle später findet.')


def _widerspruch_meldung(t, auftrag):
    """Meldung zu einem Platzhalter mit widersprüchlicher Kennung, der deshalb unverändert bleibt."""
    kennung = kennung_widerspruch(t)
    vorne = (f'Der Platzhalter <{t.name} data-platzhalter="{platzhalter_art(t)}"> trägt zugleich '
             f'{KENNUNG}="{kennung}". ')
    freischalten = platzhalter_art(t) in auftrag.nummern
    entfernen = kennung == 'whatsapp' and auftrag.ohne_whatsapp
    if freischalten and entfernen:
        return (vorne + 'Er bleibt deshalb unverändert, weder freigeschaltet noch entfernt. Bitte von Hand '
                f'klären, ob er zu {NAMEN[kennung]} gehört, und den Befehl noch einmal ausführen.')
    if freischalten:
        return (vorne + f'Er bleibt deshalb verborgen: Freigeschaltet würde --ohne-{kennung} ihn später als '
                f'{NAMEN[kennung]}-Inhalt entfernen. Bitte {KENNUNG} von Hand entfernen (oder den '
                'Platzhalter richtig bezeichnen) und den Befehl noch einmal ausführen.')
    return (vorne + f'--ohne-{kennung} entfernt ihn deshalb nicht. Bitte von Hand klären, ob er zu '
            f'{NAMEN[kennung]} gehört.')


def _melden(datei, warnungen, text, pos, meldung, schritte=None, hinweise=None):
    """Warnung zur Stelle pos in text. Mit hinweise (aus seite_bearbeiten) als (Schritt, Stelle,
    Meldung), damit die Meldung die Zeile im fertigen Text nennt; sonst direkt mit der Zeile in text."""
    if hinweise is not None:
        hinweise.append((len(schritte) if schritte is not None else 0, pos, meldung))
    else:
        warnungen.append(f'{datei}, Zeile {zeile(text, pos)}: {meldung}')


def links_setzen(text, art, href, datei, warnungen, schritte=None, hinweise=None):
    """Setzt href bei jedem <a data-kontakt="<art>">. Gibt (Text, gefunden, geändert) zurück.

    WhatsApp-Links ohne rel erhalten rel="noreferrer", wie die Instagram-Links. Die Platzhalter
    tragen es noch nicht: Ein <a> ohne href, aber mit rel, gilt Suchmaschinen als kaputter Link.
    """
    aenderungen = []
    gefunden = geaendert = 0
    for t in tags(text):
        if t.art != 'start' or (t.wert('data-kontakt') or '').strip() != art:
            continue
        if t.name != 'a':
            _melden(datei, warnungen, text, t.start, f'data-kontakt="{art}" steht an <{t.name}> statt an '
                    '<a>; dort wird kein Link gesetzt.', schritte, hinweise)
            continue
        gefunden += 1
        alt = t.attr('href')
        # Neues kommt vor data-kontakt, meist also direkt nach class
        dk = t.attr('data-kontakt')
        luecke = '' if text[dk.start - 1] in LEER else ' '
        rel = 'rel="noreferrer" ' if art == 'whatsapp' and t.attr('rel') is None else ''
        if alt is None:
            aenderungen.append((dk.start, dk.start, f'{luecke}href="{html.escape(href)}" {rel}'))
        else:
            if alt.wert == href and not rel:
                continue
            if alt.wert != href:
                if alt.quote:
                    aenderungen.append((alt.wstart, alt.wstop, html.escape(href)))
                else:
                    aenderungen.append((alt.start, alt.stop, f'href="{html.escape(href)}"'))
            if rel:
                aenderungen.append((dk.start, dk.start, f'{luecke}{rel}'))
        geaendert += 1
    return _anwenden(text, aenderungen, schritte), gefunden, geaendert


def nummern_setzen(text, art, anzeige, datei, warnungen, schritte=None, hinweise=None):
    """Ersetzt den Inhalt jedes Elements mit data-kontakt-nummer="<art>" durch die Nummer."""
    liste = tags(text)
    aenderungen = []
    gefunden = geaendert = 0
    for k, t in enumerate(liste):
        if t.art != 'start' or (t.wert('data-kontakt-nummer') or '').strip() != art:
            continue
        if t.name in LEERE_ELEMENTE:
            _melden(datei, warnungen, text, t.start, f'data-kontakt-nummer an <{t.name}> kann keinen Text '
                    'aufnehmen.', schritte, hinweise)
            continue
        gefunden += 1
        inhalt_stop = element_ende(text, liste, k)[0]
        if text[t.stop:inhalt_stop] != anzeige:
            aenderungen.append((t.stop, inhalt_stop, anzeige))
            geaendert += 1
    return _anwenden(text, aenderungen, schritte), gefunden, geaendert


# ---------------------------------------------------------------- JSON-LD

class JsonKnoten:
    """Objekt, Liste oder einfacher Wert mit Lage im JSON-Text."""
    __slots__ = ('art', 'start', 'stop', 'wert', 'mitglieder', 'elemente')

    def mitglied(self, schluessel):
        for m in self.mitglieder:
            if m[0] == schluessel:
                return m
        return None


_J_LEER = ' \t\n\r'
_J_STRING = re.compile(r'"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"')
_J_ATOM = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null')


def _j_leer(s, i):
    while i < len(s) and s[i] in _J_LEER:
        i += 1
    return i


def _j_knoten(s, i):
    """Liest einen JSON-Wert ab i; gibt (Knoten, Position danach) zurück."""
    if i >= len(s):
        raise ValueError('JSON endet zu früh')
    k = JsonKnoten()
    k.start = i
    if s[i] in '{[':
        objekt = s[i] == '{'
        k.art = 'objekt' if objekt else 'liste'
        k.mitglieder, k.elemente = [], []
        zu = '}' if objekt else ']'
        i = _j_leer(s, i + 1)
        if i < len(s) and s[i] == zu:
            k.stop = i + 1
            return k, k.stop
        while True:
            if objekt:
                m = _J_STRING.match(s, i)
                if not m:
                    raise ValueError(f'Schlüssel erwartet an Stelle {i}')
                i = _j_leer(s, m.end())
                if i >= len(s) or s[i] != ':':
                    raise ValueError(f'«:» erwartet an Stelle {i}')
                w, i = _j_knoten(s, _j_leer(s, i + 1))
                k.mitglieder.append((json.loads(m.group()), m.start(), w))
            else:
                w, i = _j_knoten(s, i)
                k.elemente.append(w)
            i = _j_leer(s, i)
            if i < len(s) and s[i] == ',':
                i = _j_leer(s, i + 1)
                continue
            if i < len(s) and s[i] == zu:
                k.stop = i + 1
                return k, k.stop
            raise ValueError(f'«,» oder «{zu}» erwartet an Stelle {i}')
    m = (_J_STRING if s[i] == '"' else _J_ATOM).match(s, i)
    if not m:
        raise ValueError(f'unerwartetes Zeichen an Stelle {i}')
    k.art, k.wert, k.stop = 'wert', json.loads(m.group()), m.end()
    return k, k.stop


def json_lesen(s):
    json.loads(s)                     # klare Fehlermeldung bei ungültigem JSON
    k, i = _j_knoten(s, _j_leer(s, 0))
    if _j_leer(s, i) != len(s):
        raise ValueError('Zeichen nach dem JSON-Wert')
    return k


def _objekte(k):
    if k.art == 'objekt':
        yield k
        for _, _, w in k.mitglieder:
            yield from _objekte(w)
    elif k.art == 'liste':
        for e in k.elemente:
            yield from _objekte(e)


def _ist_geschaeft(obj):
    m = obj.mitglied('@type')
    if m is None:
        return False
    w = m[2]
    if w.art == 'wert':
        return w.wert == GESCHAEFT
    return w.art == 'liste' and any(e.art == 'wert' and e.wert == GESCHAEFT for e in w.elemente)


def _ld_skripte(text):
    for t in tags(text):
        if t.art == 'start' and t.name == 'script' and t.inhalt:
            typ = (t.wert('type') or '').split(';')[0].strip().lower()
            if typ == 'application/ld+json':
                yield t


def jsonld_telefon(text, wert, datei, warnungen, schritte=None, hinweise=None):
    """Ergänzt oder ändert "telephone" im Objekt HomeAndConstructionBusiness.

    Fügt den Eintrag direkt nach "email" ein, mit demselben Einzug; alles andere im JSON bleibt
    stehen, wie es ist. Gibt (Text, Liste der Ergebnisse je Objekt) zurück.
    """
    eintrag_wert = json.dumps(wert, ensure_ascii=False)
    aenderungen = []
    ergebnisse = []
    for t in _ld_skripte(text):
        a0 = t.inhalt[0]
        inhalt = text[a0:t.inhalt[1]]
        try:
            baum = json_lesen(inhalt)
        except ValueError as e:
            _melden(datei, warnungen, text, a0, f'Das JSON-LD ist kein gültiges JSON ({e}); "telephone" wurde '
                    'nicht eingetragen.', schritte, hinweise)
            continue
        for obj in _objekte(baum):
            if not _ist_geschaeft(obj):
                continue
            tel = obj.mitglied('telephone')
            if tel is not None:
                w = tel[2]
                if w.art != 'wert' or not isinstance(w.wert, str):
                    warnungen.append(f'{datei}: "telephone" im JSON-LD ist kein einfacher Text; bitte von '
                                     'Hand prüfen.')
                    ergebnisse.append('nicht geändert')
                elif w.wert == wert:
                    ergebnisse.append('unverändert')
                else:
                    aenderungen.append((a0 + w.start, a0 + w.stop, eintrag_wert))
                    ergebnisse.append('geändert')
                continue
            nach = obj.mitglied('email') or (obj.mitglieder[-1] if obj.mitglieder else None)
            if nach is None:
                warnungen.append(f'{datei}: Das Objekt {GESCHAEFT} im JSON-LD ist leer; '
                                 '"telephone" wurde nicht eingetragen.')
                continue
            if nach[0] != 'email':
                warnungen.append(f'{datei}: Im JSON-LD fehlt "email"; "telephone" steht deshalb am Schluss '
                                 'des Objekts.')
            zs = inhalt.rfind('\n', 0, nach[1]) + 1
            einzug = inhalt[zs:nach[1]]
            if einzug.strip(' \t'):
                neu = f', "telephone": {eintrag_wert}'          # Objekt auf einer Zeile
            else:
                neu = f',{_zeilenende(text, a0 + nach[2].stop)}{einzug}"telephone": {eintrag_wert}'
            aenderungen.append((a0 + nach[2].stop, a0 + nach[2].stop, neu))
            ergebnisse.append('ergänzt')
    neu_text = _anwenden(text, aenderungen, schritte)
    if aenderungen:
        # Kontrolle: Das JSON bleibt gültig, und jedes bearbeitete Objekt trägt die neue Nummer
        soll = sum(1 for e in ergebnisse if e in ('unverändert', 'geändert', 'ergänzt'))
        if _mit_nummer(neu_text, wert) != soll:
            raise HtmlFehler('Interner Fehler beim Eintragen ins JSON-LD; die Seite bleibt unverändert.')
    return neu_text, ergebnisse


def _zeilenende(text, pos):
    """Zeilenende der Zeile, in der pos liegt (bei gemischten Dateien zählt die Stelle selbst)."""
    nl = text.find('\n', pos)
    if nl < 0:
        nl = text.rfind('\n', 0, pos)
    if nl < 0:
        return '\r\n' if '\r\n' in text else '\n'
    return '\r\n' if nl > 0 and text[nl - 1] == '\r' else '\n'


def _mit_nummer(text, wert):
    """Zahl der Objekte HomeAndConstructionBusiness, deren "telephone" schon wert ist."""
    anzahl = 0
    for t in _ld_skripte(text):
        try:
            baum = json_lesen(text[t.inhalt[0]:t.inhalt[1]])
        except ValueError:
            continue
        for obj in _objekte(baum):
            m = obj.mitglied('telephone') if _ist_geschaeft(obj) else None
            if m is not None and m[2].art == 'wert' and m[2].wert == wert:
                anzahl += 1
    return anzahl


# ---------------------------------------------------------------- Ablauf

class Auftrag:
    def __init__(self, nummern, ohne_whatsapp):
        self.nummern = nummern                  # {'telefon': Nummer, 'whatsapp': Nummer}
        self.ohne_whatsapp = ohne_whatsapp


def seite_bearbeiten(datei, text, auftrag, warnungen):
    """Wendet alle Änderungen auf den Text einer Seite an; gibt (neuer Text, Bericht) zurück.

    bericht['meldungen'] nennt Warnungen zu einzelnen Stellen als (Zeile, Meldung), die Zeile im
    neuen Text: korrigierte und widersprüchliche Kennungen, data-kontakt an einem anderen Element
    als <a>, data-kontakt-nummer an einem leeren Element, ungültiges JSON-LD.
    """
    bericht = {'entfernt': 0, 'entfernt_frei': [], 'jsonld': [], 'meldungen': []}
    if auftrag.ohne_whatsapp:
        text, bericht['entfernt'], bericht['entfernt_frei'] = whatsapp_entfernen(text)
    schritte = []               # Änderungen je Schritt, um die Stellen der Hinweise umzurechnen
    hinweise = []               # (Schritt, Stelle im Text vor diesem Schritt, Meldung)
    for art, nummer in auftrag.nummern.items():
        text, sichtbar = platzhalter_freischalten(text, art, hinweise, schritte)
        href = nummer.tel if art == 'telefon' else nummer.wa
        text, links, links_neu = links_setzen(text, art, href, datei, warnungen, schritte, hinweise)
        text, spans, spans_neu = nummern_setzen(text, art, nummer.anzeige, datei, warnungen, schritte, hinweise)
        bericht[art] = {'sichtbar': sichtbar, 'links': links, 'links_neu': links_neu,
                        'nummern': spans, 'nummern_neu': spans_neu}
    if 'telefon' in auftrag.nummern:
        text, bericht['jsonld'] = jsonld_telefon(text, auftrag.nummern['telefon'].jsonld, datei, warnungen,
                                                 schritte, hinweise)
    for schritt, pos, meldung in hinweise:
        for aenderungen in schritte[schritt:]:
            pos = _verschieben(pos, aenderungen)
        bericht['meldungen'].append((zeile(text, pos), meldung))
    # Platzhalter mit widersprüchlicher Kennung, die dieser Lauf sonst freigeschaltet oder entfernt
    # hätte: Sie stehen unverändert im neuen Text
    for t in tags(text):
        if t.art != 'start':
            continue
        kennung = kennung_widerspruch(t)
        if kennung and (platzhalter_art(t) in auftrag.nummern or (kennung == 'whatsapp' and auftrag.ohne_whatsapp)):
            bericht['meldungen'].append((zeile(text, t.start), _widerspruch_meldung(t, auftrag)))
    bericht['meldungen'].sort(key=lambda x: x[0])
    return text, bericht


def bestand(text):
    """Platzhalter je Art, die nach der Bearbeitung noch auf der Seite stehen."""
    platzhalter = {}
    for t in tags(text):
        if t.art == 'start' and t.attr('data-platzhalter') is not None:
            art = platzhalter_art(t)
            platzhalter[art] = platzhalter.get(art, 0) + 1
    return platzhalter


def _attributwert(text, a):
    """Wert des Attributs a für die Suche, aus dem Quelltext normalisiert wie der Seitentext."""
    return '' if a.wstart is None else _normal(text[a.wstart:a.wstop])


def _nennt_whatsapp(wert):
    """True, wenn der normalisierte Wert WhatsApp oder wa.me nennt, auch %-kodiert (w%61.me)."""
    if WHATSAPP_BEZUG.search(wert):
        return True
    return '%' in wert and WHATSAPP_BEZUG.search(_normal(unquote(wert))) is not None


def _json_texte(k):
    """(Stelle, Text) für jeden Schlüssel und jeden Textwert im JSON-Baum k."""
    if k.art == 'objekt':
        for schluessel, start, w in k.mitglieder:
            yield start, schluessel
            yield from _json_texte(w)
    elif k.art == 'liste':
        for e in k.elemente:
            yield from _json_texte(e)
    elif isinstance(k.wert, str):
        yield k.start, k.wert


def _jsonld_bezuege(text, t):
    """Stellen im JSON-LD-Skript t, die WhatsApp oder wa.me nennen: Schlüssel und Texte, mit
    aufgelösten JSON-Escapes (\\u0057). Bei ungültigem JSON wird der Inhalt roh durchsucht."""
    a0, a1 = t.inhalt
    try:
        baum = json_lesen(text[a0:a1])
    except (ValueError, RecursionError):
        z, s = _normalisieren(text[a0:a1], range(a0, a1))
        return [s[m.start()] for m in WHATSAPP_BEZUG.finditer(z)]
    return [a0 + pos for pos, wert in _json_texte(baum) if _nennt_whatsapp(_normal(wert))]


def _offen_vor(liste, k):
    """Namen der Elemente, die vor liste[k] geöffnet und noch offen sind, in der Reihenfolge des
    Öffnens. Vereinfacht wie in element_ende: Ein Endtag schliesst bis zum passenden Element,
    <li>, <dd>, <dt>, <td>, <th>, <tr> und die Starttags aus P_SCHLIESSER schliessen ihre
    Vorgänger, eine Überschrift (h1 bis h6) eine unmittelbar offene Überschrift und <button> ein
    offenes <button>; </body> und </html> schliessen nichts."""
    stapel = []

    def schliessen(namen, grenzen):
        for i in range(len(stapel) - 1, -1, -1):
            if stapel[i] in namen:
                del stapel[i:]
                return
            if stapel[i] in grenzen:
                return

    for t in liste[:k]:
        if t.art == 'start':
            if t.name in LEERE_ELEMENTE or t.selbst and (t.name in FREMD or any(x in FREMD for x in stapel)):
                continue
            if t.name == 'li':
                schliessen({'li'}, LISTEN_GRENZE)
            elif t.name in ('dt', 'dd'):
                schliessen({'dt', 'dd'}, LISTEN_GRENZE)
            elif t.name == 'tr':
                schliessen({'tr'}, {'table', 'thead', 'tbody', 'tfoot', 'template'})
            elif t.name in ('td', 'th'):
                schliessen({'td', 'th'}, {'tr', 'table', 'template'})
            if t.name in P_SCHLIESSER:
                schliessen({'p'}, P_GRENZE)
            if t.name in UEBERSCHRIFTEN and stapel and stapel[-1] in UEBERSCHRIFTEN:
                stapel.pop()
            elif t.name == 'button':
                schliessen({'button'}, BEREICH_GRENZE)
            stapel.append(t.name)
        elif t.art == 'end' and t.name in stapel and t.name not in ('body', 'html'):
            del stapel[len(stapel) - 1 - stapel[::-1].index(t.name):]
    return stapel


def _vorfahr_schliesst(x, kette, name, zwischen=()):
    """Schliesst das Endtag </x> eines Vorfahren auch das verborgene Element name? kette: die
    noch offenen Elemente von unterhalb x bis ins Element hinein, mit name; zwischen: die davon
    zwischen x und name. Wie im Browser: </p>, </br>, </body> und </html> zählen hier nicht
    (</p> und </br> erzeugen oft nur ein leeres Element), </form> nimmt nur das Formular weg.
    Ein Formatierungselement setzt der Browser im nächsten Text wieder ein, ausser nach dem
    Endtag eines Marker-Elements oder wenn ein Marker (etwa <td>) dazwischen liegt. Ein
    Endtag eines besonderen Elements (BESONDERE) schliesst nicht über eine Grenze
    (BEREICH_GRENZE) hinweg, jedes andere nicht über ein besonderes Element."""
    if x in ('p', 'br', 'body', 'html', 'form') or (
            name in FORMATIERUNG and x not in MARKER and MARKER.isdisjoint(zwischen)):
        return False
    if x in FORMATIERUNG or x not in BESONDERE:
        return not any(e in BESONDERE for e in kette)
    if x in TABELLEN_TEILE:
        grenzen = {'html', 'table', 'template'}
    else:
        grenzen = BEREICH_GRENZE | ({'ol', 'ul'} if x == 'li' else set())
    return not any(e in grenzen for e in kette)


def _ende_gleicher_art(liste, k):
    """Ende (Position nach dem Endtag) des Elements liste[k] beim nächsten Endtag gleichen Namens
    auf derselben Tiefe, gezählt nur über Tags dieses Namens; None, wenn es keines gibt. Ersatz,
    wenn element_ende am fehlerhaften HTML im Element scheitert; nur für Elemente, deren Endtag
    nicht wegfallen darf (sonst schliesst der Browser sie oft schon früher).

    None auch, wenn vorher das Endtag eines davor geöffneten Elements kommt, das der Browser
    auch über dieses Element hinweg schliesst (_vorfahr_schliesst): «<section><div hidden>alt
    </section><p>…</p></div>» zeigt den Absatz. Ein Endtag, das zu gar keinem offenen Element
    passt, übergeht er dagegen."""
    name, tiefe = liste[k].name, 0
    vorher = _offen_vor(liste, k)
    innen = []                  # im Element geöffnete Elemente anderen Namens
    for t in liste[k + 1:]:
        if t.art == 'start':
            if t.name == name:
                if not (t.selbst and name in FREMD):
                    tiefe += 1
            elif t.name not in LEERE_ELEMENTE and not (t.selbst and (
                    t.name in FREMD or any(x in FREMD for x in vorher + [name] + innen))):
                innen.append(t.name)
        elif t.art == 'end':
            if t.name == name:
                if not tiefe:
                    return t.stop
                tiefe -= 1
            elif t.name in innen:
                del innen[len(innen) - 1 - innen[::-1].index(t.name):]
            elif t.name in vorher:
                i = len(vorher) - 1 - vorher[::-1].index(t.name)
                if _vorfahr_schliesst(t.name, vorher[i + 1:] + [name] + innen, name, vorher[i + 1:]):
                    return None
    return None


def _p_ende_im_browser(liste, k):
    """Wo der Browser das <p> liste[k] schliesst, wenn element_ende an fehlerhaftem HTML darin
    scheitert (etwa <p hidden>alt <span>x <div>…): am Anfang des nächsten Starttags aus
    P_SCHLIESSER oder am Ende von </p>. None, wenn sich das ohne den ganzen Baum nicht sicher
    sagen lässt (ein Element aus P_GRENZE, FREMD oder <select> im Absatz, ein Endtag, das zu
    keinem Element im Absatz gehört)."""
    offen = []
    for t in liste[k + 1:]:
        if t.art == 'start':
            if t.name in P_SCHLIESSER:
                return t.start
            if t.name in LEERE_ELEMENTE:
                continue
            if t.name in P_GRENZE or t.name in FREMD or t.name == 'select':
                return None
            offen.append(t.name)
        elif t.art == 'end':
            if t.name in offen:
                del offen[len(offen) - 1 - offen[::-1].index(t.name):]
            elif t.name == 'p':
                return t.stop
            elif t.name not in ('br', 'body', 'html'):
                return None
    return None


def verborgene_bereiche(text, liste):
    """Lage (Anfang, Ende) der Elemente, deren Inhalt der Browser nicht zeigt: <template>,
    Elemente mit hidden und Platzhalter (data-platzhalter), wie sichtbar_live() in tools/pruefen.py,
    dazu <input type="hidden">. Enthält ein solches Element fehlerhaftes HTML, an dem element_ende
    scheitert, reicht es bei Elementen mit Pflicht-Endtag (div, section …) bis zum nächsten Endtag
    gleichen Namens auf derselben Tiefe (_ende_gleicher_art), ausser ein Endtag eines davor
    geöffneten Elements kommt vorher (etwa </section> um ein <div hidden>). Ein <p> endet dann,
    wo der Browser es schliesst (_p_ende_im_browser); andere Elemente, deren Endtag wegfallen darf
    (li, td …), ein <p>, bei dem das unsicher ist, und Elemente mit einem solchen Endtag eines
    Vorfahren gelten nur mit ihrem Starttag als verborgen. Im Zweifel nennt whatsapp_bezuege eine
    Stelle also ohne «(verborgen)»."""
    bereiche = []
    for k, t in enumerate(liste):
        if t.art != 'start' or not (
                t.name == 'template' or t.attr('hidden') is not None
                or t.attr('data-platzhalter') is not None
                or (t.name == 'input' and (t.wert('type') or '').strip().lower() == 'hidden')):
            continue
        try:
            stop = element_ende(text, liste, k)[1]
        except HtmlFehler:
            if t.name == 'p':
                stop = _p_ende_im_browser(liste, k) or t.stop
            elif t.name in OPTIONALES_ENDE:
                stop = t.stop
            else:
                stop = _ende_gleicher_art(liste, k) or t.stop
        bereiche.append((t.start, stop))
    return bereiche


def whatsapp_bezuege(text):
    """WhatsApp-Stellen, die nach --ohne-whatsapp noch auf der Seite stehen, als Liste von
    (Zeile, Beschreibung), je Zeile ein Eintrag.

    Gefunden werden Links und Nummern (data-kontakt, data-kontakt-nummer="whatsapp"), Elemente
    mit einem Attribut, das WhatsApp oder wa.me nennt (href, title, aria-label, alt, content,
    data-kontakt-inhalt mit anderer Schreibweise …), Text, der WhatsApp nennt, und WhatsApp im
    JSON-LD (Schlüssel und Texte). Gesucht wird im normalisierten Text (seitentext, _normalisieren):
    Zeichenreferenzen aufgelöst, unsichtbare Zeichen entfernt, über Inline-Tags hinweg. Kommentare,
    Skripte und Stile zählen nicht. Was in einem schon genannten Element steht, erscheint nicht
    noch einmal. Die Zeile ist die des Fundes: bei Text die seines ersten Zeichens (bei einer
    Zeichenreferenz die ihres «&»), bei einem Attribut die des Attributs.

    Auch verborgene Stellen zählen (verborgene_bereiche: <template>, hidden, Platzhalter einer
    anderen Art, <input type="hidden">), denn Skripte oder spätere Freischaltungen können sie
    einblenden. Ihre Beschreibung endet mit « (verborgen)».
    """
    liste = tags(text)
    seite = seitentext(text, liste)
    verborgen = verborgene_bereiche(text, liste)
    funde = []                  # (Position, Beschreibung, verborgen)
    genannt = []                # Lage der schon genannten Elemente

    def in_genanntem(pos):
        return any(a <= pos < b for a, b in genannt)

    def ist_verborgen(pos):
        return any(a <= pos < b for a, b in verborgen)

    for k, t in enumerate(liste):
        if t.art != 'start' or in_genanntem(t.start):
            continue
        ort = t.start
        if (t.wert('data-kontakt') or '').strip() == 'whatsapp':
            was = 'Link' if t.name == 'a' else f'<{t.name} data-kontakt="whatsapp">'
        elif (t.wert('data-kontakt-nummer') or '').strip() == 'whatsapp':
            was = 'Nummer'
        else:
            # Ein übrig gebliebener Platzhalter (etwa ein Tippfehler) ist verborgen und wird
            # schon als unbekannter Platzhalter gemeldet
            for attr in t.attrs:
                wert = _attributwert(text, attr) if attr.name != 'data-platzhalter' else ''
                if _nennt_whatsapp(wert):
                    break
            else:
                continue
            ort = attr.start
            was = f'<{t.name} {attr.name}="{_kurz(wert, 40)}">'
        try:
            stop = element_ende(text, liste, k)[1]
        except HtmlFehler:
            stop = t.stop
        genannt.append((t.start, stop))
        funde.append((ort, _beschreibung(was, _ausschnitt(seite, t.stop, stop)), ist_verborgen(t.start)))
    zeichen, stellen = seite
    for m in WHATSAPP_BEZUG.finditer(zeichen):
        pos = stellen[m.start()]
        if in_genanntem(pos):
            continue
        zs = text.rfind('\n', 0, pos) + 1
        ze = text.find('\n', stellen[m.end() - 1])
        ze = len(text) if ze < 0 else ze
        funde.append((pos, _beschreibung('Text', _ausschnitt(seite, zs, ze)), ist_verborgen(pos)))
    for t in _ld_skripte(text):
        for pos in _jsonld_bezuege(text, t):
            funde.append((pos, 'JSON-LD nennt WhatsApp', ist_verborgen(t.start)))
    je_zeile = {}
    for pos, was, versteckt in sorted(funde, key=lambda f: f[0]):
        if versteckt:
            was += ' (verborgen)'
        eintraege = je_zeile.setdefault(zeile(text, pos), [])
        if was not in eintraege:
            eintraege.append(was)
    return [(z, ', '.join(eintraege)) for z, eintraege in je_zeile.items()]


def hat_whatsapp_stelle(text):
    """True, wenn die Seite eine Stelle hat, an der dieses Werkzeug WhatsApp eintragen kann: einen
    WhatsApp-Platzhalter oder freigeschalteten WhatsApp-Inhalt (ist_whatsapp_inhalt), einen Link
    <a data-kontakt="whatsapp"> oder ein Element mit data-kontakt-nummer="whatsapp"."""
    for t in tags(text):
        if t.art != 'start':
            continue
        if (ist_whatsapp_inhalt(t)
                or (t.name == 'a' and (t.wert('data-kontakt') or '').strip() == 'whatsapp')
                or (t.name not in LEERE_ELEMENTE
                    and (t.wert('data-kontakt-nummer') or '').strip() == 'whatsapp')):
            return True
    return False


def _mehrzahl(n, einzahl, mehrzahl):
    return f'{n} {einzahl if n == 1 else mehrzahl}'


def bericht_text(b, auftrag):
    """Kurzer Bericht für eine Seite: (was geändert wird, was schon stimmt)."""
    neu, aktuell = [], []
    teile = []
    if b['entfernt']:
        teile.append(f'{b["entfernt"]} Platzhalter')
    if b['entfernt_frei']:
        teile.append(_mehrzahl(len(b['entfernt_frei']), 'freigeschaltete Stelle', 'freigeschaltete Stellen'))
    if teile:
        neu.append('WhatsApp ' + ' und '.join(teile) + ' entfernt')
    for art in auftrag.nummern:
        x = b[art]
        teile = []
        if x['sichtbar']:
            teile.append(f'{x["sichtbar"]} Platzhalter sichtbar')
        if x['links_neu']:
            teile.append(_mehrzahl(x['links_neu'], 'Link', 'Links') + ' gesetzt')
        if x['nummern_neu']:
            teile.append(_mehrzahl(x['nummern_neu'], 'Nummer', 'Nummern') + ' eingesetzt')
        if teile:
            neu.append(f'{NAMEN[art]} ' + ', '.join(teile))
        teile = []
        if x['links'] > x['links_neu']:
            teile.append(_mehrzahl(x['links'] - x['links_neu'], 'Link', 'Links'))
        if x['nummern'] > x['nummern_neu']:
            teile.append(_mehrzahl(x['nummern'] - x['nummern_neu'], 'Nummer', 'Nummern'))
        if teile:
            aktuell.append(f'{NAMEN[art]} ' + ', '.join(teile))
    for e in b['jsonld']:
        if e == 'unverändert':
            aktuell.append('JSON-LD telephone')
        else:
            neu.append(f'JSON-LD telephone {e}')
    return neu, aktuell


def _zeilen(text):
    teile = text.split('\n')
    zeilen = [z + '\n' for z in teile[:-1]]
    if teile[-1]:
        zeilen.append(teile[-1])
    return zeilen


def diff_ausgeben(name, alt, neu):
    for z in difflib.unified_diff(_zeilen(alt), _zeilen(neu), f'a/{name}', f'b/{name}', n=2):
        if not z.endswith('\n'):
            z += '\n\\ No newline at end of file\n'
        sys.stdout.write(z)


def git_offen(ordner, namen):
    """Namen der Dateien, die laut git noch nicht committete Änderungen haben (ohne git: keine)."""
    offen = []
    for name in namen:
        try:
            r = subprocess.run(['git', '--no-optional-locks', 'status', '--porcelain', '--', name],
                               cwd=str(ordner), capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            return []
        if r.returncode != 0:
            return []                   # kein git-Repository
        if r.stdout.strip():
            offen.append(name)
    return offen


class _Hilfe(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, 'Aufruf: ')

    def _split_lines(self, text, width):
        # Optionen wie --ohne-whatsapp nicht am Bindestrich umbrechen
        return textwrap.wrap(' '.join(text.split()), width, break_on_hyphens=False)


class _Parser(argparse.ArgumentParser):
    """argparse mit deutschen Fehlermeldungen (die häufigsten werden übersetzt)."""
    UEBERSETZUNG = [
        (r'unrecognized arguments: (.*)', r'unbekannte Angaben: \1'),
        (r'the following arguments are required: (.*)', r'Es fehlt: \1'),
        (r'argument (\S+): expected one argument', r'Bei \1 fehlt der Wert.'),
        (r'argument (\S+): expected at least one argument', r'Bei \1 fehlt der Wert.'),
        (r'argument (\S+): not allowed with argument (\S+)', r'\1 und \2 schliessen sich aus.'),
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


def _parser():
    ap = _Parser(description=__doc__, formatter_class=_Hilfe, add_help=False)
    ap._optionals.title = 'Optionen'
    ap.add_argument('-h', '--help', action='help', help='diese Hilfe anzeigen und beenden')
    ap.add_argument('--telefon', metavar='NUMMER',
                    help='Telefonnummer in der Form 0XX XXX XX XX (weitere Schreibweisen oben); allein, '
                         'ohne WhatsApp-Option, bleiben die WhatsApp-Plätze verborgen und vorbereitet')
    ap.add_argument('--whatsapp', metavar='NUMMER',
                    help='WhatsApp-Nummer eintragen; Exit-Code 2, wenn keine Seite mehr eine '
                         'WhatsApp-Stelle hat (nach --ohne-whatsapp)')
    ap.add_argument('--whatsapp-wie-telefon', action='store_true',
                    help='für WhatsApp dieselbe Nummer wie bei --telefon verwenden; Exit-Code 2 wie '
                         'bei --whatsapp')
    ap.add_argument('--ohne-whatsapp', action='store_true',
                    help='alle WhatsApp-Platzhalter und freigeschalteten WhatsApp-Inhalte '
                         '(data-kontakt-inhalt="whatsapp") samt Inhalt entfernen; mit --schreiben '
                         'endgültig, zurück nur aus der Versionsgeschichte (siehe oben). Andere '
                         'WhatsApp-Stellen nennt es zum Entfernen von Hand, verborgene mit '
                         '«(verborgen)» (was es dabei erkennt und was nicht, steht oben)')
    ap.add_argument('--schreiben', action='store_true',
                    help='Änderungen wirklich schreiben (ohne: Probelauf mit Diff)')
    ap.add_argument('--ordner', default=str(Path(__file__).resolve().parent.parent),
                    help='Ordner der Website (Standard: der Ordner über tools/)')
    return ap


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(errors='backslashreplace')
        except AttributeError:
            pass
    ap = _parser()
    args = ap.parse_args(argv)
    wa_optionen = [o for o, an in (('--whatsapp', args.whatsapp is not None),
                                   ('--whatsapp-wie-telefon', args.whatsapp_wie_telefon),
                                   ('--ohne-whatsapp', args.ohne_whatsapp)) if an]
    if args.telefon is None and not wa_optionen:
        ap.error('Bitte --telefon und/oder eine WhatsApp-Option angeben '
                 '(--whatsapp, --whatsapp-wie-telefon oder --ohne-whatsapp).')
    if len(wa_optionen) > 1:
        ap.error(f'Bitte nur eine WhatsApp-Option angeben, nicht {" und ".join(wa_optionen)}.')
    if args.whatsapp_wie_telefon and args.telefon is None:
        ap.error('--whatsapp-wie-telefon braucht --telefon.')

    nummern = {}
    try:
        if args.telefon is not None:
            nummern['telefon'] = nummer_lesen(args.telefon, 'Telefonnummer')
        if args.whatsapp is not None:
            nummern['whatsapp'] = nummer_lesen(args.whatsapp, 'WhatsApp-Nummer')
        elif args.whatsapp_wie_telefon:
            nummern['whatsapp'] = nummern['telefon']
    except NummerFehler as e:
        print(f'Fehler: {e}', file=sys.stderr)
        return 2

    ordner = Path(args.ordner)
    try:                        # auch is_dir bricht bei zu langen Namen oder fehlenden Rechten ab
        if not ordner.is_dir():
            print(f'Fehler: Den Ordner {ordner} gibt es nicht.', file=sys.stderr)
            return 2
        dateien = sorted(p for p in ordner.glob('*.html') if p.is_file())
    except OSError as e:
        print(f'Fehler: Der Ordner {ordner} lässt sich nicht lesen ({e}).', file=sys.stderr)
        return 2
    if not dateien:
        print(f'Fehler: Im Ordner {ordner} liegen keine HTML-Dateien.', file=sys.stderr)
        return 2

    auftrag = Auftrag(nummern, args.ohne_whatsapp)
    if 'telefon' in nummern:
        n = nummern['telefon']
        print(f'Telefon:   {n.anzeige}   (Link {n.tel}, JSON-LD "{n.jsonld}")')
    if 'whatsapp' in nummern:
        n = nummern['whatsapp']
        print(f'WhatsApp:  {n.anzeige}   (Link {n.wa})')
    elif args.ohne_whatsapp:
        print('WhatsApp:  wird entfernt (--ohne-whatsapp)')
    else:
        print('WhatsApp:  bleibt, wie es ist')
    print()

    warnungen = []
    fehler = []
    ergebnisse = []
    for pfad in dateien:
        try:
            roh = pfad.read_bytes()
        except OSError as e:
            fehler.append(f'{pfad.name} lässt sich nicht lesen ({e}).')
            continue
        try:
            alt = roh.decode('utf-8')
        except UnicodeDecodeError as e:
            fehler.append(f'{pfad.name}: keine gültige UTF-8-Datei ({e}).')
            continue
        try:
            neu, bericht = seite_bearbeiten(pfad.name, alt, auftrag, warnungen)
        except HtmlFehler as e:
            fehler.append(f'{pfad.name}: {e}')
            continue
        ergebnisse.append((pfad, roh, alt, neu, bericht))

    if fehler:
        for f in fehler:
            print(f'Fehler: {f}', file=sys.stderr)
        print('Es wurde nichts geschrieben. Bitte die genannten Stellen prüfen.', file=sys.stderr)
        return 1

    # WhatsApp-Nummer, aber keine Seite hat noch eine WhatsApp-Stelle: Die Plätze wurden wohl mit
    # --ohne-whatsapp gelöscht. Dann nichts schreiben, auch nicht die Telefonnummer, damit der Fehler
    # nicht in einem halb erledigten Lauf untergeht.
    if 'whatsapp' in nummern and not any(hat_whatsapp_stelle(alt) for _, _, alt, _, _ in ergebnisse):
        option = '--whatsapp-wie-telefon' if args.whatsapp_wie_telefon else '--whatsapp NUMMER'
        print(f'Fehler: Keine Seite hat eine Stelle für WhatsApp (keinen WhatsApp-Platzhalter, keinen '
              f'freigeschalteten WhatsApp-Inhalt mit {KENNUNG}="whatsapp", keinen Link mit '
              'data-kontakt="whatsapp" und keine Nummer mit data-kontakt-nummer="whatsapp"). '
              'Wahrscheinlich wurden die WhatsApp-Stellen mit --ohne-whatsapp entfernt. Das ist '
              'endgültig: Dieses Werkzeug kann sie nicht wieder anlegen.\n'
              'Zurück kommen sie nur aus der Versionsgeschichte, im Ordner der Website:\n'
              "    git log --oneline -- '*.html'\n"
              "    git restore --source=<Commit davor> -- '*.html'\n"
              '<Commit davor> ist in der Liste von git log der Eintrag unter dem Commit, der den Lauf '
              'mit --ohne-whatsapp enthält (oder kurz: <jener Commit>~1). Das setzt alle Seiten auf '
              'jenen Stand zurück; spätere Änderungen an den Seiten danach mit git diff prüfen und '
              'wieder einfügen. Ist der Lauf noch nicht committet (auch wenn schon mit git add '
              "vorgemerkt): git restore --source=HEAD --staged --worktree -- '*.html'; das verwirft "
              'aber auch alle anderen nicht committeten Änderungen an den Seiten.\n'
              + ('Es wurde nichts geschrieben, auch nicht die Telefonnummer. Nur die Telefonnummer '
                 f'eintragen: denselben Befehl ohne {option}.' if 'telefon' in nummern
                 else 'Es wurde nichts geschrieben.'), file=sys.stderr)
        return 2

    # Hinweise über alle Seiten
    for art in nummern:
        if not any(b[art]['sichtbar'] or b[art]['links'] or b[art]['nummern'] for *_, b in ergebnisse):
            # Bei WhatsApp gibt es hier nur noch freigeschaltete Inhalte ohne Link und Nummer
            zusatz = (f' Es gibt nur freigeschaltete WhatsApp-Inhalte ({KENNUNG}="whatsapp") ohne Link '
                      'und ohne Nummer.' if art == 'whatsapp' else '')
            warnungen.append(f'Keine Stellen für {NAMEN[art]} gefunden (data-platzhalter, data-kontakt oder '
                             f'data-kontakt-nummer="{art}").{zusatz}')
    if 'telefon' in nummern and not any(b['jsonld'] for *_, b in ergebnisse):
        warnungen.append(f'Kein JSON-LD-Objekt {GESCHAEFT} gefunden; "telephone" wurde nicht eingetragen.')
    if 'whatsapp' in nummern and nummern['whatsapp'].ziffern[:2] not in HANDY:
        warnungen.append('Die WhatsApp-Nummer ist keine Handynummer (075 bis 079). Das geht nur, wenn sie '
                         'bei WhatsApp Business eingerichtet ist.')
    uebrige = {}
    wa_reste = []                   # Seiten, auf denen nach --ohne-whatsapp noch WhatsApp steht
    for pfad, _, alt, neu, b in ergebnisse:
        for art, anzahl in bestand(neu).items():
            if art not in ARTEN:
                warnungen.append(f'{pfad.name}: unbekannter Platzhalter data-platzhalter="{art}" '
                                 f'(erlaubt: {", ".join(ARTEN)}).')
            elif art not in ('telefon', 'whatsapp') and art not in VORLAGEN:
                uebrige[art] = uebrige.get(art, 0) + anzahl
        # Zeilen im neuen Text: nach dem Schreiben bzw. im Probelauf so, wie sie es danach wären
        nachher = ' (nach dem Schreiben)' if neu != alt and not args.schreiben else ''
        for z, meldung in b['meldungen']:
            warnungen.append(f'{pfad.name}, Zeile {z}{nachher}: {meldung}')
        if not args.ohne_whatsapp:
            continue
        stellen = whatsapp_bezuege(neu)
        if stellen:
            wa_reste.append(pfad.name)
            wann = ' (Zeilen nach dem Schreiben)' if neu != alt and not args.schreiben else ''
            verborgen = any('(verborgen)' in was for _, was in stellen)
            warnungen.append(f'{pfad.name}: WhatsApp-Stellen ausserhalb eines Platzhalters{wann}. '
                             '--ohne-whatsapp entfernt nur Platzhalter und freigeschaltete Inhalte '
                             f'({KENNUNG}="whatsapp"); diese Stellen bitte von Hand entfernen, samt '
                             'umgebenden Elementen, die dadurch leer werden (etwa <li> oder <div>):'
                             + ''.join(f'\n    Zeile {z}: {was}' for z, was in stellen)
                             + ('\n    «(verborgen)»: im Browser nicht sichtbar (in <template>, unter '
                                'hidden, in einem Platzhalter einer anderen Art oder in <input '
                                'type="hidden">); Skripte oder eine spätere Freischaltung können '
                                'sie aber einblenden.' if verborgen else ''))
    if args.ohne_whatsapp and not any(b['entfernt'] or b['entfernt_frei'] for *_, b in ergebnisse):
        if wa_reste:
            print('Hinweis: Keine WhatsApp-Platzhalter gefunden und keine freigeschalteten WhatsApp-Inhalte '
                  f'({KENNUNG}="whatsapp"). WhatsApp steht aber noch auf den Seiten (siehe Warnungen); '
                  'sie wurden wohl von Hand oder mit einer älteren Version dieses Werkzeugs bearbeitet.')
        else:
            print('Hinweis: Keine WhatsApp-Platzhalter gefunden (schon entfernt?).')
    wa_rest = (f'WhatsApp steht noch auf {_mehrzahl(len(wa_reste), "Seite", "Seiten")} '
               '(siehe Warnungen). Diese Stellen bitte von Hand entfernen.')

    geaendert = [(p, roh, alt, neu, b) for p, roh, alt, neu, b in ergebnisse if neu != alt]
    if not args.schreiben:
        for p, _, alt, neu, _ in geaendert:
            diff_ausgeben(p.name, alt, neu)
            print()

    breite = max(len(p.name) for p, *_ in ergebnisse)
    # Seiten ohne Stellen: genannt werden die Arten, um die es in diesem Lauf geht
    arten = [NAMEN[art] for art in ('telefon', 'whatsapp')
             if art in nummern or (art == 'whatsapp' and args.ohne_whatsapp)]
    keine = 'keine ' + '- und '.join(arten) + '-Stellen'        # «keine Telefon- und WhatsApp-Stellen»
    print('Zusammenfassung' + ('' if args.schreiben else ' (Probelauf, nichts geschrieben)') + ':')
    for p, _, alt, neu, b in ergebnisse:
        neu_teile, aktuell = bericht_text(b, auftrag)
        rest = ''                       # nach --ohne-whatsapp noch WhatsApp auf der Seite
        if p.name in wa_reste:
            rest = ('noch WhatsApp-Stellen ausserhalb von Platzhaltern (siehe Warnungen)'
                    if b['entfernt'] or b['entfernt_frei'] else
                    'keine WhatsApp-Platzhalter, aber WhatsApp-Stellen (siehe Warnungen)')
        if neu_teile or aktuell:
            if neu_teile:
                text = '; '.join(neu_teile) + (f' (schon aktuell: {"; ".join(aktuell)})' if aktuell else '')
            else:
                text = 'bereits aktuell: ' + '; '.join(aktuell)
            text += '; ' + rest if rest else ''
        elif rest:
            text = ('keine Telefon-Stellen und ' if 'telefon' in nummern else '') + rest
        else:
            text = keine
        print(f'  {p.name:<{breite}}  {text}')
    if uebrige:
        print('Weitere offene Platzhalter (nicht Teil dieses Werkzeugs): '
              + ', '.join(f'{art} {n}' for art, n in sorted(uebrige.items())))
    frei = [(p.name, z, was) for p, *_, b in ergebnisse for z, was in b['entfernt_frei']]
    if frei:
        print(f'Freigeschaltete WhatsApp-Inhalte ({KENNUNG}="whatsapp"), die wegfallen '
              '(Zeile vor dem Entfernen):')
        for name, z, was in frei:
            print(f'  {name}, Zeile {z}: {was}')
    for w in warnungen:
        print(f'Warnung: {w}', file=sys.stderr)

    if not geaendert:
        if wa_reste:
            print('Automatisch ist nichts zu ändern. ' + wa_rest)
        else:
            print('Nichts zu ändern: Die Seiten entsprechen bereits diesen Angaben.')
        return 0
    if not args.schreiben:
        print(f'{_mehrzahl(len(geaendert), "Datei würde", "Dateien würden")} geändert. Zum Schreiben '
              'denselben Befehl mit --schreiben ausführen.')
        if wa_reste:
            print('Auch danach gilt: ' + wa_rest)
        return 0

    for name in git_offen(ordner, [p.name for p, *_ in geaendert]):
        print(f'Achtung: {name} hat noch nicht committete Änderungen (git status). Sie bleiben erhalten '
              'und werden mitgeschrieben; prüfen Sie danach mit git diff, was alles geändert ist.',
              file=sys.stderr)
    rueckgabe = 0
    geschrieben = []
    for p, roh, _, neu, _ in geaendert:
        try:
            if p.read_bytes() != roh:
                print(f'Fehler: {p.name} wurde während des Laufs geändert und deshalb nicht geschrieben. '
                      'Bitte noch einmal ausführen.', file=sys.stderr)
                rueckgabe = 1
                continue
            schreiben(p, neu.encode('utf-8'))
        except OSError as e:
            print(f'Fehler: {p.name} liess sich nicht schreiben ({e}); die Datei ist unverändert.',
                  file=sys.stderr)
            rueckgabe = 1
            continue
        geschrieben.append(p.name)
        print(f'geschrieben: {p.name}')
    print(f'{_mehrzahl(len(geschrieben), "Datei", "Dateien")} geschrieben.')
    if rueckgabe:
        print('Nicht alle Seiten wurden geschrieben. Nach dem Beheben der Ursache denselben Befehl noch '
              'einmal ausführen; schon geschriebene Seiten bleiben dann, wie sie sind.', file=sys.stderr)
    if 'datenschutz.html' in geschrieben:
        print('Hinweis: Die Datenschutzerklärung hat sich geändert; bitte das Datum bei «Stand» nachführen.')
    if wa_reste:
        print('Noch offen: ' + wa_rest)
    return rueckgabe


def schreiben(pfad, daten):
    """Schreibt über eine Zwischendatei im selben Ordner: Bricht das Schreiben ab (etwa bei vollem
    Datenträger), bleibt die alte Seite ganz erhalten statt halb überschrieben."""
    if pfad.is_symlink():
        pfad.write_bytes(daten)
        return
    fd, zwischen = tempfile.mkstemp(dir=str(pfad.parent), prefix=f'.{pfad.name}.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(daten)
        os.chmod(zwischen, pfad.stat().st_mode & 0o7777)
        os.replace(zwischen, str(pfad))
    except BaseException:
        try:
            os.unlink(zwischen)
        except OSError:
            pass
        raise


if __name__ == '__main__':
    sys.exit(main())
